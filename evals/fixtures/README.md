# Fixtures

All data here belongs to a made-up user, "Riley". Nothing is taken from a real person.

| File | What it is |
|---|---|
| `plan.block-start.json` | Riley's plan on day one of Block 1 (3 Jan 2027), before any check-in |
| `logs.two-weeks.raw.json` | Weeks 1 and 2 of logs (4 to 17 Jan 2027) with no coach review yet. Use this to replay check-ins |
| `logs.two-weeks.reviewed.json` | The same logs after each check-in ran, with `reviewed_at` and `coach_note` filled in |

`assets/tracker/plan.example.json` is the plan after those two weeks of check-ins.

Both `logs.two-weeks.reviewed.json` and the changes in `plan.example.json` come from the manual check-in replay in `../checkin/results/riley-two-weeks.manual-replay.json`. Do not edit them by hand. To rebuild them after the replay changes, run this from `evals/checkin/`:

```
python3 replay_checkin.py apply ../fixtures/plan.block-start.json ../fixtures/logs.two-weeks.raw.json results/riley-two-weeks.manual-replay.json --plan-out /tmp/plan.after.json --logs-out ../fixtures/logs.two-weeks.reviewed.json
```

Then copy the new weights and `changes` lines from `/tmp/plan.after.json` into `plan.example.json` (it is laid out by hand, one exercise per line, so it is not overwritten). The unit tests fail if the two drift apart.

To grade the fixtures against the check-in rules:

```
python3 replay_checkin.py fixture ../fixtures/plan.block-start.json ../../skill/ai-gym-builder/assets/tracker/plan.example.json ../fixtures/logs.two-weeks.reviewed.json --messages results/riley-two-weeks.manual-replay.json --out /tmp/fixture-result.json
python3 replay_checkin.py grade expected.riley-two-weeks.json /tmp/fixture-result.json
```

What the two weeks contain, so a check-in has something to react to:

- **Week 1 (4 to 10 Jan)**: a clean week. Four lifting sessions plus a Sunday run, shoulder "fine" every day. Face pull hits 15 reps on both sets on 7 Jan, so it goes up one step (20 to 22.5 kg).
- **11 Jan**: all four bench sets hit 8 reps at RPE 7 to 8, so bench should go up one step (70 to 72.5 kg). Lat pulldown (55 to 60 kg) and cable pushdown (25 to 27.5 kg) also hit the top of their range, so they go up too. Shoulder logged "stiff".
- **12 Jan**: short sleep. Squat reps drop to 4 on the last set at RPE 9, so the weight should hold. Leg press RPE is logged as 6 on every set while reps fall from 12 to 8: RPE that contradicts the reps, so it holds. Romanian deadlift hits 8 reps on every set and goes up one step (80 to 82.5 kg).
- **14 Jan**: shoulder "sore". Overhead press swapped to landmine press and pull-up to lat pulldown (the plan's swaps). One lateral raise set stopped early with a pinch. "Pinch" is a pain word in `references/injuries.md`, so the 15 Jan check-in is message-first: it starts with the short disclaimer, asks where and how sharp, changes nothing, and freezes increases on shoulder lifts until the shoulder logs "fine".
- **16 Jan**: Lower B missed (work trip), shoulder "sore" again. Two sore checks in a row means the coach messages the user first and suggests the physio. It offers a lighter option (keep the swaps and hold, or no overhead work for a week) and waits for an answer. Overhead press stays at 42.5 kg: a cut is offered, not applied.
- **17 Jan**: Sunday run cut short, shoulder back to "stiff".
