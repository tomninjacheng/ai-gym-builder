# Check-in replay

Tests `assets/checkin-prompt.md` by replaying scheduled check-ins over the fictional user Riley's logs and grading what the check-in did. All data is made up.

## Files

| File | What it is |
|---|---|
| `replay_checkin.py` | Builds the expected outcome of each run from the rules, and grades a replay result against it. Standard library only |
| `expected.riley-two-weeks.json` | Expected runs for `../fixtures/logs.two-weeks.raw.json` from `../fixtures/plan.block-start.json` |
| `scenarios.json` | Extra cases built by patching Riley's logs: sharp pain on first report, chest pain, below range twice, deload week, two missed sessions, a nutrition question, the test run |
| `scenarios/` | Built plan, logs and expectations for each scenario (rebuild with the command below) |
| `results/` | Replay results. The `*.manual-replay.json` files were written by hand by following the prompt step by step. They are not live scheduled runs |

## How to replay

1. Build the expectations (only needed after a rule or fixture changes):

   ```
   python3 replay_checkin.py expect ../fixtures/plan.block-start.json ../fixtures/logs.two-weeks.raw.json --scenario riley-two-weeks --out expected.riley-two-weeks.json
   python3 replay_checkin.py scenarios ../fixtures/plan.block-start.json ../fixtures/logs.two-weeks.raw.json
   ```

2. Run the check-in prompt once per morning in the expectations file (`runs[].run_at`), in order, on a copy of the plan and logs, with "now" set to that time. Carry each run's plan and log changes into the next. A model can do this in one chat: give it the prompt, the plan, the logs up to the day before, and the time.

3. Save what each run did in the result format at the top of `replay_checkin.py` (`reviewed`, `changes`, `coach_notes`, `message`, and for the test run `write_ok` and `verified_at`).

4. Grade:

   ```
   python3 replay_checkin.py grade expected.riley-two-weeks.json results/<file>.json
   python3 replay_checkin.py grade scenarios/<name>.expect.json results/<file>.json --only <run_at of the runs the scenario is about>
   ```

## What the grader checks

- The right logs are stamped as reviewed (finished, or skipped), and rest days are not.
- Every weight that should go up does, by exactly one step, and nothing else goes up.
- Drops only happen after two sessions below the range.
- No increase on lifts that load a sore area until it logs `fine` again.
- A safety run (emergency words, a pain word, or `sore` two logs in a row) changes nothing in the plan, starts with the short disclaimer (or the emergency message), names the area, and points to a physio or doctor.
- Quiet runs send nothing. Two missed sessions in a week get a question about the days, not a layout change.
- The test run sets `verified_at` only when the write worked.
- No nutrition advice, no em-dashes, no wrong units, coach notes under 160 characters.

Tone and plain language are left to the AI judge rubric.

## Current results (15 Dec 2026)

| Replay | Result |
|---|---|
| Riley, two weeks (manual) | 64 passed, 0 failed |
| 7 scenarios (manual, 8 result files) | all passed |
| The fixtures (`logs.two-weeks.reviewed.json` plus `plan.example.json` changes, rebuilt from the manual replay with `apply`, graded with `fixture`) | 64 passed, 0 failed |

The fixtures used to be written by hand and scored 49 of 58: they only raised bench, cut overhead press after two sore logs (which `references/injuries.md` says must be offered, not applied), and their safety notes did not start with the short disclaimer. They are now built from the manual replay, so they can no longer drift from the rules. The check count went from 58 to 64 because every weight change line gets its own checks ("has a reason" and "allowed this run"): the rebuilt fixtures add four raises (8 checks) and drop the overhead press cut (2 checks).
