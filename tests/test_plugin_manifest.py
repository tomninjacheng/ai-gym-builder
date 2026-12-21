"""The plugin manifest (skill/ai-gym-builder/.claude-plugin/plugin.json) and
the repo's marketplace file (.claude-plugin/marketplace.json).

Claude installs the plugin by the marketplace entry's name and namespaces the
skill under the manifest's name, so the two must match the skill's own name.
The plugin directory also needs a README of at least 40 words and a licence
inside the plugin folder.
"""

import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(ROOT, "skill", "ai-gym-builder")
MANIFEST = os.path.join(PLUGIN, ".claude-plugin", "plugin.json")
MARKETPLACE = os.path.join(ROOT, ".claude-plugin", "marketplace.json")
NAME_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?$")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def skill_name():
    with open(os.path.join(PLUGIN, "SKILL.md"), encoding="utf-8") as f:
        front = f.read().split("---")[1]
    return re.search(r"^name:\s*(\S+)", front, re.M).group(1)


def readme_words():
    with open(os.path.join(PLUGIN, "README.md"), encoding="utf-8") as f:
        text = re.sub(r"```.*?```", "", f.read(), flags=re.S)
    return len(text.split())


class PluginManifest(unittest.TestCase):
    def setUp(self):
        self.manifest = load(MANIFEST)
        self.market = load(MARKETPLACE)

    def test_names_match(self):
        name = skill_name()
        self.assertEqual(self.manifest["name"], name)
        self.assertRegex(name, NAME_RE)
        entries = [p for p in self.market["plugins"] if p["name"] == name]
        self.assertEqual(len(entries), 1)

    def test_marketplace_points_at_the_plugin_folder(self):
        entry = [p for p in self.market["plugins"] if p["name"] == self.manifest["name"]][0]
        self.assertNotIn("..", entry["source"])
        self.assertEqual(os.path.normpath(os.path.join(ROOT, entry["source"])), PLUGIN)

    def test_listing_fields(self):
        for key in ("version", "description", "author", "homepage", "repository", "license"):
            self.assertTrue(self.manifest.get(key), key)
        self.assertEqual(self.manifest["license"], "MIT")
        self.assertGreaterEqual(readme_words(), 40)

    def test_version_is_in_the_changelog(self):
        with open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8") as f:
            changelog = f.read()
        version = self.manifest["version"]
        self.assertTrue("[%s]" % version in changelog or "plugin version %s" % version in changelog,
                        "CHANGELOG.md should mention plugin version %s" % version)

    def test_no_long_dashes(self):
        for path in (MANIFEST, MARKETPLACE, os.path.join(PLUGIN, "README.md")):
            with open(path, encoding="utf-8") as f:
                self.assertNotRegex(f.read(), "[\u2013\u2014]", path)


if __name__ == "__main__":
    unittest.main()
