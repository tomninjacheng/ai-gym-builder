"""Tests for skill/ai-gym-builder/scripts/fill_template.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import copy
import json
import os
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
import io

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skill", "ai-gym-builder")
sys.path.insert(0, os.path.join(SKILL, "scripts"))

import fill_template as ft  # noqa: E402

EXAMPLE_PLAN = os.path.join(SKILL, "assets", "tracker", "plan.example.json")
TEMPLATE = os.path.join(SKILL, "assets", "tracker", "index.html")
LOGS = os.path.join(SKILL, "evals", "fixtures", "logs.two-weeks.reviewed.json")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def block(page, block_id):
    m = re.search(r'<script id="%s" type="application/json">(.*?)</script>' % block_id, page, re.DOTALL)
    return m.group(1)


class FillTemplateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.out = os.path.join(self.tmp, "tracker.html")

    def run_cli(self, *args):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return ft.main(list(args))

    def test_template_ships_without_a_plan(self):
        page = read(TEMPLATE)
        self.assertEqual(block(page, "plan-data").strip(), "null")
        self.assertEqual(block(page, "logs-data").strip(), "null")

    def test_fills_plan_and_title(self):
        self.assertEqual(self.run_cli(EXAMPLE_PLAN, "--out", self.out), 0)
        page = read(self.out)
        self.assertEqual(json.loads(block(page, "plan-data")), load(EXAMPLE_PLAN))
        self.assertIn("<title>Riley&#x27;s gym coach</title>", page)
        self.assertEqual(block(page, "logs-data"), "null")

    def test_fills_logs(self):
        self.assertEqual(self.run_cli(EXAMPLE_PLAN, "--logs", LOGS, "--out", self.out), 0)
        page = read(self.out)
        self.assertEqual(json.loads(block(page, "logs-data")), load(LOGS))

    def test_script_breakout_is_escaped(self):
        plan = load(EXAMPLE_PLAN)
        plan["profile"]["goal"]["why"] = "</script><script>alert(1)</script>"
        page = ft.fill(read(TEMPLATE), plan)
        data = block(page, "plan-data")
        self.assertNotIn("</script", data)
        self.assertEqual(json.loads(data)["profile"]["goal"]["why"], plan["profile"]["goal"]["why"])

    def test_invalid_plan_is_not_written(self):
        plan = load(EXAMPLE_PLAN)
        bad = copy.deepcopy(plan)
        bad["sessions"]["C"]["exercises"][0]["id"] = "upright_row"  # on the avoid list
        path = os.path.join(self.tmp, "bad.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(bad, f)
        self.assertEqual(self.run_cli(path, "--out", self.out), 1)
        self.assertFalse(os.path.exists(self.out))

    def test_template_ships_without_disclaimer_data(self):
        self.assertEqual(block(read(TEMPLATE), "disclaimer-data").strip(), "null")

    def test_disclaimer_comes_from_disclaimer_md(self):
        d = ft.load_disclaimer()
        md = read(ft.DEFAULT_DISCLAIMER)
        self.assertEqual(d["title"], "Before we start")
        self.assertTrue(d["paragraphs"][0].startswith("This coach is an AI tool"))
        self.assertIn("This coach does not give nutrition advice.", d["paragraphs"])
        self.assertFalse(any("I agree" in p for p in d["paragraphs"]))
        for p in d["paragraphs"]:
            for sentence in p.split(". "):
                self.assertIn(sentence.rstrip("."), md)
        self.assertTrue(d["short"].startswith("Quick reminder: I'm an AI coach"))

    def test_fill_injects_disclaimer(self):
        self.assertEqual(self.run_cli(EXAMPLE_PLAN, "--out", self.out), 0)
        page = read(self.out)
        data = json.loads(block(page, "disclaimer-data"))
        self.assertEqual({k: v for k, v in data.items() if k != "i18n"}, ft.load_disclaimer())
        # The Chinese copies ride along so the Coach tab can switch language.
        self.assertEqual(sorted(data["i18n"]), ["zh-Hans", "zh-Hant"])

    def test_fill_uses_edited_disclaimer(self):
        md = read(ft.DEFAULT_DISCLAIMER).replace("Its plans are general suggestions", "Its plans are rough ideas")
        path = os.path.join(self.tmp, "disclaimer.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(md)
        self.assertEqual(self.run_cli(EXAMPLE_PLAN, "--out", self.out, "--disclaimer", path), 0)
        self.assertIn("rough ideas", block(read(self.out), "disclaimer-data"))

    def test_template_fallback_matches_disclaimer_md(self):
        m = re.search(r"var DISCLAIMER_FALLBACK = (\{.*?\});\n", read(TEMPLATE))
        self.assertIsNotNone(m, "template has no DISCLAIMER_FALLBACK")
        self.assertEqual(json.loads(m.group(1)), ft.load_disclaimer())

    def test_tracker_hooks_present(self):
        page = read(TEMPLATE)
        for hook in ("set-weight", "set-reps", "set-rpe", "set-done", "finish", "tab-today",
                     "help", "tour", "tour-next", "tour-skip", "tour-option", "tour-feedback", "tour-finish", "rpe-trainer"):
            self.assertIn('data-testid="%s"' % hook, page)

    def test_rest_day_has_no_finish_status(self):
        page = read(TEMPLATE)
        self.assertIn("l.finished_at || l.skipped || !l.session ? \"\" : '<span class=\"badge\">Not finished</span> '", page)

    def test_today_default_is_off(self):
        self.assertEqual(block(read(TEMPLATE), "view-data").strip(), "null")
        self.assertEqual(self.run_cli(EXAMPLE_PLAN, "--out", self.out), 0)
        self.assertEqual(block(read(self.out), "view-data").strip(), "null")

    def test_today_for_demo_pages(self):
        self.assertEqual(self.run_cli(EXAMPLE_PLAN, "--out", self.out, "--today", "2027-05-03"), 0)
        self.assertEqual(json.loads(block(read(self.out), "view-data")), {"today": "2027-05-03"})

    def test_today_must_be_a_date(self):
        self.assertEqual(self.run_cli(EXAMPLE_PLAN, "--out", self.out, "--today", "next monday"), 2)
        self.assertFalse(os.path.exists(self.out))

    def test_template_reads_view_date(self):
        page = read(TEMPLATE)
        self.assertIn('readJsonScript("view-data")', page)

    def test_no_em_dash_in_template(self):
        self.assertNotIn(chr(0x2014), read(TEMPLATE))


if __name__ == "__main__":
    unittest.main()
