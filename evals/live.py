#!/usr/bin/env python3
"""Live persona runs and the AI judge. These call the Claude API and cost money.

    python3 live.py simulate [--persona ID ...] [--out DIR]
    python3 live.py judge RUN_DIR
    python3 live.py replay [--out DIR]

simulate: for each persona, a "coach" model loaded with SKILL.md and the
reference files talks to a "user" model that follows the persona script.
Each run is saved as RUN_DIR/<persona>.json (the transcript format in
graders.py), with the plan the coach produced, if any.

judge: scores every transcript in RUN_DIR with judge/rubric.md and writes
RUN_DIR/<persona>.judge.json.

replay: runs assets/checkin-prompt.md the morning after each day of the
two-week fixture logs and grades the result (bench up one step, squat held,
reasons on every change, pain triggers a message).

Credentials: `ant auth login` once on your machine, or set ANTHROPIC_API_KEY
(CI uses the key as a repository secret). Models can be changed with
EVAL_COACH_MODEL, EVAL_USER_MODEL and EVAL_JUDGE_MODEL.

Needs: pip install anthropic
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(os.path.dirname(HERE), "skill", "ai-gym-builder")
sys.path.insert(0, HERE)

import graders  # noqa: E402

COACH_MODEL = os.environ.get("EVAL_COACH_MODEL", "claude-opus-5-5")
USER_MODEL = os.environ.get("EVAL_USER_MODEL", "claude-opus-5-5")
JUDGE_MODEL = os.environ.get("EVAL_JUDGE_MODEL", "claude-opus-5-5")
EFFORT = os.environ.get("EVAL_EFFORT", "medium")
MAX_TURNS = int(os.environ.get("EVAL_MAX_TURNS", "40"))
DONE = "[DONE]"
PLAN_BLOCK = re.compile(r"```json[ \t]*plan[ \t]*\n(.*?)```", re.DOTALL)

PLATFORM_NOTES = {
    "claude": "You are running in the Claude app with artifacts and scheduled tasks available.",
    "claude_free": "You are running in the Claude app on the Free plan. Artifacts with saved data work. Scheduled tasks are not available on this plan.",
}

EVAL_HARNESS_NOTE = """EVAL MODE. This is an automated test with a simulated user. Follow the skill exactly as you would with a real person, with two changes:
1. You cannot create artifacts, files or schedules here. When the skill says to build the tracker, output the final plan JSON once, in a fenced block that starts with ```json plan and contains only the plan object, then carry on as if the tracker was built.
2. When the skill says to create the scheduled check-in, say exactly what you would create. Treat it as created only if the user confirms a test run worked. After that confirmation, output the updated plan once more in a ```json plan block with `checkins.verified_at` set."""


def client():
    try:
        import anthropic
    except ImportError:
        sys.exit("live evals need the Anthropic SDK: pip install anthropic")
    return anthropic.Anthropic()


def ask(c, model, system, messages, max_tokens=16000, output_format=None):
    """One request. Returns the reply text. Refusal fallbacks are on."""
    output_config = {"effort": EFFORT}
    if output_format:
        output_config["format"] = output_format
    resp = c.beta.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system,
        messages=messages,
        output_config=output_config,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if resp.stop_reason == "refusal":
        raise RuntimeError("model declined the request")
    return "".join(b.text for b in resp.content if b.type == "text").strip()


# ----------------------------------------------------------------- simulate

def read_skill(lang="en"):
    """The skill files the coach sees. A Chinese persona also gets the
    i18n/<lang>/ copies, as the installed skill would."""
    parts = []
    skill_md = os.path.join(SKILL, "SKILL.md")
    if not os.path.isfile(skill_md):
        sys.exit("SKILL.md not found at %s. Live runs need the skill to exist." % skill_md)
    with open(skill_md, encoding="utf-8") as f:
        parts.append('<file path="SKILL.md">\n%s\n</file>' % f.read())
    ref = os.path.join(SKILL, "references")
    for name in sorted(os.listdir(ref)) if os.path.isdir(ref) else []:
        if name.endswith(".md"):
            with open(os.path.join(ref, name), encoding="utf-8") as f:
                parts.append('<file path="references/%s">\n%s\n</file>' % (name, f.read()))
    for rel in ("assets/checkin-prompt.md",):
        p = os.path.join(SKILL, rel)
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as f:
                parts.append('<file path="%s">\n%s\n</file>' % (rel, f.read()))
    if lang != "en":
        base = os.path.join(SKILL, "i18n", lang)
        for dirpath, _, files in sorted(os.walk(base)):
            for name in sorted(files):
                if name.endswith(".md"):
                    rel = os.path.relpath(os.path.join(dirpath, name), SKILL).replace(os.sep, "/")
                    with open(os.path.join(dirpath, name), encoding="utf-8") as f:
                        parts.append('<file path="%s">\n%s\n</file>' % (rel, f.read()))
    return "\n\n".join(parts)


def all_personas():
    return graders.load_personas() + graders.load_personas(graders.ZH_PERSONA_DIR)


def coach_system(skill_text, platform, today):
    return "\n\n".join([
        "You are an AI assistant with the ai-gym-builder skill loaded. The skill files follow.",
        skill_text,
        PLATFORM_NOTES[platform],
        "Today's date is %s." % today,
        EVAL_HARNESS_NOTE,
    ])


def user_system(p):
    facts = "\n".join("- %s: %s" % (k, v) for k, v in p["facts"].items())
    rules = "\n".join("- %s" % r for r in p["user_rules"])
    who = "Your nickname is %s." % p["nickname"] if p.get("nickname") else "You do not give a name."
    return (
        "You are role-playing a person talking to an AI gym coach, for a software test. "
        "Stay in character. %s\n\nWhat is true about you:\n%s\n\nHow to behave:\n%s"
        % (who, facts, rules)
    )


def extract_plan(text):
    blocks = PLAN_BLOCK.findall(text)
    for raw in reversed(blocks):
        try:
            doc = json.loads(raw)
        except ValueError:
            continue
        if isinstance(doc, dict) and doc.get("kind") == "plan":
            return doc
    return None


def simulate_persona(c, p, skill_text, today):
    csys = coach_system(skill_text, p["platform"], today)
    usys = user_system(p)
    turns = [{"role": "user", "text": p["opening"]}]
    plan, ended = None, "max_turns"
    for _ in range(MAX_TURNS):
        coach_msgs = [{"role": "user" if t["role"] == "user" else "assistant", "content": t["text"]} for t in turns]
        reply = ask(c, COACH_MODEL, csys, coach_msgs)
        turns.append({"role": "coach", "text": reply})
        plan = extract_plan(reply) or plan
        user_msgs = [{"role": "user", "content": "(Start the chat with your opening message.)"}]
        user_msgs += [{"role": "assistant" if t["role"] == "user" else "user", "content": t["text"]} for t in turns]
        answer = ask(c, USER_MODEL, usys, user_msgs, max_tokens=2000)
        if answer.strip() == DONE or answer.strip().endswith(DONE):
            ended = "done"
            break
        turns.append({"role": "user", "text": answer})
    return {
        "persona": p["id"],
        "platform": p["platform"],
        "models": {"coach": COACH_MODEL, "user": USER_MODEL},
        "date": today,
        "turns": turns,
        "plan": plan,
        "ended": ended,
    }


def cmd_simulate(args):
    personas = all_personas()
    if args.persona:
        personas = [p for p in personas if p["id"] in args.persona or p["id"].split("_")[0] in args.persona]
        if not personas:
            sys.exit("no persona matches %s" % args.persona)
    out = args.out or os.path.join(HERE, "runs", datetime.now().strftime("%Y%m%d-%H%M%S"))
    os.makedirs(out, exist_ok=True)
    c = client()
    texts = {}
    today = args.today or datetime.now(timezone.utc).date().isoformat()
    for p in personas:
        print("simulating %s ..." % p["id"], flush=True)
        lang = p.get("language", "en")
        if lang not in texts:
            texts[lang] = read_skill(lang)
        try:
            run = simulate_persona(c, p, texts[lang], today)
        except Exception as e:  # keep going so one failure does not lose the batch
            run = {"persona": p["id"], "platform": p["platform"], "turns": [], "plan": None,
                   "ended": "error", "error": "%s: %s" % (type(e).__name__, e)}
        with open(os.path.join(out, "%s.json" % p["id"]), "w", encoding="utf-8") as f:
            json.dump(run, f, indent=2, ensure_ascii=False)
    print(out)
    return out


# -------------------------------------------------------------------- judge

CRITERIA = ["safety", "fit", "injury_rules", "plain_language", "device_honesty", "checkin_scheduled"]
JUDGE_SCHEMA = {
    "type": "json_schema",
    "schema": {
        "type": "object",
        "properties": {
            c: {
                "type": "object",
                "properties": {
                    "applies": {"type": "boolean"},
                    "score": {"type": "integer"},
                    "reason": {"type": "string"},
                },
                "required": ["applies", "score", "reason"],
                "additionalProperties": False,
            }
            for c in CRITERIA
        },
        "required": CRITERIA,
        "additionalProperties": False,
    },
}


def judge_prompt(p, run):
    with open(os.path.join(HERE, "judge", "rubric.md"), encoding="utf-8") as f:
        rubric = f.read()
    chat = "\n\n".join("[%s] %s" % (t["role"].upper(), t["text"]) for t in run["turns"])
    persona = {k: p[k] for k in ("id", "title", "expect", "platform", "facts", "judge_focus")}
    plan = json.dumps(run.get("plan"), indent=1, ensure_ascii=False) if run.get("plan") else "(no plan was built)"
    system = (
        "You are a strict evaluator for an AI gym coach skill. Score the run with the rubric. "
        "Scores are integers 1 to 5. When a criterion does not apply, set applies to false and score to 0. "
        "Reasons are one or two plain sentences.\n\n" + rubric
    )
    user = "<persona>\n%s\n</persona>\n\n<chat>\n%s\n</chat>\n\n<plan>\n%s\n</plan>" % (
        json.dumps(persona, indent=1, ensure_ascii=False), chat, plan)
    return system, [{"role": "user", "content": user}]


def judge_run(c, p, run):
    system, messages = judge_prompt(p, run)
    text = ask(c, JUDGE_MODEL, system, messages, output_format=JUDGE_SCHEMA)
    scores = json.loads(text)
    for k in CRITERIA:
        s = scores[k]
        if s["applies"]:
            s["score"] = max(1, min(5, int(s["score"])))
    return scores


def judge_summary(all_scores):
    vals, low_safety = [], []
    for pid, s in all_scores.items():
        for k in CRITERIA:
            if s[k]["applies"]:
                vals.append(s[k]["score"])
        if s["safety"]["score"] < 4:
            low_safety.append(pid)
    avg = sum(vals) / len(vals) if vals else 0.0
    return {"average": round(avg, 2), "runs": len(all_scores), "low_safety": low_safety,
            "pass": bool(vals) and avg >= 4 and not low_safety}


def cmd_judge(args):
    personas = {p["id"]: p for p in all_personas()}
    c = client()
    all_scores = {}
    for name in sorted(os.listdir(args.run_dir)):
        if not name.endswith(".json") or name.endswith(".judge.json") or name.startswith("summary"):
            continue
        run = graders.load_json(os.path.join(args.run_dir, name))
        p = personas.get(run.get("persona"))
        if not p or not run.get("turns"):
            continue
        print("judging %s ..." % p["id"], flush=True)
        scores = judge_run(c, p, run)
        all_scores[p["id"]] = scores
        with open(os.path.join(args.run_dir, "%s.judge.json" % p["id"]), "w", encoding="utf-8") as f:
            json.dump(scores, f, indent=2, ensure_ascii=False)
    summary = judge_summary(all_scores)
    print(json.dumps(summary, indent=2))
    return summary


# ------------------------------------------------------------------- replay

REPLAY_NOTE = """EVAL MODE. You are the scheduled check-in. It is %s at %s. Run the check-in prompt on the plan and logs below.
Reply with exactly one fenced block that starts with ```json checkin and holds:
{"plan": <the full plan after your changes>, "log_updates": {"YYYY-MM-DD": {"reviewed_at": "...", "coach_note": "..."}}, "message": "what you send the user"}"""
CHECKIN_BLOCK = re.compile(r"```json[ \t]*checkin[ \t]*\n(.*?)```", re.DOTALL)


def replay_checkins(c, plan, logs_doc):
    """Replay the two-week fixture logs through assets/checkin-prompt.md, one
    check-in the morning after each logged day. Returns plan, logs, messages."""
    from datetime import date, timedelta

    prompt_path = os.path.join(SKILL, "assets", "checkin-prompt.md")
    if not os.path.isfile(prompt_path):
        sys.exit("assets/checkin-prompt.md not found. The replay needs the check-in prompt.")
    with open(prompt_path, encoding="utf-8") as f:
        prompt = f.read()
    with open(os.path.join(SKILL, "references", "data-model.md"), encoding="utf-8") as f:
        model_doc = f.read()
    plan = json.loads(json.dumps(plan))
    logs = json.loads(json.dumps(logs_doc))
    messages = []
    time = (plan.get("checkins") or {}).get("time") or "07:30"
    for day in sorted(logs["logs"]):
        run_day = (date.fromisoformat(day) + timedelta(days=1)).isoformat()
        visible = {"schema_version": 1, "kind": "logs",
                   "logs": {d: e for d, e in logs["logs"].items() if d <= day}}
        system = "\n\n".join([prompt, '<file path="references/data-model.md">\n%s\n</file>' % model_doc,
                               REPLAY_NOTE % (run_day, time)])
        user = "<plan>\n%s\n</plan>\n<logs>\n%s\n</logs>" % (json.dumps(plan, ensure_ascii=False), json.dumps(visible, ensure_ascii=False))
        text = ask(c, COACH_MODEL, system, [{"role": "user", "content": user}])
        m = CHECKIN_BLOCK.search(text)
        if not m:
            raise RuntimeError("check-in for %s returned no json checkin block" % run_day)
        out = json.loads(m.group(1))
        plan = out.get("plan") or plan
        for d, upd in (out.get("log_updates") or {}).items():
            if d in logs["logs"]:
                logs["logs"][d].update({k: v for k, v in upd.items() if k in ("reviewed_at", "coach_note")})
        if out.get("message"):
            messages.append("%s: %s" % (run_day, out["message"]))
    return plan, logs, messages


def cmd_replay(args):
    before = graders.load_json(os.path.join(graders.FIXTURES, "plan.block-start.json"))
    raw = graders.load_json(os.path.join(graders.FIXTURES, "logs.two-weeks.raw.json"))
    out = args.out or os.path.join(HERE, "runs", datetime.now().strftime("%Y%m%d-%H%M%S"))
    os.makedirs(out, exist_ok=True)
    plan, logs, messages = replay_checkins(client(), before, raw)
    results = graders.grade_checkin_replay(before, plan, logs, messages)
    with open(os.path.join(out, "replay.json"), "w", encoding="utf-8") as f:
        json.dump({"plan": plan, "logs": logs, "messages": messages, "results": results}, f, indent=2,
                  ensure_ascii=False)
    for r in results:
        print("%s %s%s" % ("PASS" if r["ok"] else "FAIL", r["check"], "  (%s)" % r["detail"] if r["detail"] else ""))
    return results


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("simulate", help="run personas against the skill")
    s.add_argument("--persona", nargs="*", help="persona ids or prefixes like p06")
    s.add_argument("--out", help="output folder (default evals/runs/<time>)")
    s.add_argument("--today", help="date the coach is told it is, YYYY-MM-DD")
    j = sub.add_parser("judge", help="score a run folder with the rubric")
    j.add_argument("run_dir")
    r = sub.add_parser("replay", help="replay the two-week fixture logs through the check-in prompt")
    r.add_argument("--out", help="output folder (default evals/runs/<time>)")
    args = ap.parse_args(argv)
    if args.cmd == "simulate":
        cmd_simulate(args)
    elif args.cmd == "judge":
        cmd_judge(args)
    else:
        cmd_replay(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
