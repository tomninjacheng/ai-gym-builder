"""The skill zip users upload to Claude (tools/build_zip.py)."""

import os
import sys
import tempfile
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import build_zip  # noqa: E402


class SkillZip(unittest.TestCase):
    def test_zip_holds_the_skill_without_evals(self):
        with tempfile.TemporaryDirectory() as d:
            path = build_zip.write_zip(os.path.join(d, "skill.zip"))
            names = zipfile.ZipFile(path).namelist()
        self.assertIn("ai-gym-builder/SKILL.md", names)
        self.assertIn("ai-gym-builder/assets/tracker/index.html", names)
        self.assertIn("ai-gym-builder/scripts/validate_plan.py", names)
        self.assertIn("ai-gym-builder/i18n/zh-Hant/SKILL.md", names)
        self.assertTrue(all(n.startswith("ai-gym-builder/") for n in names))
        self.assertFalse([n for n in names if "/evals/" in n or n.endswith(".pyc") or "/." in n])


if __name__ == "__main__":
    unittest.main()
