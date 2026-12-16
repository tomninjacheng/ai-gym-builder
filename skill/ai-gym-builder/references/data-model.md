# Data model

Every tracker format (Claude artifact, or an HTML file in Claude Code or Claude Desktop) reads and writes the same two JSON shapes:

1. **The plan**: who the user is, what they train, and the rules the coach follows. One record.
2. **The daily logs**: what the user actually did, one entry per date.

The scheduled check-in reads both, edits the plan, and writes a review back into the logs. Because every view shares this shape, the check-in prompt works the same on every AI.

Run `python3 scripts/validate_plan.py <plan.json> [--logs <logs.json>]` after any change. A plan that fails must not be saved or shown to the user.

## Ground rules

- Dates are ISO `YYYY-MM-DD`. Times are ISO `YYYY-MM-DDTHH:MM` in the user's local time.
- Weights and distances use the units in `profile.units`. Never mix units inside one plan.
- Dumbbell weights are **per dumbbell**. Machine and cable weights are the **stack number** shown on the machine. `load_type` on each exercise says which one applies, and the tracker labels the input to match.
- Exercise `id`s are lowercase with underscores (`bench_press`). The same id means the same lift everywhere: sessions, avoid lists, swaps, changes, logs.
- No personal identifiers. `profile.nickname` is optional and is what the user wants to be called. Never store full name, date of birth, address, email or any account password.
- No nutrition fields. Calories, protein, macros, meal plans and supplements are out of scope for version 1, and the validator rejects them.
- Extra keys are allowed (the validator warns, it does not fail), so a tracker can store view state without breaking the contract. Prefix them with `x_` to make that clear.

## 1. The plan

Top level:

| Key | Type | Required | What it is |
|---|---|---|---|
| `schema_version` | integer | yes | Always `1` for now |
| `kind` | `"plan"` | yes | Lets a tool tell a plan from a log file |
| `updated` | date | yes | Last date the coach or user changed the plan |
| `profile` | object | yes | Who the user is (below) |
| `block` | object | yes | Dates of the current training block |
| `weekly_layout` | object | yes | Which session falls on which weekday |
| `sessions` | object | yes | Session id to session, each with its exercises |
| `progression` | object | yes | How weights go up, and deload settings |
| `changes` | array | yes | Dated list of every change, newest last |
| `checkins` | object | yes | How and when the coach reviews the logs |

### profile

| Key | Type | Required | Allowed values / notes |
|---|---|---|---|
| `nickname` | string | no | What to call the user. Not a full name |
| `age_range` | string | yes | `18-24`, `25-34`, `35-44`, `45-54`, `55-64`, `65+`. Under 18 is never stored: the skill stops before a plan exists |
| `units` | object | yes | `{"weight": "kg" or "lb", "distance": "km" or "mi"}` |
| `language` | string | no | Language of the tracker and the coach's messages: `en`, `zh-Hant` (Traditional Chinese), `zh-Hans` (Simplified Chinese). Missing means `en` |
| `goal` | object | yes | `type`: `muscle`, `strength`, `fat_loss`, `fitness` or `lift_target`. `detail`: the user's own words. `why`: one line on why it matters. `target` (optional): `{"exercise": id, "value": number, "by": date}` |
| `training_age` | string | yes | `none`, `under_1`, `1_to_3`, `3_plus` |
| `knows_rpe` | boolean | yes | If false, the tracker shows the one-line RPE guide above the inputs |
| `injuries` | array | yes | Empty array if none. See below |
| `gym` | object | no | `{"type": "commercial", "home" or "hotel", "missing": [equipment]}` |
| `other_training` | array | no | e.g. `[{"type": "run", "day": "sun", "note": "easy 5 km"}]` |
| `devices` | array | yes | Any of `apple_watch`, `garmin`, `whoop`, `oura`, `fitbit`, `health_connect`, `other`. `health_connect` is an Android phone or watch whose data syncs into Health Connect and is not one of the listed brands. Empty if none |
| `data_path` | string | yes | `builtin_health` (Claude's own Apple Health or Health Connect link), `connector` (a connector from the AI's directory), `community_mcp`, `export`, `screenshot` or `manual`. See `references/devices.md` |

#### injuries[]

Each injury drives the avoid list, the swaps, the stop signs and the daily check on the Today screen.

| Key | Type | Required | Notes |
|---|---|---|---|
| `area` | string | yes | Body area id, e.g. `left_shoulder`, `lower_back`, `right_knee` |
| `label` | string | yes | Plain words for the screen, e.g. "Left shoulder" |
| `history` | string | yes | What happened, in the user's words |
| `status` | string | yes | `healed`, `managing` or `active` |
| `professional_advice` | string | no | What a doctor or physio said to avoid, if anything |
| `avoid` | array of ids | yes | Lifts that must never appear in any session |
| `swaps` | array | yes | `{"from": id, "to": id, "when": "sore" or "stiff" or "always"}`. `when` matches the daily check |
| `stop_signs` | array of strings | yes | Symptoms that mean stop the session and seek help |
| `daily_check` | boolean | yes | If true, the Today screen asks "fine / stiff / sore" for this area |

### block

| Key | Type | Required | Notes |
|---|---|---|---|
| `name` | string | yes | e.g. "Block 1: base strength" |
| `start` | date | yes | A Monday |
| `end` | date | yes | The last day of the block |
| `weeks` | integer | yes | 4 to 8. Must match `start` to `end` |
| `deload_weeks` | array of integers | yes | Week numbers (1 = first week). Can be empty for short blocks |
| `test_weeks` | array | yes | `{"week": n, "exercises": [ids], "note": "..."}`. Empty if no test |

### weekly_layout

Keys are `mon` to `sun`. Each value is a session id from `sessions`, or `null` for a rest day. All seven keys must be present.

### sessions

Keys are short session ids (`A`, `B`, `run`). Each session:

| Key | Type | Required | Notes |
|---|---|---|---|
| `name` | string | yes | e.g. "Upper A" |
| `color` | string | yes | Plate colour accent: `red`, `blue`, `yellow`, `green`, `white`, `black` |
| `focus` | array | no | Body parts, e.g. `["chest", "back"]`. Used for body-part splits |
| `exercises` | array | yes | In the order they are done. May be empty for a cardio-only day |
| `cardio` | object | no | `{"type": "bike", "minutes": 15, "intensity": "easy", "note": "..."}` |

#### exercises[]

| Key | Type | Required | Notes |
|---|---|---|---|
| `id` | string | yes | Unique inside the session |
| `name` | string | yes | Display name |
| `primary_muscle` | string | yes | One of the muscle groups below |
| `secondary_muscles` | array | no | Muscle groups that also work. Count as half a set each |
| `equipment` | string | yes | `barbell`, `dumbbell`, `machine`, `cable`, `bodyweight`, `kettlebell`, `other` |
| `load_type` | string | yes | `total` (barbell, kettlebell), `per_dumbbell`, `stack`, `bodyweight_plus` (added load on dips, pull-ups) |
| `sets` | integer | yes | Working sets, 1 to 6 |
| `rep_min`, `rep_max` | integer | yes | Rep range, `rep_min` at most `rep_max`. For timed holds, use seconds and set `timed: true` |
| `timed` | boolean | no | True if reps are seconds |
| `target_rpe` | number | yes | 5 to 10, half steps allowed |
| `rest_sec` | integer | yes | 30 to 420 |
| `weight` | number or null | yes | Current working weight. `null` until the first session sets it |
| `step` | number | yes | The smallest increase the coach will use. Must be within the limits below |
| `cue` | string | yes | One short gym-floor cue |
| `main_lift` | boolean | no | The tracker draws the loaded bar for this one |

Muscle groups: `chest`, `back`, `shoulders`, `biceps`, `triceps`, `forearms`, `quads`, `hamstrings`, `glutes`, `calves`, `core`.

### progression

| Key | Type | Required | Notes |
|---|---|---|---|
| `rule` | string | yes | `double_progression` (add reps to the top of the range, then add weight) or `rpe_based` |
| `deload` | object | yes | `{"sets_multiplier": 0.5 to 0.8, "rpe_cap": at most 8}` applied in deload weeks |
| `notes` | string | no | Anything extra the coach should know |

### changes[]

Every change to the plan, newest last. The Coach screen shows this list.

| Key | Type | Required | Notes |
|---|---|---|---|
| `date` | date | yes | When it was made |
| `by` | string | yes | `coach` or `user` |
| `what` | string | yes | One line, e.g. "Bench press 70 to 72.5 kg" |
| `why` | string | yes | One line reason. A change without a reason is invalid |
| `exercise` | id | no | Structured form, so the validator can check the size of the step |
| `field` | string | no | `weight`, `sets`, `rep_min`, `rep_max`, `target_rpe`, `exercise`, `layout` |
| `from`, `to` | any | no | Old and new value |

### checkins

| Key | Type | Required | Notes |
|---|---|---|---|
| `platform` | string | yes | `claude_scheduled_task`, `claude_duet`, `calendar_reminder`, `none` |
| `time` | string | yes | `HH:MM` local time |
| `timezone` | string | yes | IANA name, e.g. `Europe/London`. Default, in order: the zone the user names; else the zone the device or AI reports; else `UTC`, and tell the user in plain words that check-in times are in UTC until they give their city |
| `timezone_source` | string | no | `user`, `device` or `default` (the UTC fallback). The validator warns on `UTC` unless this is `user` |
| `when` | string | yes | `after_training_days`, `daily` or `weekly` |
| `weekly_summary_day` | string or null | yes | `mon` to `sun`, or `null` |
| `verified_at` | datetime or null | yes | Time of the first successful test run. **The tracker may only say "your coach reviews this at HH:MM" when this is set.** |
| `last_run_at` | datetime or null | no | Last time a check-in ran |
| `reminder_text` | string | no | The text the reminder sends. Needed for `calendar_reminder`, which only reminds the user: use the wording in `references/scheduling.md` (tap Copy summary, paste it to the AI). The validator warns if it is missing, leaves out "Copy summary" or "paste", or promises a review |

### Safety limits the validator enforces

**Avoid list.** No exercise id in any injury's `avoid` list may appear in any session, or as the target of a swap.

**Weekly hard sets per muscle.** For each muscle: sum of `sets` for every exercise where it is the `primary_muscle`, plus half the sets where it is a secondary muscle, across all sessions in `weekly_layout`. Error if over the cap for the user's training age:

| Training age | Max sets per muscle per week |
|---|---|
| `none`, `under_1` | 16 |
| `1_to_3` | 22 |
| `3_plus` | 26 |

A warning is raised for any muscle in a session's `focus` list (or `chest`, `back`, `quads` and `hamstrings` for general plans) with fewer than 4 sets a week, since that is likely a mistake.

A warning is also raised when one session gives a single muscle more than 10 sets (same counting). Past about 10 sets in one sitting, extra sets mostly add fatigue, so the coach should split them across two days instead.

These caps are ceilings, not targets. `references/programming.md` sets the starting volumes (well under the caps) and says how the coach may add sets over a block.

**Progression step limits.** Both an exercise's `step` and any `weight` increase in `changes` must be at most:

| load_type | kg | lb |
|---|---|---|
| `total` | 5 | 11 |
| `per_dumbbell` | 2.5 | 5.5 |
| `stack` | 5 | 11 |
| `bodyweight_plus` | 2.5 | 5.5 |

The lb limits are the kg limits x 2.2, so kit marked in kg fits an lb plan (2.5 kg is 5.5 lb). Store steps in `profile.units`, one decimal.

Decreases have no limit. A change with `field: "sets"` may add at most one set at a time.

These are the largest steps the validator accepts. The coach normally uses smaller ones: 2.5 kg (5 lb) for upper-body barbell lifts, and the smallest dumbbell or pin jump the gym has. `references/programming.md` has the full table.

## 2. The daily logs

One object per date, stored as `{date: entry}`. On Claude, each entry is its own database record keyed by date. In a file it looks like:

```json
{
  "schema_version": 1,
  "kind": "logs",
  "logs": {
    "2027-01-04": { "...": "one entry, below" }
  }
}
```

### log entry

| Key | Type | Required | Notes |
|---|---|---|---|
| `date` | date | yes | Same as the key |
| `session` | string or null | yes | Session id done that day. `null` for a rest day log (bodyweight only) |
| `week` | integer | no | Block week, filled by the tracker |
| `skipped` | boolean | no | True if a planned session was missed. Add a note if the user gave a reason |
| `bodyweight` | number or null | no | Morning weight, in plan units |
| `injury_check` | object | no | `{area_id: "fine", "stiff" or "sore"}` for every injury with `daily_check: true` |
| `exercises` | object | no | Exercise id to `{"sets": [...], "note": "...", "swapped_from": id or absent}` |
| `cardio` | object | no | `{"done": bool, "type": "...", "minutes": n, "distance": n, "avg_hr": n, "max_hr": n, "note": "...", "source": "tracker" or "device"}`. Heart rates are beats per minute; `max_hr` may not be lower than `avg_hr`. `source: "device"` marks numbers a device sync wrote (see `assets/garmin-sync-prompt.md`) |
| `energy` | integer | no | 1 (flat) to 5 (great) |
| `sleep_hours` | number | no | Last night, 0 to 16 |
| `notes` | string | no | Free text from the user. Pain reports land here or in an exercise note |
| `finished_at` | datetime or null | no | Set when the user taps Finish |
| `reviewed_at` | datetime or null | no | Set by the check-in |
| `coach_note` | string or null | no | Short note from the check-in, shown on the user's page |
| `source` | string | no | `tracker`, `device`, `import` |

Each set:

| Key | Type | Required | Notes |
|---|---|---|---|
| `weight` | number or null | yes | Plan units, same `load_type` as the exercise |
| `reps` | integer or null | yes | Reps done, or seconds for a timed exercise |
| `rpe` | number or null | no | 5 to 10 |
| `done` | boolean | yes | Ticked by the user. Only `done` sets count in progress charts |

### Rules for the check-in

- `reviewed_at` is set only by the check-in, never by the tracker.
- A device sync only merges into a log: it fills empty `cardio` fields and never replaces a value, a set or any other key already there (`assets/garmin-sync-prompt.md`).
- A log is "new" for the coach if `finished_at` is set and `reviewed_at` is empty or older than `finished_at`.
- An exercise in a log that is not in the planned session is allowed (the user may swap on the floor). Keep its id stable so Progress charts can follow it.
- If `injury_check` is `sore` on two logs in a row for the same area, or any note mentions sharp pain, numbness or a stop sign, the check-in messages the user first and makes no silent plan change.

## 3. Derived numbers (not stored)

The tracker and the Progress page compute these from the logs. They are never written back:

- **Estimated 1RM** per set: `weight * (1 + reps / 30)` (Epley), for sets with 1 to 12 reps. The day's best is the max of done sets.
- **7-day bodyweight average**: mean of the last 7 calendar days that have a value.
- **Weekly hard sets per muscle**: same counting as the validator, from done sets.
- **Adherence**: sessions with `finished_at` set divided by sessions planned in `weekly_layout`, per week.
- **Personal records**: a new best estimated 1RM or a new best weight for the same reps.
