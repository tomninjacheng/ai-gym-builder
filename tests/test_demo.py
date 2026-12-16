"""The live demo page in docs/demo/ must match the template and the demo data.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import io
import json
import os
import re
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import build_demo as bd  # noqa: E402


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def block(page, block_id):
    m = re.search(r'<script id="%s" type="application/json">(.*?)</script>' % block_id, page, re.S)
    return m.group(1) if m else None


class DemoPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read(bd.OUT)

    def test_demo_is_up_to_date(self):
        self.assertEqual(self.page, bd.build(),
                         "docs/demo/index.html is out of date. Run: python3 tools/build_demo.py")
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(bd.main(["--check"]), 0)

    def test_opens_on_its_own_date(self):
        self.assertEqual(json.loads(block(self.page, "view-data")), {"today": bd.TODAY})

    def test_holds_only_riley(self):
        plan = json.loads(block(self.page, "plan-data"))
        self.assertEqual(plan["profile"]["nickname"], "Riley")
        self.assertIn("made-up", self.page)

    def test_has_the_logs(self):
        logs = json.loads(block(self.page, "logs-data"))
        self.assertGreater(len(logs["logs"]), 50)

    def test_no_em_dash(self):
        self.assertNotIn(chr(0x2014), self.page)

    def test_pages_does_not_run_jekyll(self):
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "docs", ".nojekyll")))


if __name__ == "__main__":
    unittest.main()
