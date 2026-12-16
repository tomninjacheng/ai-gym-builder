"""Tests for the secrets layer of skill/ai-gym-builder/evals/privacy_scan.py.

Run from the repo root:
    python3 -m unittest discover -s tests -v

Every fake key here is built at run time from pieces, so this file never
holds a string the scan would flag. None of them is a real key.
"""

import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skill", "ai-gym-builder", "evals"))

import privacy_scan  # noqa: E402

D = "-"
RAND = "Q7vK2mXp9LwR4tYz8NbC3dHf6JgS1aUe5"  # 33 mixed characters, made up
HEX = "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08"


def fake(kind):
    return {
        "anthropic": "sk" + D + "ant" + D + "api03" + D + RAND + "AbCd_ef",
        "openai_proj": "sk" + D + "proj" + D + RAND + "xyz",
        "openai_old": "sk" + D + "T3BlbkFJ" + RAND[:28],
        "aws_id": "AK" + "IA" + "Q3EGRIW7TZ5KMN4Q",
        "aws_secret": "aws_secret_access_key = " + "wJalrXUtnFEMI/K7MDENG/" + "bPxRfiCYEXAMPLEKEY",
        "github": "gh" + "p_" + RAND + "abc",
        "github_pat": "github" + "_pat_" + "11ABCDEFG0" + RAND + "_" + RAND,
        "google": "AI" + "za" + "SyD" + RAND[:32],
        "slack": "xo" + "xb" + D + "1234567890" + D + "0987654321" + D + RAND[:24],
        "tailscale": "ts" + "key" + D + "auth" + D + "kXYZ123CNTRL" + D + RAND[:24],
        "private_key": "-----BEGIN " + "RSA PRIVATE" + " KEY-----",
        "jwt": "ey" + "JhbGciOiJIUzI1NiJ9" + "." + "ey" + "JzdWIiOiIxMjM0NTY3ODkwIn0" + "." + "SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV",
        "bearer": "Authorization: " + "Bearer " + RAND + "Zq",
        "env_hex": "WEBHOOK_SECRET=" + HEX,
        "env_b64": 'MY_SERVICE_TOKEN: "' + RAND + '"',
    }[kind]


def kinds(line):
    return [k for k, _ in privacy_scan.find_secrets(line)]


class SecretPatterns(unittest.TestCase):
    def test_each_key_type_is_found(self):
        expect = {
            "anthropic": "Anthropic API key", "openai_proj": "OpenAI API key", "openai_old": "OpenAI API key",
            "aws_id": "AWS access key id", "aws_secret": "AWS secret access key", "github": "GitHub token",
            "github_pat": "GitHub token", "google": "Google API key", "slack": "Slack token",
            "tailscale": "Tailscale key", "private_key": "private key block", "jwt": "JWT",
            "bearer": "bearer token",
        }
        for name, label in expect.items():
            with self.subTest(name):
                self.assertIn(label, kinds("x " + fake(name) + " y"))

    def test_env_assignments_with_random_values(self):
        for name in ("env_hex", "env_b64"):
            with self.subTest(name):
                found = kinds(fake(name))
                self.assertTrue(found and found[0].startswith("secret assigned to"), found)

    def test_one_finding_per_secret(self):
        self.assertEqual(len(kinds("ANTHROPIC_API_KEY=" + fake("anthropic"))), 1)

    def test_placeholders_are_not_flagged(self):
        clean = [
            "ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}",
            'api_key = os.environ["ANTHROPIC_API_KEY"]',
            "export OPENAI_API_KEY=your-api-key-goes-here",
            "token = 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'",
            "PASSWORD=change_me_before_you_deploy_this",
            "The coach never asks for your password or an API key.",
            "Authorization: Bearer $TOKEN",
            "sk-ant-... is what an Anthropic key starts with",
            '"session_id": "upper_a_2027_05_03_strength_block"',
        ]
        for line in clean:
            with self.subTest(line):
                self.assertEqual(kinds(line), [])

    def test_secret_is_never_printed_whole(self):
        key = fake("anthropic")
        for _, shown in privacy_scan.find_secrets(key):
            self.assertNotIn(key[8:], shown)
            self.assertTrue(shown.startswith(key[:4]))

    def test_allow_marker_skips_a_line(self):
        f = privacy_scan.scan_text(fake("github") + "  # privacy-scan: allow", "x.md", [], set())
        self.assertEqual(f, [])


class FolderScan(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.dir)

    def write(self, rel, text):
        path = os.path.join(self.dir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def scan(self):
        return privacy_scan.scan(self.dir, denylist=[])["findings"]

    def test_secret_in_a_config_file_fails(self):
        self.write("config/settings.yml", "slack: " + fake("slack") + "\n")
        found = self.scan()
        self.assertEqual([(f["file"], f["kind"]) for f in found], [(os.path.join("config", "settings.yml"), "secret")])
        self.assertNotIn(fake("slack"), str(found))

    def test_key_files_are_flagged_by_name(self):
        self.write("deploy/server.pem", "not really a key\n")
        self.write("id_ed25519", "x\n")
        kinds_found = {(f["file"], f["kind"]) for f in self.scan()}
        self.assertIn((os.path.join("deploy", "server.pem"), "secret_file"), kinds_found)
        self.assertIn(("id_ed25519", "secret_file"), kinds_found)

    def test_local_env_is_skipped_but_example_is_scanned(self):
        self.write(".env", "ANTHROPIC_API_KEY=" + fake("anthropic") + "\n")
        self.write(".env.local", "ANTHROPIC_API_KEY=" + fake("anthropic") + "\n")
        self.assertEqual(self.scan(), [])
        self.write(".env.example", "ANTHROPIC_API_KEY=" + fake("anthropic") + "\n")
        self.assertEqual([f["file"] for f in self.scan()], [".env.example"])

    def test_cli_exit_code(self):
        self.write("notes.md", fake("google") + "\n")
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()):
            code = privacy_scan.main([self.dir])
        self.assertEqual(code, 1)
        self.assertIn("Google API key", out.getvalue())
        self.assertNotIn(fake("google"), out.getvalue())


@unittest.skipUnless(shutil.which("git"), "git is not installed")
class HistoryScan(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.git("init", "-q")

    def tearDown(self):
        shutil.rmtree(self.dir)

    def git(self, *args):
        subprocess.run(["git", "-C", self.dir, "-c", "user.name=Test", "-c", "user.email=test@example.com",
                        "-c", "commit.gpgsign=false"] + list(args), check=True, capture_output=True)

    def commit(self, rel, text, msg):
        with open(os.path.join(self.dir, rel), "w", encoding="utf-8") as f:
            f.write(text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", msg)

    def test_removed_secret_is_still_found_in_history(self):
        self.commit("app.py", "KEY = '" + fake("anthropic") + "'\n", "add key")
        self.commit("app.py", "KEY = os.environ['KEY']\n", "remove key")
        self.assertEqual(privacy_scan.scan(self.dir, denylist=[])["findings"], [])
        hist = privacy_scan.scan_history(self.dir, denylist=[])
        self.assertEqual(hist["commits_scanned"], 2)
        self.assertEqual([(f["file"], f["kind"]) for f in hist["findings"]], [("app.py", "secret")])
        self.assertEqual(len(hist["findings"][0]["commit"]), 8)

    def test_committed_key_file_is_found(self):
        self.commit("deploy.key", "x\n", "oops")
        hist = privacy_scan.scan_history(self.dir, denylist=[])
        self.assertIn(("deploy.key", "secret_file"), {(f["file"], f["kind"]) for f in hist["findings"]})

    def test_clean_history(self):
        self.commit("README.md", "Riley squats 100 kg.\n", "readme")
        self.assertEqual(privacy_scan.scan_history(self.dir, denylist=[])["findings"], [])

    def test_cli_history_flag(self):
        self.commit("a.txt", fake("github") + "\n", "token")
        os.remove(os.path.join(self.dir, "a.txt"))
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "gone")
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()):
            self.assertEqual(privacy_scan.main([self.dir]), 0)
            self.assertEqual(privacy_scan.main([self.dir, "--history"]), 1)
        self.assertIn("history scan: 2 commits, 1 findings", out.getvalue())


if __name__ == "__main__":
    unittest.main()
