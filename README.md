# AI gym builder

English | [繁體中文](README.zh-Hant.md) | [简体中文](README.zh-Hans.md)

A Claude skill that turns Claude into your personal gym coach and gives you a live tracker page on your phone to use at the gym.

Once you start the skill in a chat, Claude asks you questions and walks you through setup: your goal, your schedule, your gym and any old injuries. Then it writes you a 4 to 8 week strength plan and builds your tracker page. This takes about 20 to 30 minutes, and you can answer most questions with a tap.

After that, everything happens on your live tracker page. It is an artifact in Claude, which means a web page that Claude builds and keeps in your account, and you can open it on your phone. At the gym, check what's on today and log each set as you go, and your progress charts fill in as you log. If something feels off, leave a note on that day or lift, like "left knee felt tight" or "this felt easy". The coach reads the same page at each check-in, so it sees every set and note you logged. Then it adjusts the plan and replies right there on the page.

New to lifting? The first time you open the page, a short tour shows you around and teaches you how to rate how hard a set felt (this is called RPE).

**You train and log. The coach reads it and adjusts.**

<p align="center">
  <img src="docs/screenshots/home.png" width="190" alt="Home screen: today's session with the week's sessions in a row, logged days, and back squat progress toward the goal">
  <img src="docs/screenshots/today.png" width="190" alt="Today screen: morning check for bodyweight and the left shoulder, then bench press with last time's sets">
  <img src="docs/screenshots/progress-dark.png" width="190" alt="Progress screen in dark mode: best squat, sessions done, bodyweight trend and the estimated one-rep max chart with the goal line">
  <img src="docs/screenshots/coach.png" width="190" alt="Coach screen: the goal, the next test, the check-in time and a dated list of every plan change with its reason">
</p>

<p align="center">
  <img src="docs/screenshots/tour-log.png" width="190" alt="First-time tour, step Log a set: a sample set row with weight 60, reps 8, RPE 8 and a green tick, and how to log it">
  <img src="docs/screenshots/tour-rpe.png" width="190" alt="RPE trainer in the tour: a table from RPE 10, no reps left, down to 5 to 6, four or more left, with 7 and 8 marked as the usual target">
</p>

<p align="center"><sub>The screenshots show Riley, a made-up user, 11 weeks into training. The last two show the first-time tour and its RPE trainer.</sub></p>

<p align="center"><b><a href="https://tomninjacheng.github.io/ai-gym-builder/demo/">Try the live demo</a></b><br><sub>Riley's tracker in your browser, nothing to install. The link works once GitHub Pages is switched on for this repo. Anything you log there stays in your own browser.</sub></p>

> **Safety first.** This is an AI tool, not a doctor, physio or certified trainer. It is for adults only, and it gives no nutrition advice. Read the [disclaimer](DISCLAIMER.md) before you start.

---

## Contents

- [Set it up in 5 steps](#set-it-up-in-5-steps)
- [What you get](#what-you-get)
- [What you need](#what-you-need)
- [How setup works](#how-setup-works)
- [Other ways to install](#other-ways-to-install)
- [Watches and health apps](#watches-and-health-apps)
- [Safety rules the coach always follows](#safety-rules-the-coach-always-follows)
- [Questions](#questions)
- [What is in this repo](#what-is-in-this-repo)
- [For developers: run the checks](#for-developers-run-the-checks)
- [Contributing and licence](#contributing-and-licence)

## Set it up in 5 steps

You don't need to write any code. The coach only works in **Claude**, because it needs to build you a live page that saves your data, and other AI assistants can't do that yet.

You need a Claude account. The free plan covers everything except scheduled check-ins, which need a paid plan.

1. **Download the coach.** Click this link: [ai-gym-builder.zip](https://github.com/tomninjacheng/ai-gym-builder/releases/latest/download/ai-gym-builder.zip). Your browser downloads one file. Leave it zipped.
2. **Switch on files.** Open [claude.ai](https://claude.ai), click your name or picture, then **Settings**, then **Capabilities**. Turn on **Code execution and file creation** (on some screens it is called **Create and edit files**).
3. **Add the coach to Claude.** In the sidebar click **Plugins**, then **Add**, then **Upload plugin**, and pick the zip from step 1. If you see **Customize** instead of **Plugins**, click **Customize**, then **Skills**, then **+**, then **Upload a skill**.
4. **Start.** Open a new chat and type: **Set up my gym coach.**
5. **Answer the questions.** Tap an answer or type your own. If you're not sure about something, just say "skip". At the end, Claude gives you your tracker page. Open it on your phone and follow the short tour.

If the menus look different, Anthropic's help article [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude) has the latest steps (checked December 2026).

## What you get

1. **A live tracker page for your phone.** This is what you use every day:
   - **Home:** today's session, your week and how you're progressing, all on one screen.
   - **Today:** your session, with boxes for the weight, reps and how hard each set felt (RPE), plus a notes box for your coach.
   - **History:** every day you logged, with the coach's reply under each one.
   - **Progress:** charts for your main lifts, bodyweight and weekly sets.
   - **Coach:** your goal, your next test, and a dated list of every change to your plan, each with a one-line reason.
   - **A first-time tour** and a one-minute **RPE trainer** with a quick quiz. Tap the **?** button to see them again any time.
2. **A training plan.** A 4 to 8 week block built around your goal, experience, schedule, gym and any injuries. Lifts that could aggravate an old injury are left out, and on days it feels sore you get a safer swap.
3. **A coach that checks in.** At a time you pick (say 7:30 the morning after each training day), the coach reads your logs and notes, adjusts the weights using clear rules, and writes its reply on your page. If anything sounds like pain or an injury, it messages you before it changes anything.

## What you need

- **A Claude account.** The free plan works. Automatic check-ins need a paid plan. See the table below.
- **A gym, or some equipment at home.** The coach plans around what you have.
- **Optional: a watch or health app** (Garmin, Apple Watch and others). You don't need one. Logging by hand works fine.

| Claude app | Tracker you get | Coach replies on the page | Automatic check-ins |
|---|---|---|---|
| Claude app (web, desktop, phone) | Full live tracker page with saved data | Yes | Yes, with scheduled tasks on a paid plan |
| Claude Code or Claude Desktop | Tracker page or an HTML file | Yes, when the check-in can reach the file | Yes, with scheduled tasks |
| Any Claude app on the Free plan | Full live tracker page with saved data | The coach replies in chat when you paste your summary | A calendar reminder, then you paste a summary from the page |

Plans, prices and features change often, so the skill checks what your Claude app and plan can actually do before it promises anything. Full details are in [`references/platforms.md`](skill/ai-gym-builder/references/platforms.md).

## How setup works

1. **Disclaimer.** You read a short disclaimer and type "I agree". The coach asks nothing personal until you do.
2. **Safety check.** A few yes or no health questions. If you're under 18, or you say yes to a warning sign like chest pain, the coach stops and tells you who to see instead.
3. **About you.** Up to 19 quick questions, one at a time. You can tap an answer or type your own. They cover your goal, experience, schedule, gym, injuries and units (kg or lb, km or miles). Short on time? Say "use defaults" and you only answer four.
4. **Your watch or health app.** If Claude can read it, the coach looks at your last few weeks. If not, you log by hand.
5. **Your plan.** The coach shows you week 1 and an outline of the whole block in chat. Change anything you like before it builds the tracker.
6. **Your tracker page.** The coach builds your page. Open it, take the short tour (or skip it), and log one test set to make sure saving works.
7. **Check-ins.** You tell the coach your city and pick a time. The coach schedules a check-in and runs it once as a test. It only tells you "your coach reviews this at 07:30" once that test has worked.
8. **Hand-off card.** A short summary of where your tracker is, when the coach checks in, what to do if something hurts, and how to change the plan.

From then on, you train and log, and the check-ins keep your plan moving. Every 4 to 8 weeks the coach suggests your next block, and nothing changes until you approve it.

## Other ways to install

### If the download link does not work

The link in step 1 only works once a release is published. If it doesn't work, make the zip yourself:

1. On this GitHub page click the green **Code** button, then **Download ZIP**, and unzip it.
2. Inside, find the folder `skill/ai-gym-builder`. Compress just that folder (Mac: right-click, then **Compress**. Windows: right-click, then **Send to**, then **Compressed (zipped) folder**). Keep the name `ai-gym-builder`, or the upload fails.
3. Upload that zip in step 3 above.

### Claude Code

```bash
git clone https://github.com/tomninjacheng/ai-gym-builder.git
mkdir -p ~/.claude/skills
cp -r ai-gym-builder/skill/ai-gym-builder ~/.claude/skills/
```

Start Claude Code and type `/ai-gym-builder`, or just ask for a gym coach. See [Claude Code skills](https://code.claude.com/docs/en/skills) for more.

### Claude Code, as a plugin

This repo is also a plugin marketplace. In Claude Code (version 2.1.275 or later), type:

```
/plugin install ai-gym-builder --marketplace tomninjacheng/ai-gym-builder
```

Or from your shell:

```bash
claude plugin marketplace add tomninjacheng/ai-gym-builder
claude plugin install ai-gym-builder@tomninjacheng-plugins
```

As a plugin, the skill runs as `/ai-gym-builder:ai-gym-builder`. To get a newer version later, run `claude plugin update ai-gym-builder@tomninjacheng-plugins`.

## Watches and health apps

The coach tries these in order and tells you which one it picked:

1. A connector Claude already offers (for example its built-in health link).
2. A connector made by the community. This is for advanced users only, and the coach warns you first because a third party runs it.
3. A file you export from your watch app.
4. A screenshot of your watch app.
5. Logging by hand. The tracker works fully this way.

The coach never asks for your watch or account password. Details for each device are in [`references/devices.md`](skill/ai-gym-builder/references/devices.md).

## Safety rules the coach always follows

- It shows the disclaimer and waits for "I agree" before asking anything personal.
- Adults only. It stops for anyone under 18, anyone pregnant, and anyone who answers yes on the health screen, until they have clearance.
- It never diagnoses or treats an injury, and it never tells you to train through pain. If your log mentions pain or a stop sign, the coach messages you before it changes anything.
- It never takes a lift off your "avoid" list unless you tell it a doctor or physio has cleared it.
- Weights go up in small fixed steps, and a script checks them before any plan is saved.
- No nutrition advice of any kind.
- It never asks for your full name, date of birth, address, email, phone number or passwords.

The full disclaimer is in [DISCLAIMER.md](DISCLAIMER.md).

## Questions

**Who can see my data?**
Only you and Anthropic, the company behind Claude. Your plan and logs stay in your own Claude account and files. This project has no server, and its authors never see your data.

**Does it cost anything?**
The skill is free. Some Claude features, like scheduled check-ins, need a paid plan. If something isn't available on your plan, the coach tells you and offers another way.

**Will it tell me what to eat?**
No. Version 1 doesn't give nutrition advice. For that, talk to a registered dietitian.

**Can I use pounds and miles?**
Yes. You pick kg or lb, and km or miles, during setup.

**Which languages?**
English, Traditional Chinese and Simplified Chinese. Talk to the coach in Chinese and it replies in Chinese, and the tracker has a language switch on the Coach tab. English is the original. A test fails whenever a Chinese translation falls behind its English file, so they stay in sync. See [`skill/ai-gym-builder/i18n/README.md`](skill/ai-gym-builder/i18n/README.md).

**I am a complete beginner. Is this for me?**
Yes. The coach explains each term the first time it comes up and starts you on a simple plan. The tour includes a one-minute RPE trainer that teaches you how to rate how hard a set felt.

**Something went wrong. Where do I report it?**
Open an issue on this repo and pick the form that fits: a bug, a safety concern about the coaching, or a request for a new watch or app. Please don't paste your real health details or logs. Describe the problem in general terms instead. For security or privacy problems, use private reporting rather than a public issue. See [SECURITY.md](SECURITY.md).

## What is in this repo

```
ai-gym-builder/
├── README.md               you are here
├── DISCLAIMER.md           what the coach is and is not
├── CONTRIBUTING.md         how to help
├── LICENSE                 MIT
├── .claude-plugin/         marketplace.json, so Claude Code can install the plugin from this repo
├── *.zh-Hant.md, *.zh-Hans.md  README and DISCLAIMER in Traditional and Simplified Chinese
├── CHANGELOG.md            what changed in each version
├── SECURITY.md             how to report a security or privacy problem
├── docs/demo/              the live demo page (made-up user Riley), built by tools/build_demo.py
├── docs/screenshots/       pictures for this page, taken from the demo
├── skill/ai-gym-builder/   the skill itself
│   ├── .claude-plugin/     plugin.json (the plugin's name, version and description) and icon.png
│   ├── README.md           short plugin description for the plugin directory
│   ├── SKILL.md            the coach's main instructions
│   ├── references/         detailed guides the coach reads when it needs them
│   ├── assets/             tracker template, example plan, check-in and Garmin sync prompts
│   ├── i18n/               Chinese translations (zh-Hant, zh-Hans), glossary and source hashes
│   ├── scripts/            plan checker and tracker builder (Python)
│   └── evals/              test users, graders and checks
├── tools/                  builders for the skill zip and the demo page, and the translation checker i18n.py
├── tests/                  unit tests
└── .github/                automatic checks, issue forms and the pull request checklist
```

## For developers: run the checks

You need Python 3.10 or newer. The basic checks need no extra packages.

```bash
# Unit tests
python3 -m unittest discover -s tests -v

# Check the example plan against the rules
python3 skill/ai-gym-builder/scripts/validate_plan.py skill/ai-gym-builder/assets/tracker/plan.example.json

# Check that every Chinese translation is up to date with its English source
python3 tools/i18n.py check

# Build a tracker page from the example plan and open it in your browser
python3 skill/ai-gym-builder/scripts/fill_template.py \
  skill/ai-gym-builder/assets/tracker/plan.example.json \
  --logs skill/ai-gym-builder/evals/fixtures/logs.two-weeks.reviewed.json \
  --out /tmp/riley.html
```

Open `/tmp/riley.html?today=2027-01-18` to see the example plan on a training day. The `today` setting pins the date, so there is always a session to show. Add `--lang zh-Hant` or `--lang zh-Hans` for a Chinese page, or open it with `?lang=zh-Hant`.

When an English file changes, `tests/test_i18n.py` fails until its Chinese translations are updated and stamped. The workflow is in [`skill/ai-gym-builder/i18n/README.md`](skill/ai-gym-builder/i18n/README.md).

The live demo and the screenshots use 11 weeks of Riley's made-up data:

```bash
# Rebuild docs/demo/index.html after changing the tracker, the disclaimer or the demo data
python3 tools/build_demo.py

# Retake the screenshots from the demo (needs Playwright, see the script)
python3 docs/screenshots/capture.py
```

`tests/test_demo.py` fails if the demo page is out of date.

To make the skill zip for a GitHub release (the file the download link in step 1 points to), run `python3 tools/build_zip.py`. It writes `dist/ai-gym-builder.zip`.

To publish the demo, go to the repo's **Settings**, then **Pages**, choose **Deploy from a branch**, and pick the `main` branch with the `/docs` folder.

The full test setup (11 test users, an AI judge, browser checks and a privacy scan) is described in [`skill/ai-gym-builder/evals/README.md`](skill/ai-gym-builder/evals/README.md).

## Contributing and licence

Help is welcome, especially from coaches, physios, and people who use Claude on different apps and plans. Start with [CONTRIBUTING.md](CONTRIBUTING.md).

Released under the [MIT licence](LICENSE).
