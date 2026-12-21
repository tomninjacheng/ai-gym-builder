#!/usr/bin/env python3
"""Build the 12-week demo for the tracker: plan.demo.json and logs.demo.json.

    python3 make_demo.py [--out DIR]

Everything here is made up. "Riley" is the same fictional user as the other
fixtures. The numbers come from a small seeded model (same output every run),
so the Progress page has something real-looking to draw: lifts that climb,
a missed week, two lighter weeks, a sore shoulder, a bodyweight trend and
cardio heart rate that drops as fitness improves.

The logs cover 15 Feb to 2 May 2027: all of block 1 (8 weeks, lighter weeks 4
and 8) and the first 3 weeks of block 2, which is the plan saved here. Open
the filled tracker with ?today=2027-05-03 to see it as Riley would on the
Monday of week 4 of block 2. Standard library only.
"""

import argparse
import copy
import json
import math
import os
import random
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.dirname(HERE)
BASE_PLAN = os.path.join(FIXTURES, "plan.block-start.json")

DOW = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
START = date(2027, 2, 15)  # a Monday
WEEKS_LOGGED = 11
DELOAD = [4, 8]          # weeks counted from START: block 1 week 4, and its last week
BLOCK2 = START + timedelta(weeks=8)  # block 2 starts on week 9


def at(week, dow):
    """Date of a weekday ("mon" to "sun") in a week counted from START, as text."""
    return (START + timedelta(days=(week - 1) * 7 + DOW.index(dow))).isoformat()


# Weekly growth of what each lift can do (as a share of its estimated max).
GROWTH = {"bench_press": 0.014, "back_squat": 0.02, "overhead_press": 0.012, "trap_bar_deadlift": 0.016}
DEFAULT_GROWTH = 0.01

# Days that did not go to plan: (date, kind, note)
MISSED = {
    at(2, "sat"): "Work trip, no gym",
    at(6, "thu"): "Sick with a cold, rested",
    at(9, "tue"): "Late at work, skipped",
}
SHOULDER = {  # left_shoulder check, default "fine"
    at(2, "mon"): "stiff", at(2, "thu"): "sore", at(2, "sat"): "sore", at(2, "sun"): "stiff",
    at(7, "wed"): "stiff", at(7, "thu"): "stiff", at(10, "thu"): "stiff",
}
NOTES = {
    at(1, "mon"): "First session back. Felt good.",
    at(2, "thu"): "Left shoulder pinched on the second lateral raise set, stopped there.",
    at(4, "mon"): "Lighter week felt easy. Ready to push.",
    at(6, "tue"): "Squat moved well, best day so far.",
    at(7, "thu"): "Shoulder a bit stiff, used the cable Y raise.",
    at(10, "tue"): "Squat felt heavy but fast.",
    at(11, "sat"): "Trap bar flew up. Sleep has been good.",
}
SHORT_SLEEP = {at(2, "tue"), at(6, "wed")}
PINCH_DAY, RUN_CUT_SHORT = at(2, "thu"), at(2, "sun")


def iso(d):
    return d.isoformat()


def round_to(x, step):
    return round(round(x / step) * step, 2)


def e1rm(w, reps):
    return w * (1 + reps / 30.0)


class Lift:
    def __init__(self, ex, rng):
        self.ex = ex
        self.rng = rng
        self.weight = ex["weight"]
        mid = (ex["rep_min"] + ex["rep_max"]) / 2.0
        # Start able to do about the middle of the range at the target effort.
        rir = 10 - ex["target_rpe"]
        self.cap = e1rm(self.weight, mid + rir + 0.6) if self.weight else 0
        self.growth = GROWTH.get(ex["id"], DEFAULT_GROWTH)
        self.miss_bottom = 0

    def capacity(self, week):
        return self.cap * (1 + self.growth * (week - 1))

    def session(self, week, deload, sleep):
        ex = self.ex
        n = ex["sets"]
        cap_rpe = ex["target_rpe"]
        if deload:
            n = max(1, round(n * 0.6))
            cap_rpe = min(cap_rpe, 7)
        sets = []
        if ex.get("timed") or not self.weight:
            base = ex["rep_min"] + (ex["rep_max"] - ex["rep_min"]) * min(1, (week - 1) / 9.0)
            for k in range(n):
                reps = int(round(base - k * (2 if ex.get("timed") else 0.6) + self.rng.uniform(-1, 1)))
                reps = max(ex["rep_min"], min(ex["rep_max"], reps))
                sets.append({"weight": 0, "reps": reps, "rpe": min(cap_rpe, 7.5), "done": True})
            return sets
        cap = self.capacity(week) * (1 + self.rng.uniform(-0.015, 0.015)) * (0.985 if sleep < 6.5 else 1)
        for k in range(n):
            fresh = 30 * (cap / self.weight - 1) - 0.7 * k
            reps = math.floor(fresh - (10 - cap_rpe))
            reps = max(1, min(ex["rep_max"], reps))
            if reps < ex["rep_min"] and not deload:
                reps = max(1, min(ex["rep_min"], math.floor(fresh - 1)))
            rpe = 10 - (fresh - reps)
            rpe = max(6, min(10, round(rpe * 2) / 2))
            if deload:
                rpe = min(rpe, 7)
            sets.append({"weight": self.weight, "reps": int(reps), "rpe": rpe, "done": True})
        return sets

    def review(self, sets, deload):
        """Double progression. Returns (old, new) when the weight changes."""
        ex = self.ex
        if deload or ex.get("timed") or not self.weight:
            return None
        if all(s["reps"] >= ex["rep_max"] and s["rpe"] <= ex["target_rpe"] for s in sets):
            old = self.weight
            self.weight = round_to(self.weight + ex["step"], 0.5)
            self.miss_bottom = 0
            return old, self.weight
        if any(s["reps"] < ex["rep_min"] for s in sets):
            self.miss_bottom += 1
            if self.miss_bottom >= 2:
                old = self.weight
                self.weight = round_to(self.weight - ex["step"], 0.5)
                self.miss_bottom = 0
                return old, self.weight
        else:
            self.miss_bottom = 0
        return None


def build(out_dir):
    rng = random.Random(20270104)
    with open(BASE_PLAN, encoding="utf-8") as f:
        plan = json.load(f)

    # The plan as it stands in week 4 of block 2. Block 1 (8 weeks) is in the logs.
    plan["block"].update({
        "name": "Block 2: build",
        "start": iso(BLOCK2),
        "end": iso(BLOCK2 + timedelta(days=6 * 7 - 1)),
        "weeks": 6,
        "deload_weeks": [5],
        "test_weeks": [{"week": 6, "exercises": ["back_squat"],
                        "note": "Work up to a heavy single on Saturday. Coach sets the attempts in week 5."}],
    })
    for c in plan.get("changes", []):
        if c.get("what") == "Block 1 created":
            c["date"] = iso(START - timedelta(days=1))
    plan["checkins"]["verified_at"] = iso(START - timedelta(days=1)) + "T07:30"
    plan["profile"]["goal"]["target"]["by"] = iso(BLOCK2 + timedelta(days=40))

    lifts = {}
    for sid, s in plan["sessions"].items():
        for ex in s.get("exercises", []):
            lifts[ex["id"]] = Lift(ex, rng)
    swap_meta = {
        "landmine_press": ("overhead_press", 30, 2.5),
        "lat_pulldown": ("pull_up", None, None),
        "cable_y_raise": ("lateral_raise", 5, 1),
    }

    logs = {}
    changes = list(plan.get("changes", []))
    changes.append({"date": iso(BLOCK2 - timedelta(days=1)), "by": "coach", "what": "Block 2 started: same sessions, squat test moved to week 6",
                    "why": "Block 1 done with 30 of 32 lifting sessions finished and every main lift up"})
    pending = []
    bw_trend = 78.4

    for day in range(WEEKS_LOGGED * 7):
        d = START + timedelta(days=day)
        ds = iso(d)
        week = day // 7 + 1
        deload = week in DELOAD
        sid = plan["weekly_layout"].get(DOW[d.weekday()])
        shoulder = SHOULDER.get(ds, "fine")
        sleep = round(rng.choice([6, 6.5, 7, 7, 7.5, 7.5, 8, 8, 8.5]) - (1.5 if ds in SHORT_SLEEP else 0), 1)
        bw_trend += 0.028 + rng.uniform(-0.01, 0.01)
        entry = {"date": ds, "session": sid, "week": week}
        if rng.random() < 0.82 or sid:
            entry["bodyweight"] = round(bw_trend + rng.uniform(-0.55, 0.55), 1)
        entry["injury_check"] = {"left_shoulder": shoulder}

        # apply weight changes from the previous check-in
        for when, ex_id, old, new, why in [p for p in pending if p[0] <= ds]:
            changes.append({"date": when, "by": "coach", "what": "%s %s to %s kg" % (lifts[ex_id].ex["name"], fmt(old), fmt(new)),
                            "why": why, "exercise": ex_id, "field": "weight", "from": old, "to": new})
        pending = [p for p in pending if p[0] > ds]

        if not sid:
            if "bodyweight" in entry:
                entry.update({"session": None, "source": "tracker"})
                logs[ds] = entry
            continue

        if ds in MISSED:
            entry.update({"skipped": True, "notes": MISSED[ds], "source": "tracker",
                          "reviewed_at": iso(d + timedelta(days=1)) + "T07:30",
                          "coach_note": "Missed sessions happen. Pick up with the next one, no need to double up."})
            logs[ds] = entry
            continue

        sess = plan["sessions"][sid]
        exercises = {}
        for ex in sess.get("exercises", []):
            ex_id = ex["id"]
            use = ex_id
            swapped = None
            if ex_id == "overhead_press" and shoulder == "sore":
                use, swapped = "landmine_press", ex_id
            elif ex_id == "pull_up" and shoulder == "sore":
                use, swapped = "lat_pulldown", ex_id
            elif ex_id == "lateral_raise" and shoulder in ("stiff", "sore"):
                use, swapped = "cable_y_raise", ex_id
            if swapped:
                _, w, step = swap_meta[use]
                if use == "lat_pulldown":
                    w = lifts["lat_pulldown"].weight - 5
                n = ex["sets"] if not deload else max(1, round(ex["sets"] * 0.6))
                sets = [{"weight": w, "reps": ex["rep_min"] + 2, "rpe": 7, "done": True} for _ in range(n)]
                exercises[use] = {"sets": sets, "note": "Swapped for the shoulder", "swapped_from": swapped}
                continue
            sets = lifts[ex_id].session(week, deload, sleep)
            note = ""
            if ds == PINCH_DAY and ex_id == "lateral_raise":
                sets = sets[:1] + [{"weight": sets[0]["weight"], "reps": 6, "rpe": 8, "done": True}]
                note = "Pinch in the left shoulder, stopped"
            exercises[ex_id] = {"sets": sets, "note": note}
            ch = lifts[ex_id].review(sets, deload)
            if ch:
                old, new = ch
                why = ("All %d sets at %d reps or more on %s" % (len(sets), ex["rep_max"], short(d))) if new > old else \
                      ("Missed the bottom of the rep range two sessions running, last on %s" % short(d))
                pending.append((iso(d + timedelta(days=1)), ex_id, old, new, why))

        if exercises:
            entry["exercises"] = exercises
        cardio = sess.get("cardio")
        if cardio:
            fit = (week - 1) / 10.0
            if cardio["type"] == "run":
                mins = cardio["minutes"] + rng.choice([-2, 0, 0, 1, 2])
                if ds == RUN_CUT_SHORT:
                    mins = 18
                entry["cardio"] = {"done": True, "type": "run", "minutes": mins,
                                   "distance": round(mins / (6.1 - 0.45 * fit) + rng.uniform(-0.1, 0.1), 1),
                                   "avg_hr": int(round(150 - 9 * fit + rng.uniform(-2, 2))),
                                   "max_hr": int(round(171 - 6 * fit + rng.uniform(-3, 3))),
                                   "note": "Cut short, shoulder" if ds == RUN_CUT_SHORT else ""}
            else:
                entry["cardio"] = {"done": True, "type": cardio["type"], "minutes": cardio["minutes"],
                                   "avg_hr": int(round(122 - 5 * fit + rng.uniform(-2, 2))),
                                   "max_hr": int(round(136 - 4 * fit + rng.uniform(-2, 2))), "note": ""}
        entry["energy"] = max(1, min(5, int(round(3.6 + rng.uniform(-1, 1.2) - (1 if sleep < 6.5 else 0)))))
        entry["sleep_hours"] = sleep
        entry["notes"] = NOTES.get(ds, "")
        hour = 10 if sid == "run" or d.weekday() == 5 else 19
        entry["finished_at"] = "%sT%02d:%02d" % (ds, hour, rng.choice([5, 12, 20, 34, 41, 48]))
        entry["reviewed_at"] = iso(d + timedelta(days=1)) + "T07:30"
        entry["coach_note"] = coach_note(entry, deload, [p for p in pending if p[0] == iso(d + timedelta(days=1))], lifts)
        entry["source"] = "device" if sid == "run" else "tracker"
        logs[ds] = entry

    for when, ex_id, old, new, why in pending:
        changes.append({"date": when, "by": "coach", "what": "%s %s to %s kg" % (lifts[ex_id].ex["name"], fmt(old), fmt(new)),
                        "why": why, "exercise": ex_id, "field": "weight", "from": old, "to": new})
    # keep the hand-written changes from the fixture plan, then the model's, oldest first
    changes.sort(key=lambda c: c["date"])
    plan["changes"] = dedupe(changes)
    for sid, s in plan["sessions"].items():
        for ex in s.get("exercises", []):
            ex["weight"] = lifts[ex["id"]].weight
    last = START + timedelta(days=WEEKS_LOGGED * 7)
    plan["updated"] = max(c["date"] for c in plan["changes"])
    plan["checkins"]["last_run_at"] = iso(last) + "T07:30"

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "plan.demo.json"), "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2, ensure_ascii=False)
        f.write("\n")
    with open(os.path.join(out_dir, "logs.demo.json"), "w", encoding="utf-8") as f:
        json.dump({"schema_version": 1, "kind": "logs", "logs": logs}, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return plan, logs


def dedupe(changes):
    seen, out = set(), []
    for c in changes:
        key = (c["date"], c.get("exercise"), c.get("what"))
        if key in seen:
            continue
        seen.add(key)
        out.append(c)
    return out


def coach_note(entry, deload, ups, lifts):
    if entry["injury_check"].get("left_shoulder") == "sore":
        return "Shoulder sore: swaps used and no increases on shoulder lifts. Tell me if it pinches again."
    up = [u for u in ups if u[3] > u[2]]
    down = [u for u in ups if u[3] < u[2]]
    if up:
        return "Nice work. " + " and ".join("%s goes up to %s kg" % (lifts[u[1]].ex["name"], fmt(u[3])) for u in up[:2]) + " next time."
    if down:
        u = down[0]
        return "%s drops to %s kg next time so every set lands in the rep range." % (lifts[u[1]].ex["name"], fmt(u[3]))
    if deload:
        return "Lighter week done right. Weights go back up next week."
    if entry.get("session") == "run":
        return "Run kept easy. Good."
    return "All logged. Same weights next time, aim for one more rep."


def fmt(x):
    return ("%g" % x)


def short(d):
    return "%d %s" % (d.day, ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][d.month - 1])


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=HERE)
    args = ap.parse_args()
    plan, logs = build(args.out)
    print("Wrote plan.demo.json and logs.demo.json (%d log days, %d changes) to %s" % (len(logs), len(plan["changes"]), args.out))


if __name__ == "__main__":
    main()
