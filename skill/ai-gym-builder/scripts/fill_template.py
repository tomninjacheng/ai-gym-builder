#!/usr/bin/env python3
"""Write a user's plan (and optionally starting logs) into the tracker template.

Usage:
    python3 fill_template.py PLAN.json [--logs LOGS.json] [--out tracker.html]
                             [--template assets/tracker/index.html] [--title TEXT]
                             [--disclaimer references/disclaimer.md] [--today YYYY-MM-DD]
                             [--lang en|zh-Hant|zh-Hans]

The plan is checked with validate_plan.py first. A plan with errors is never
written: the script prints the errors and exits with code 1. Warnings are
printed and allowed.

The disclaimer on the Coach tab is read from references/disclaimer.md (the
"Full disclaimer" and "Short disclaimer" quotes), so the tracker always shows
the same words the user agreed to.

The Chinese disclaimers (i18n/zh-Hant and i18n/zh-Hans references/disclaimer.md)
go in too, so the Coach tab shows the words in whichever language the page is
set to.

--lang sets the page language when the link has no ?lang= and the user has not
picked one on the Coach tab. Without it the page follows plan.profile.language,
else English.

--today sets the date the page opens on when the link has no ?today=. Use it
for demo pages built from fixture data, so a double-clicked file shows the demo
weeks instead of an empty future. Leave it out for a real user's tracker.

The result is one self-contained HTML file. On Claude, publish it as an
artifact and declare the db capability so logs save to Claude; anywhere else
it saves to the browser's local storage. Standard library only.
"""

import argparse
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import validate_plan as vp  # noqa: E402

DEFAULT_TEMPLATE = os.path.join(os.path.dirname(HERE), "assets", "tracker", "index.html")
SKILL = os.path.dirname(HERE)
DEFAULT_DISCLAIMER = os.path.join(SKILL, "references", "disclaimer.md")
LANGS = ("en", "zh-Hant", "zh-Hans")
# Section headings in each language's disclaimer.md, and the "type I agree" line to leave out.
DISCLAIMER_HEADINGS = {
    "en": ("Full disclaimer", "Short disclaimer", "type i agree"),
    "zh-Hant": ("完整免責聲明", "簡短提醒", "輸入"),
    "zh-Hans": ("完整免责声明", "简短提醒", "输入"),
}


def disclaimer_path(lang):
    if lang == "en":
        return DEFAULT_DISCLAIMER
    return os.path.join(SKILL, "i18n", lang, "references", "disclaimer.md")


def _quote_after(md, heading):
    """Paragraphs of the first > quote under a ## heading."""
    lines = md.splitlines()
    try:
        start = next(i for i, l in enumerate(lines) if l.strip().lower().startswith("## " + heading.lower()))
    except StopIteration:
        raise ValueError("disclaimer file has no '## %s' section" % heading)
    paras, cur, seen = [], [], False
    for line in lines[start + 1:]:
        s = line.strip()
        if s.startswith("## "):
            break
        if s.startswith(">"):
            seen = True
            text = s[1:].strip()
            if text:
                cur.append(text)
            elif cur:
                paras.append(" ".join(cur))
                cur = []
        elif seen:
            break
    if cur:
        paras.append(" ".join(cur))
    if not paras:
        raise ValueError("disclaimer file has no quote under '## %s'" % heading)
    return [p.replace("**", "") for p in paras]


def load_disclaimer(path=None, lang="en"):
    """Read a disclaimer.md into {"title", "paragraphs", "short"}.

    The tracker shows the full text after the user has agreed, so the bold
    heading and the "Type I agree" line are left out. lang picks the headings
    to look for (and the default file).
    """
    full_h, short_h, agree = DISCLAIMER_HEADINGS[lang]
    with open(path or disclaimer_path(lang), encoding="utf-8") as f:
        md = f.read()
    full = _quote_after(md, full_h)
    title = None
    if full and len(full[0].split()) <= 4 and len(full[0]) <= 40:
        title = full.pop(0)
    full = [p for p in full if not p.lower().startswith(agree)]
    short = _quote_after(md, short_h)
    return {"title": title, "paragraphs": full, "short": ("" if lang != "en" else " ").join(short)}


def with_translations(disclaimer):
    """Add the Chinese disclaimers under "i18n" when their files exist."""
    out = dict(disclaimer)
    tr = {}
    for lang in LANGS[1:]:
        if os.path.isfile(disclaimer_path(lang)):
            tr[lang] = load_disclaimer(lang=lang)
    if tr:
        out["i18n"] = tr
    return out


def json_for_script(obj):
    """JSON that is safe inside a <script> element."""
    text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return (text.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def replace_block(page, block_id, payload):
    pattern = re.compile(
        r'(<script id="%s" type="application/json">)(.*?)(</script>)' % re.escape(block_id),
        re.DOTALL,
    )
    page, count = pattern.subn(lambda m: m.group(1) + payload + m.group(3), page, count=1)
    if count != 1:
        raise ValueError('template has no <script id="%s"> block' % block_id)
    return page


def default_title(plan):
    nick = (plan.get("profile") or {}).get("nickname")
    return "%s's gym coach" % nick if nick else "Gym coach"


def fill(template_text, plan, logs=None, title=None, disclaimer=None, today=None, lang=None):
    if disclaimer is None:
        disclaimer = load_disclaimer()
    page = replace_block(template_text, "plan-data", json_for_script(plan))
    page = replace_block(page, "logs-data", json_for_script(logs) if logs is not None else "null")
    page = replace_block(page, "disclaimer-data", json_for_script(with_translations(disclaimer)))
    view = {k: v for k, v in (("today", today), ("lang", lang)) if v}
    if view or '<script id="view-data"' in page:
        page = replace_block(page, "view-data", json_for_script(view) if view else "null")
    page, n = re.subn(r"<title>.*?</title>", "<title>%s</title>" % html.escape(title or default_title(plan)),
                      page, count=1, flags=re.DOTALL)
    if n != 1:
        raise ValueError("template has no <title>")
    return page


def report(name, rep):
    for e in rep.errors:
        print("  ERROR   %s: %s" % (name, e), file=sys.stderr)
    for w in rep.warnings:
        print("  warning %s: %s" % (name, w), file=sys.stderr)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Fill the tracker template with a plan.")
    ap.add_argument("plan", help="path to plan.json")
    ap.add_argument("--logs", help="optional logs.json to show as starting history")
    ap.add_argument("--out", default="tracker.html", help="output HTML path (default tracker.html)")
    ap.add_argument("--template", default=DEFAULT_TEMPLATE, help="template path")
    ap.add_argument("--title", help="page title (default: \"<nickname>'s gym coach\")")
    ap.add_argument("--disclaimer", default=DEFAULT_DISCLAIMER, help="disclaimer text (default references/disclaimer.md)")
    ap.add_argument("--today", help="date the page opens on when the link has no ?today= (demo pages only)")
    ap.add_argument("--lang", choices=LANGS, help="page language when the link has no ?lang= (default: plan.profile.language, else en)")
    args = ap.parse_args(argv)
    if args.today and vp.parse_date(args.today) is None:
        print("--today must be a date like 2027-05-03", file=sys.stderr)
        return 2

    try:
        plan = vp.load(args.plan)
        logs = vp.load(args.logs) if args.logs else None
        with open(args.template, encoding="utf-8") as f:
            template_text = f.read()
        disclaimer = load_disclaimer(args.disclaimer)
    except (OSError, ValueError) as exc:
        print("Could not read input: %s" % exc, file=sys.stderr)
        return 2

    rep = vp.validate_plan(plan)
    report("plan", rep)
    ok = rep.ok
    if logs is not None:
        lrep = vp.validate_logs(logs, plan)
        report("logs", lrep)
        ok = ok and lrep.ok
    if not ok:
        print("Not written: fix the errors above first.", file=sys.stderr)
        return 1

    try:
        page = fill(template_text, plan, logs, args.title, disclaimer, args.today, args.lang)
    except ValueError as exc:
        print("Template problem: %s" % exc, file=sys.stderr)
        return 2

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(page)
    print("Wrote %s" % args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
