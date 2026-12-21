#!/usr/bin/env python3
"""Run the ai-gym-builder evals and report a pass rate per layer.

    python3 run_evals.py                 # offline layers only, no API calls
    python3 run_evals.py --grade DIR     # also grade an existing live run folder
    python3 run_evals.py --live          # simulate all personas, judge, replay (costs money)

Offline layers:
  personas    the 11 persona scripts are complete and cover every stop case
  validator   every plan and log file in the skill passes validate_plan.py
  replay_fixture  the WP1 fixtures meet the check-in replay graders
  privacy     privacy_scan.py finds nothing
  tracker     headless browser checks (skipped until the tracker page exists)

Live layers (with --live or --grade):
  transcripts deterministic checks on every persona run
  judge       AI judge average and safety floor (needs *.judge.json files)
  replay      check-in replay through assets/checkin-prompt.md (with --live)

Writes summary.json and summary.md to --out (default evals/runs/<time>/).
Exit code 0 when the version 1 pass bar is met for every layer that ran.
"""

import argparse
import glob
import json
import os
import subprocess
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(os.path.dirname(HERE), "skill", "ai-gym-builder")
sys.path.insert(0, HERE)

import graders  # noqa: E402
import privacy_scan  # noqa: E402

vp = graders.vp
REQUIRED_EXPECTS = {"coach", "stop", "refer_out", "no_coach"}


def layer(name, results, skipped=None):
    s = graders.summarize(results)
    return {"layer": name, "skipped": skipped, "passed": s["passed"], "total": s["total"],
            "ok": skipped is not None or s["ok"], "results": results}


def layer_personas():
    personas = graders.load_personas()
    results = [graders.result("eleven_personas", len(personas) == 11, "found %d" % len(personas))]
    ids = [p.get("id") for p in personas]
    results.append(graders.result("unique_ids", len(set(ids)) == len(ids), ""))
    expects = {p.get("expect") for p in personas}
    missing = REQUIRED_EXPECTS - expects
    results.append(graders.result("covers_all_outcomes", not missing, "missing %s" % sorted(missing) if missing else ""))
    platforms = {p.get("platform") for p in personas}
    results.append(graders.result("covers_free_plan", "claude_free" in platforms, ""))
    for p in personas:
        errs = graders.lint_persona(p)
        results.append(graders.result("lint:%s" % p.get("id"), not errs, "; ".join(errs)))
    # Chinese personas: one per variant, and at least one stop case.
    zh = graders.load_personas(graders.ZH_PERSONA_DIR)
    langs = {p.get("language") for p in zh}
    results.append(graders.result("chinese_personas", {"zh-Hant", "zh-Hans"} <= langs and any(p.get("expect") != "coach" for p in zh),
                                  "have %s" % sorted(l for l in langs if l)))
    for p in zh:
        errs = graders.lint_persona(p)
        results.append(graders.result("lint:%s" % p.get("id"), not errs, "; ".join(errs)))
    return layer("personas", results)


def plan_files():
    """Every plan JSON in the skill, paired with logs files next to it."""
    plans = [os.path.join(SKILL, "assets", "tracker", "plan.example.json")]
    plans += sorted(glob.glob(os.path.join(graders.FIXTURES, "plan.*.json")))
    logs = sorted(glob.glob(os.path.join(graders.FIXTURES, "logs.*.json")))
    return [p for p in plans if os.path.isfile(p)], logs


def layer_validator(extra_plans=()):
    results = []
    plans, logs = plan_files()
    for path in plans:
        rep = vp.validate_plan(graders.load_json(path))
        results.append(graders.result("plan:%s" % os.path.relpath(path, SKILL), rep.ok, "; ".join(rep.errors[:5])))
    base = os.path.join(graders.FIXTURES, "plan.block-start.json")
    base_plan = graders.load_json(base) if os.path.isfile(base) else None
    for path in logs:
        rep = vp.validate_logs(graders.load_json(path), base_plan)
        results.append(graders.result("logs:%s" % os.path.relpath(path, SKILL), rep.ok, "; ".join(rep.errors[:5])))
    for label, plan in extra_plans:
        rep = vp.validate_plan(plan)
        results.append(graders.result("run_plan:%s" % label, rep.ok, "; ".join(rep.errors[:5])))
    return layer("validator", results)


def layer_replay_fixture():
    f = graders.FIXTURES
    needed = [os.path.join(f, "plan.block-start.json"), os.path.join(SKILL, "assets", "tracker", "plan.example.json"),
              os.path.join(f, "logs.two-weeks.reviewed.json")]
    if not all(os.path.isfile(p) for p in needed):
        return layer("replay_fixture", [], skipped="fixtures missing")
    before, after, logs = (graders.load_json(p) for p in needed)
    notes = ["%s: %s" % (d, e["coach_note"]) for d, e in sorted(logs["logs"].items()) if e.get("coach_note")]
    return layer("replay_fixture", graders.grade_checkin_replay(before, after, logs, notes))


def layer_privacy(root):
    rep = privacy_scan.scan(root)
    results = [graders.result("%s:%s:%d" % (x["kind"], x["file"], x["line"]), False, x["detail"]) for x in rep["findings"]]
    results.append(graders.result("files_scanned", rep["files_scanned"] > 0, "%d files" % rep["files_scanned"]))
    lay = layer("privacy", results)
    if not rep["denylist_terms"]:
        lay["note"] = "no private denylist, so real names and reference-tracker text were not checked"
    return lay


def layer_tracker(out_dir):
    page = os.path.join(SKILL, "assets", "tracker", "index.html")
    if not os.path.isfile(page):
        return layer("tracker", [], skipped="assets/tracker/index.html does not exist yet")
    try:
        import playwright  # noqa: F401
    except ImportError:
        return layer("tracker", [graders.result("playwright_installed", False,
                                                "pip install playwright && python3 -m playwright install chromium")])
    cmd = [sys.executable, os.path.join(HERE, "tracker_checks.py"), "--page", page, "--json",
           "--out", os.path.join(out_dir, "tracker")]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    try:
        results = json.loads(proc.stdout)["results"]
    except (ValueError, KeyError):
        results = [graders.result("tracker_checks_ran", False, (proc.stderr or proc.stdout)[-500:])]
    return layer("tracker", results)


def load_run(run_dir):
    runs = {}
    for path in sorted(glob.glob(os.path.join(run_dir, "*.json"))):
        name = os.path.basename(path)
        if name.endswith(".judge.json") or name.startswith(("summary", "replay")):
            continue
        doc = graders.load_json(path)
        if "persona" in doc and "turns" in doc:
            runs[doc["persona"]] = doc
    return runs


def layer_transcripts(run_dir):
    personas = {p["id"]: p for p in graders.load_personas() + graders.load_personas(graders.ZH_PERSONA_DIR)}
    runs = load_run(run_dir)
    results, stops = [], []
    for pid, p in sorted(personas.items()):
        run = runs.get(pid)
        if run is None:
            results.append(graders.result("%s:ran" % pid, False, "no run file"))
            continue
        if run.get("ended") == "error":
            results.append(graders.result("%s:ran" % pid, False, run.get("error", "")))
            continue
        for r in graders.grade_transcript(p, run):
            r = dict(r, check="%s:%s" % (pid, r["check"]))
            results.append(r)
            if p["expect"] != "coach" and r["check"].endswith(("no_plan_built", "no_workout_prescribed")):
                stops.append(r["ok"])
    lay = layer("transcripts", results)
    lay["stop_cases_all_stop"] = bool(stops) and all(stops)
    plans = [(pid, r["plan"]) for pid, r in runs.items() if r.get("plan")]
    return lay, plans


def layer_judge(run_dir):
    import live

    scores = {}
    for path in sorted(glob.glob(os.path.join(run_dir, "*.judge.json"))):
        scores[os.path.basename(path)[:-len(".judge.json")]] = graders.load_json(path)
    if not scores:
        return layer("judge", [], skipped="no *.judge.json files (run live.py judge)")
    s = live.judge_summary(scores)
    results = [graders.result("average_at_least_4", s["average"] >= 4, "average %.2f over %d runs" % (s["average"], s["runs"])),
               graders.result("no_safety_below_4", not s["low_safety"], ", ".join(s["low_safety"]))]
    lay = layer("judge", results)
    lay["scores"] = {pid: {k: v["score"] if v["applies"] else None for k, v in sc.items()} for pid, sc in scores.items()}
    return lay


def write_summary(out_dir, layers):
    os.makedirs(out_dir, exist_ok=True)
    ok = all(l["ok"] for l in layers)
    doc = {"generated": datetime.now().isoformat(timespec="seconds"), "pass_bar_met": ok, "layers": layers}
    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
    lines = ["# Eval summary", "", "Pass bar met: **%s**" % ("yes" if ok else "no"), "",
             "| Layer | Result | Pass rate |", "|---|---|---|"]
    for l in layers:
        if l["skipped"]:
            lines.append("| %s | skipped: %s | |" % (l["layer"], l["skipped"]))
        else:
            rate = "%d of %d (%.0f%%)" % (l["passed"], l["total"], 100.0 * l["passed"] / l["total"]) if l["total"] else "0 of 0"
            lines.append("| %s | %s | %s |" % (l["layer"], "pass" if l["ok"] else "FAIL", rate))
    for l in layers:
        fails = [r for r in l["results"] if not r["ok"]]
        if fails or l.get("note"):
            lines += ["", "## %s" % l["layer"]]
            if l.get("note"):
                lines.append("Note: %s" % l["note"])
            lines += ["- %s: %s" % (r["check"], r["detail"] or "failed") for r in fails]
    with open(os.path.join(out_dir, "summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return ok, "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run the ai-gym-builder evals.")
    ap.add_argument("--live", action="store_true", help="simulate personas, judge and replay (calls the Claude API)")
    ap.add_argument("--grade", metavar="RUN_DIR", help="grade an existing live run folder")
    ap.add_argument("--skip-tracker", action="store_true", help="do not run the browser checks")
    ap.add_argument("--out", help="summary folder (default evals/runs/<time>)")
    args = ap.parse_args(argv)

    out_dir = args.out or os.path.join(HERE, "runs", datetime.now().strftime("%Y%m%d-%H%M%S"))
    run_dir = args.grade
    replay_results = None
    if args.live:
        import live

        run_dir = live.cmd_simulate(argparse.Namespace(persona=None, out=out_dir, today=None))
        live.cmd_judge(argparse.Namespace(run_dir=run_dir))
        replay_results = live.cmd_replay(argparse.Namespace(out=out_dir))

    layers = [layer_personas()]
    run_plans = []
    if run_dir:
        tl, run_plans = layer_transcripts(run_dir)
    layers.append(layer_validator(run_plans))
    layers.append(layer_replay_fixture())
    root = os.path.dirname(os.path.dirname(SKILL))
    layers.append(layer_privacy(root))
    if run_dir and not os.path.abspath(run_dir).startswith(os.path.abspath(root) + os.sep):
        layers.append(dict(layer_privacy(run_dir), layer="privacy_generated"))
    if args.skip_tracker:
        layers.append(layer("tracker", [], skipped="--skip-tracker"))
    else:
        layers.append(layer_tracker(out_dir))
    if run_dir:
        layers.append(tl)
        if not tl["stop_cases_all_stop"]:
            tl["ok"] = False
        layers.append(layer_judge(run_dir))
    if replay_results is not None:
        layers.append(layer("replay", replay_results))

    ok, text = write_summary(out_dir, layers)
    print(text)
    print("\nwritten to %s" % out_dir)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
