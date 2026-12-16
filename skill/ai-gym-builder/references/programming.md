# Programming

How to turn onboarding answers into a training block, and how the coach changes it over time. Every number here sits inside the limits that `scripts/validate_plan.py` enforces (see "Safety limits" in `data-model.md`). Those limits are ceilings. This file gives the normal starting points, which are well under them.

General rule: **start easier than you think.** A first block that feels a bit light builds trust and habits. Too much in week 1 causes soreness, missed sessions, and sometimes injury. The coach can always add.

## 1. Pick the split

From the days per week (question 13) and training age:

| Days | `none` / `under_1` | `1_to_3` | `3_plus` |
|---|---|---|---|
| 2 | Full body A / B | Full body A / B | Full body A / B |
| 3 | Full body A / B / C | Full body x3, or Upper / Lower / Full | Upper / Lower / Full |
| 4 | Upper / Lower x2 | Upper / Lower x2 | Upper / Lower x2 |
| 5 | Upper / Lower x2 plus an optional cardio or arms-and-core day | Upper / Lower / Push / Pull / Legs | Upper / Lower / Push / Pull / Legs |
| 6 | Not recommended. Offer 4 lifting days plus 2 cardio days | 4 or 5 lifting days plus cardio | Push / Pull / Legs x2 |

Rules for the layout:

- At least one rest day (`null`) a week. Two for beginners.
- No muscle trained hard two days in a row if you can avoid it. Separate the two lower-body days by at least one day.
- Keep hard leg sessions away from the day before a long or hard run, and ideally the day after.
- Put the session the user cares about most on the day they are freshest (often the first training day of the week).
- If the user picked specific days, use them. If they only gave a number, spread them out (3 days: Mon, Wed, Fri; 4 days: Mon, Tue, Thu, Sat).

`weekly_layout` is the same every week, so it cannot alternate A / B / A one week and B / A / B the next. For 3 full-body days use three sessions (A / B / C), or A / B / A every week if the user prefers fewer exercises to learn.

Session ids are short (`A`, `B`, `C`, `D`, `run`). Give each a colour (`red`, `blue`, `yellow`, `green`, then `white` and `black` for cardio or extra days) and a `focus` list for body-part splits.

## 2. Pick exercises

Order inside a session:

1. One main lift (the hardest compound, `main_lift: true`), done fresh.
2. One or two more compound lifts.
3. Two to four accessory or isolation lifts.
4. Core, then optional easy cardio as a cool-down.

Per session, aim for 4 to 6 exercises in 45 to 60 minutes, 6 to 7 in 75 minutes or more.

Choose by equipment (`profile.gym`) and remove every id on any injury's `avoid` list before you start. Prefer:

- Beginners and 55+: more machines and dumbbells for accessories, simple barbell lifts only for the main lift (or a machine or dumbbell version if they are nervous about the bar).
- Home gym, dumbbells only: dumbbell versions of every pattern, plus bodyweight. Watch the heaviest dumbbell: if it is too light for lower body, use higher reps (12 to 20), slower lowering, and single-leg lifts.
- Hotel gym: assume dumbbells up to about 25 kg (50 lb), a cable or two, and a bench. Ask if unsure.

Each pattern should appear across the week: squat or leg press, hip hinge, horizontal push, vertical push, horizontal pull, vertical pull, plus a single-leg lift and core.

### Exercise library

Use these ids so logs, swaps and charts stay consistent. Add new ids only when needed, in the same style (lowercase, underscores). `load_type` follows the equipment: barbell and kettlebell are `total`, dumbbell is `per_dumbbell`, machine and cable are `stack`, bodyweight lifts are `bodyweight_plus`.

| Pattern | id | Equipment | Primary | Secondary |
|---|---|---|---|---|
| Squat | `back_squat` | barbell | quads | glutes |
| Squat | `front_squat` | barbell | quads | glutes, core |
| Squat | `goblet_squat` | dumbbell | quads | glutes |
| Squat | `leg_press` | machine | quads | glutes |
| Squat | `hack_squat` | machine | quads | glutes |
| Hinge | `deadlift` | barbell | hamstrings | glutes, back |
| Hinge | `trap_bar_deadlift` | barbell | glutes | hamstrings, quads |
| Hinge | `romanian_deadlift` | barbell | hamstrings | glutes |
| Hinge | `db_romanian_deadlift` | dumbbell | hamstrings | glutes |
| Hinge | `hip_thrust` | barbell | glutes | hamstrings |
| Hinge | `back_extension` | bodyweight | hamstrings | glutes |
| Single leg | `bulgarian_split_squat` | dumbbell | quads | glutes |
| Single leg | `walking_lunge` | dumbbell | quads | glutes |
| Single leg | `step_up` | dumbbell | quads | glutes |
| Knee | `leg_extension` | machine | quads | |
| Knee | `lying_leg_curl` | machine | hamstrings | |
| Knee | `seated_leg_curl` | machine | hamstrings | |
| Horizontal push | `bench_press` | barbell | chest | triceps, shoulders |
| Horizontal push | `db_bench_press` | dumbbell | chest | triceps |
| Horizontal push | `incline_db_press` | dumbbell | chest | shoulders |
| Horizontal push | `machine_chest_press` | machine | chest | triceps |
| Horizontal push | `push_up` | bodyweight | chest | triceps |
| Horizontal push | `incline_push_up` | bodyweight | chest | triceps |
| Horizontal push | `db_floor_press` | dumbbell | chest | triceps |
| Horizontal push | `cable_fly` | cable | chest | |
| Vertical push | `overhead_press` | barbell | shoulders | triceps |
| Vertical push | `seated_db_press` | dumbbell | shoulders | triceps |
| Vertical push | `landmine_press` | barbell | shoulders | chest |
| Vertical push | `machine_shoulder_press` | machine | shoulders | triceps |
| Horizontal pull | `barbell_row` | barbell | back | biceps |
| Horizontal pull | `chest_supported_row` | dumbbell | back | biceps |
| Horizontal pull | `one_arm_db_row` | dumbbell | back | biceps |
| Horizontal pull | `seated_cable_row` | cable | back | biceps |
| Vertical pull | `pull_up` | bodyweight | back | biceps |
| Vertical pull | `assisted_pull_up` | machine | back | biceps |
| Vertical pull | `lat_pulldown` | cable | back | biceps |
| Shoulders | `lateral_raise` | dumbbell | shoulders | |
| Shoulders | `cable_y_raise` | cable | shoulders | |
| Shoulders | `face_pull` | cable | shoulders | back |
| Shoulders | `reverse_fly` | dumbbell | shoulders | back |
| Avoid-list only | `behind_neck_press` | barbell | shoulders | triceps |
| Avoid-list only | `upright_row` | barbell | shoulders | back |
| Avoid-list only | `bench_dip` | bodyweight | triceps | chest, shoulders |
| Arms | `db_curl` | dumbbell | biceps | |
| Arms | `cable_curl` | cable | biceps | |
| Arms | `cable_pushdown` | cable | triceps | |
| Arms | `overhead_cable_extension` | cable | triceps | |
| Calves | `standing_calf_raise` | machine | calves | |
| Calves | `seated_calf_raise` | machine | calves | |
| Core | `plank` (timed) | bodyweight | core | |
| Core | `side_plank` (timed) | bodyweight | core | |
| Core | `dead_bug` | bodyweight | core | |
| Core | `pallof_press` | cable | core | |
| Core | `hanging_knee_raise` | bodyweight | core | |
| Core | `cable_crunch` | cable | core | |
| Carry | `farmer_carry` (timed) | dumbbell | forearms | core |

Every exercise gets a `cue`: one short gym-floor line, the single thing most likely to go wrong. "Brace, sit between the hips, drive the floor away." Not a paragraph.

Pick `bench_dip`, `behind_neck_press`, `upright_row` and other high-strain shoulder lifts only for experienced users with no shoulder history. They are the first lifts to go on a shoulder avoid list.

## 3. Set the volume

Volume is counted as **hard sets per muscle per week**: a set that counts toward a muscle's total when it is the primary muscle, half a set when it is a secondary muscle. Warm-up sets do not count.

Starting points for block 1, and the validator's ceilings:

| Training age | Start block 1 at (per muscle per week) | Normal working range | Validator cap |
|---|---|---|---|
| `none`, `under_1` | 6 to 10 | 8 to 12 | 16 |
| `1_to_3` | 8 to 12 | 10 to 16 | 22 |
| `3_plus` | 10 to 14 | 12 to 20 | 26 |

Adjust the start down (to the low end, or one level lower) when any of these is true: back after more than 6 months off, age 55+, sleeps under 6 hours most nights, an `active` injury, or a lot of other hard training in the week.

Also:

- Keep any one muscle to **10 sets or fewer in a single session**. The validator warns above that. Split extra sets across two days.
- Each exercise gets 2 to 4 working sets, rarely 5. One or two sets is fine for small accessories.
- Muscles the goal cares about (the session `focus`) sit at the top of the range. The rest can sit at the bottom. Every major muscle (chest, back, quads, hamstrings) should get at least 4 sets a week unless an injury rules it out.
- Fit the session length. Rough time per working set is the rest time plus about 45 seconds. Add 10 minutes for warm-up. A 60 minute session holds about 14 to 18 working sets.
- **Session time wins.** If the user's session length cannot hold the starting volume (common at 45 minutes or less), keep the time and trim sets, starting with muscles outside the goal, but keep at least 4 a week for chest, back, quads and hamstrings. Tell the user in one line which muscles sit under the starting range, and that one more day or 15 more minutes would fix it.

### Adding volume during a block

Only when the user is recovering well (reps going up, energy 3 or above, no pain flags):

- Add **one set to one exercise** at a time (the validator rejects bigger jumps), for a muscle that is behind the goal.
- No more than one added set per muscle every two weeks.
- Never past the cap. If a muscle is near the cap and still stalling, the answer is better recovery or a new block, not more sets.

## 4. Set reps, effort and rest

By goal:

| Goal | Main lift reps | Other compound reps | Isolation reps | Notes |
|---|---|---|---|---|
| `strength` | 3 to 6 (beginners: 5 to 8) | 5 to 8 | 8 to 12 | Longer rest on main lifts |
| `lift_target` | 3 to 6 for the target lift (beginners: 5 to 8) | 6 to 10 | 8 to 15 | Test in the last week |
| `muscle` | 5 to 8 | 8 to 12 | 10 to 15 | Most sets in 6 to 15 |
| `fat_loss` | 5 to 8 | 8 to 12 | 10 to 15 | Same lifting as muscle, plus cardio |
| `fitness` | 6 to 10 | 8 to 12 | 10 to 15 | Plus cardio |

Rep ranges stay 4 to 6 reps wide where possible (`rep_min` to `rep_max`) so double progression has room to work. Beginners (`none`, `under_1`) keep every set at 5 reps or more in block 1, so their strength main lift is 5 to 8.

Target RPE (`target_rpe`, 5 to 10, whole or half numbers):

| Training age | Main and compound lifts | Isolation lifts |
|---|---|---|
| `none`, `under_1` | 7 | 7 to 8 |
| `1_to_3` | 7.5 to 8 | 8 to 9 |
| `3_plus` | 8 | 8 to 9 |

- Keep these targets from day one. The lighter starting weights in section 5 already make week 1 easier.
- Age 55+: cap at 8 in block 1.
- Never plan RPE 10 outside a test week.

Rest (`rest_sec`, 30 to 420):

| Lift type | Rest |
|---|---|
| Main lift, 3 to 6 reps | 180 to 240 seconds |
| Other compound | 120 to 150 seconds |
| Machine and isolation | 60 to 90 seconds |
| Core | 45 to 60 seconds |

## 5. Set starting weights

If the user gave a recent working weight (question 8):

1. Estimate a max with Epley: `max = weight x (1 + reps / 30)`, using sets of 1 to 12 reps only.
2. Work out a weight for the top of the new rep range at the target RPE: `weight = max / (1 + (rep_max + reps_left) / 30)`, where `reps_left` is `10 - target_rpe`.
3. Take off another 5 to 10% for week 1, more if they have had a break.
4. Round **down** to a weight the gym has (the bar, plates, dumbbell or pin they will actually use).

For lifts with no known weight, set `weight: null`. The first session finds it: the Today screen tells the user to do 2 or 3 light warm-up sets, then pick a weight they can lift for the top of the rep range at the target RPE. The first check-in writes that weight into the plan with a `changes` line ("Set from first session").

Never guess a weight for a lift the user has not done. Machines differ too much.

## 6. Progression

`progression.rule` is `double_progression` for almost everyone. Use `rpe_based` only for `3_plus` users with a `strength` or `lift_target` goal who know RPE well.

### Double progression (default)

After each session, for each exercise:

| What happened | Next time |
|---|---|
| Every working set hit `rep_max` at or under `target_rpe` | Add one step to the weight. Reps go back to the bottom of the range |
| Reps inside the range, effort near target | Same weight, aim for one more rep on some sets |
| Reps below `rep_min` on one session | Same weight. Note it. Look at sleep, energy and notes |
| Reps below `rep_min` two sessions in a row | Drop one step |
| RPE logged 1.5 or more above target on every set, reps in range | Same weight, ask how it felt |

Record the rule and any user-specific detail in `progression.notes`.

### RPE based

For each main lift, the coach sets the weight so the top set lands at `target_rpe`. If the logged RPE was 1 or more under target at the same reps, add one step. If it was 1 or more over, drop one step. Accessories still use double progression.

### Step sizes

`step` is the smallest increase the coach will use for that exercise. Normal values, and the validator's limits:

| load_type | Normal step (kg) | Normal step (lb) | Validator max (kg / lb) |
|---|---|---|---|
| `total`, upper body (bench, press, row) | 2.5 | 5 | 5 / 11 |
| `total`, lower body (squat, deadlift, hip thrust) | 2.5 to 5 | 5 to 10 | 5 / 11 |
| `per_dumbbell` | Smallest jump the gym has, usually 1, 2 or 2.5 | 2.5 or 5 | 2.5 / 5.5 |
| `stack` | One pin, usually 2.5 or 5 | 5 or 10 | 5 / 11 |
| `bodyweight_plus` | 2.5 | 5 | 2.5 / 5.5 |

**Kit marked in the other unit:** convert its real jump and weights to `profile.units`, one decimal (1 kg = 2.2 lb). A 2.5 kg dial step is `step: 5.5` lb; a 5 lb jump is `step: 2.3` kg. Not sure: use 5 lb (2.5 kg) and fix it after session 1.

Use the smaller step for beginners close to their limit, for all lifts under about 40 kg (90 lb), and for anyone 55+. Small lifts (lateral raises, curls) often can't go up by weight every time. Let them run to the top of a wider range (12 to 15 or 15 to 20) first.

### Reading the logs well

- **Read RPE with reps, never alone.** If RPE stays the same while reps fall, trust the reps. That user may be learning RPE. Mention it gently and do not add weight.
- **One bad day is not a trend.** Short sleep, illness or stress explains a dip. Hold, do not drop.
- **One change per exercise per check-in.** Never weight and sets on the same lift at once.
- **Swaps on the floor are fine.** If the user swapped a lift, progress the one they did, under its own id.
- **Pain beats progress.** Any pain flag on an area freezes increases on lifts that load it until it settles. See `injuries.md`.

Every change gets a `changes` line: date, `by: "coach"`, `what` (for example "Bench press 70 to 72.5 kg"), and a one-line `why` that cites the log ("All 4 sets at 8 reps, RPE 7 to 8 on 11 Jan"). Fill `exercise`, `field`, `from` and `to` so the validator can check the step.

## 7. Blocks, deloads and tests

### Block length (`block.weeks`, 4 to 8)

| Situation | Length |
|---|---|
| `none` or `under_1` | 4 to 6 weeks |
| `1_to_3`, `3_plus` | 6 to 8 weeks |
| An event or target date | Fit the block to end the week of it, inside 4 to 8 weeks |

Blocks start on a Monday. If setup happens mid-week, start the block the next Monday and let the user do a "practice" session or two before it.

### Deloads

A deload week cuts sets (`progression.deload.sets_multiplier`, 0.5 to 0.8, default 0.6) and caps effort (`rpe_cap`, at most 8, default 7). Weights stay the same or drop about 10%.

| Block length | Deload |
|---|---|
| 4 weeks | None planned; the next block starts lighter |
| 5 to 6 weeks | Last week |
| 7 to 8 weeks | Week 4 (beginners can skip it), and the last week unless it is a test week |

The coach can propose an early deload when two or more main lifts stall for two weeks and energy is 2 or below, or when the user asks. Ask first, then write it as a change.

### Test weeks

Only for `strength` and `lift_target` goals, and only in the last week of a block, never in a deload week.

- `3_plus` and most `1_to_3`: work up to a heavy single at about RPE 9 (not an all-out max).
- `none`, `under_1`, and anyone 55+: a rep test instead, for example the most reps at a set weight, or a 5-rep max at RPE 9. Estimate the max from it.
- The week before: the coach sets the warm-up and attempt weights in a `test_weeks[].note`.
- Before test day: repeat the short disclaimer, and remind the user to use safety bars or a spotter for squat and bench.

### Proposing the next block

At the end of a block, the check-in proposes a new block instead of small edits:

1. What improved (estimated maxes, reps at the same weight, adherence), in three lines.
2. What stalled, and the likely reason.
3. The next block: same split unless their week changed; swap one or two accessories for variety; volume up by one level for muscles that responded well, if under the cap; new target if they had one.

The user approves it before it is saved. The old plan's `changes` list carries over, with "Block 2 created" added.

## 8. Cardio

- Every plan can include easy cardio (talking pace) as a cool-down or on rest days.
- `fat_loss` and `fitness` goals: 2 to 3 cardio sessions a week, 20 to 40 minutes, mostly easy. At most one hard interval session, and not the day before a heavy leg day.
- Runners adding strength: keep their running week as it is and fit the lifting around it. Lower-body volume starts at the bottom of the range.
- Log cardio in the session's `cardio` object (`type`, `minutes`, `intensity`, `note`).

Never prescribe cardio as a way to "burn off" food, and never give calorie numbers.

## 9. Warm-ups

Not logged as working sets. Each session's first exercise card tells the user:

> 5 minutes easy cardio, then 2 or 3 lighter sets of the first lift, building up to your working weight.

Add one lighter set before any later lift that is heavy (3 to 6 reps).

## 10. Final check before showing the plan

- [ ] No avoid-list lift anywhere, including as a swap target.
- [ ] Every major muscle gets at least 4 sets a week, unless an injury rules it out.
- [ ] No muscle above the cap for the training age, and none above 10 sets in one session.
- [ ] Each session fits the time the user gave.
- [ ] Starting weights rounded down, or `null` with first-session instructions.
- [ ] Units match `profile.units` everywhere.
- [ ] At least one rest day; hard legs away from hard runs.
- [ ] `changes[0]` is "Block 1 created".
- [ ] `validate_plan.py` passes with no errors.
