#!/usr/bin/env python3
"""Retake the README screenshots of the tracker from the live demo page.

All data in the screenshots belongs to Riley, a made-up user. Never take
screenshots from a real person's tracker.

Run from the repo root:

    python3 tools/build_demo.py
    python3 docs/screenshots/capture.py

It opens docs/demo/index.html (or the page you pass) with ?today=2027-05-03,
the Monday after the demo's last log, so the screens always show the same day.

Needs: pip install playwright && python3 -m playwright install chromium
Set CHROMIUM_PATH to use a Chromium or Chrome that is already installed.
"""

import functools
import http.server
import os
import socketserver
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
TODAY = "2027-05-03"
DEFAULT_PAGE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "docs", "demo", "index.html")

# (file name, screen, colour scheme). Screens are opened with ?tour=0, so the
# first-open tour does not cover them. TOUR_SHOTS open the tour at a step.
SHOTS = [
    ("home.png", "home", "light"),
    ("today.png", "today", "light"),
    ("history.png", "history", "light"),
    ("progress.png", "progress", "light"),
    ("progress-dark.png", "progress", "dark"),
    ("coach.png", "coach", "light"),
]
# (file name, number of Next taps from the first step, colour scheme)
TOUR_SHOTS = [
    ("tour-log.png", 1, "light"),
    ("tour-rpe.png", 4, "light"),
]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    if len(sys.argv) > 2:
        sys.exit("usage: capture.py [PATH/TO/filled-tracker.html]")
    page_path = os.path.abspath(sys.argv[1] if len(sys.argv) == 2 else DEFAULT_PAGE)
    from playwright.sync_api import sync_playwright

    handler = functools.partial(QuietHandler, directory=os.path.dirname(page_path))
    server = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d/%s?today=%s" % (server.server_address[1],
                                                os.path.basename(page_path), TODAY)

    errors = []
    with sync_playwright() as p:
        launch = {"executable_path": os.environ["CHROMIUM_PATH"]} if os.environ.get("CHROMIUM_PATH") else {}
        browser = p.chromium.launch(**launch)
        for name, screen, scheme in SHOTS:
            ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                      color_scheme=scheme, reduced_motion="reduce")
            page = ctx.new_page()
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(base + "&tour=0#" + screen)
            page.wait_for_timeout(500)
            page.screenshot(path=os.path.join(HERE, name))
            print("saved", name)
            ctx.close()
        for name, taps, scheme in TOUR_SHOTS:
            ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                      color_scheme=scheme, reduced_motion="reduce")
            page = ctx.new_page()
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(base + "&tour=1#home")
            page.wait_for_timeout(500)
            for _ in range(taps):
                page.locator('[data-testid="tour-next"]').click()
                page.wait_for_timeout(150)
            page.screenshot(path=os.path.join(HERE, name))
            print("saved", name)
            ctx.close()
        browser.close()
    server.shutdown()
    if errors:
        sys.exit("page errors: %s" % errors)


if __name__ == "__main__":
    main()
