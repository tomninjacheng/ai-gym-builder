# Contributing

Thanks for wanting to help. This is a small project and every fix counts, from a typo to a new chart on the tracker.

If you have never contributed to an open source project before, that is fine. The steps below walk you through it.

## Ways to help

- **Report a problem.** Open an issue. Say which Claude app you used (web, desktop, phone or Claude Code), what you expected, and what happened instead.
- **Improve the coaching.** Coaches, physios and experienced lifters: if a rule in [`programming.md`](skill/ai-gym-builder/references/programming.md) or [`injuries.md`](skill/ai-gym-builder/references/injuries.md) looks wrong or unsafe, tell us why, with a source if you have one.
- **Test on another Claude app or plan.** Try the setup on the phone app, Desktop, Code or the Free plan and tell us what broke.
- **Fix the tracker or the scripts.** See "Run the checks" below.
- **Translate.** A Chinese version is planned. Please open an issue before you start any translation so work is not done twice.

## Rules for every change

These keep the coach safe and the repo free of personal data. Pull requests that break them cannot be merged.

1. **No real people's data and no secrets.** Never add a real name, email, date of birth, health detail, or logs from a real person, including your own. Never add an API key, token, password or private key. If you find one, report it privately as described in [SECURITY.md](SECURITY.md). All sample data uses Riley, a made-up user. If you need a new example, make up a new person and say so in the file.
2. **Safety rules only get stricter.** Do not loosen a stop rule, the step limits, the avoid lists or the disclaimer flow without an issue and a clear reason first.
3. **No nutrition advice.** No calories, protein targets, macros, meal plans, diets or supplements, anywhere.
4. **Plain language.** Short sentences and everyday gym words. Explain a term the first time it appears (RPE, deload, 1RM). Do not use the long dash (em dash). Use a comma, a colon or a new sentence instead.
5. **Units are the user's choice.** Never hard-code kg or lb. Read them from `profile.units`.
6. **One shape for data.** The plan and log format is defined in [`data-model.md`](skill/ai-gym-builder/references/data-model.md). If you change it, update the validator, the example plan and the tests in the same pull request.
7. **Keep copies in step.** The disclaimer lives in both [`references/disclaimer.md`](skill/ai-gym-builder/references/disclaimer.md) and [DISCLAIMER.md](DISCLAIMER.md). The Chinese copies live in [`i18n/`](skill/ai-gym-builder/i18n/). If you change the coaching rules, check whether these need the same change.
8. **Be honest about limits.** If a feature only works on some plans or in some countries, say so. Check facts about AI products against the official help pages and add the date you checked.

## Your first pull request, step by step

1. **Fork** this repo (the **Fork** button at the top right of the GitHub page). You get your own copy.
2. **Clone** your copy to your computer:
   ```bash
   git clone https://github.com/YOUR-NAME/ai-gym-builder.git
   cd ai-gym-builder
   ```
3. **Make a branch** for your change:
   ```bash
   git checkout -b fix-squat-cue
   ```
4. **Make your change**, then run the checks (next section).
5. **Commit and push:**
   ```bash
   git add .
   git commit -m "Clearer squat cue in programming.md"
   git push origin fix-squat-cue
   ```
6. **Open a pull request** on GitHub. Say what you changed and why, and paste the result of the checks.

Small pull requests are easier to review. One fix per pull request is ideal.

## Run the checks

You need Python 3.10 or newer. The basic checks use only the standard library.

```bash
# Unit tests
python3 -m unittest discover -s tests -v

# Every shipped plan must pass the validator
python3 skill/ai-gym-builder/scripts/validate_plan.py skill/ai-gym-builder/assets/tracker/plan.example.json
python3 skill/ai-gym-builder/scripts/validate_plan.py skill/ai-gym-builder/evals/fixtures/plan.block-start.json \
  --logs skill/ai-gym-builder/evals/fixtures/logs.two-weeks.raw.json

# No personal data, API keys or tokens in the repo (add --history to scan every past commit)
python3 skill/ai-gym-builder/evals/privacy_scan.py

# Generated files are up to date
python3 tools/build_demo.py --check
```

If you change the tracker template, the disclaimer or the demo data, rebuild the live demo with `python3 tools/build_demo.py` and commit `docs/demo/index.html` with your change.

The same checks run automatically on every pull request (see [`.github/workflows/evals.yml`](.github/workflows/evals.yml)).

### Tracker checks in a real browser

If you change the tracker page (`skill/ai-gym-builder/assets/tracker/index.html`), also run the browser checks:

```bash
pip install playwright
python3 -m playwright install chromium
python3 skill/ai-gym-builder/evals/tracker_checks.py
```

They check that the page loads with no errors, a set can be logged and survives a refresh, and that dark mode, phone width and reduced motion all work.

### Live checks with an AI

The full evals run 12 made-up users through the skill with a real AI and score the results. They call the Claude API, so they cost money and are only run by hand. See [`evals/README.md`](skill/ai-gym-builder/evals/README.md).

## Screenshots

The pictures in the README come from Riley's example plan. If you change how the tracker looks, retake them:

```bash
pip install playwright
python3 -m playwright install chromium
python3 skill/ai-gym-builder/scripts/fill_template.py \
  skill/ai-gym-builder/assets/tracker/plan.example.json \
  --logs skill/ai-gym-builder/evals/fixtures/logs.two-weeks.reviewed.json \
  --out /tmp/riley.html
python3 docs/screenshots/capture.py /tmp/riley.html
```

Never take screenshots from a real person's tracker, including your own.

## Reporting a safety problem

If the coach gave advice that could hurt someone (for example, it kept going after a chest pain answer, or added a lift from an avoid list), open an issue with **Safety** in the title. Describe what happened in general words. Please do not paste your own health details.

## Licence

By contributing, you agree that your work is released under the project's [MIT licence](LICENSE).
