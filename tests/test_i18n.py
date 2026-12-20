"""The Chinese translations stay in step with the English sources.

- Every translation listed in i18n/sources.json was stamped against the current
  English file (tools/i18n.py check). An English edit fails this test until the
  translations are updated and stamped again.
- Each translation has the same headings, code blocks and tables as its source.
- The safety texts are copied word for word where the coach needs them.
- The tracker's Chinese disclaimer matches the Chinese disclaimer.md, and every
  tracker string has both Chinese forms.
"""

import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skill", "ai-gym-builder")
I18N = os.path.join(SKILL, "i18n")
TRACKER = os.path.join(SKILL, "assets", "tracker", "index.html")
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(SKILL, "scripts"))

import i18n  # noqa: E402
import fill_template as ft  # noqa: E402

LANGS = ("zh-Hant", "zh-Hans")


def read(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as f:
        return f.read()


def shape(text):
    """Heading levels, code fence count and table count, outside code."""
    heads, fences, tables, in_fence = [], 0, 0, False
    for line in text.split("\n"):
        if line.startswith("```"):
            fences += 1
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = re.match(r"^(#{1,6}) ", line)
        if m:
            heads.append(len(m.group(1)))
        if re.match(r"^\|\s*:?-{3,}", line):
            tables += 1
    return heads, fences, tables


def quote_under(md, heading_start):
    """First > quote under the heading that starts with heading_start, as one string."""
    lines = md.split("\n")
    i = next(n for n, line in enumerate(lines) if line.startswith(heading_start))
    out, seen = [], False
    for line in lines[i + 1:]:
        if line.startswith(">"):
            seen = True
            out.append(line[1:].strip())
        elif seen:
            break
    return "\n".join(out).strip()


class SourcesTest(unittest.TestCase):
    def test_no_stale_or_missing_translation(self):
        found = i18n.problems()
        msg = "\n".join("%s %s: %s" % (kind, tr, detail) for tr, kind, detail in found)
        self.assertEqual(found, [], "translations need updating (see skill/ai-gym-builder/i18n/README.md):\n" + msg)

    def test_check_command_exit_code(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "i18n.py"), "check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_stale_is_caught(self):
        doc = i18n.load()
        tr, entry = sorted(doc["files"].items())[0]
        doc["files"][tr] = dict(entry, source_hash="0" * 40)
        kinds = {(t, k) for t, k, _ in i18n.problems(doc)}
        self.assertIn((tr, "stale"), kinds)

    def test_hash_is_git_blob_hash(self):
        # git hash-object of "hello\n"; CRLF counts as LF
        self.assertEqual(i18n.blob_hash_bytes(b"hello\r\n"), "ce013625030ba8dba906f756967f9e9ca394464a")

    def test_hans_keeps_lines_that_name_both_variants(self):
        text = ("見 [platforms](skill/ai-gym-builder/i18n/zh-Hant/references/platforms.md)\n"
                "中文是 README.zh-Hant.md、README.zh-Hans.md\n"
                "加上 `--lang zh-Hant` 或 `--lang zh-Hans`\n"
                "├── *.zh-Hant.md, *.zh-Hans.md  README\n")
        self.assertEqual(i18n.swap_lang_codes(text),
                         "見 [platforms](skill/ai-gym-builder/i18n/zh-Hans/references/platforms.md)\n"
                         "中文是 README.zh-Hant.md、README.zh-Hans.md\n"
                         "加上 `--lang zh-Hant` 或 `--lang zh-Hans`\n"
                         "├── *.zh-Hant.md, *.zh-Hans.md  README\n")

    def test_both_variants_have_the_same_files(self):
        files = i18n.load()["files"]
        hant = {t.replace("zh-Hant", "LANG") for t in files if "zh-Hant" in t}
        hans = {t.replace("zh-Hans", "LANG") for t in files if "zh-Hans" in t}
        self.assertEqual(hant, hans)
        self.assertTrue(any(t.endswith("/SKILL.md") for t in files))


class StructureTest(unittest.TestCase):
    def test_same_headings_code_and_tables_as_english(self):
        for tr, entry in sorted(i18n.load()["files"].items()):
            with self.subTest(tr=tr):
                self.assertEqual(shape(read(ROOT, tr)), shape(read(ROOT, entry["source"])),
                                 "%s does not mirror the headings, code blocks or tables of %s" % (tr, entry["source"]))

    def test_no_em_dashes(self):
        paths = [os.path.join(ROOT, t) for t in i18n.load()["files"]]
        for p in paths:
            with self.subTest(path=os.path.relpath(p, ROOT)):
                self.assertNotIn("\u2014", read(p))

    def test_ids_and_keys_stay_english(self):
        for lang in LANGS:
            dm = read(I18N, lang, "references", "data-model.md")
            for key in ("`schema_version`", "`weekly_layout`", "`injury_check`", "`verified_at`", "`language`"):
                self.assertIn(key, dm, "%s data-model.md lost %s" % (lang, key))


class SafetyTextTest(unittest.TestCase):
    def test_disclaimer_and_reminders_copied_word_for_word(self):
        agree = {"zh-Hant": "我同意", "zh-Hans": "我同意"}
        for lang in LANGS:
            with self.subTest(lang=lang):
                d = ft.load_disclaimer(lang=lang)
                root_doc = read(ROOT, "DISCLAIMER.%s.md" % lang)
                checkin = read(I18N, lang, "assets", "checkin-prompt.md")
                for p in d["paragraphs"]:
                    self.assertIn(p, root_doc)
                self.assertIn(d["short"], checkin)
                self.assertIn(agree[lang], read(I18N, lang, "references", "disclaimer.md"))
                self.assertEqual(len(d["paragraphs"]), len(ft.load_disclaimer()["paragraphs"]),
                                 "the Chinese disclaimer must have as many paragraphs as the English one")

    def test_emergency_message_everywhere(self):
        for lang in LANGS:
            with self.subTest(lang=lang):
                screen = read(I18N, lang, "references", "safety-screen.md")
                msg = next(line[1:].strip() for line in screen.split("\n")
                           if line.startswith(">") and ("119" in line and "999" in line and "120" in line))
                self.assertIn(msg, read(I18N, lang, "assets", "checkin-prompt.md"))

    def test_no_nutrition_rule_kept(self):
        for lang, word in (("zh-Hant", "營養"), ("zh-Hans", "营养")):
            self.assertIn(word, read(I18N, lang, "SKILL.md").split("\n## ")[1])


class TrackerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read(TRACKER)

    def js_value(self, name):
        """A JSON-shaped table written as `var NAME = ...;` in the tracker."""
        start = self.page.find("var %s = " % name)
        self.assertGreater(start, 0, "tracker has no %s table" % name)
        text = self.page[start + len("var %s = " % name):]
        # The tables are JSON apart from trailing commas, which this page does not use.
        value, _ = json.JSONDecoder().raw_decode(text)
        return value

    def test_every_string_has_both_chinese_forms(self):
        table = self.js_value("STR")
        self.assertGreater(len(table), 150)
        for en, zh in table.items():
            with self.subTest(en=en):
                self.assertEqual(len(zh), 2)
                for z in zh:
                    self.assertTrue(z.strip())
                    self.assertRegex(z, r"[\u4e00-鿿]", "translation has no Chinese")
                    self.assertNotIn("\u2014", z)
        for row in self.js_value("STR_RE"):
            with self.subTest(pattern=row[0]):
                self.assertEqual(len(row), 3)
                re.compile(row[0])
                self.assertTrue(row[0].startswith("^") and row[0].endswith("$"), "patterns must be anchored")
                groups = re.compile(row[0]).groups
                for z in row[1:]:
                    for n in re.findall(r"\$(\d)|\{(\d)\}", z):
                        self.assertLessEqual(int(n[0] or n[1]), groups)

    def test_disclaimer_matches_chinese_files(self):
        table = self.js_value("DISCLAIMER_I18N")
        for lang in LANGS:
            self.assertEqual(table[lang], ft.load_disclaimer(lang=lang),
                             "DISCLAIMER_I18N[%s] in the tracker differs from i18n/%s/references/disclaimer.md" % (lang, lang))

    def test_exercise_names_match_programming_tables(self):
        names = self.js_value("EX_ZH")
        for i, lang in enumerate(LANGS):
            md = read(I18N, lang, "references", "programming.md")
            table = dict(re.findall(r"^\|[^|\n]*\| `([a-z0-9_]+)` \| ([^|\n]+?) \|", md, re.M))
            self.assertEqual({k: v[i] for k, v in names.items()}, table)

    def test_cjk_fonts_and_language_switch(self):
        for needle in ('"Noto Sans TC"', '"Noto Sans SC"', 'id="langSel"', "html:lang(zh-Hant)", "html:lang(zh-Hans)"):
            self.assertIn(needle, self.page)


class FillTemplateLangTest(unittest.TestCase):
    def test_lang_and_chinese_disclaimers_written(self):
        plan = ft.vp.load(os.path.join(SKILL, "assets", "tracker", "plan.example.json"))
        page = ft.fill(read(TRACKER), plan, lang="zh-Hans")
        view = json.loads(re.search(r'<script id="view-data" type="application/json">(.*?)</script>', page).group(1))
        self.assertEqual(view, {"lang": "zh-Hans"})
        dis = json.loads(re.search(r'<script id="disclaimer-data" type="application/json">(.*?)</script>', page).group(1))
        self.assertEqual(dis["i18n"]["zh-Hant"], ft.load_disclaimer(lang="zh-Hant"))
        self.assertEqual(dis["paragraphs"], ft.load_disclaimer()["paragraphs"])

    def test_plan_language_is_validated(self):
        plan = ft.vp.load(os.path.join(SKILL, "assets", "tracker", "plan.example.json"))
        plan["profile"]["language"] = "zh-Hant"
        self.assertTrue(ft.vp.validate_plan(plan).ok)
        plan["profile"]["language"] = "zh"
        self.assertFalse(ft.vp.validate_plan(plan).ok)


if __name__ == "__main__":
    unittest.main()
