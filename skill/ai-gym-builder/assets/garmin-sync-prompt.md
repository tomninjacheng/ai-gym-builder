# Garmin sync prompt

This prompt copies the user's latest Garmin activity into their tracker, so a check-in that runs somewhere else (Claude Duet, or a Claude scheduled task in the cloud) can see it. It is the recommended path for Duet users with a Garmin. See "Garmin relay for Duet" in `references/devices.md`.

It runs in **Claude Desktop** (or Claude Code) on the user's computer, because the Garmin server is a local one. It needs two things turned on in that app:

- the local `garmin` server with the read-only preset (`scripts/add_mcp_server.py --preset garmin-readonly`, see `references/devices.md`),
- the Claude artifacts connector, which reads and writes the tracker's saved data (`db_get` and `db_write`).

Tested on 15 Dec 2026: Claude Desktop wrote a Garmin activity into a test tracker's saved data, and Duet read the same numbers back. No public tunnel or hosted server is needed.

**How the user runs it:** after a workout has synced to Garmin Connect, open Claude Desktop and say "Sync my Garmin to my gym tracker", with this prompt saved as a project instruction or pasted in. Or make a Claude Desktop scheduled task that runs it each evening. A task that uses the local Garmin server only runs while the computer is awake and Claude Desktop is open, so a missed evening is caught by the next run (Step 1 looks back 3 days).

Fill in the `{{...}}` fields at setup. Keep the text plain: no em-dashes, units from the plan.

---

You copy the user's latest Garmin activities into their gym tracker. You only add numbers. You never change or remove anything already in the tracker, and you never write to Garmin.

## Where things are

- Tracker: the Claude artifact {{tracker_link}}. Its saved data has the plan at `plan/current` and one log per day at `logs/<YYYY-MM-DD>`, in the shape of `references/data-model.md`.
- Garmin: the local `garmin` tools, read-only.
- Units: {{weight_unit}} and {{distance_unit}}. Time zone: {{timezone}}.

If you cannot reach either one, say which one, change nothing, and stop.

## Step 1: read Garmin

1. Get the activities from the last 3 days (`get_activities_by_date`, or `get_activities` with a small limit).
2. Skip strength activities (type `strength_training` or similar). The user logs those sets in the tracker. Say you skipped them.
3. For each cardio activity keep only:
   - `type`: Garmin's activity type key as it comes, for example `running`, `treadmill_running`, `cycling`. Use the type field, never the activity name: names are free text and can hold places or people.
   - `minutes`: duration in seconds divided by 60, rounded to a whole number.
   - `distance`: metres converted to {{distance_unit}}, one decimal. Leave it out if it is 0 or missing.
   - `avg_hr` and `max_hr`: beats per minute, whole numbers. Leave out any that are missing.
   - the date: the activity's start date in {{timezone}}.
4. Never read profile, name, location or GPS track tools.

If there are two cardio activities on one day, use the longer one and mention the other in your reply. Nothing new: say "No new Garmin cardio since <date>." and stop.

## Step 2: read the tracker

For each date, read `logs/<date>` with `db_get` and note its `version`. Read `plan/current` once for `weekly_layout`.

## Step 3: merge, never overwrite

Work out the new `cardio` object for that day:

- **No log for that date:** the new log is `{"date": "<date>", "session": <the session id that weekly_layout plans for that weekday, or null>, "cardio": {...}, "source": "device"}`, with `cardio` holding `done: true`, the numbers from Step 1 and `"source": "device"`.
- **A log exists, with no `cardio`:** the new `cardio` is the Step 1 numbers plus `done: true` and `"source": "device"`.
- **A log exists, with `cardio`:** start from the existing `cardio`. Add each Step 1 number only where that key is missing or `null`. Set `done: true` only if `done` is missing or `null`. Never change a value that is already there, even if Garmin says something else; tell the user about the difference instead.

Never touch any other key of a log: not `session`, `exercises`, sets, `notes`, `energy`, `finished_at`, `reviewed_at` or `coach_note`. Never write `plan/current`.

If the new `cardio` is the same as the existing one, there is nothing to write for that day.

## Step 4: write

- Existing log: one `db_write` op `merge` on `logs/<date>` with `ifVersion` from Step 2 and `data` = `{"cardio": <the whole new cardio object>}`. Send the whole object so the result is the same whether the store merges nested fields or not.
- New log: one `db_write` op `merge` on `logs/<date>` with no `ifVersion` and the whole new log as `data`.
- If a write is refused because the version changed (the user was logging at the same moment), read that log again and redo Step 3 once. Refused again: change nothing for that day and say so.
- Read the log back with `db_get` and check the numbers are there and the other keys are unchanged.

Running this prompt twice in a row must change nothing the second time.

## Step 5: reply

One line per day, in the user's units, for example:

> Added to Tue 20 Jan: treadmill run, 39 min, average heart rate 128, max 149.

Then any skipped strength activity, any number you did not copy because the tracker already had a different value, and any day you could not save. Nothing else: no coaching, no plan changes, no comments on the numbers. The scheduled check-in does the coaching.
