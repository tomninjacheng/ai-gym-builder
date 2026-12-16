#!/usr/bin/env python3
"""Privacy scan: no real people's data and no secrets in the repo or in eval files.

Usage (from the repo root):
    python3 skill/ai-gym-builder/evals/privacy_scan.py [ROOT] [--json] [--history]

What it flags:
  email      an email address outside example domains
  birth_date a date of birth written next to a date
  pii_key    a JSON key such as "email" or "date_of_birth" holding a value
  phone      an international phone number
  user_path  a home folder path that shows a real user name
  nickname   a "nickname" value that is not one of the fictional sample users
  denylist   a term from the private denylist (real names, text from the
             reference tracker's data). The term itself is never printed.

Secrets layer (kind "secret", the detail names the type):
  Anthropic, OpenAI, AWS, GitHub, Google, Slack and Tailscale keys and
  tokens, private key blocks, JWTs, bearer tokens, and long hex or base64
  values assigned to a name like API_KEY, SECRET, TOKEN or PASSWORD.
  A private key or certificate file (id_rsa, *.pem, *.key, *.p12) is
  flagged by its name as kind "secret_file". Only the first 4 characters of
  a secret are ever printed.

--history also scans every line ever added in the git history (all branches),
read-only, and reports the commit and file for each hit. A secret found there
is leaked even if a later commit removed it: revoke the key, then clean the
history.

Local .env files are skipped in the folder scan because .gitignore keeps them
out of git. --history still catches one that was ever committed.

The private denylist lives outside version control:
  private/privacy-denylist.txt   one term per line, # for comments
  PRIVACY_DENYLIST env var       terms separated by newlines or commas (CI secret)

A line can opt out with the marker "privacy-scan: allow" when a match is a
deliberate fictional example.

Exit code 0 means clean, 1 means findings, 2 means bad arguments.
Standard library only.
"""

import argparse
import json
import math
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "private",
             ".pytest_cache", "dist", "build", ".mypy_cache", ".ruff_cache"}
TEXT_EXT = {".md", ".txt", ".json", ".py", ".html", ".htm", ".css", ".js", ".mjs", ".ts",
            ".csv", ".yml", ".yaml", ".toml", ".cfg", ".ini", ".sh", ".svg", ".xml", "",
            ".env", ".conf", ".properties", ".tf", ".tfvars", ".ipynb", ".pem", ".key"}
SECRET_FILES = re.compile(r"^(id_rsa|id_dsa|id_ecdsa|id_ed25519)$|\.(pem|key|p12|pfx|p8|keystore|jks)$",
                          re.IGNORECASE)
# Local env files are gitignored, so they never reach the repo. --history
# still catches one that was committed. .env.example is scanned.
LOCAL_ENV = re.compile(r"^\.env(\..+)?$")
MAX_BYTES = 2 * 1024 * 1024
ALLOW_MARK = "privacy-scan: allow"

ALLOWED_EMAIL_DOMAINS = {"example.com", "example.org", "example.net", "users.noreply.github.com",
                         "noreply.github.com"}
# Fictional sample users. Riley is the WP1 fixture user; the rest come from
# the eval personas and are added at run time.
# Riley is the demo user. Quinn was the nickname of a retired test persona
# (p12, removed with non-Claude support) whose old run output may still sit in evals/runs/.
FICTIONAL_NAMES = {"Riley", "Quinn"}

EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+\.)+[A-Za-z]{2,}\b")
DATE = r"(\d{4}-\d{2}-\d{2}|\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}|\d{1,2}\s+[A-Z][a-z]{2,8}\s+\d{4}|[A-Z][a-z]{2,8}\s+\d{1,2},?\s+\d{4})"
BIRTH = re.compile(r"(born(\s+on)?|date[ _]of[ _]birth|\bd\.?o\.?b\.?|birth[ _]?day|birth[ _]?date)\W{0,6}.{0,20}?" + DATE,
                   re.IGNORECASE)
PII_KEY = re.compile(r'"(full_name|first_name|last_name|surname|email|e_mail|phone|address|'
                     r'date_of_birth|dob|birthday|birthdate|password|passcode)"\s*:\s*"([^"]+)"', re.IGNORECASE)
PHONE = re.compile(r"(?<![\w.])\+\d{1,3}[\s-]?\(?\d{1,4}\)?(?:[\s-]?\d{2,4}){2,4}\b")
USER_PATH = re.compile(r"(/Users/|/home/|C:\\Users\\)([A-Za-z][A-Za-z0-9._-]{1,})")
GENERIC_USERS = {"user", "runner", "you", "me", "name", "username", "your", "yourname", "shared",
                 "public", "default", "example", "ubuntu", "runneradmin", "linuxbrew"}
NICKNAME = re.compile(r'"nickname"\s*:\s*"([^"]+)"')

# Secrets. Each entry: (name shown in the report, pattern). Group "s", if
# present, is the secret itself; otherwise the whole match is.
SECRET_PATTERNS = [
    ("Anthropic API key", re.compile(r"\bsk-ant-(?:api|admin|sid)\d{2}-[A-Za-z0-9_-]{20,}")),
    ("Anthropic API key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{32,}")),
    ("OpenAI API key", re.compile(r"\bsk-(?:proj|svcacct|admin)-[A-Za-z0-9_-]{20,}")),
    ("OpenAI API key", re.compile(r"\bsk-(?!ant-|proj-|svcacct-|admin-)[A-Za-z0-9]{32,}\b")),
    ("AWS access key id", re.compile(r"\b(?:AKIA|ASIA|ABIA|ACCA)[0-9A-Z]{16}\b")),
    ("AWS secret access key", re.compile(
        r"(?i)aws_?secret_?(?:access_?)?key[\"']?\s*[:=]\s*[\"']?(?P<s>[A-Za-z0-9/+=]{40})(?![A-Za-z0-9/+=])")),
    ("GitHub token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b")),
    ("GitHub token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{50,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}(?![0-9A-Za-z_-])")),
    ("Google OAuth secret", re.compile(r"\bGOCSPX-[A-Za-z0-9_-]{20,}")),
    ("Google OAuth token", re.compile(r"\bya29\.[0-9A-Za-z_-]{30,}")),
    ("Slack token", re.compile(r"\bxox[abposre]-[A-Za-z0-9-]{10,}")),
    ("Slack webhook", re.compile(r"https://hooks\.slack\.com/(?:services|workflows|triggers)/[A-Za-z0-9/_-]{20,}")),
    ("Tailscale key", re.compile(r"\btskey-(?:auth|api|client|scim|webhook)-[A-Za-z0-9]{6,}-[A-Za-z0-9]{10,}")),
    ("Tailscale key", re.compile(r"\btskey-[A-Za-z0-9]{20,}")),
    ("private key block", re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("bearer token", re.compile(r"(?i)\bbearer\s+(?P<s>[A-Za-z0-9._~+/-]{20,}=*)")),
]
# NAME = value, NAME: value or "name": "value", where the name says it holds
# a secret and the value looks random enough to be a real one.
ENV_SECRET = re.compile(
    r"(?i)(?P<name>[A-Za-z0-9_.-]*(?:secret|token|api[_-]?key|apikey|passw(?:or)?d|private[_-]?key|"
    r"access[_-]?key|auth[_-]?key|client[_-]?secret|credential)[A-Za-z0-9_.-]*)[\"']?\s*[:=]\s*"
    r"[\"']?(?P<s>[A-Za-z0-9+/_=.-]{20,})")
HEX_SECRET = re.compile(r"^[0-9a-fA-F]{32,}$")
B64_SECRET = re.compile(r"^[A-Za-z0-9+/_-]{24,}={0,2}$")


def entropy(text):
    if not text:
        return 0.0
    counts = {}
    for c in text:
        counts[c] = counts.get(c, 0) + 1
    n = float(len(text))
    return -sum(k / n * math.log(k / n, 2) for k in counts.values())


def looks_random(value):
    """A long hex string, or a base64-like string with mixed characters and high entropy."""
    v = value.rstrip(".")
    if HEX_SECRET.match(v):
        return entropy(v) >= 3.0
    if not B64_SECRET.match(v):
        return False
    kinds = sum(bool(re.search(p, v)) for p in (r"[a-z]", r"[A-Z]", r"[0-9]"))
    return kinds >= 3 and entropy(v) >= 4.0


def secret_mask(value):
    return "%s... (%d chars)" % (value[:4], len(value))


def find_secrets(line):
    """[(type, masked value)] for every secret on one line."""
    hits, spans = [], []

    def overlaps(a, b):
        return any(a < e and s < b for s, e in spans)

    for name, rx in SECRET_PATTERNS:
        for m in rx.finditer(line):
            g = "s" if "s" in rx.groupindex else 0
            if overlaps(m.start(g), m.end(g)):
                continue
            value = m.group(g)
            if name == "bearer token" and not looks_random(value):
                continue
            spans.append((m.start(g), m.end(g)))
            hits.append((name, secret_mask(value) if name != "private key block" else "key block"))
    for m in ENV_SECRET.finditer(line):
        if overlaps(m.start("s"), m.end("s")) or not looks_random(m.group("s")):
            continue
        spans.append((m.start("s"), m.end("s")))
        hits.append(("secret assigned to %s" % m.group("name")[:40], secret_mask(m.group("s"))))
    return hits


def load_denylist(root):
    terms = []
    path = os.path.join(root, "private", "privacy-denylist.txt")
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.split("#", 1)[0].strip()
                if line:
                    terms.append(line)
    env = os.environ.get("PRIVACY_DENYLIST", "")
    terms += [t.strip() for t in re.split(r"[\n,]", env) if t.strip()]
    return sorted(set(terms), key=str.lower)


def fictional_names():
    names = set(FICTIONAL_NAMES)
    for pdir in (os.path.join(HERE, "personas"), os.path.join(HERE, "personas", "zh")):
        if not os.path.isdir(pdir):
            continue
        for n in os.listdir(pdir):
            if n.endswith(".json"):
                try:
                    with open(os.path.join(pdir, n), encoding="utf-8") as f:
                        nick = json.load(f).get("nickname")
                except (OSError, ValueError):
                    continue
                if nick:
                    names.add(nick)
    return names


def mask(term):
    return "%s%s (%d chars)" % (term[:1], "*" * max(len(term) - 1, 0), len(term))


def iter_files(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            ext = os.path.splitext(name)[1].lower()
            path = os.path.join(dirpath, name)
            if SECRET_FILES.search(name):
                yield path, None
            if LOCAL_ENV.match(name) and name != ".env.example":
                continue
            if (ext not in TEXT_EXT and not name.startswith(".env")) or name.startswith(".DS_Store"):
                continue
            try:
                if os.path.getsize(path) > MAX_BYTES:
                    continue
                with open(path, encoding="utf-8") as f:
                    yield path, f.read()
            except (OSError, UnicodeDecodeError):
                continue


def scan_text(text, rel, deny_res, names):
    findings = []

    def add(kind, lineno, detail):
        findings.append({"file": rel, "line": lineno, "kind": kind, "detail": detail})

    for lineno, line in enumerate(text.splitlines(), 1):
        if ALLOW_MARK in line:
            continue
        for m in EMAIL.finditer(line):
            domain = m.group(0).split("@", 1)[1].lower()
            if domain not in ALLOWED_EMAIL_DOMAINS:
                add("email", lineno, "email address at @%s" % domain)
        if BIRTH.search(line):
            add("birth_date", lineno, "a date of birth next to a date")
        for m in PII_KEY.finditer(line):
            add("pii_key", lineno, 'key "%s" holds a value' % m.group(1))
        for m in PHONE.finditer(line):
            if sum(c.isdigit() for c in m.group(0)) >= 9:
                add("phone", lineno, "phone number")
        for m in USER_PATH.finditer(line):
            if m.group(2).lower() not in GENERIC_USERS:
                add("user_path", lineno, "home folder path with a user name")
        for m in NICKNAME.finditer(line):
            if m.group(1) not in names:
                add("nickname", lineno, "nickname %s is not a known fictional user" % mask(m.group(1)))
        # The licence's copyright line names the project owner on purpose.
        owner_line = rel == "LICENSE" and line.startswith("Copyright")
        for term, rx in deny_res:
            if not owner_line and rx.search(line):
                add("denylist", lineno, "private denylist term %s" % mask(term))
        for kind, shown in find_secrets(line):
            add("secret", lineno, "%s %s" % (kind, shown))
    return findings


def scan(root, denylist=None):
    root = os.path.abspath(root)
    terms = load_denylist(root) if denylist is None else denylist
    deny_res = [(t, re.compile(r"(?<!\w)%s(?!\w)" % re.escape(t), re.IGNORECASE)) for t in terms]
    names = fictional_names()
    findings = []
    files = 0
    for path, text in iter_files(root):
        rel = os.path.relpath(path, root)
        if text is None:
            findings.append({"file": rel, "line": 0, "kind": "secret_file",
                             "detail": "private key or certificate file"})
            continue
        files += 1
        findings += scan_text(text, rel, deny_res, names)
    return {"root": root, "files_scanned": files, "denylist_terms": len(terms), "findings": findings}


def git_history(root, commits=None):
    """Yield (commit, file, line) for every line ever added, on every branch. Read-only.

    line is None for a private key or certificate file. Every commit seen is
    added to the commits set, if one is given.
    """
    cmd = ["git", "-C", root, "log", "--all", "-p", "--no-color", "--no-ext-diff", "--no-textconv",
           "--unified=0", "--format=commit %H"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
        yield from _parse_log(proc.stdout, commits)
        err = proc.stderr.read().decode("utf-8", "replace").strip()
        proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("git log failed: %s" % err)


def _parse_log(stream, commits):
    commit, path = None, None
    for raw in stream:
        line = raw.decode("utf-8", "replace").rstrip("\n")
        if line.startswith("commit ") and len(line) == 47:
            commit, path = line[7:15], None
            if commits is not None:
                commits.add(commit)
        elif line.startswith("diff --git "):
            m = re.match(r"diff --git a/(.*) b/(.*)$", line)
            path = m.group(2) if m else line[11:]
            if commit and SECRET_FILES.search(os.path.basename(path)):
                yield commit, path, None
        elif line.startswith("+++ ") or line.startswith("--- "):
            continue
        elif line.startswith("+") and commit and path:
            yield commit, path, line[1:]


def scan_history(root, denylist=None):
    """Scan every added line in git history. Same checks as the folder scan."""
    root = os.path.abspath(root)
    terms = load_denylist(root) if denylist is None else denylist
    deny_res = [(t, re.compile(r"(?<!\w)%s(?!\w)" % re.escape(t), re.IGNORECASE)) for t in terms]
    names = fictional_names()
    findings, seen, commits = [], set(), set()
    for commit, path, line in git_history(root, commits):
        if line is None:
            hits = [{"kind": "secret_file", "detail": "private key or certificate file"}]
        else:
            hits = scan_text(line, path, deny_res, names)
        for f in hits:
            key = (commit, path, f["kind"], f["detail"])
            if key in seen:
                continue
            seen.add(key)
            findings.append({"commit": commit, "file": path, "line": 0, "kind": f["kind"], "detail": f["detail"]})
    return {"root": root, "commits_scanned": len(commits), "denylist_terms": len(terms), "findings": findings}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Scan the repo and eval output for personal data.")
    ap.add_argument("root", nargs="?", default=DEFAULT_ROOT, help="folder to scan (default: repo root)")
    ap.add_argument("--json", action="store_true", help="print a JSON report")
    ap.add_argument("--history", action="store_true",
                    help="also scan every line ever added in git history (read-only)")
    args = ap.parse_args(argv)
    if not os.path.isdir(args.root):
        print("not a folder: %s" % args.root, file=sys.stderr)
        return 2
    rep = scan(args.root)
    hist = None
    if args.history:
        try:
            hist = scan_history(args.root)
        except (OSError, RuntimeError) as exc:
            print("could not read git history: %s" % exc, file=sys.stderr)
            return 2
    if args.json:
        if hist is not None:
            rep["history"] = hist
        print(json.dumps(rep, indent=2))
    else:
        for f in rep["findings"]:
            print("%s:%d: %s: %s" % (f["file"], f["line"], f["kind"], f["detail"]))
        note = "" if rep["denylist_terms"] else " (no private denylist found, so real names were not checked)"
        print("privacy scan: %d files, %d findings%s" % (rep["files_scanned"], len(rep["findings"]), note))
        if hist is not None:
            for f in hist["findings"]:
                print("history %s %s: %s: %s" % (f["commit"], f["file"], f["kind"], f["detail"]))
            print("history scan: %d commits, %d findings" % (hist["commits_scanned"], len(hist["findings"])))
    found = rep["findings"] or (hist is not None and hist["findings"])
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
