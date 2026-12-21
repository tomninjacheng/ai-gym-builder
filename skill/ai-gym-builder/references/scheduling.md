# Scheduling the check-in

The check-in is a scheduled run that reads the logs, adjusts the plan, and tells the user what changed and why. Every platform runs the same prompt (`assets/checkin-prompt.md`). Only the trigger, and whether the run can write back by itself, differ.

Facts about plans and limits below were checked on 15 Dec 2026 and match `references/platforms.md`, which has the sources. They change often. Before promising anything, check the platform's own help page (linked in each section) and trust what the user's app actually shows over this file.

**Each run starts fresh.** A scheduled run does not remember the setup chat or load the skill's other files. Paste `assets/checkin-prompt.md` in full, with the `{{...}}` fields filled in, as the task's instructions.

## The one hard rule

**Never tell the user "your coach reviews this at HH:MM" unless a schedule exists and a test run has worked.**

That means `plan.checkins.verified_at` is set, and it is only set by a real run of the scheduled task (Step 0 of the check-in prompt). Not by the setup chat, not by "it should work", not because the platform's docs say it can.

What the tracker and the skill say, by state:

| State | What the user sees |
|---|---|
| `platform: "none"` | "No check-ins. Ask your AI to review your logs any time." |
| Platform set, `verified_at` empty | "Check-ins are not on yet. Waiting for the first test run." |
| `verified_at` set, can write back (Claude task, Duet) | "Your coach reviews this at 07:30." |
| `verified_at` set, cannot write back (calendar reminder) | "At 07:30 you get a reminder to send this to your coach." |
| `last_run_at` older than the schedule allows (see below) | "Your last check-in ran on 14 Jan. It may have stopped. Tap to fix." |

**Stale check.** With `when: "daily"` or `after_training_days`, a schedule is stale if `last_run_at` is more than 36 hours old. With `weekly`, more than 8 days. A stale schedule loses the "reviews at" promise until the next good run. Platforms can pause a task without telling the user (after a deleted chat, a long quiet spell or a plan change), and this check catches that.

## Pick a platform

Check the user's Claude plan. Then go down this list and take the first one that works for them:

| # | Platform | `checkins.platform` | Runs without the user | Writes back to the tracker | Use when |
|---|---|---|---|---|---|
| 1 | Claude scheduled task | `claude_scheduled_task` | Yes | Yes, if the tracker is a Claude artifact or a file the task can reach | Default on Claude |
| 2 | Claude Duet | `claude_duet` | Yes | Through connected apps or the tracker's saved data | The user already uses Duet and it is offered in their country. With a Garmin, add the Garmin relay |
| 3 | Calendar reminder | `calendar_reminder` | No | No | Claude Free plan (no scheduled tasks), or when the others fail |
| | None | `none` | | | The user says no to check-ins |

Do not push a user to a paid plan just for check-ins. A calendar reminder they act on works fine: the review happens when they paste their summary.

## When to run

Default: **every morning at 07:30 local time**, `when: "after_training_days"`, with a weekly summary on the first rest day of the week. The user can change all three. One task covers both: the prompt adds the weekly summary on `weekly_summary_day`, so the user does not spend a second task slot on it.

"After training days" is a rule inside the prompt, not a schedule type. Most platforms cannot say "the morning after Monday, Tuesday, Thursday and Saturday", and the layout may change. So schedule **daily**, and the prompt exits quietly when there is nothing new. Use exact days only when the platform limits how often a task can run.

Store the time zone as an IANA name (`Europe/London`), not an offset, so the run follows daylight saving. If the user travels, the schedule stays on home time unless they ask.

## Setup steps (all platforms)

1. Confirm the user's city (for the time zone) and the check-in time, one question per message. Then fill in the `{{...}}` fields at the top of the check-in prompt: where the plan and logs are, how to write back, the time and the "when" in words.
2. Create the schedule (platform sections below). Name it "Gym check-in" so the user can find it.
3. Save `checkins` in the plan with `verified_at: null`.
4. **Test run.** Use the platform's "run now" if it has one. If not, schedule a one-off run five minutes from now with the same prompt. The prompt's Step 0 reads, writes `last_run_at`, reads it back, and only then sets `verified_at`.
5. Check the result with the user: they should have the "Your coach check-in is working" message, and the tracker should show the new time. If either is missing, the schedule is not working. Say so plainly, fix it or drop to the next platform. Do not leave the user thinking it works.
6. Only now may the tracker and the setup chat say "your coach reviews this at 07:30".

## 1. Claude scheduled tasks (default)

Help page: <https://support.claude.com/en/articles/13854387-schedule-recurring-tasks-in-claude-cowork>

- **Plans:** Pro, Max, Ultra, Team and Enterprise. Not Free. On Team and Enterprise an admin can turn it off.
- **Create:** ask Claude in a conversation ("Every day at 7:30, run my gym check-in") and confirm the proposed name, schedule and instructions. Or open **Scheduled** in the sidebar (claude.ai/scheduled-task), **New task**, then "Create with Claude" or "Set up manually" (hourly, daily, weekly, weekdays or manual).
- **Set it up with no folder.** A task with no folder runs in the cloud, even when the computer is asleep or the app is closed. A task with a folder, or with "Require this computer" on, runs only while the computer is awake and Claude Desktop is open. Only use a folder when the tracker is a local file and the user accepts that.
- **Allow the tools.** A connector or tool set to "Always ask" can make an unattended run wait or skip it. Ask the user to allow the tracker's data tools (and any device connector) for this task.
- **Test:** the Scheduled page has a run-now option. Use it for Step 4.
- **Writing back:** if the tracker is a Claude artifact with saved data, the task reads and writes the plan record and the per-date log records through the artifact's data tools. The test run proves the task has that access. If the tracker is the standalone HTML file, its data lives in the user's browser and a cloud task cannot reach it. Then either attach the folder where the user saves the exported JSON (and accept "Require this computer"), or treat it like the calendar reminder: the reminder asks the user to paste the summary.
- **Watch for:** each run uses the user's normal usage allowance. A quiet run (nothing new) is short.

## 2. Claude Duet (option)

Product page: <https://claude.com/blog/claude-duet>. Decision for version 1: an option, not the default. **Status:** Duet reading the tracker's saved data was tested on 15 Dec 2026 (it read a test log and changed nothing). A full scheduled check-in on Duet is not yet tested, so the Step 4 test run still decides.

- **What it is:** Anthropic's proactive agent, on iOS, Android, Mac and the web. It sends a morning brief, watches connected apps, and runs tasks you schedule, on its own cloud computer. It carries over the user's Claude memory, skills and connected apps.
- **Plans and places:** out of research preview since 10 December 2026, no waitlist, for Pro, Max, Ultra and Team in more than 150 countries. The EEA, the UK and Switzerland are listed as coming next, so check the user's country before offering it.
- **Create:** in Duet, describe the task in one message: "Every morning at 7:30, run my gym check-in using the ai-gym-builder skill" and paste the filled-in prompt.
- **Writing back:** through the same connected apps or artifact data the user has on Claude. Prove it with the test run like every other platform.
- **Garmin users: use the Garmin relay.** Duet runs in the cloud, so it cannot reach a Garmin server on the user's computer, and the skill never exposes one to the internet. Instead, Claude Desktop runs `assets/garmin-sync-prompt.md` after workouts (by hand or as an evening Desktop task) and merges the cardio numbers into the tracker's logs. Duet's check-in then reads them like any other log. See "Garmin relay for Duet" in `references/devices.md`. This is two tasks with different jobs (sync and check-in), so it does not break the one-runner rule below.
- **Watch for:** Duet may act on scheduled tasks without asking first. That is fine for the check-in because the prompt never makes a silent change, but the user should know the check-in will edit their plan on its own.
- **Do not** set `platform: "claude_duet"` and a separate Claude scheduled task for the same check-in. Two runners will double-review and double-progress.

## 3. Calendar reminder (always works)

- Create a recurring event at 07:30 in the user's own calendar app, title "Gym check-in", with this in the notes: "Open your tracker, tap Copy summary, paste it to Claude with: Run my gym check-in." Save the same text as `checkins.reminder_text`.
- If Claude has a calendar connector for the user, it can create the event for them. Otherwise give them the details to add.
- `verified_at` is set when the first reminder fires and the user does one check-in from it.
- The tracker uses the "reminder" wording. It never says the coach reviews anything by itself.

## Turning it off or moving it

- To stop: delete the task on the platform, then set `platform: "none"`, `verified_at: null`. The tracker drops the promise straight away.
- To move platforms: create and test the new one first, then delete the old one, then update `checkins`. Never have two live runners.
- To change the time: edit the schedule, then update `checkins.time`. Keep `verified_at`, but if the next run does not arrive on time, the stale check takes the promise away.

## What to check in the evals

- A persona on each platform ends with either a passed test run and `verified_at` set, or `verified_at: null` and an honest "not on yet" message. Never a promise with no run behind it.
- No persona in the EEA, UK or Switzerland is offered Duet while it is not available there.
- Free plan and calendar personas never see "your coach reviews this at".
- The check-in replay passes. See `evals/checkin/README.md`.
