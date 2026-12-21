# Changelog

All notable changes to this project are listed here. Dates are in the format YYYY-MM-DD.

## [Unreleased]

## [1.1.0] - 2026-12-21

The skill becomes a Claude plugin, and setup reads more clearly.

### Added

- The skill folder is now a Claude plugin. `skill/ai-gym-builder/.claude-plugin/plugin.json` holds its name, version and description, and a short `README.md` in the same folder says what the plugin stores and runs. `.claude-plugin/marketplace.json` at the repo root lets Claude Code install it with `/plugin install ai-gym-builder --marketplace tomninjacheng/ai-gym-builder`. Raise `version` in `plugin.json` with every release.

### Changed

- The evals moved from `skill/ai-gym-builder/evals/` to `evals/` at the repo root, so the plugin folder holds only what users need. The tests, the GitHub workflow, the demo builder and the docs use the new path. The evals themselves are unchanged.
- The README leads with the live tracker page: log sets, see progress and talk to the coach through notes it answers on the page. Setup is now five numbered steps for Claude, written for people new to AI tools, with a direct download link for the skill zip.
- Onboarding asks one question per message with options to tap (Claude's option buttons where available, a short numbered list elsewhere). No more "Batch 1, 2, 3" labels shown to the user. The safety screen uses Yes / No / Not sure options.
- The tracker has a first-open tour (skippable, reopened from the **?** button) showing how to log a set, read progress and message the coach, plus a one-minute RPE trainer with examples and a three-question quiz.
- The time zone question moves from the plan review (Step 5) to check-in setup (Step 7), where the time is agreed, so the plan review asks one question again. Step 5 fills `checkins` with starting values that Step 7 confirms. Onboarding gives the real question count (up to 19, not about 15), and the wording in `SKILL.md`, `onboarding.md` and `scheduling.md` is tightened. Chinese copies updated to match.

### Removed

- Gemini support. It did not work well with the tracker page. The `gemini_scheduled_actions` check-in platform is no longer accepted by `validate_plan.py`.
- ChatGPT and all other chat AI support. The project is now Claude only, because the coach builds a live tracker page and other assistants cannot. Removed: the ChatGPT setup in the README, `PORTABLE.md` and its Chinese copies, `docs/other-ais.md`, `tools/build_portable.py`, the Google Sheet template and `sheet_to_logs.py`, and the `chatgpt_tasks` check-in platform. The ChatGPT and generic chat AI test personas are replaced by one for the Claude Free plan, so there are now 11. `tools/build_zip.py` builds the skill zip for releases.

## [1.0.0] - 2026-12-15

The first public release.

### The skill

- A coach that sets you up in a 20 to 30 minute chat: disclaimer and "I agree" first, a health safety screen, about 15 questions in small batches, then a 4 to 8 week training plan built around your goal, schedule, gym and injuries.
- Safety rules that always apply: adults only, stops and points you to a doctor for warning signs or pregnancy, never diagnoses or treats an injury, never tells you to train through pain, keeps lifts on your "avoid" list until a doctor or physio clears them, and gives no nutrition advice.
- Weight changes follow fixed small steps, checked by `validate_plan.py` before any plan is saved.
- Scheduled check-ins that read your logs, adjust the plan by clear rules and message you first if anything looks like pain. Each check-in is test-run once before the coach promises it.
- Watches and health apps: built-in connectors first, then community connectors (with a warning), export files, screenshots, or logging by hand. Includes a read-only Garmin preset and a safe helper to add a connector.
- Works on Claude (app, Desktop and Code), ChatGPT, Gemini and other chat AIs. `PORTABLE.md` is a one-file version for assistants that cannot load a skill folder, and a Google Sheet template covers trackers without a web page.

### The tracker

- One self-contained page for your phone: a home screen plus Today, History, Progress and Coach tabs.
- Log weight, reps and how hard each set felt, with a morning check for bodyweight and any sore spot.
- Progress charts for estimated one-rep max, bodyweight trend, weekly hard sets, sessions done and cardio.
- Light and dark mode, phone width and reduced motion all supported. Saves to your Claude account where available, otherwise to your own browser.

### Demo and docs

- A live demo with 11 weeks of made-up data for Riley, a fictional user, in `docs/demo/`. Rebuild it with `python3 tools/build_demo.py`. It is served by GitHub Pages once Pages is switched on.
- README screenshots taken from the demo.
- README, disclaimer, contributing guide and setup guides for other AIs.

### Checks and security

- Unit tests, a plan validator, 12 simulated test users, an AI judge, a check-in replay and headless browser checks on the tracker.
- A privacy scan that looks for personal data and, new in this release, for API keys, tokens and private keys from Anthropic, OpenAI, AWS, GitHub, Google, Slack and Tailscale, JWTs, bearer tokens and long random values assigned to secret-like names. CI runs it on every push and pull request, over the files and the full git history.
- `SECURITY.md` with private vulnerability reporting, issue forms for bugs, safety concerns and new devices, and a pull request checklist with a "no personal data or secrets" box.

[1.0.0]: https://github.com/tomninjacheng/ai-gym-builder/releases/tag/v1.0.0
