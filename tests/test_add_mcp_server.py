"""Tests for skill/ai-gym-builder/scripts/add_mcp_server.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skill", "ai-gym-builder", "scripts"))

import add_mcp_server as ams  # noqa: E402

EXISTING = {
    "preferences": {"sidebarMode": "chat", "someList": ["a", "b"]},
    "otherSetting": True,
}


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = ams.main(argv)
    return code, out.getvalue(), err.getvalue()


class AddMcpServerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "Claude", "claude_desktop_config.json")
        os.makedirs(os.path.dirname(self.path))

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, data):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(data if isinstance(data, str) else json.dumps(data))

    def read(self):
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)

    def backups(self):
        folder = os.path.dirname(self.path)
        return [n for n in os.listdir(folder) if ".backup-" in n]

    def test_preset_added_and_other_keys_kept(self):
        self.write(EXISTING)
        code, out, _ = run(["--preset", "garmin-readonly", "--config", self.path])
        self.assertEqual(code, 0)
        cfg = self.read()
        self.assertEqual(cfg["preferences"], EXISTING["preferences"])
        self.assertTrue(cfg["otherSetting"])
        tools = cfg["mcpServers"]["garmin"]["env"]["GARMIN_ENABLED_TOOLS"].split(",")
        self.assertEqual(len(tools), 17)
        self.assertTrue(all(t.startswith("get_") for t in tools))
        self.assertNotIn("get_full_name", tools)
        self.assertEqual(len(self.backups()), 1)

    def test_backup_matches_original(self):
        self.write(EXISTING)
        run(["--preset", "garmin-readonly", "--config", self.path])
        backup = os.path.join(os.path.dirname(self.path), self.backups()[0])
        with open(backup, encoding="utf-8") as f:
            self.assertEqual(json.load(f), EXISTING)

    def test_refuses_existing_entry(self):
        start = dict(EXISTING, mcpServers={"garmin": {"command": "x"}})
        self.write(start)
        code, _, err = run(["--preset", "garmin-readonly", "--config", self.path])
        self.assertEqual(code, 1)
        self.assertIn("already", err)
        self.assertEqual(self.read(), start)
        self.assertEqual(self.backups(), [])

    def test_keeps_other_servers(self):
        self.write(dict(EXISTING, mcpServers={"other": {"command": "y"}}))
        code, _, _ = run(["--preset", "garmin-readonly", "--config", self.path])
        self.assertEqual(code, 0)
        self.assertEqual(set(self.read()["mcpServers"]), {"other", "garmin"})

    def test_refuses_invalid_json(self):
        self.write('{"preferences": {')
        code, _, err = run(["--preset", "garmin-readonly", "--config", self.path])
        self.assertEqual(code, 1)
        self.assertIn("not valid JSON", err)
        with open(self.path, encoding="utf-8") as f:
            self.assertEqual(f.read(), '{"preferences": {')

    def test_missing_file_is_created_without_backup(self):
        code, _, _ = run(["--preset", "garmin-readonly", "--config", self.path])
        self.assertEqual(code, 0)
        self.assertIn("garmin", self.read()["mcpServers"])
        self.assertEqual(self.backups(), [])

    def test_dry_run_writes_nothing(self):
        self.write(EXISTING)
        code, out, _ = run(["--preset", "garmin-readonly", "--config", self.path, "--dry-run"])
        self.assertEqual(code, 0)
        self.assertIn("Dry run", out)
        self.assertEqual(self.read(), EXISTING)
        self.assertEqual(self.backups(), [])

    def test_custom_server(self):
        self.write("{}")
        code, _, _ = run([
            "--name", "demo", "--command", "npx", "--env", "DEMO_MODE=readonly",
            "--config", self.path, "--", "-y", "demo-mcp",
        ])
        self.assertEqual(code, 0)
        self.assertEqual(
            self.read()["mcpServers"]["demo"],
            {"command": "npx", "args": ["-y", "demo-mcp"], "env": {"DEMO_MODE": "readonly"}},
        )

    def test_refuses_secret_env(self):
        self.write("{}")
        code, _, err = run([
            "--name", "demo", "--command", "npx", "--env", "GARMIN_PASSWORD=x",
            "--config", self.path,
        ])
        self.assertEqual(code, 2)
        self.assertIn("password", err)
        self.assertEqual(self.read(), {})

    def test_usage_errors(self):
        self.assertEqual(run(["--config", self.path])[0], 2)
        self.assertEqual(
            run(["--preset", "garmin-readonly", "--command", "x", "--config", self.path])[0], 2
        )

    def test_default_paths(self):
        home = os.path.join("HOME")
        mac = ams.default_config_path("Darwin", {}, home)
        self.assertEqual(
            mac,
            os.path.join(home, "Library", "Application Support", "Claude",
                         "claude_desktop_config.json"),
        )
        win = ams.default_config_path("Windows", {"APPDATA": "APPDATA_DIR"}, home)
        self.assertEqual(win, os.path.join("APPDATA_DIR", "Claude", "claude_desktop_config.json"))
        win_no_env = ams.default_config_path("Windows", {}, home)
        self.assertEqual(
            win_no_env,
            os.path.join(home, "AppData", "Roaming", "Claude", "claude_desktop_config.json"),
        )
        linux = ams.default_config_path("Linux", {}, home)
        self.assertEqual(
            linux, os.path.join(home, ".config", "Claude", "claude_desktop_config.json")
        )

    def test_no_em_dashes(self):
        with open(ams.__file__, encoding="utf-8") as f:
            self.assertNotIn(chr(0x2014), f.read())


if __name__ == "__main__":
    unittest.main()
