# Onboarding

Up to 19 short questions on five topics: goal, body and history, injuries, schedule and gym, devices. Ask **one question per message**, with options the user can tap or pick by number, and only add a follow-up when an answer calls for it.

## Rules while asking

- **One question at a time.** Each message asks one question. Never send a list of questions. A follow-up is its own message too.
- **Tap options.** Every question below lists its options. If you have a tool that shows the user tappable choices (in Claude, the question tool that shows options as buttons), use it for every question: one question per card, 2 to 4 short options, with the user free to type their own answer. Where the tool allows several picks, use that for days of the week and devices. Without such a tool, put the options on their own lines as a short numbered list and end with "Or type your own answer." A reply of just "2" picks option 2.
- **Open questions get example options too.** For "why does this matter" or "what happened", offer two or three common answers plus "type your own".
- **Always a way out.** Add "Skip" as the last option when the tool has room, or say "or skip" in the text. Skip means use the default.
- **No section labels.** The topic names in this file are for you. Never show the user "Batch 1", "Round 2 of 5", "Topic 3" or a question number. A short plain hint is fine: "Now a few about your week."
- **Reflect back once per topic.** After the last question of a topic, give a one-line summary ("Got it: muscle gain, no date, you want to look fitter for a wedding.") and fix anything they correct.
- **Defaults, never blocks.** Every question has a default. "Skip", "not sure" or no answer means use the default and say so in the summary.
- **No identifiers.** Never ask for full name, date of birth, address, email, phone or any password. Offer the nickname question only once and accept "no".
- **Units once.** Ask with the body questions, save in `profile.units`, and use those units in every later message, plan and screen.
- **Plain words.** Explain any term the first time: RPE, 1RM, deload, split.
- **No nutrition.** If they bring up diet, say this coach does not cover nutrition and move on. Do not ask about food.

Open with one line on what happens next:

> Now some quick questions about you, one at a time. Most need just a tap. After that I'll draft a plan you can change before anything is built. If you'd rather skip them, pick "Use defaults" and I'll ask only four things.

With a tap tool, make that first message a question: "Ready?" with the options "Let's go" and "Use defaults".

## Shortcut: use all defaults

If the user says "use defaults", "just make a plan", or asks for no questions, skip the topics below. Ask just these four, still one at a time with options: units (kg or lb), age range, any injuries or movements that hurt (None / Yes, I'll describe it), and which days they can train.

Use every default from "When the user skips everything" below for the rest. An injury answer still goes through `injuries.md` (ask 10 to 12 for it). If they skip these too, use the defaults and ask them to tell the coach if anything hurts. List the defaults you used in one short list and say any of them can be changed later.

## Topic 1: Goal

| # | Question and options | Default | Goes to |
|---|---|---|---|
| 1 | What's your main goal? Options: Build muscle / Get stronger / Lose fat / Get fitter overall (or type a lift target, like "bench 100 kg") | `muscle` | `goal.type` (`muscle`, `strength`, `fat_loss`, `fitness`, `lift_target`), and `goal.detail` in their words |
| 2 | Is there a number and a date? Options: No date / A lift by a date / An event | none | `goal.target` if it is a lift (`exercise`, `value`, `by`). An event date sets the block end |
| 3 | Why does this matter to you? Options: Feel healthier / Look better / Sport or event (or type your own) | none | `goal.why`. Used in check-ins when motivation dips |
| 4 | What should I call you? Options: No name, thanks (or type a nickname) | none | `profile.nickname` |

Follow-up: if the goal is fat loss, add: "I'll build the training side. This coach doesn't give food or diet advice, so for that a registered dietitian is the right person." Then continue. Fat loss plans keep the lifting heavy and add cardio; see `programming.md`.

If the target is far from realistic (for example a beginner wanting to double a lift in 6 weeks), say so kindly, suggest a nearer target for this block, and keep the long-term goal in `goal.detail`.

## Topic 2: Body and history

| # | Question and options | Default | Goes to |
|---|---|---|---|
| 5 | Your age range? Options: 18-24 / 25-34 / 35-44 / 45 or over (then 45-54 / 55-64 / 65+) | ask again once (already 18+ from the screen); if still skipped, use `35-44` | `profile.age_range` |
| 6 | Weights in kg or lb? Options: kg and km / lb and miles | ask again once, then `kg` and `km` | `profile.units` |
| 7 | How long have you been lifting regularly? Options: Never / Under a year / 1 to 3 years / More than 3 | `none` | `profile.training_age` (`none`, `under_1`, `1_to_3`, `3_plus`) |
| 8 | Any recent working weights you know, like "squat 80 kg for 5"? Bodyweight too, if you'd like to track it. Options: I don't know them (or type them) | none | Starting weights (see `programming.md`). Bodyweight goes in the first log, not the plan |

Follow-up for 7: if they had a long break, ask "When did you last train regularly?" More than 6 months off counts as one level lower for volume, but starting weights can use their old numbers minus about 20%.

Follow-up for 8: if they give a weight for a number of reps, keep it as is. Do not convert it to a max in front of them unless they ask.

## Topic 3: Injuries and health

Run these through `injuries.md`, which turns answers into the avoid list, swaps, stop signs and the daily check.

| # | Question and options | Default | Goes to |
|---|---|---|---|
| 9 | Any injuries, past or current? Options: None / Yes (then: where, and roughly what happened) | none (empty list) | `injuries[].area`, `label`, `history` |
| 10 | Which movements hurt or feel risky now? Options: None right now (or type them) | none | `injuries[].avoid` and `swaps` |
| 11 | Has a doctor or physio told you to avoid anything? Options: No / Yes (type what) | none | `injuries[].professional_advice`, and those lifts go on `avoid` |
| 12 | How does it feel these days? Options: Fully healed / Fine if I'm careful / Still painful | `managing` | `injuries[].status` (`healed`, `managing`, `active`) |

Ask 10 to 12 once per injury. If they list more than two injuries, take them one at a time.

If the user says it is still painful (`active`) and has not seen anyone about it, suggest they see a physio, say you will build around it in the meantime, and keep everything that loads that area light and pain-free. Do not pause setup for this unless it is a red flag from `safety-screen.md`.

## Topic 4: Schedule and gym

| # | Question and options | Default | Goes to |
|---|---|---|---|
| 13 | Which days can you lift? Options: pick days, Mon to Sun (or "It changes") | 3 days: Mon, Wed, Fri | `weekly_layout`, split choice |
| 14 | How long can a session be? Options: 45 min / 60 min / 75 min / 90 min | 60 minutes | Number of exercises and sets per session |
| 15 | Where do you train? Options: Full gym / Home gym / Hotel gym / Dumbbells only (then ask what is missing, if anything) | `commercial`, nothing missing | `profile.gym` (`type`, `missing`) |
| 16 | Any other sport or running in your week? Options: None / Running / Other sport (then which days) | none | `profile.other_training` and layout (keep hard leg days away from hard runs) |

Follow-up for 13: if they say "it changes every week", plan for the smallest number of days they can reliably do, and tell them extra days can be cardio.

Follow-up for 14: under 40 minutes means fewer exercises, not rushed rest. Say so.

Follow-up for 15 (optional, one line): "Do you know how much the dumbbells go up by, like 1, 2 or 2.5 kg, and do the machines have small add-on weights?" Default: 2.5 kg (5 lb) dumbbell jumps and one full pin on machines, fixed after session 1. Goes to each exercise's `step` (see "Step sizes" in `programming.md`).

## Topic 5: Devices and habits

| # | Question and options | Default | Goes to |
|---|---|---|---|
| 17 | Do you wear a watch or ring? Options: Apple Watch / Garmin / Other / None. Then: iPhone or Android? | none | `profile.devices`, then `devices.md` picks `data_path` |
| 18 | How much do you sleep on a normal night? Options: Under 6 h / 6 to 7 h / 7 to 8 h / Over 8 h | not asked again | Context only, not stored in the plan. Short sleep means start with fewer sets |
| 19 | Do you know RPE, a 1 to 10 score for how hard a set felt? Options: Yes / A bit / No | `false` | `profile.knows_rpe` (`true` only for "Yes"). If false, the tracker shows the RPE guide |

If they don't know RPE, teach it in two lines now, and say the tracker has a one-minute RPE trainer under its help button:

> RPE is how hard a set felt, out of 10. RPE 8 means you could have done about 2 more good reps. RPE 10 means not one more. Most of your sets will aim for 7 to 8.

## After the last topic

Give a full summary in five lines (one per topic) and ask "Anything to fix before I draft your plan?" with the options "Looks good" and "Change something". Then go to Step 4 (device and data) in `SKILL.md`.

## Labels the tracker and plan always use

Set these up from the start, because they are the most common logging mix-ups:

- **Dumbbells are per dumbbell.** "24 kg" means one 24 kg dumbbell in each hand, not 48 kg total.
- **Machines and cables use the stack number** shown on the pin, whatever it means in real weight.
- **Barbells are the total**, bar included.
- **Bodyweight lifts log added weight** (0 if none).

Say this once when you show the plan, in one short list.

## When the user skips everything

If the user skips most questions, still build a plan. Use every default: muscle goal, 35-44, `kg` and `km` (after asking units once more), `none` training age, no injuries, 3 full-body days (Mon, Wed, Fri), 60 minutes, commercial gym, no devices, RPE guide on. Tell them which defaults you used in one short list and that they can change any of them by telling the coach.

The two things that never default: the "I agree" and the safety screen.
