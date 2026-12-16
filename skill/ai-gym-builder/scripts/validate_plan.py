#!/usr/bin/env python3
"""Check an ai-gym-builder plan (and optionally its logs) against the data model.

Usage:
    python3 validate_plan.py PLAN.json [--logs LOGS.json] [--json]

Exit code 0 means no errors (warnings are allowed), 1 means at least one error,
2 means a file could not be read. Standard library only, so it runs anywhere
Python 3.8+ is installed.

The rules mirror references/data-model.md. If you change one, change the other.
"""

import argparse
import json
import re
import sys
from datetime import date, datetime

SCHEMA_VERSION = 1

AGE_RANGES = {"18-24", "25-34", "35-44", "45-54", "55-64", "65+"}
WEIGHT_UNITS = {"kg", "lb"}
LANGUAGES = {"en", "zh-Hant", "zh-Hans"}  # profile.language: the language the coach and tracker use
DISTANCE_UNITS = {"km", "mi"}
GOAL_TYPES = {"muscle", "strength", "fat_loss", "fitness", "lift_target"}
TRAINING_AGES = {"none", "under_1", "1_to_3", "3_plus"}
INJURY_STATUS = {"healed", "managing", "active"}
SWAP_WHEN = {"sore", "stiff", "always"}
DEVICES = {"apple_watch", "garmin", "whoop", "oura", "fitbit", "health_connect", "other"}
DATA_PATHS = {"builtin_health", "connector", "community_mcp", "export", "screenshot", "manual"}
GYM_TYPES = {"commercial", "home", "hotel"}
WEEKDAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
COLORS = {"red", "blue", "yellow", "green", "white", "black"}
MUSCLES = {
    "chest", "back", "shoulders", "biceps", "triceps", "forearms",
    "quads", "hamstrings", "glutes", "calves", "core",
}
EQUIPMENT = {"barbell", "dumbbell", "machine", "cable", "bodyweight", "kettlebell", "other"}
LOAD_TYPES = {"total", "per_dumbbell", "stack", "bodyweight_plus"}
PROGRESSION_RULES = {"double_progression", "rpe_based"}
CHANGE_BY = {"coach", "user"}
CHANGE_FIELDS = {"weight", "sets", "rep_min", "rep_max", "target_rpe", "exercise", "layout"}
CHECKIN_PLATFORMS = {
    "claude_scheduled_task", "claude_duet",
    "calendar_reminder", "none",
}
CHECKIN_WHEN = {"after_training_days", "daily", "weekly"}
INJURY_CHECK_VALUES = {"fine", "stiff", "sore"}
LOG_SOURCES = {"tracker", "device", "import"}

# Max hard sets per muscle per week, by training age.
MAX_WEEKLY_SETS = {"none": 16, "under_1": 16, "1_to_3": 22, "3_plus": 26}
MIN_WEEKLY_SETS_WARN = 4
# Sets for one muscle in one session above this get a warning: past about 10,
# extra sets add fatigue faster than they add progress, so split them across days.
MAX_SESSION_SETS_WARN = 10
DEFAULT_CORE_MUSCLES = ["chest", "back", "quads", "hamstrings"]

# Largest allowed weight step, by load type and unit. The lb limits are the kg
# limits converted (x 2.2, one decimal), so kit marked in kg fits an lb plan:
# a 2.5 kg dumbbell jump is 5.5 lb.
MAX_STEP = {
    "total": {"kg": 5, "lb": 11},
    "per_dumbbell": {"kg": 2.5, "lb": 5.5},
    "stack": {"kg": 5, "lb": 11},
    "bodyweight_plus": {"kg": 2.5, "lb": 5.5},
}
TIMEZONE_SOURCES = {"user", "device", "default"}


# Any key that looks like nutrition data is rejected anywhere in the files.
NUTRITION_KEYS = re.compile(
    r"^(calories|kcal|protein|carbs?|carbohydrates?|fats?|macros?|meal(s|_plan)?|"
    r"diet|supplements?|nutrition|food(_log)?)$",
    re.IGNORECASE,
)
# Keys that would hold personal identifiers we must never store.
PII_KEYS = re.compile(
    r"^(full_name|first_name|last_name|surname|email|e_mail|phone|address|"
    r"date_of_birth|dob|birthday|password|passcode)$",
    re.IGNORECASE,
)

ID_RE = re.compile(r"^[a-z0-9]+(_[a-z0-9]+)*$")
TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, path, msg):
        self.errors.append("%s: %s" % (path, msg))

    def warn(self, path, msg):
        self.warnings.append("%s: %s" % (path, msg))

    @property
    def ok(self):
        return not self.errors

    def as_dict(self):
        return {"ok": self.ok, "errors": self.errors, "warnings": self.warnings}


# ---------- small type helpers ----------

def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def parse_date(v):
    if not isinstance(v, str):
        return None
    try:
        return date.fromisoformat(v) if len(v) == 10 else None
    except ValueError:
        return None


def parse_datetime(v):
    if not isinstance(v, str):
        return None
    for fmt in ("%Y-%m-%dT%H:%M", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(v, fmt)
        except ValueError:
            pass
    return None


def need(rep, obj, key, path, kind=None, allowed=None, nullable=False):
    """Check a required key. Returns the value, or None if missing or wrong."""
    if not isinstance(obj, dict) or key not in obj:
        rep.error(path, "missing '%s'" % key)
        return None
    return check_value(rep, obj[key], "%s.%s" % (path, key), kind, allowed, nullable)


def maybe(rep, obj, key, path, kind=None, allowed=None, nullable=True):
    """Check an optional key if present."""
    if not isinstance(obj, dict) or key not in obj:
        return None
    return check_value(rep, obj[key], "%s.%s" % (path, key), kind, allowed, nullable)


def check_value(rep, v, path, kind, allowed, nullable):
    if v is None:
        if not nullable:
            rep.error(path, "must not be null")
        return None
    checks = {
        "str": (lambda x: isinstance(x, str) and x.strip() != "", "a non-empty string"),
        "int": (is_int, "a whole number"),
        "num": (is_num, "a number"),
        "bool": (lambda x: isinstance(x, bool), "true or false"),
        "list": (lambda x: isinstance(x, list), "a list"),
        "dict": (lambda x: isinstance(x, dict), "an object"),
        "date": (lambda x: parse_date(x) is not None, "a date like 2027-01-04"),
        "datetime": (lambda x: parse_datetime(x) is not None, "a time like 2027-01-04T07:30"),
        "id": (lambda x: isinstance(x, str) and bool(ID_RE.match(x)), "a lowercase_id"),
    }
    if kind:
        fn, label = checks[kind]
        if not fn(v):
            rep.error(path, "must be %s, got %r" % (label, v))
            return None
    if allowed is not None and v not in allowed:
        rep.error(path, "must be one of %s, got %r" % (", ".join(sorted(allowed)), v))
        return None
    return v


def scan_forbidden_keys(rep, obj, path):
    """Walk the whole document and reject nutrition or personal-identifier keys."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = "%s.%s" % (path, k)
            if isinstance(k, str) and NUTRITION_KEYS.match(k):
                rep.error(p, "nutrition data is out of scope for version 1")
            if isinstance(k, str) and PII_KEYS.match(k):
                rep.error(p, "personal identifiers must not be stored")
            scan_forbidden_keys(rep, v, p)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            scan_forbidden_keys(rep, v, "%s[%d]" % (path, i))


def warn_unknown(rep, obj, known, path):
    if not isinstance(obj, dict):
        return
    for k in obj:
        if k not in known and not str(k).startswith("x_"):
            rep.warn("%s.%s" % (path, k), "unknown key (prefix custom keys with x_)")


# ---------- plan ----------

def validate_plan(plan):
    rep = Report()
    if not isinstance(plan, dict):
        rep.error("plan", "must be a JSON object")
        return rep

    scan_forbidden_keys(rep, plan, "plan")
    warn_unknown(rep, plan, {
        "schema_version", "kind", "updated", "profile", "block", "weekly_layout",
        "sessions", "progression", "changes", "checkins",
    }, "plan")

    v = need(rep, plan, "schema_version", "plan", "int")
    if v is not None and v != SCHEMA_VERSION:
        rep.error("plan.schema_version", "expected %d, got %d" % (SCHEMA_VERSION, v))
    need(rep, plan, "kind", "plan", allowed={"plan"})
    need(rep, plan, "updated", "plan", "date")

    profile = need(rep, plan, "profile", "plan", "dict") or {}
    units, training_age, avoid = check_profile(rep, profile)

    check_block(rep, need(rep, plan, "block", "plan", "dict") or {})

    sessions = need(rep, plan, "sessions", "plan", "dict") or {}
    exercise_index = check_sessions(rep, sessions, units, avoid)

    layout = need(rep, plan, "weekly_layout", "plan", "dict") or {}
    check_layout(rep, layout, sessions)

    check_avoid_in_swaps(rep, profile, avoid)
    check_weekly_volume(rep, layout, sessions, training_age)

    check_progression(rep, need(rep, plan, "progression", "plan", "dict") or {})
    check_changes(rep, need(rep, plan, "changes", "plan", "list") or [], exercise_index, units)
    check_checkins(rep, need(rep, plan, "checkins", "plan", "dict") or {})
    return rep


def check_profile(rep, p):
    path = "plan.profile"
    warn_unknown(rep, p, {
        "nickname", "age_range", "units", "goal", "training_age", "knows_rpe",
        "injuries", "gym", "other_training", "devices", "data_path", "language",
    }, path)
    maybe(rep, p, "nickname", path, "str")
    maybe(rep, p, "language", path, allowed=LANGUAGES)
    age = p.get("age_range") if isinstance(p, dict) else None
    if isinstance(age, str) and age not in AGE_RANGES and age.lower().startswith(("under", "<", "1-", "13", "14", "15", "16", "17")):
        rep.error(path + ".age_range", "users under 18 must not get a plan; the skill stops at the safety screen")
    else:
        need(rep, p, "age_range", path, allowed=AGE_RANGES)

    units_obj = need(rep, p, "units", path, "dict") or {}
    weight_unit = need(rep, units_obj, "weight", path + ".units", allowed=WEIGHT_UNITS) or "kg"
    need(rep, units_obj, "distance", path + ".units", allowed=DISTANCE_UNITS)

    goal = need(rep, p, "goal", path, "dict") or {}
    gtype = need(rep, goal, "type", path + ".goal", allowed=GOAL_TYPES)
    need(rep, goal, "detail", path + ".goal", "str")
    maybe(rep, goal, "why", path + ".goal", "str")
    target = maybe(rep, goal, "target", path + ".goal", "dict")
    if target:
        need(rep, target, "exercise", path + ".goal.target", "id")
        val = need(rep, target, "value", path + ".goal.target", "num")
        if val is not None and val <= 0:
            rep.error(path + ".goal.target.value", "must be above 0")
        need(rep, target, "by", path + ".goal.target", "date")
    elif gtype == "lift_target":
        rep.error(path + ".goal.target", "a lift_target goal needs a target")

    training_age = need(rep, p, "training_age", path, allowed=TRAINING_AGES) or "1_to_3"
    need(rep, p, "knows_rpe", path, "bool")

    avoid = {}  # exercise id -> injury label
    injuries = need(rep, p, "injuries", path, "list") or []
    seen_areas = set()
    for i, inj in enumerate(injuries):
        ip = "%s.injuries[%d]" % (path, i)
        if not isinstance(inj, dict):
            rep.error(ip, "must be an object")
            continue
        area = need(rep, inj, "area", ip, "id")
        if area in seen_areas:
            rep.error(ip + ".area", "duplicate injury area %r" % area)
        seen_areas.add(area)
        label = need(rep, inj, "label", ip, "str") or area
        need(rep, inj, "history", ip, "str")
        need(rep, inj, "status", ip, allowed=INJURY_STATUS)
        maybe(rep, inj, "professional_advice", ip, "str")
        for j, ex in enumerate(need(rep, inj, "avoid", ip, "list") or []):
            if check_value(rep, ex, "%s.avoid[%d]" % (ip, j), "id", None, False):
                avoid[ex] = label
        for j, sw in enumerate(need(rep, inj, "swaps", ip, "list") or []):
            sp = "%s.swaps[%d]" % (ip, j)
            if not isinstance(sw, dict):
                rep.error(sp, "must be an object")
                continue
            a = need(rep, sw, "from", sp, "id")
            b = need(rep, sw, "to", sp, "id")
            need(rep, sw, "when", sp, allowed=SWAP_WHEN)
            if a and a == b:
                rep.error(sp, "swaps an exercise for itself")
        stops = need(rep, inj, "stop_signs", ip, "list")
        if stops is not None:
            if not stops:
                rep.error(ip + ".stop_signs", "every injury needs at least one stop sign")
            for j, s in enumerate(stops):
                check_value(rep, s, "%s.stop_signs[%d]" % (ip, j), "str", None, False)
        need(rep, inj, "daily_check", ip, "bool")

    gym = maybe(rep, p, "gym", path, "dict")
    if gym:
        need(rep, gym, "type", path + ".gym", allowed=GYM_TYPES)
        maybe(rep, gym, "missing", path + ".gym", "list")
    maybe(rep, p, "other_training", path, "list")
    for j, d in enumerate(need(rep, p, "devices", path, "list") or []):
        check_value(rep, d, "%s.devices[%d]" % (path, j), None, DEVICES, False)
    need(rep, p, "data_path", path, allowed=DATA_PATHS)
    return weight_unit, training_age, avoid


def check_block(rep, b):
    path = "plan.block"
    need(rep, b, "name", path, "str")
    start = parse_date(need(rep, b, "start", path, "date"))
    end = parse_date(need(rep, b, "end", path, "date"))
    weeks = need(rep, b, "weeks", path, "int")
    if weeks is not None and not 4 <= weeks <= 8:
        rep.error(path + ".weeks", "a block is 4 to 8 weeks, got %d" % weeks)
    if start and start.weekday() != 0:
        rep.warn(path + ".start", "blocks normally start on a Monday")
    if start and end:
        if end <= start:
            rep.error(path + ".end", "must be after start")
        elif weeks:
            days = (end - start).days + 1
            if days != weeks * 7:
                rep.error(path, "start to end is %d days but weeks is %d (%d days)" % (days, weeks, weeks * 7))
    deloads = need(rep, b, "deload_weeks", path, "list") or []
    for j, w in enumerate(deloads):
        if check_value(rep, w, "%s.deload_weeks[%d]" % (path, j), "int", None, False) is not None and weeks:
            if not 1 <= w <= weeks:
                rep.error("%s.deload_weeks[%d]" % (path, j), "week %d is outside the block" % w)
    if weeks and weeks >= 6 and not deloads:
        rep.warn(path + ".deload_weeks", "a block of 6 or more weeks usually has a deload week")
    for j, t in enumerate(need(rep, b, "test_weeks", path, "list") or []):
        tp = "%s.test_weeks[%d]" % (path, j)
        if not isinstance(t, dict):
            rep.error(tp, "must be an object")
            continue
        w = need(rep, t, "week", tp, "int")
        if w is not None and weeks and not 1 <= w <= weeks:
            rep.error(tp + ".week", "week %d is outside the block" % w)
        if w is not None and w in deloads:
            rep.error(tp + ".week", "a test week cannot also be a deload week")
        need(rep, t, "exercises", tp, "list")
        maybe(rep, t, "note", tp, "str")


def check_sessions(rep, sessions, unit, avoid):
    """Returns {exercise_id: exercise} across all sessions."""
    index = {}
    if not sessions:
        rep.error("plan.sessions", "needs at least one session")
    for sid, s in sessions.items():
        sp = "plan.sessions.%s" % sid
        if not isinstance(s, dict):
            rep.error(sp, "must be an object")
            continue
        warn_unknown(rep, s, {"name", "color", "focus", "exercises", "cardio"}, sp)
        need(rep, s, "name", sp, "str")
        need(rep, s, "color", sp, allowed=COLORS)
        for j, m in enumerate(maybe(rep, s, "focus", sp, "list") or []):
            check_value(rep, m, "%s.focus[%d]" % (sp, j), None, MUSCLES, False)
        exercises = need(rep, s, "exercises", sp, "list")
        cardio = maybe(rep, s, "cardio", sp, "dict")
        if exercises == [] and not cardio:
            rep.error(sp, "has no exercises and no cardio")
        if cardio:
            need(rep, cardio, "type", sp + ".cardio", "str")
            mins = need(rep, cardio, "minutes", sp + ".cardio", "num")
            if mins is not None and not 1 <= mins <= 240:
                rep.error(sp + ".cardio.minutes", "must be 1 to 240")
        seen = set()
        for j, ex in enumerate(exercises or []):
            ep = "%s.exercises[%d]" % (sp, j)
            if not isinstance(ex, dict):
                rep.error(ep, "must be an object")
                continue
            eid = need(rep, ex, "id", ep, "id")
            if eid:
                ep = "%s.exercises[%s]" % (sp, eid)
                if eid in seen:
                    rep.error(ep, "listed twice in the same session")
                seen.add(eid)
                if eid in avoid:
                    rep.error(ep, "is on the avoid list for %s" % avoid[eid])
                if eid in index and index[eid].get("load_type") != ex.get("load_type"):
                    rep.error(ep, "same id used with a different load_type in another session")
                index.setdefault(eid, ex)
            check_exercise(rep, ex, ep, unit)
    return index


def check_exercise(rep, ex, ep, unit):
    warn_unknown(rep, ex, {
        "id", "name", "primary_muscle", "secondary_muscles", "equipment", "load_type",
        "sets", "rep_min", "rep_max", "timed", "target_rpe", "rest_sec", "weight",
        "step", "cue", "main_lift",
    }, ep)
    need(rep, ex, "name", ep, "str")
    prim = need(rep, ex, "primary_muscle", ep, allowed=MUSCLES)
    for k, m in enumerate(maybe(rep, ex, "secondary_muscles", ep, "list") or []):
        if check_value(rep, m, "%s.secondary_muscles[%d]" % (ep, k), None, MUSCLES, False) == prim:
            rep.error("%s.secondary_muscles[%d]" % (ep, k), "repeats the primary muscle")
    equip = need(rep, ex, "equipment", ep, allowed=EQUIPMENT)
    load = need(rep, ex, "load_type", ep, allowed=LOAD_TYPES)
    if equip == "dumbbell" and load and load != "per_dumbbell":
        rep.error(ep + ".load_type", "dumbbell lifts are logged per dumbbell")
    if load == "per_dumbbell" and equip and equip != "dumbbell":
        rep.error(ep + ".load_type", "per_dumbbell only fits dumbbell lifts")
    if load == "stack" and equip and equip not in ("machine", "cable"):
        rep.error(ep + ".load_type", "stack only fits machine or cable lifts")

    sets = need(rep, ex, "sets", ep, "int")
    if sets is not None and not 1 <= sets <= 6:
        rep.error(ep + ".sets", "must be 1 to 6, got %d" % sets)
    timed = maybe(rep, ex, "timed", ep, "bool") is True
    lo = need(rep, ex, "rep_min", ep, "int")
    hi = need(rep, ex, "rep_max", ep, "int")
    cap = 180 if timed else 30
    if lo is not None and hi is not None:
        if lo < 1:
            rep.error(ep + ".rep_min", "must be at least 1")
        if lo > hi:
            rep.error(ep, "rep_min %d is above rep_max %d" % (lo, hi))
        if hi > cap:
            rep.error(ep + ".rep_max", "must be at most %d" % cap)
    rpe = need(rep, ex, "target_rpe", ep, "num")
    if rpe is not None:
        if not 5 <= rpe <= 10:
            rep.error(ep + ".target_rpe", "must be 5 to 10, got %s" % rpe)
        elif (rpe * 2) != int(rpe * 2):
            rep.error(ep + ".target_rpe", "use whole or half steps")
    rest = need(rep, ex, "rest_sec", ep, "int")
    if rest is not None and not 30 <= rest <= 420:
        rep.error(ep + ".rest_sec", "must be 30 to 420 seconds")
    if "weight" not in ex:
        rep.error(ep, "missing 'weight' (use null if not set yet)")
    else:
        w = check_value(rep, ex["weight"], ep + ".weight", "num", None, True)
        if w is not None and w < 0:
            rep.error(ep + ".weight", "cannot be negative")
    step = need(rep, ex, "step", ep, "num")
    if step is not None and load in MAX_STEP:
        limit = MAX_STEP[load][unit]
        if step <= 0:
            rep.error(ep + ".step", "must be above 0")
        elif step > limit + 1e-9:
            rep.error(ep + ".step", "%s %s is above the %s %s limit for %s loads" % (step, unit, limit, unit, load))
    need(rep, ex, "cue", ep, "str")
    maybe(rep, ex, "main_lift", ep, "bool")


def check_layout(rep, layout, sessions):
    path = "plan.weekly_layout"
    for day in WEEKDAYS:
        if day not in layout:
            rep.error(path, "missing '%s' (use null for a rest day)" % day)
            continue
        sid = layout[day]
        if sid is not None and sid not in sessions:
            rep.error("%s.%s" % (path, day), "session %r does not exist" % sid)
    for day in layout:
        if day not in WEEKDAYS:
            rep.error("%s.%s" % (path, day), "not a weekday key (mon to sun)")
    used = {v for v in layout.values() if v is not None}
    for sid in sessions:
        if sid not in used:
            rep.warn("plan.sessions.%s" % sid, "is not on any day in weekly_layout")
    if layout and all(layout.get(d) is not None for d in WEEKDAYS):
        rep.warn(path, "no rest day in the week")


def check_avoid_in_swaps(rep, profile, avoid):
    for i, inj in enumerate(profile.get("injuries") or []):
        if not isinstance(inj, dict):
            continue
        for j, sw in enumerate(inj.get("swaps") or []):
            if isinstance(sw, dict) and sw.get("to") in avoid:
                rep.error("plan.profile.injuries[%d].swaps[%d].to" % (i, j),
                          "%r is on the avoid list for %s" % (sw["to"], avoid[sw["to"]]))


def session_sets(session):
    """Hard sets per muscle in one session: primary counts 1, secondary counts 0.5."""
    totals = {}
    if not isinstance(session, dict):
        return totals
    for ex in session.get("exercises") or []:
        if not isinstance(ex, dict) or not is_int(ex.get("sets")):
            continue
        prim = ex.get("primary_muscle")
        if prim in MUSCLES:
            totals[prim] = totals.get(prim, 0) + ex["sets"]
        for m in ex.get("secondary_muscles") or []:
            if m in MUSCLES and m != prim:
                totals[m] = totals.get(m, 0) + ex["sets"] * 0.5
    return totals


def weekly_sets(layout, sessions):
    """Hard sets per muscle per week: primary counts 1, secondary counts 0.5."""
    totals = {}
    for day in WEEKDAYS:
        s = sessions.get(layout.get(day)) if layout.get(day) is not None else None
        for m, n in session_sets(s).items():
            totals[m] = totals.get(m, 0) + n
    return totals


def check_weekly_volume(rep, layout, sessions, training_age):
    totals = weekly_sets(layout, sessions)
    cap = MAX_WEEKLY_SETS.get(training_age, 22)
    for m, n in sorted(totals.items()):
        if n > cap:
            rep.error("plan.weekly_volume.%s" % m,
                      "%g hard sets a week is above the %d cap for training age %s" % (n, cap, training_age))
    used = {layout.get(d) for d in WEEKDAYS if layout.get(d) is not None}
    for sid in sorted(used, key=str):
        for m, n in sorted(session_sets(sessions.get(sid)).items()):
            if n > MAX_SESSION_SETS_WARN:
                rep.warn("plan.sessions.%s" % sid,
                         "%g sets for %s in one session; above %d, split them across days"
                         % (n, m, MAX_SESSION_SETS_WARN))
    focus = set()
    for day in WEEKDAYS:
        s = sessions.get(layout.get(day)) if layout.get(day) is not None else None
        if isinstance(s, dict):
            focus.update(m for m in (s.get("focus") or []) if m in MUSCLES)
    has_lifting = any(totals.values())
    for m in sorted(focus or (DEFAULT_CORE_MUSCLES if has_lifting else [])):
        if totals.get(m, 0) < MIN_WEEKLY_SETS_WARN:
            rep.warn("plan.weekly_volume.%s" % m, "only %g sets a week, check this is intended" % totals.get(m, 0))


def check_progression(rep, p):
    path = "plan.progression"
    need(rep, p, "rule", path, allowed=PROGRESSION_RULES)
    d = need(rep, p, "deload", path, "dict") or {}
    mult = need(rep, d, "sets_multiplier", path + ".deload", "num")
    if mult is not None and not 0.5 <= mult <= 0.8:
        rep.error(path + ".deload.sets_multiplier", "must be 0.5 to 0.8")
    cap = need(rep, d, "rpe_cap", path + ".deload", "num")
    if cap is not None and not 5 <= cap <= 8:
        rep.error(path + ".deload.rpe_cap", "must be 5 to 8")
    maybe(rep, p, "notes", path, "str")


def check_changes(rep, changes, index, unit):
    prev = None
    for i, c in enumerate(changes):
        cp = "plan.changes[%d]" % i
        if not isinstance(c, dict):
            rep.error(cp, "must be an object")
            continue
        d = parse_date(need(rep, c, "date", cp, "date"))
        if d and prev and d < prev:
            rep.error(cp + ".date", "changes must be in date order, oldest first")
        prev = d or prev
        need(rep, c, "by", cp, allowed=CHANGE_BY)
        need(rep, c, "what", cp, "str")
        need(rep, c, "why", cp, "str")
        field = maybe(rep, c, "field", cp, allowed=CHANGE_FIELDS)
        ex_id = maybe(rep, c, "exercise", cp, "id")
        if field in ("weight", "sets") and not ex_id:
            rep.error(cp, "a %s change must name the exercise" % field)
        if ex_id and ex_id not in index and field != "exercise":
            rep.warn(cp + ".exercise", "%r is not in the current sessions" % ex_id)
        old, new = c.get("from"), c.get("to")
        if field == "weight" and is_num(old) and is_num(new) and new > old:
            load = (index.get(ex_id) or {}).get("load_type")
            if load in MAX_STEP:
                limit = MAX_STEP[load][unit]
                if new - old > limit + 1e-9:
                    rep.error(cp, "weight jump of %g %s is above the %g %s limit for %s loads"
                              % (new - old, unit, limit, unit, load))
        if field == "sets" and is_int(old) and is_int(new) and new - old > 1:
            rep.error(cp, "add at most one set at a time (got %d to %d)" % (old, new))


# Platforms that only remind the user (no write-back). Their reminder must use
# the wording in references/scheduling.md: tap Copy summary, paste it to the AI.
REMINDER_PLATFORMS = {"calendar_reminder"}
REMINDER_MUST = ("copy summary", "paste")
REMINDER_NEVER = ("reviews this", "will review", "reviews your")


def check_reminder_text(rep, c, platform, path):
    text = maybe(rep, c, "reminder_text", path, "str")
    if platform not in REMINDER_PLATFORMS:
        return
    where = path + ".reminder_text"
    if not isinstance(text, str) or not text.strip():
        rep.warn(where, "%s only reminds the user, so save the reminder wording from "
                 "references/scheduling.md (tap Copy summary, paste it to your AI)" % platform)
        return
    low = text.lower()
    missing = [w for w in REMINDER_MUST if w not in low]
    if missing:
        rep.warn(where, "reminder should tell the user to tap Copy summary and paste it to their AI "
                 "(see references/scheduling.md); missing %s" % ", ".join(repr(w) for w in missing))
    if any(w in low for w in REMINDER_NEVER):
        rep.warn(where, "a reminder platform cannot review logs by itself, so the reminder must not "
                 "promise a review")


def known_timezone(name):
    """True or False when the zone database can tell, None when it is missing."""
    try:
        from zoneinfo import ZoneInfo, ZoneInfoNotFoundError, available_timezones
    except ImportError:
        return None
    if not available_timezones():
        return None
    try:
        ZoneInfo(name)
        return True
    except (ZoneInfoNotFoundError, ValueError):
        return False


def check_checkins(rep, c):
    path = "plan.checkins"
    platform = need(rep, c, "platform", path, allowed=CHECKIN_PLATFORMS)
    t = need(rep, c, "time", path, "str")
    if t is not None and not TIME_RE.match(t):
        rep.error(path + ".time", "must be HH:MM, got %r" % t)
    tz = need(rep, c, "timezone", path, "str")
    src = maybe(rep, c, "timezone_source", path, allowed=TIMEZONE_SOURCES)
    if tz is not None:
        known = known_timezone(tz)
        if known is False:
            rep.error(path + ".timezone", "%r is not an IANA time zone name (like Europe/London)" % tz)
        elif known is None and "/" not in tz and tz != "UTC":
            rep.warn(path + ".timezone", "expected an IANA name like Europe/London")
        if tz in ("UTC", "Etc/UTC") and src != "user":
            rep.warn(path + ".timezone", "UTC is the fallback: tell the user check-in times are in UTC "
                     "and ask for their city (set timezone_source to 'user' if they chose UTC)")
    need(rep, c, "when", path, allowed=CHECKIN_WHEN)
    if "weekly_summary_day" not in c:
        rep.error(path, "missing 'weekly_summary_day' (use null for none)")
    else:
        check_value(rep, c["weekly_summary_day"], path + ".weekly_summary_day", None, set(WEEKDAYS), True)
    if "verified_at" not in c:
        rep.error(path, "missing 'verified_at' (use null until a test run has worked)")
    else:
        check_value(rep, c["verified_at"], path + ".verified_at", "datetime", None, True)
    maybe(rep, c, "last_run_at", path, "datetime")
    check_reminder_text(rep, c, platform, path)
    if platform == "none" and c.get("verified_at"):
        rep.error(path + ".verified_at", "cannot be set when there is no check-in platform")


# ---------- logs ----------

def validate_logs(logs_doc, plan=None):
    rep = Report()
    if not isinstance(logs_doc, dict):
        rep.error("logs", "must be a JSON object")
        return rep
    scan_forbidden_keys(rep, logs_doc, "logs")
    v = need(rep, logs_doc, "schema_version", "logs", "int")
    if v is not None and v != SCHEMA_VERSION:
        rep.error("logs.schema_version", "expected %d, got %d" % (SCHEMA_VERSION, v))
    need(rep, logs_doc, "kind", "logs", allowed={"logs"})
    entries = need(rep, logs_doc, "logs", "logs", "dict") or {}

    sessions, areas, plan_ex = {}, set(), {}
    if isinstance(plan, dict):
        sessions = plan.get("sessions") or {}
        for inj in (plan.get("profile") or {}).get("injuries") or []:
            if isinstance(inj, dict) and inj.get("daily_check"):
                areas.add(inj.get("area"))
        for s in sessions.values():
            for ex in (s or {}).get("exercises") or []:
                if isinstance(ex, dict) and ex.get("id"):
                    plan_ex[ex["id"]] = ex

    for key, e in entries.items():
        lp = "logs.%s" % key
        if parse_date(key) is None:
            rep.error(lp, "key must be a date like 2027-01-04")
        if not isinstance(e, dict):
            rep.error(lp, "must be an object")
            continue
        warn_unknown(rep, e, {
            "date", "session", "week", "skipped", "bodyweight", "injury_check", "exercises",
            "cardio", "energy", "sleep_hours", "notes", "finished_at", "reviewed_at",
            "coach_note", "source",
        }, lp)
        if e.get("date") != key:
            rep.error(lp + ".date", "must match the key %s" % key)
        if "session" not in e:
            rep.error(lp, "missing 'session' (use null for a rest day)")
        elif e["session"] is not None and sessions and e["session"] not in sessions:
            rep.error(lp + ".session", "session %r is not in the plan" % e["session"])
        maybe(rep, e, "week", lp, "int")
        maybe(rep, e, "skipped", lp, "bool")
        bw = maybe(rep, e, "bodyweight", lp, "num")
        if bw is not None and not 25 <= bw <= 400:
            rep.error(lp + ".bodyweight", "looks wrong: %s" % bw)
        ic = maybe(rep, e, "injury_check", lp, "dict") or {}
        for area, val in ic.items():
            check_value(rep, val, "%s.injury_check.%s" % (lp, area), None, INJURY_CHECK_VALUES, False)
            if areas and area not in areas:
                rep.warn("%s.injury_check.%s" % (lp, area), "area is not a daily-check injury in the plan")
        for ex_id, ex in (maybe(rep, e, "exercises", lp, "dict") or {}).items():
            ep = "%s.exercises.%s" % (lp, ex_id)
            if not ID_RE.match(str(ex_id)):
                rep.error(ep, "exercise id must be lowercase_with_underscores")
            if not isinstance(ex, dict):
                rep.error(ep, "must be an object")
                continue
            maybe(rep, ex, "note", ep, "str" if ex.get("note") else None)
            sw = maybe(rep, ex, "swapped_from", ep, "id")
            if plan_ex and ex_id not in plan_ex and not sw:
                rep.warn(ep, "not in the plan; add swapped_from if it replaced a planned lift")
            timed = (plan_ex.get(ex_id) or plan_ex.get(sw) or {}).get("timed") is True
            for k, st in enumerate(need(rep, ex, "sets", ep, "list") or []):
                check_set(rep, st, "%s.sets[%d]" % (ep, k), timed)
        cardio = maybe(rep, e, "cardio", lp, "dict")
        if cardio:
            need(rep, cardio, "done", lp + ".cardio", "bool")
            for k in ("minutes", "distance", "avg_hr", "max_hr"):
                val = maybe(rep, cardio, k, lp + ".cardio", "num")
                if val is not None and val < 0:
                    rep.error("%s.cardio.%s" % (lp, k), "cannot be negative")
            avg_hr = cardio.get("avg_hr") if is_num(cardio.get("avg_hr")) else None
            max_hr = cardio.get("max_hr") if is_num(cardio.get("max_hr")) else None
            for k, val in (("avg_hr", avg_hr), ("max_hr", max_hr)):
                if val is not None and val > 0 and not 30 <= val <= 240:
                    rep.warn("%s.cardio.%s" % (lp, k), "looks wrong for a heart rate: %s" % val)
            if avg_hr is not None and max_hr is not None and max_hr < avg_hr:
                rep.error(lp + ".cardio.max_hr", "is lower than avg_hr (%s < %s)" % (max_hr, avg_hr))
            maybe(rep, cardio, "source", lp + ".cardio", allowed=LOG_SOURCES)
        en = maybe(rep, e, "energy", lp, "int")
        if en is not None and not 1 <= en <= 5:
            rep.error(lp + ".energy", "must be 1 to 5")
        sl = maybe(rep, e, "sleep_hours", lp, "num")
        if sl is not None and not 0 <= sl <= 16:
            rep.error(lp + ".sleep_hours", "must be 0 to 16")
        maybe(rep, e, "notes", lp, "str" if e.get("notes") else None)
        fin = parse_datetime(maybe(rep, e, "finished_at", lp, "datetime"))
        rev = parse_datetime(maybe(rep, e, "reviewed_at", lp, "datetime"))
        if fin and rev and rev < fin:
            rep.warn(lp + ".reviewed_at", "is before finished_at, so the coach has not seen the latest version")
        maybe(rep, e, "coach_note", lp, "str")
        maybe(rep, e, "source", lp, allowed=LOG_SOURCES)
    return rep


def check_set(rep, st, sp, timed):
    if not isinstance(st, dict):
        rep.error(sp, "must be an object")
        return
    for k in ("weight", "reps", "done"):
        if k not in st:
            rep.error(sp, "missing '%s'" % k)
    w = check_value(rep, st.get("weight"), sp + ".weight", "num", None, True)
    if w is not None and w < 0:
        rep.error(sp + ".weight", "cannot be negative")
    r = check_value(rep, st.get("reps"), sp + ".reps", "int", None, True)
    if r is not None and not 0 <= r <= (600 if timed else 100):
        rep.error(sp + ".reps", "looks wrong: %d" % r)
    rpe = check_value(rep, st.get("rpe"), sp + ".rpe", "num", None, True)
    if rpe is not None and not 5 <= rpe <= 10:
        rep.error(sp + ".rpe", "must be 5 to 10")
    done = check_value(rep, st.get("done"), sp + ".done", "bool", None, False)
    if done and r is None:
        rep.error(sp, "a done set needs reps")


# ---------- CLI ----------

def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Validate an ai-gym-builder plan and logs.")
    ap.add_argument("plan", help="path to plan.json")
    ap.add_argument("--logs", help="path to logs.json")
    ap.add_argument("--json", action="store_true", help="print a JSON report")
    args = ap.parse_args(argv)
    try:
        plan = load(args.plan)
        logs = load(args.logs) if args.logs else None
    except (OSError, ValueError) as exc:
        print("Could not read input: %s" % exc, file=sys.stderr)
        return 2

    result = {"plan": validate_plan(plan).as_dict()}
    if logs is not None:
        result["logs"] = validate_logs(logs, plan).as_dict()
    ok = all(r["ok"] for r in result.values())

    if args.json:
        print(json.dumps({"ok": ok, **result}, indent=2))
    else:
        for name, r in result.items():
            print("%s: %s (%d errors, %d warnings)" % (
                name, "OK" if r["ok"] else "FAIL", len(r["errors"]), len(r["warnings"])))
            for e in r["errors"]:
                print("  ERROR   " + e)
            for w in r["warnings"]:
                print("  warning " + w)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
