"""Tests for skill/ai-gym-builder/scripts/validate_plan.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import copy
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skill", "ai-gym-builder")
sys.path.insert(0, os.path.join(SKILL, "scripts"))

import validate_plan as vp  # noqa: E402

EXAMPLE_PLAN = os.path.join(SKILL, "assets", "tracker", "plan.example.json")
FIXTURES = os.path.join(SKILL, "evals", "fixtures")
EM_DASH = chr(0x2014)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def find_ex(plan, ex_id):
    for s in plan["sessions"].values():
        for ex in s["exercises"]:
            if ex["id"] == ex_id:
                return ex
    raise KeyError(ex_id)


class Base(unittest.TestCase):
    def setUp(self):
        self.plan = load(EXAMPLE_PLAN)
        self.logs = load(os.path.join(FIXTURES, "logs.two-weeks.reviewed.json"))

    def assertPlanError(self, plan, fragment):
        rep = vp.validate_plan(plan)
        self.assertFalse(rep.ok, "expected an error containing %r" % fragment)
        self.assertTrue(any(fragment in e for e in rep.errors),
                        "no error contains %r. Errors: %s" % (fragment, rep.errors))

    def assertLogError(self, logs, fragment, plan=None):
        rep = vp.validate_logs(logs, plan if plan is not None else self.plan)
        self.assertTrue(any(fragment in e for e in rep.errors),
                        "no error contains %r. Errors: %s" % (fragment, rep.errors))


class TestShippedFiles(Base):
    def test_example_plan_is_clean(self):
        rep = vp.validate_plan(self.plan)
        self.assertEqual(rep.errors, [])
        self.assertEqual(rep.warnings, [])

    def test_all_fixture_plans_and_logs_are_clean(self):
        plans = [EXAMPLE_PLAN] + [os.path.join(FIXTURES, f) for f in os.listdir(FIXTURES) if f.startswith("plan.")]
        for p in plans:
            self.assertEqual(vp.validate_plan(load(p)).errors, [], p)
        for f in os.listdir(FIXTURES):
            if f.startswith("logs."):
                rep = vp.validate_logs(load(os.path.join(FIXTURES, f)), self.plan)
                self.assertEqual(rep.errors, [], f)
                self.assertEqual(rep.warnings, [], f)

    def test_fixture_logs_cover_the_checkin_scenarios(self):
        logs = self.logs["logs"]
        self.assertGreaterEqual(len(logs), 12)
        self.assertTrue(any(e.get("skipped") for e in logs.values()), "needs a missed session")
        sore = [d for d, e in sorted(logs.items()) if e.get("injury_check", {}).get("left_shoulder") == "sore"]
        self.assertGreaterEqual(len(sore), 2, "needs sore twice in a row")
        self.assertTrue(any("swapped_from" in ex for e in logs.values() for ex in (e.get("exercises") or {}).values()))

    def test_no_nutrition_or_identity_keys_anywhere(self):
        for root, _, files in os.walk(SKILL):
            for f in files:
                if f.endswith(".json"):
                    doc = load(os.path.join(root, f))
                    rep = vp.Report()
                    vp.scan_forbidden_keys(rep, doc, f)
                    self.assertEqual(rep.errors, [], f)

    def test_no_em_dashes_in_shipped_text(self):
        for root, _, files in os.walk(ROOT):
            if ".git" in root:
                continue
            for f in files:
                if f.endswith((".md", ".json", ".py")):
                    with open(os.path.join(root, f), encoding="utf-8") as fh:
                        self.assertNotIn(EM_DASH, fh.read(), "em-dash found in %s" % f)


class TestSchema(Base):
    def test_missing_top_level_key(self):
        for key in ("profile", "block", "weekly_layout", "sessions", "progression", "changes", "checkins"):
            p = copy.deepcopy(self.plan)
            del p[key]
            self.assertPlanError(p, "missing '%s'" % key)

    def test_wrong_schema_version(self):
        self.plan["schema_version"] = 2
        self.assertPlanError(self.plan, "expected 1")

    def test_bad_units(self):
        self.plan["profile"]["units"]["weight"] = "stone"
        self.assertPlanError(self.plan, "units.weight")

    def test_under_18_is_rejected(self):
        self.plan["profile"]["age_range"] = "16-17"
        self.assertPlanError(self.plan, "under 18")

    def test_unknown_age_range(self):
        self.plan["profile"]["age_range"] = "30s"
        self.assertPlanError(self.plan, "age_range")

    def test_lift_target_needs_target(self):
        del self.plan["profile"]["goal"]["target"]
        self.assertPlanError(self.plan, "needs a target")

    def test_injury_needs_stop_signs(self):
        self.plan["profile"]["injuries"][0]["stop_signs"] = []
        self.assertPlanError(self.plan, "at least one stop sign")

    def test_rep_range_order(self):
        ex = find_ex(self.plan, "bench_press")
        ex["rep_min"], ex["rep_max"] = 10, 6
        self.assertPlanError(self.plan, "rep_min 10 is above rep_max 6")

    def test_rpe_range_and_steps(self):
        ex = find_ex(self.plan, "bench_press")
        ex["target_rpe"] = 11
        self.assertPlanError(self.plan, "target_rpe")
        ex["target_rpe"] = 7.3
        self.assertPlanError(self.plan, "half steps")

    def test_dumbbell_must_be_per_dumbbell(self):
        find_ex(self.plan, "incline_db_press")["load_type"] = "total"
        self.assertPlanError(self.plan, "per dumbbell")

    def test_layout_unknown_session(self):
        self.plan["weekly_layout"]["wed"] = "Z"
        self.assertPlanError(self.plan, "session 'Z' does not exist")

    def test_layout_missing_day(self):
        del self.plan["weekly_layout"]["fri"]
        self.assertPlanError(self.plan, "missing 'fri'")

    def test_block_dates_match_weeks(self):
        self.plan["block"]["end"] = "2027-02-20"
        self.assertPlanError(self.plan, "weeks is 8")

    def test_block_length_limits(self):
        self.plan["block"]["weeks"] = 12
        self.assertPlanError(self.plan, "4 to 8 weeks")

    def test_test_week_cannot_be_deload(self):
        self.plan["block"]["deload_weeks"] = [4, 8]
        self.assertPlanError(self.plan, "cannot also be a deload")

    def test_change_needs_reason(self):
        self.plan["changes"][1]["why"] = ""
        self.assertPlanError(self.plan, "changes[1].why")

    def test_changes_in_date_order(self):
        self.plan["changes"].append({"date": "2027-01-01", "by": "coach", "what": "x", "why": "y"})
        self.assertPlanError(self.plan, "date order")

    def test_checkin_time_format(self):
        self.plan["checkins"]["time"] = "7:30am"
        self.assertPlanError(self.plan, "HH:MM")

    def test_no_platform_cannot_be_verified(self):
        self.plan["checkins"]["platform"] = "none"
        self.assertPlanError(self.plan, "no check-in platform")

    def test_unverified_checkin_is_allowed(self):
        self.plan["checkins"]["verified_at"] = None
        self.assertEqual(vp.validate_plan(self.plan).errors, [])

    def test_nutrition_keys_rejected(self):
        self.plan["profile"]["protein"] = 160
        self.assertPlanError(self.plan, "nutrition")

    def test_identity_keys_rejected(self):
        self.plan["profile"]["email"] = "someone@example.com"
        self.assertPlanError(self.plan, "personal identifiers")

    def test_custom_x_keys_allowed_without_warning(self):
        self.plan["x_theme"] = "dark"
        rep = vp.validate_plan(self.plan)
        self.assertEqual(rep.errors, [])
        self.assertEqual(rep.warnings, [])

    def test_unknown_key_warns(self):
        self.plan["profile"]["favourite_colour"] = "red"
        rep = vp.validate_plan(self.plan)
        self.assertTrue(rep.ok)
        self.assertTrue(any("favourite_colour" in w for w in rep.warnings))

    def test_not_an_object(self):
        self.assertFalse(vp.validate_plan([]).ok)


class TestAvoidList(Base):
    def test_avoid_lift_in_session(self):
        self.plan["sessions"]["C"]["exercises"].append({
            "id": "upright_row", "name": "Upright row", "primary_muscle": "shoulders",
            "equipment": "barbell", "load_type": "total", "sets": 3, "rep_min": 10, "rep_max": 12,
            "target_rpe": 8, "rest_sec": 90, "weight": 30, "step": 2.5, "cue": "x",
        })
        self.assertPlanError(self.plan, "avoid list for Left shoulder")

    def test_avoid_lift_as_swap_target(self):
        self.plan["profile"]["injuries"][0]["swaps"].append({"from": "lateral_raise", "to": "upright_row", "when": "sore"})
        self.assertPlanError(self.plan, "'upright_row' is on the avoid list")

    def test_avoid_list_from_second_injury(self):
        self.plan["profile"]["injuries"].append({
            "area": "lower_back", "label": "Lower back", "history": "Disc bulge", "status": "managing",
            "avoid": ["romanian_deadlift"], "swaps": [], "stop_signs": ["Pain down the leg"], "daily_check": False,
        })
        self.assertPlanError(self.plan, "avoid list for Lower back")


class TestWeeklyVolume(Base):
    def test_counts_primary_and_half_secondary(self):
        totals = vp.weekly_sets(self.plan["weekly_layout"], self.plan["sessions"])
        # bench 4 + incline 3 + db bench 3
        self.assertEqual(totals["chest"], 10)
        # row 4 + pulldown 3 + pull-up 3 + cable row 3, plus face pull 2 * 0.5
        self.assertEqual(totals["back"], 14)

    def test_session_used_twice_counts_twice(self):
        self.plan["weekly_layout"]["wed"] = "A"
        totals = vp.weekly_sets(self.plan["weekly_layout"], self.plan["sessions"])
        self.assertEqual(totals["chest"], 17)

    def test_over_cap_for_beginner(self):
        self.plan["profile"]["training_age"] = "none"
        self.plan["weekly_layout"]["wed"] = "A"  # chest 17 > 16
        self.assertPlanError(self.plan, "chest")

    def test_same_plan_fine_for_experienced(self):
        self.plan["profile"]["training_age"] = "3_plus"
        self.plan["weekly_layout"]["wed"] = "A"
        self.assertEqual(vp.validate_plan(self.plan).errors, [])

    def test_low_volume_on_focus_muscle_warns(self):
        self.plan["sessions"]["B"]["exercises"] = [
            e for e in self.plan["sessions"]["B"]["exercises"] if e["primary_muscle"] != "hamstrings"]
        self.plan["sessions"]["D"]["exercises"] = [
            e for e in self.plan["sessions"]["D"]["exercises"]
            if e["primary_muscle"] != "hamstrings" and "hamstrings" not in e.get("secondary_muscles", [])]
        rep = vp.validate_plan(self.plan)
        self.assertTrue(rep.ok, rep.errors)
        self.assertTrue(any("hamstrings" in w for w in rep.warnings))

    def test_too_many_sets_in_one_session_warns(self):
        a = self.plan["sessions"]["A"]["exercises"]
        a[0]["sets"] = 6  # bench
        a[2]["sets"] = 5  # incline: chest 11 in one session
        rep = vp.validate_plan(self.plan)
        self.assertTrue(rep.ok, rep.errors)
        self.assertTrue(any("11 sets for chest in one session" in w for w in rep.warnings), rep.warnings)

    def test_ten_sets_in_one_session_is_fine(self):
        a = self.plan["sessions"]["A"]["exercises"]
        a[0]["sets"] = 5
        a[2]["sets"] = 5
        rep = vp.validate_plan(self.plan)
        self.assertFalse(any("in one session" in w for w in rep.warnings), rep.warnings)

    def test_rest_days_do_not_count(self):
        layout = {d: None for d in vp.WEEKDAYS}
        self.assertEqual(vp.weekly_sets(layout, self.plan["sessions"]), {})


class TestProgressionLimits(Base):
    def test_barbell_step_too_big_kg(self):
        find_ex(self.plan, "back_squat")["step"] = 10
        self.assertPlanError(self.plan, "limit for total loads")

    def test_dumbbell_step_too_big(self):
        find_ex(self.plan, "incline_db_press")["step"] = 4
        self.assertPlanError(self.plan, "limit for per_dumbbell loads")

    def test_pound_limits(self):
        self.plan["profile"]["units"]["weight"] = "lb"
        find_ex(self.plan, "back_squat")["step"] = 10
        self.assertEqual(vp.validate_plan(self.plan).errors, [])
        find_ex(self.plan, "back_squat")["step"] = 15
        self.assertPlanError(self.plan, "15 lb is above the 11 lb limit")

    def test_kg_dial_step_fits_lb_plan(self):
        # A 2.5 kg dumbbell dial step is 5.5 lb: it must not break the lb cap.
        self.plan["profile"]["units"]["weight"] = "lb"
        find_ex(self.plan, "incline_db_press")["step"] = 5.5
        self.assertEqual(vp.validate_plan(self.plan).errors, [])
        find_ex(self.plan, "incline_db_press")["step"] = 6
        self.assertPlanError(self.plan, "6 lb is above the 5.5 lb limit")

    def test_kg_plate_change_fits_lb_plan(self):
        self.plan["profile"]["units"]["weight"] = "lb"
        self.plan["changes"].append({
            "date": "2027-01-20", "by": "coach", "what": "Squat 200 to 211 lb", "why": "5 kg plates",
            "exercise": "back_squat", "field": "weight", "from": 200, "to": 211,
        })
        self.assertEqual(vp.validate_plan(self.plan).errors, [])

    def test_change_jump_too_big(self):
        self.plan["changes"].append({
            "date": "2027-01-20", "by": "coach", "what": "Squat 95 to 105", "why": "Felt easy",
            "exercise": "back_squat", "field": "weight", "from": 95, "to": 105,
        })
        self.assertPlanError(self.plan, "weight jump of 10 kg")

    def test_change_at_limit_is_fine(self):
        self.plan["changes"].append({
            "date": "2027-01-20", "by": "coach", "what": "Trap bar 120 to 125", "why": "Top of range",
            "exercise": "trap_bar_deadlift", "field": "weight", "from": 120, "to": 125,
        })
        self.assertEqual(vp.validate_plan(self.plan).errors, [])

    def test_decrease_has_no_limit(self):
        self.plan["changes"].append({
            "date": "2027-01-20", "by": "coach", "what": "Squat 95 to 70", "why": "Back pain, coach asked for a physio check",
            "exercise": "back_squat", "field": "weight", "from": 95, "to": 70,
        })
        self.assertEqual(vp.validate_plan(self.plan).errors, [])

    def test_add_one_set_at_a_time(self):
        self.plan["changes"].append({
            "date": "2027-01-20", "by": "coach", "what": "Bench 4 to 6 sets", "why": "More volume",
            "exercise": "bench_press", "field": "sets", "from": 4, "to": 6,
        })
        self.assertPlanError(self.plan, "at most one set")

    def test_weight_change_needs_exercise(self):
        self.plan["changes"].append({
            "date": "2027-01-20", "by": "coach", "what": "Heavier", "why": "x", "field": "weight", "from": 1, "to": 2,
        })
        self.assertPlanError(self.plan, "must name the exercise")

    def test_deload_settings(self):
        self.plan["progression"]["deload"]["sets_multiplier"] = 1.0
        self.assertPlanError(self.plan, "sets_multiplier")


class TestDataPathAndDevices(Base):
    def test_builtin_health_and_health_connect_accepted(self):
        plan = copy.deepcopy(self.plan)
        plan["profile"]["data_path"] = "builtin_health"
        plan["profile"]["devices"] = ["health_connect"]
        rep = vp.validate_plan(plan)
        self.assertEqual(rep.errors, [])
        self.assertEqual(rep.warnings, [])

    def test_unknown_data_path_rejected(self):
        plan = copy.deepcopy(self.plan)
        plan["profile"]["data_path"] = "bluetooth"
        self.assertPlanError(plan, "data_path")


class TestTimezone(Base):
    def test_unknown_zone_is_error(self):
        if vp.known_timezone("Europe/London") is None:
            self.skipTest("no time zone database on this machine")
        self.plan["checkins"]["timezone"] = "Mars/Olympus"
        self.assertPlanError(self.plan, "not an IANA time zone name")

    def test_utc_fallback_warns(self):
        self.plan["checkins"]["timezone"] = "UTC"
        rep = vp.validate_plan(self.plan)
        self.assertEqual(rep.errors, [])
        self.assertTrue(any("UTC is the fallback" in w for w in rep.warnings), rep.warnings)

    def test_utc_chosen_by_user_is_clean(self):
        self.plan["checkins"]["timezone"] = "UTC"
        self.plan["checkins"]["timezone_source"] = "user"
        rep = vp.validate_plan(self.plan)
        self.assertFalse(any("UTC" in w for w in rep.warnings), rep.warnings)

    def test_bad_source_is_error(self):
        self.plan["checkins"]["timezone_source"] = "guess"
        self.assertPlanError(self.plan, "timezone_source")


class TestReminderWording(Base):
    CALENDAR = "Open your tracker, tap Copy summary, paste it to your AI with: Run my gym check-in."

    def warnings_for(self, platform, text=None):
        plan = copy.deepcopy(self.plan)
        plan["checkins"]["platform"] = platform
        if text is not None:
            plan["checkins"]["reminder_text"] = text
        rep = vp.validate_plan(plan)
        self.assertEqual(rep.errors, [])
        return [w for w in rep.warnings if "reminder_text" in w]

    def test_missing_wording_warns(self):
        self.assertEqual(len(self.warnings_for("calendar_reminder")), 1)

    def test_scheduling_wording_is_clean(self):
        self.assertEqual(self.warnings_for("calendar_reminder", self.CALENDAR), [])

    def test_wording_without_copy_summary_warns(self):
        w = self.warnings_for("calendar_reminder", "Time for the gym check-in!")
        self.assertTrue(any("Copy summary" in x for x in w), w)

    def test_wording_that_promises_a_review_warns(self):
        w = self.warnings_for("calendar_reminder", "Tap Copy summary and paste it. Your coach reviews this at 07:30.")
        self.assertTrue(any("promise" in x for x in w), w)

    def test_non_claude_platforms_are_rejected(self):
        for platform in ("chatgpt_tasks", "gemini_scheduled_actions"):
            plan = copy.deepcopy(self.plan)
            plan["checkins"]["platform"] = platform
            self.assertPlanError(plan, "platform")

    def test_writing_platforms_need_no_wording(self):
        self.assertEqual(self.warnings_for("claude_scheduled_task"), [])


class TestLogs(Base):
    def test_date_key_must_match(self):
        self.logs["logs"]["2027-01-04"]["date"] = "2027-01-05"
        self.assertLogError(self.logs, "must match the key")

    def test_unknown_session(self):
        self.logs["logs"]["2027-01-04"]["session"] = "Z"
        self.assertLogError(self.logs, "not in the plan")

    def test_injury_check_values(self):
        self.logs["logs"]["2027-01-04"]["injury_check"]["left_shoulder"] = "bad"
        self.assertLogError(self.logs, "injury_check.left_shoulder")

    def test_set_rpe_range(self):
        self.logs["logs"]["2027-01-04"]["exercises"]["bench_press"]["sets"][0]["rpe"] = 12
        self.assertLogError(self.logs, "rpe")

    def test_done_set_needs_reps(self):
        s = self.logs["logs"]["2027-01-04"]["exercises"]["bench_press"]["sets"][0]
        s["reps"] = None
        self.assertLogError(self.logs, "a done set needs reps")

    def test_energy_range(self):
        self.logs["logs"]["2027-01-04"]["energy"] = 9
        self.assertLogError(self.logs, "energy")

    def test_nutrition_in_logs_rejected(self):
        self.logs["logs"]["2027-01-04"]["calories"] = 2500
        self.assertLogError(self.logs, "nutrition")

    def test_unplanned_exercise_warns_unless_swapped(self):
        self.logs["logs"]["2027-01-04"]["exercises"]["cable_fly"] = {"sets": [{"weight": 10, "reps": 12, "done": True}]}
        rep = vp.validate_logs(self.logs, self.plan)
        self.assertTrue(rep.ok)
        self.assertTrue(any("cable_fly" in w for w in rep.warnings))

    def test_timed_holds_allow_long_reps(self):
        self.logs["logs"]["2027-01-05"]["exercises"]["plank"]["sets"][0]["reps"] = 120
        self.assertEqual(vp.validate_logs(self.logs, self.plan).errors, [])

    def test_logs_without_plan(self):
        self.assertEqual(vp.validate_logs(self.logs).errors, [])

    def test_device_cardio_with_max_hr_is_clean(self):
        self.logs["logs"]["2027-01-04"]["cardio"] = {
            "done": True, "type": "treadmill_running", "minutes": 39,
            "avg_hr": 128, "max_hr": 149, "source": "device"}
        rep = vp.validate_logs(self.logs, self.plan)
        self.assertEqual(rep.errors, [])
        self.assertFalse(any("cardio" in w for w in rep.warnings), rep.warnings)

    def test_max_hr_below_avg_hr(self):
        self.logs["logs"]["2027-01-04"]["cardio"] = {"done": True, "avg_hr": 150, "max_hr": 140}
        self.assertLogError(self.logs, "cardio.max_hr")

    def test_max_hr_negative(self):
        self.logs["logs"]["2027-01-04"]["cardio"] = {"done": True, "max_hr": -1}
        self.assertLogError(self.logs, "cannot be negative")

    def test_unlikely_heart_rate_warns(self):
        self.logs["logs"]["2027-01-04"]["cardio"] = {"done": True, "avg_hr": 128, "max_hr": 320}
        rep = vp.validate_logs(self.logs, self.plan)
        self.assertTrue(any("max_hr" in w for w in rep.warnings), rep.warnings)

    def test_cardio_source_values(self):
        self.logs["logs"]["2027-01-04"]["cardio"] = {"done": True, "source": "garmin"}
        self.assertLogError(self.logs, "cardio.source")


class TestCli(Base):
    def run_cli(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = vp.main(list(args))
        return code, buf.getvalue()

    def test_ok_exit_code(self):
        code, out = self.run_cli(EXAMPLE_PLAN, "--logs", os.path.join(FIXTURES, "logs.two-weeks.raw.json"))
        self.assertEqual(code, 0, out)
        self.assertIn("plan: OK", out)
        self.assertIn("logs: OK", out)

    def test_fail_exit_code_and_json(self):
        find_ex(self.plan, "back_squat")["step"] = 20
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(self.plan, f)
            path = f.name
        try:
            code, out = self.run_cli(path, "--json")
            self.assertEqual(code, 1)
            report = json.loads(out)
            self.assertFalse(report["ok"])
            self.assertTrue(report["plan"]["errors"])
        finally:
            os.unlink(path)

    def test_unreadable_file(self):
        import contextlib
        with contextlib.redirect_stderr(io.StringIO()):
            code, _ = self.run_cli("/no/such/file.json")
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
