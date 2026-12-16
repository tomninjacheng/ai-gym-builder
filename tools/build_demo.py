#!/usr/bin/env python3
"""Build docs/demo/index.html, the live demo of the tracker.

The demo is the tracker template filled with Riley's 11 weeks of made-up data
(skill/ai-gym-builder/evals/fixtures/demo/). It opens on Monday 3 May 2027,
the day after the last log, so it looks the same on every visit. Riley is not
a real person.

GitHub Pages serves the docs/ folder, so once Pages is on the demo lives at
https://tomninjacheng.github.io/ai-gym-builder/demo/

Usage, from the repo root:
    python3 tools/build_demo.py           # write docs/demo/index.html
    python3 tools/build_demo.py --check   # exit 1 if docs/demo/index.html is out of date

Rebuild after any change to the tracker template, the disclaimer or the demo
data. tests/test_demo.py runs --check in CI. Standard library only.
"""

import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skill", "ai-gym-builder")
sys.path.insert(0, os.path.join(SKILL, "scripts"))

import fill_template as ft  # noqa: E402
import validate_plan as vp  # noqa: E402

DEMO = os.path.join(SKILL, "evals", "fixtures", "demo")
PLAN = os.path.join(DEMO, "plan.demo.json")
LOGS = os.path.join(DEMO, "logs.demo.json")
OUT = os.path.join(ROOT, "docs", "demo", "index.html")
TODAY = "2027-05-03"
TITLE = "Gym coach demo (Riley, a made-up user)"


def build():
    """Return the demo page as text. Raises ValueError if the data is invalid."""
    plan = vp.load(PLAN)
    logs = vp.load(LOGS)
    rep = vp.validate_plan(plan)
    lrep = vp.validate_logs(logs, plan)
    if not (rep.ok and lrep.ok):
        raise ValueError("demo data does not validate: %s" % "; ".join(rep.errors + lrep.errors))
    with open(ft.DEFAULT_TEMPLATE, encoding="utf-8") as f:
        template = f.read()
    return ft.fill(template, plan, logs, TITLE, ft.load_disclaimer(), TODAY)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the live demo page in docs/demo/.")
    ap.add_argument("--check", action="store_true", help="exit 1 if docs/demo/index.html is out of date")
    args = ap.parse_args(argv)
    try:
        page = build()
    except (OSError, ValueError) as exc:
        print("Could not build the demo: %s" % exc, file=sys.stderr)
        return 2
    if args.check:
        try:
            with open(OUT, encoding="utf-8") as f:
                current = f.read()
        except OSError:
            current = None
        if current != page:
            print("docs/demo/index.html is out of date. Run: python3 tools/build_demo.py", file=sys.stderr)
            return 1
        print("docs/demo/index.html is up to date")
        return 0
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    print("Wrote %s" % os.path.relpath(OUT, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
