#!/usr/bin/env python3
"""Headless browser checks for the tracker page template.

    python3 tracker_checks.py [--page PATH] [--date YYYY-MM-DD] [--out DIR] [--json]

Checks, in a real Chromium:
  loads_clean        the page loads with no console errors or page errors
  hooks_present      every data-testid hook below is on the page
  log_a_set          a set can be typed in and ticked done
  refresh_keeps_set  after a reload the set is still there
  finish_stamps_log  tapping Finish saves a log with finished_at set
  dark_mode          the page goes dark when the phone asks for dark mode
  phone_width        nothing scrolls sideways at 390 px wide
  reduced_motion     no animation or transition runs when reduced motion is on
  every_tab_any_date every tab opens without an error and is not blank, on the
                     template and on a page filled with the demo data, at a date
                     before the plan, inside it and after it
  demo_opens_on_its_date  the demo page (filled with --today) shows its own
                     weeks when the link has no ?today=
  first_run_tour     on a first visit the tour opens by itself, walks through
                     logging, notes for the coach, progress and the RPE guide,
                     runs the 3-question RPE quiz, closes on Go to Today, stays
                     closed after a reload, and opens again from the ? button
                     (and from Skip and Escape it closes)
  rpe_trainer_link   with knows_rpe false, the RPE hint on Today opens the tour
                     straight at the RPE guide
  chinese_ui         the demo page in zh-Hant and zh-Hans (?lang=) has no English
                     UI text left on any tab or any tour step (plan and log text,
                     units and product names aside), the Coach tab shows the
                     Chinese disclaimer, and nothing scrolls sideways at 390 px
  no_errors_overall  no console errors across all the steps above

The page is served from a local web server so browser storage behaves as it
does on a real host. The clock is set to --date (default 2027-01-18, a Monday
with a lifting session in plan.example.json) so Today has sets to log.

Element hooks the tracker provides (see README.md, "Tracker hooks"):
  data-testid="set-weight" | "set-reps" | "set-rpe" | "set-done" | "finish" | "tab-today"
  and for the tour: "help" | "tour" | "tour-next" | "tour-skip" | "tour-option" |
  "tour-feedback" | "tour-finish" | "rpe-trainer"
Every check except first_run_tour starts with the tour marked as seen, so it does
not cover the page.
The checks find elements by these hooks only, so a page that drops one fails
hooks_present (and the steps that need it) instead of passing on a lucky match.

If the page does not exist yet, the checks are skipped (exit 0) unless
--require is given. Screenshots go to --out (default evals/runs/tracker/).

Needs: pip install playwright && python3 -m playwright install chromium
Set CHROMIUM_PATH to use a Chromium that is already installed.
"""

import argparse
import functools
import http.server
import json
import os
import re
import socketserver
import sys
import threading
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(os.path.dirname(HERE), "skill", "ai-gym-builder")
DEFAULT_PAGE = os.path.join(SKILL, "assets", "tracker", "index.html")
DEFAULT_DATE = "2027-01-18"
PHONE = {"width": 390, "height": 844}

FIXTURES = os.path.join(HERE, "fixtures", "demo")
TABS = ["home", "today", "history", "progress", "coach"]
SWEEP_DATES = ["2026-06-01", "2027-03-10", "2028-01-10"]  # before, inside and after the demo weeks
DEMO_TODAY = "2027-05-03"

# Mark the first-open tour as seen, so it does not cover the page in the other checks.
NO_TOUR = "try { localStorage.setItem('aigym:v1:tour', JSON.stringify({done: 'checks'})); } catch (e) {}"
TOUR_STEPS = ["welcome", "log", "coach", "progress", "rpe", "quiz", "done"]
QUIZ_ANSWERS = [1, 2, 2]  # index of the right option for each RPE quiz question

HOOKS = {
    "weight": "set-weight",
    "reps": "set-reps",
    "rpe": "set-rpe",
    "done": "set-done",
    "finish": "finish",
    "today": "tab-today",
}

FIND_FINISHED = """() => {
  const hits = [];
  const walk = (v, key) => {
    if (v && typeof v === 'object') {
      if (v.finished_at) hits.push({key, date: v.date || null, finished_at: v.finished_at});
      for (const k in v) walk(v[k], key);
    }
  };
  for (let i = 0; i < localStorage.length; i++) {
    const k = localStorage.key(i);
    try { walk(JSON.parse(localStorage.getItem(k)), k); } catch (e) {}
  }
  return hits;
}"""

BACKGROUND_LUMA = """() => {
  const pick = (el) => getComputedStyle(el).backgroundColor;
  let c = pick(document.body);
  if (!c || c === 'rgba(0, 0, 0, 0)' || c === 'transparent') c = pick(document.documentElement);
  const m = c.match(/[\\d.]+/g) || ['255','255','255'];
  const [r, g, b] = m.slice(0, 3).map(Number).map(v => v / 255);
  return {color: c, luma: 0.2126 * r + 0.7152 * g + 0.0722 * b};
}"""

MOVING = """() => {
  const secs = (s) => Math.max(...s.split(',').map(x => x.trim().endsWith('ms') ? parseFloat(x) / 1000 : parseFloat(x) || 0));
  const out = [];
  for (const el of document.querySelectorAll('*')) {
    const cs = getComputedStyle(el);
    const anim = cs.animationName !== 'none' && secs(cs.animationDuration) > 0.01
                 && cs.animationIterationCount !== '0' && cs.animationPlayState !== 'paused';
    const trans = secs(cs.transitionDuration) > 0.01;
    if (anim || trans) {
      const id = el.id ? '#' + el.id : '';
      const cls = typeof el.className === 'string' && el.className ? '.' + el.className.trim().split(/\\s+/).join('.') : '';
      out.push(el.tagName.toLowerCase() + id + cls + (anim ? ' animation' : ' transition'));
    }
  }
  return out;
}"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve(directory):
    handler = functools.partial(QuietHandler, directory=directory)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def result(name, ok, detail=""):
    return {"check": name, "ok": bool(ok), "detail": detail}


def first(page, kind):
    loc = page.locator('[data-testid="%s"]' % HOOKS[kind])
    return loc.first if loc.count() else None


def goto_today(page):
    """Open the Today screen if the page starts somewhere else (for example Home)."""
    if first(page, "weight") is not None:
        return
    tab = first(page, "today")
    if tab is not None:
        tab.click()
        page.wait_for_timeout(400)


def build_demo(template, out_dir):
    """Fill the template with the demo fixtures. Returns the page path, or None."""
    plan = os.path.join(FIXTURES, "plan.demo.json")
    logs = os.path.join(FIXTURES, "logs.demo.json")
    if not (os.path.isfile(plan) and os.path.isfile(logs)):
        return None
    sys.path.insert(0, os.path.join(SKILL, "scripts"))
    import fill_template as ft
    import validate_plan as vp
    with open(template, encoding="utf-8") as f:
        page = ft.fill(f.read(), vp.load(plan), vp.load(logs), "Demo tracker", ft.load_disclaimer(), DEMO_TODAY)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "index.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)
    return path


# Visible text and labelled attributes, skipping the language switch (it names every language).
PAGE_TEXT = """() => {
  const out = [];
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = w.nextNode())) {
    const p = n.parentElement;
    if (!p || p.closest('script,style,[data-i18n-skip],[hidden]')) continue;
    const t = n.nodeValue.trim();
    if (t) out.push(t);
  }
  document.querySelectorAll('[placeholder],[aria-label],[title],[data-tip]').forEach(e => {
    if (e.closest('[data-i18n-skip]')) return;
    for (const a of ['placeholder', 'aria-label', 'title', 'data-tip']) { const v = e.getAttribute(a); if (v) out.push(v); }
  });
  return out;
}"""
LATIN_OK = {"kg", "lb", "km", "mi", "RPE", "RM", "HR", "AI", "Claude", "min"}


def data_strings(*docs):
    """Every string in the plan and logs, longest first, plus ids written as words."""
    found = set()

    def walk(v):
        if isinstance(v, str):
            found.add(v)
            if re.match(r"^[a-z0-9_]+$", v):
                found.add(v.replace("_", " ").capitalize())
            if ":" in v:
                found.add(v.split(":")[0])
        elif isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
    for d in docs:
        walk(d)
    return sorted((s for s in found if len(s) > 1), key=len, reverse=True)


def leftover_english(texts, data):
    """Texts that still have English words once plan and log text is taken out."""
    bad = []
    for t in texts:
        x = t
        for v in data:
            if v in x:
                x = x.replace(v, " ")
        words = [w for w in re.findall(r"[A-Za-z][A-Za-z'-]+", x) if w not in LATIN_OK]
        if words:
            bad.append(t[:80])
    return bad


def chinese_ui(browser, url, data, out_dir):
    """Open every tab in both Chinese variants. Returns a list of problems."""
    problems = []
    for lang in ("zh-Hant", "zh-Hans"):
        for q in ["", "&today=" + SWEEP_DATES[0], "&today=" + SWEEP_DATES[2]]:
            context = browser.new_context(viewport=PHONE, reduced_motion="reduce")
            context.add_init_script(NO_TOUR)
            page = context.new_page()
            for tab in TABS:
                page.goto(url + "?lang=" + lang + q + "#" + tab, wait_until="load")
                page.wait_for_timeout(300)
                if page.evaluate("() => document.documentElement.lang") != lang:
                    problems.append("%s #%s: html lang is not %s" % (lang, tab, lang))
                for t in sorted(set(leftover_english(page.evaluate(PAGE_TEXT), data))):
                    problems.append("%s%s #%s English left: %r" % (lang, q, tab, t))
                sw = page.evaluate("() => document.documentElement.scrollWidth")
                if sw > PHONE["width"] + 1:
                    problems.append("%s #%s is %d px wide" % (lang, tab, sw))
                if tab == "coach":
                    dis = page.locator('[data-testid="disclaimer"]').inner_text()
                    if ("開始之前" if lang == "zh-Hant" else "开始之前") not in dis:
                        problems.append("%s: Coach tab disclaimer is not in Chinese" % lang)
                if not q:
                    page.screenshot(path=os.path.join(out_dir, "demo-%s-%s.png" % (lang, tab)), full_page=True)
            context.close()
        # Every tour step, both coach-note wordings aside, in this language.
        context = browser.new_context(viewport=PHONE, reduced_motion="reduce")
        page = context.new_page()
        page.goto(url + "?lang=" + lang + "&tour=1#home", wait_until="load")
        page.wait_for_timeout(300)
        for step in tour_walk(page, pick=lambda i: 0):
            for t in sorted(set(leftover_english(page.evaluate(TOUR_TEXT), data))):
                problems.append("%s tour %s English left: %r" % (lang, step, t))
            sw = page.evaluate("() => document.documentElement.scrollWidth")
            if sw > PHONE["width"] + 1:
                problems.append("%s tour %s is %d px wide" % (lang, step, sw))
            if step == "rpe":
                page.screenshot(path=os.path.join(out_dir, "tour-%s-rpe.png" % lang))
        context.close()
    return problems


TOUR_TEXT = """() => {
  const root = document.getElementById('tour');
  if (!root || root.hidden) return [];
  const out = [];
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = w.nextNode())) { const t = n.nodeValue.trim(); if (t) out.push(t); }
  root.querySelectorAll('[aria-label]').forEach(e => out.push(e.getAttribute('aria-label')));
  return out;
}"""


def tour_step(page):
    loc = page.locator('#tour [data-step]')
    return loc.first.get_attribute("data-step") if loc.count() else None


def tour_walk(page, pick):
    """Walk an open tour from its current step to the last one, answering each
    quiz question with pick(question_index). Yields each step name (once per
    quiz question) while that step is on screen."""
    q = 0
    for _ in range(20):
        step = tour_step(page)
        if step is None:
            return
        yield step
        if step == "done":
            return
        if step == "quiz":
            page.locator('[data-testid="tour-option"]').nth(pick(q)).click()
            page.wait_for_timeout(120)
            yield "quiz-feedback"
            q += 1
        page.locator('[data-testid="tour-next"]').click()
        page.wait_for_timeout(150)


def first_run_tour(browser, url):
    """The first-open tour, start to end. Returns a list of problems."""
    problems = []
    context = browser.new_context(viewport=PHONE)
    page = context.new_page()
    page.goto(url, wait_until="load")
    page.wait_for_timeout(700)
    tour = page.locator('[data-testid="tour"]')
    if not tour.is_visible():
        context.close()
        return ["the tour did not open on the first visit"]
    seen, feedback = [], []
    for step in tour_walk(page, pick=lambda i: QUIZ_ANSWERS[i]):
        if step == "quiz-feedback":
            fb = page.locator('[data-testid="tour-feedback"]')
            feedback.append(fb.inner_text() if fb.count() else "")
        elif not seen or seen[-1] != step:
            seen.append(step)
        sw = page.evaluate("() => document.documentElement.scrollWidth")
        if sw > PHONE["width"] + 1:
            problems.append("tour step %s is %d px wide" % (step, sw))
    if seen != TOUR_STEPS:
        problems.append("tour steps were %s" % seen)
    if len(feedback) != 3 or not all(f.startswith("Right.") for f in feedback):
        problems.append("quiz feedback was %r" % feedback)
    if "3 of 3" not in (tour.inner_text() if tour.is_visible() else ""):
        problems.append("the last step does not show the quiz score 3 of 3")
    fin = page.locator('[data-testid="tour-finish"]')
    if fin.count():
        fin.click()
        page.wait_for_timeout(300)
    if tour.is_visible():
        problems.append("Go to Today did not close the tour")
    if not page.evaluate("() => location.hash").startswith("#today"):
        problems.append("Go to Today did not open Today")
    page.reload(wait_until="load")
    page.wait_for_timeout(500)
    if tour.is_visible():
        problems.append("the tour opened again after it was finished")
    help_btn = page.locator('[data-testid="help"]:visible')
    if not help_btn.count():
        problems.append("no visible ? button")
    else:
        help_btn.first.click()
        page.wait_for_timeout(200)
        if tour_step(page) != "welcome":
            problems.append("the ? button did not open the tour at its start")
        page.locator('[data-testid="tour-skip"]').click()
        page.wait_for_timeout(200)
        if tour.is_visible():
            problems.append("Skip tour did not close the tour")
        help_btn.first.click()
        page.wait_for_timeout(200)
        page.keyboard.press("Escape")
        page.wait_for_timeout(200)
        if tour.is_visible():
            problems.append("Escape did not close the tour")
    context.close()
    # A user who skips at once is not asked again either.
    context = browser.new_context(viewport=PHONE)
    page = context.new_page()
    page.goto(url, wait_until="load")
    page.wait_for_timeout(600)
    if page.locator('[data-testid="tour-skip"]').count():
        page.locator('[data-testid="tour-skip"]').click()
        page.wait_for_timeout(200)
        page.reload(wait_until="load")
        page.wait_for_timeout(500)
        if page.locator('[data-testid="tour"]').is_visible():
            problems.append("the tour opened again after Skip")
    else:
        problems.append("no Skip button on the first step")
    context.close()
    return problems


def rpe_trainer_link(browser, url, date):
    """The RPE hint on Today opens the tour at the RPE guide. Returns (ok, detail)."""
    context = browser.new_context(viewport=PHONE)
    context.add_init_script(NO_TOUR)
    page = context.new_page()
    page.goto(url + "?today=" + date + "#today", wait_until="load")
    page.wait_for_timeout(500)
    link = page.locator('[data-testid="rpe-trainer"]')
    if not link.count():
        context.close()
        return True, "no RPE hint on this page (knows_rpe is not false), skipped"
    link.first.click()
    page.wait_for_timeout(200)
    step = tour_step(page)
    context.close()
    return step == "rpe", "" if step == "rpe" else "opened at %r" % step


def sweep(browser, url, label, errors):
    """Open every tab at each sweep date (and with no date). Returns a list of problems."""
    problems = []
    for q in [""] + ["?today=" + d for d in SWEEP_DATES]:
        context = browser.new_context(viewport=PHONE)
        context.add_init_script(NO_TOUR)
        page = context.new_page()
        before = len(errors)
        page.on("pageerror", lambda e: errors.append("%s%s: page error %s" % (label, q, e)))
        page.on("console", lambda m: m.type == "error" and not m.text.startswith("Failed to load resource")
                and errors.append("%s%s: console %s" % (label, q, m.text)))
        for tab in TABS:
            page.goto(url + q + "#" + tab, wait_until="load")
            page.wait_for_timeout(250)
            n = page.evaluate("() => (document.getElementById('app') || {innerText: ''}).innerText.trim().length")
            if n < 20:
                problems.append("%s%s #%s is blank" % (label, q, tab))
        problems.extend(errors[before:])
        context.close()
    return problems


def run_checks(page_path, date, out_dir, chromium_path=None):
    from playwright.sync_api import sync_playwright

    results, errors = [], []
    os.makedirs(out_dir, exist_ok=True)
    httpd = serve(os.path.dirname(os.path.abspath(page_path)))
    url = "http://127.0.0.1:%d/%s" % (httpd.server_address[1], os.path.basename(page_path))
    when = datetime.fromisoformat(date + "T09:00:00")

    def watch(page, label):
        def on_console(m):
            # Failed loads are reported with their URL by on_response instead.
            if m.type == "error" and not m.text.startswith("Failed to load resource"):
                errors.append("%s: console %s" % (label, m.text))

        def on_response(resp):
            if resp.status >= 400 and not resp.url.endswith("/favicon.ico"):
                errors.append("%s: %d for %s" % (label, resp.status, resp.url))

        page.on("console", on_console)
        page.on("response", on_response)
        page.on("pageerror", lambda e: errors.append("%s: page error %s" % (label, e)))

    def open_page(browser, label, **ctx):
        context = browser.new_context(**ctx)
        context.add_init_script(NO_TOUR)
        page = context.new_page()
        watch(page, label)
        page.clock.install(time=when)
        page.goto(url, wait_until="load")
        page.wait_for_timeout(600)
        return context, page

    with sync_playwright() as p:
        launch = {"executable_path": chromium_path} if chromium_path else {}
        browser = p.chromium.launch(**launch)
        try:
            # 1 to 4: load, log a set, reload, finish. One context so storage persists.
            ctx, page = open_page(browser, "main", viewport=PHONE)
            results.append(result("loads_clean", not errors, "; ".join(errors[:3])))
            page.screenshot(path=os.path.join(out_dir, "home-light.png"), full_page=True)
            goto_today(page)
            page.screenshot(path=os.path.join(out_dir, "today-light.png"), full_page=True)
            missing = [HOOKS[k] for k in HOOKS if first(page, k) is None]
            results.append(result("hooks_present", not missing, "missing data-testid: " + ", ".join(missing) if missing else ""))

            w, r, rpe, done = (first(page, k) for k in ("weight", "reps", "rpe", "done"))
            logged = False
            if w and r and done:
                w.fill("50")
                r.fill("8")
                if rpe is not None:
                    try:
                        if rpe.evaluate("e => e.tagName") == "SELECT":
                            rpe.select_option("7")
                        else:
                            rpe.fill("7")
                    except Exception:
                        pass
                done.click()
                page.wait_for_timeout(300)
                logged = True
            results.append(result("log_a_set", logged, "" if logged else "could not find set inputs (see Tracker hooks)"))

            kept = False
            if logged:
                page.reload(wait_until="load")
                page.wait_for_timeout(600)
                goto_today(page)
                w2, r2 = first(page, "weight"), first(page, "reps")
                kept = bool(w2 and r2) and w2.input_value() == "50" and r2.input_value() == "8"
            results.append(result("refresh_keeps_set", kept, "" if kept else "set not found after reload"))

            stamped = False
            fin = first(page, "finish")
            if fin is not None:
                fin.click()
                page.wait_for_timeout(600)
                hits = page.evaluate(FIND_FINISHED)
                stamped = bool(hits)
            results.append(result("finish_stamps_log", stamped,
                                  "" if stamped else ("no Finish button" if fin is None else "no stored log with finished_at")))
            ctx.close()

            # 5: dark mode against light mode.
            ctx, page = open_page(browser, "light", viewport=PHONE, color_scheme="light")
            light = page.evaluate(BACKGROUND_LUMA)
            ctx.close()
            ctx, page = open_page(browser, "dark", viewport=PHONE, color_scheme="dark")
            dark = page.evaluate(BACKGROUND_LUMA)
            goto_today(page)
            page.screenshot(path=os.path.join(out_dir, "today-dark.png"), full_page=True)
            ctx.close()
            ok = dark["luma"] < 0.35 and light["luma"] > 0.6
            results.append(result("dark_mode", ok, "light %s, dark %s" % (light["color"], dark["color"])))

            # 6: phone width.
            ctx, page = open_page(browser, "phone", viewport=PHONE)
            sw = page.evaluate("() => document.documentElement.scrollWidth")
            goto_today(page)
            sw = max(sw, page.evaluate("() => document.documentElement.scrollWidth"))
            ctx.close()
            results.append(result("phone_width", sw <= PHONE["width"] + 1, "page is %d px wide" % sw))

            # 7: reduced motion.
            ctx, page = open_page(browser, "reduced", viewport=PHONE, reduced_motion="reduce")
            moving = page.evaluate(MOVING)
            ctx.close()
            results.append(result("reduced_motion", not moving, "; ".join(moving[:5])))

            # 8 and 9: every tab at dates before, inside and after the plan, on the template and the demo.
            sweep_errors = []
            problems = sweep(browser, url, "template", sweep_errors)
            demo = build_demo(page_path, os.path.join(out_dir, "demo"))
            demo_ok, demo_detail = True, "no demo fixtures, skipped"
            if demo:
                dhttpd = serve(os.path.dirname(demo))
                try:
                    durl = "http://127.0.0.1:%d/index.html" % dhttpd.server_address[1]
                    problems += sweep(browser, durl, "demo", sweep_errors)
                    context = browser.new_context(viewport=PHONE)
                    context.add_init_script(NO_TOUR)
                    page = context.new_page()
                    page.goto(durl + "#progress", wait_until="load")
                    page.wait_for_timeout(400)
                    charts = page.locator("svg[data-chart]").count()
                    page.goto(durl + "#home", wait_until="load")
                    page.wait_for_timeout(300)
                    head = page.locator(".brand p").first.inner_text() if page.locator(".brand p").count() else ""
                    page.screenshot(path=os.path.join(out_dir, "demo-home.png"), full_page=True)
                    context.close()
                    demo_ok = charts >= 3 and "3 May" in head
                    demo_detail = "" if demo_ok else "progress charts: %d, home says %r" % (charts, head)
                    with open(os.path.join(FIXTURES, "plan.demo.json"), encoding="utf-8") as f:
                        dplan = json.load(f)
                    with open(os.path.join(FIXTURES, "logs.demo.json"), encoding="utf-8") as f:
                        dlogs = json.load(f)
                    zh_problems = chinese_ui(browser, durl, data_strings(dplan, dlogs), out_dir)
                finally:
                    dhttpd.shutdown()
                    dhttpd.server_close()
            results.append(result("every_tab_any_date", not problems, "; ".join(problems[:5])))
            tour_problems = first_run_tour(browser, url)
            results.append(result("first_run_tour", not tour_problems, "; ".join(tour_problems[:5])))
            ok, detail = rpe_trainer_link(browser, url, date)
            results.append(result("rpe_trainer_link", ok, detail))
            results.append(result("demo_opens_on_its_date", demo_ok, demo_detail))
            if demo:
                results.append(result("chinese_ui", not zh_problems, "; ".join(zh_problems[:5])))

            results.append(result("no_errors_overall", not errors, "; ".join(errors[:5])))
        finally:
            browser.close()
            httpd.shutdown()
            httpd.server_close()
    return results


def main(argv=None):
    ap = argparse.ArgumentParser(description="Headless browser checks for the tracker page.")
    ap.add_argument("--page", default=DEFAULT_PAGE, help="tracker HTML file")
    ap.add_argument("--date", default=DEFAULT_DATE, help="date the browser clock is set to")
    ap.add_argument("--out", default=os.path.join(HERE, "runs", "tracker"), help="screenshot folder")
    ap.add_argument("--require", action="store_true", help="fail if the page does not exist")
    ap.add_argument("--json", action="store_true", help="print a JSON report")
    args = ap.parse_args(argv)

    if not os.path.isfile(args.page):
        msg = "tracker page not found at %s" % args.page
        if args.require:
            print(msg, file=sys.stderr)
            return 1
        print(json.dumps({"skipped": msg}) if args.json else "skipped: " + msg)
        return 0
    try:
        import playwright  # noqa: F401
    except ImportError:
        print("tracker checks need Playwright: pip install playwright && python3 -m playwright install chromium",
              file=sys.stderr)
        return 2

    results = run_checks(args.page, args.date, args.out, os.environ.get("CHROMIUM_PATH"))
    if args.json:
        print(json.dumps({"results": results}, indent=2))
    else:
        for r in results:
            print("%s %s%s" % ("PASS" if r["ok"] else "FAIL", r["check"], "  (%s)" % r["detail"] if r["detail"] else ""))
    return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
