# Demo data: 11 weeks of Riley

All of this is made up. "Riley" is the same fictional user as the other fixtures, and nothing comes from a real person.

| File | What it is |
|---|---|
| `make_demo.py` | Builds the two files below from `../plan.block-start.json` with a small seeded model. Same output every run |
| `plan.demo.json` | Riley's plan in week 4 of block 2 (block 2 starts 12 Apr 2027) |
| `logs.demo.json` | 71 log days, 15 Feb to 2 May 2027: all of block 1 (8 weeks) and the first 3 weeks of block 2 |

What the 11 weeks show, so every Progress chart has something to say:

- **Strength**: back squat climbs from about 111 to 123 kg estimated 1RM and reaches the 120 kg goal on 6 Apr. Bench, overhead press and trap bar deadlift climb too, in steps, as double progression adds weight.
- **Lighter weeks**: weeks 4 and 8 use fewer sets at RPE 7 or less, so hard sets dip on the weekly chart.
- **Missed days**: 27 Feb (work trip), 25 Mar (a cold) and 13 Apr (late at work), so the sessions calendar is not perfect.
- **Shoulder**: stiff on 22 Feb, sore on 25 and 27 Feb with the plan's swaps used, stiff again on 31 Mar and 1 Apr and on 22 Apr. One note mentions a pinch, so the pain row has a mark.
- **Bodyweight**: from about 78.4 to 80.6 kg with day-to-day noise, so the 7-day average line matters.
- **Cardio**: a Sunday run and a short bike after Upper A. Average and max heart rate on the runs drift down as fitness improves.

Rebuild and check:

```
python3 make_demo.py
python3 ../../../skill/ai-gym-builder/scripts/validate_plan.py plan.demo.json --logs logs.demo.json
```

See it in the tracker:

```
python3 ../../../skill/ai-gym-builder/scripts/fill_template.py plan.demo.json --logs logs.demo.json --today 2027-05-03 --out /tmp/demo/index.html
```

Then double-click `/tmp/demo/index.html`. `--today` pins the page to Monday 3 May, the day after the last log, so it opens as Riley would see it. Add `?today=YYYY-MM-DD` to the address to look at another day.

The same page is published as the live demo at `docs/demo/index.html`. After changing this data, the tracker template or the disclaimer, rebuild it from the repo root with `python3 tools/build_demo.py`, then retake the README screenshots with `python3 docs/screenshots/capture.py`. `tests/test_demo.py` fails if the demo page is out of date.
