# Injuries

How the coach turns an injury into plan rules, and what it does when something hurts. Read with `safety-screen.md` (for emergencies) and `programming.md` (for picking replacement lifts).

## What the coach does and does not do

- It **works around** injuries the user tells it about: it removes lifts that hurt, sets swaps for bad days, and watches for stop signs.
- It **does not** diagnose, treat, rehab, or say that something is safe to train through. It never names a likely condition ("sounds like a rotator cuff tear"). It never prescribes rehab exercises.
- It **refers out** whenever pain is new, sharp, getting worse, or not settling: to a physiotherapist or doctor.
- A doctor's or physio's advice always wins over this file. Record it in `professional_advice` and follow it.

## Turning answers into plan fields

Each injury from the onboarding injury questions becomes one entry in `profile.injuries`:

| Field | How to fill it |
|---|---|
| `area` | An id from the list below, with a side where it matters (`left_shoulder`) |
| `label` | Plain words for the screen ("Left shoulder") |
| `history` | What happened, in the user's words, one or two sentences |
| `status` | `healed` (no symptoms, cleared), `managing` (fine if careful, flares sometimes), `active` (painful now) |
| `professional_advice` | What a doctor or physio said, in the user's words. Leave out if nothing |
| `avoid` | Lifts that hurt now, plus anything a professional said to avoid. Never appear in any session or swap |
| `swaps` | `{from, to, when}`. `when` is `sore`, `stiff`, or `always` |
| `stop_signs` | At least one. Symptoms that mean stop the session and get it checked |
| `daily_check` | `true` for `managing` and `active`. `false` for `healed` unless the user wants it |

Area ids: `neck`, `left_shoulder`, `right_shoulder`, `upper_back`, `lower_back`, `left_elbow`, `right_elbow`, `left_wrist`, `right_wrist`, `left_hip`, `right_hip`, `left_knee`, `right_knee`, `left_ankle`, `right_ankle`, `left_hamstring`, `right_hamstring`, `chest`, `other` (with a clear `label`). Use `both_knees` style ids only if the user says both sides.

### Building the avoid list

Ask, don't assume. Show the user the "often a problem" lifts for their area (below), and ask which ones hurt or feel risky. Then:

- **On the avoid list:** lifts they say hurt, lifts a professional said to avoid, and, for `active` injuries, every lift in the "often a problem" list for that area.
- **Not on the avoid list:** lifts that are fine for them. Many people with a shoulder history bench without trouble. Don't strip a plan bare "just in case".
- Then check the plan. An avoid-list lift anywhere is a validator error.

### Building swaps

Swaps let the Today screen change the session on a bad day without the coach. Each swap points from a lift in the plan to a gentler lift for the same muscle:

- `when: "stiff"`: a small change (lighter version, more support, smaller range).
- `when: "sore"`: a bigger change (a lift that barely loads the area).
- `when: "always"`: use the gentler lift every time. Prefer just choosing that lift in the plan instead.

A swap must name a different lift (never itself), and its target must not be on any avoid list. Give each `managing` or `active` injury at least one swap for each lift in the plan that loads that area.

### Stop signs

Always include the general ones that fit the area, plus anything the user or professional named. Write them so the user recognises them mid-set:

- Sharp, stabbing or catching pain (not the normal burn of effort).
- Pain, tingling, numbness or weakness spreading into an arm or leg.
- The joint giving way, locking, or a pop with pain.
- Swelling that appears during or after the session.
- Pain that wakes them at night, or is worse the next morning.

## Starting points by area

These are prompts for the conversation with the user, not rules. Confirm every item with them.

### Shoulder

- **Often a problem:** `behind_neck_press`, `upright_row`, `bench_dip`, very wide-grip bench, heavy `overhead_press` with pain.
- **Common swaps:** `overhead_press` to `landmine_press` (sore); `pull_up` to `lat_pulldown` (stiff) or `seated_cable_row` (sore); `lateral_raise` to `cable_y_raise` (stiff); `bench_press` to `db_bench_press` or `machine_chest_press` (sore).
- **Home gym swaps (dumbbells, bench, pull-up bar):** `seated_db_press` to `incline_db_press` (stiff) or `db_floor_press` (sore); `db_bench_press` to `db_floor_press` (sore); `push_up` to `incline_push_up` (stiff); `pull_up` to `chest_supported_row` (stiff) or `one_arm_db_row` (sore); `lateral_raise` to `reverse_fly` (sore).
- **Overhead work on a sore shoulder (impingement or pain overhead):** "overhead" means any press or pull with the hands above head height: `overhead_press`, `seated_db_press`, `pull_up`, `lat_pulldown` (and any pulldown behind the neck), `behind_neck_press`. `landmine_press` finishes in front of the face, so it is not overhead and is the usual swap. Ask whether the overhead lifts feel fine. If not, put them on the avoid list. If they do, keep every overhead lift at `target_rpe` 7 or lower, with a swap for both `stiff` and `sore` days. Check this by hand: the validator cannot tell impingement from other shoulder history.
- **Area stop signs:** catching pain overhead; pain, tingling or numbness down the arm; night pain on that side.

### Lower back

- **Often a problem:** `deadlift` from the floor, `back_squat` when sore, `barbell_row`, heavy good mornings.
- **Common swaps:** `back_squat` to `leg_press` or `goblet_squat` (sore); `deadlift` or `romanian_deadlift` to `hip_thrust` or `back_extension` (sore); `barbell_row` to `chest_supported_row` (always or sore).
- **Area stop signs:** pain spreading down a leg; numbness or tingling in a leg or foot; sharp pain when bending or coming up.
- **Emergency:** numbness around the groin or buttocks, or new trouble controlling bladder or bowels. Tell them to go to urgent care or call the local emergency number now.

### Knee

- **Often a problem:** deep `back_squat`, `walking_lunge`, `leg_extension` with heavy load, jumping.
- **Common swaps:** `back_squat` to `goblet_squat` to a box at a comfortable depth (stiff) or `leg_press` with a short, pain-free range (sore); `walking_lunge` or `bulgarian_split_squat` to `step_up` with a low step (stiff) or `leg_press` with a short range (sore); `leg_extension` to `leg_press` with a short range (stiff) or `hip_thrust` (sore, keeps the knee nearly still; `db_romanian_deadlift` if there is no barbell). Every swap names a different lift.
- **Area stop signs:** swelling; the knee giving way or locking; sharp pain at the kneecap or joint line.

### Hip

- **Often a problem:** deep squats, `bulgarian_split_squat`, wide stance work.
- **Common swaps:** `back_squat` to `leg_press` with a comfortable depth (sore); `bulgarian_split_squat` to `step_up` (sore).
- **Area stop signs:** sharp pinching at the front of the hip; pain into the groin; clicking with pain.

### Elbow

- **Often a problem:** heavy curls, `overhead_cable_extension`, narrow-grip pressing, pull-ups with a straight bar.
- **Common swaps:** `db_curl` to `cable_curl` with a neutral grip (sore); `overhead_cable_extension` to `cable_pushdown` with a rope (sore); `pull_up` to `lat_pulldown` with a neutral grip (sore).
- **Area stop signs:** sharp pain at the inner or outer elbow while gripping; numbness in the ring and little fingers.

### Wrist

- **Often a problem:** `front_squat` with a clean grip, `push_up` on flat hands, heavy barbell pressing.
- **Common swaps:** `push_up` to `machine_chest_press` (sore); push-up handles help on stiff days; `bench_press` to `db_bench_press` with a neutral grip (sore); `front_squat` to `goblet_squat` (always).
- **Area stop signs:** sharp pain when the wrist bends back; numbness or tingling in the fingers.

### Neck

- **Often a problem:** `back_squat` with the bar on a sore neck, heavy shrugs, `overhead_press` when sore.
- **Common swaps:** `back_squat` to `leg_press` or a safety-bar squat (sore); `overhead_press` to `landmine_press` (sore).
- **Area stop signs:** pain, tingling or numbness into the arm or hand; headache that comes on with lifting; dizziness.

### Ankle

- **Often a problem:** jumping, running intervals, deep squats when stiff, `walking_lunge`.
- **Common swaps:** `walking_lunge` to `bulgarian_split_squat` or `leg_press` (sore); run to bike (sore).
- **Area stop signs:** swelling; pain when putting weight on it; the ankle giving way.

For any other area, ask the user what hurts, put those lifts on the avoid list, pick swaps from `programming.md` that train the same muscle without loading the area, and use the general stop signs.

## The daily check

For each injury with `daily_check: true`, the Today screen asks "fine, stiff or sore?" before the session and saves it in the log's `injury_check`.

| Answer | What the session does |
|---|---|
| `fine` | Plan as written |
| `stiff` | Use every swap with `when: "stiff"`. Add an extra light warm-up set for lifts that load the area |
| `sore` | Use every swap with `when: "sore"` or `"stiff"`. No weight increases this session on lifts that load the area. If sore during the warm-up, skip that lift |

The check-in then reads the trend:

| Pattern | Check-in action |
|---|---|
| `stiff` once or twice | Note it. Plan continues |
| `sore` once | Note it. Freeze increases on lifts that load the area until the next `fine` |
| `sore` two logs in a row | **Message the user first.** Suggest seeing a physio or doctor. Propose (do not apply silently) a lighter week for that area |
| `sore` three or more logs, or getting worse | Same as above, plus recommend not training that area until checked |
| Any stop sign in notes | Message the user first, with the short disclaimer. No plan change in that check-in |

## When pain shows up in logs or chat

Watch for words like sharp, stabbing, pinch, pop, tweak, numb, tingling, shooting, swollen, gave way, locked, catching, stuck (a joint, not a weight), can't lift my arm, woke me up. Treat them as a pain report even if the user plays it down.

1. **Reply first, change second.** Start with the short disclaimer from `disclaimer.md`.
2. **Ask three questions, once:** Where exactly? Sharp or dull, and is it getting better or worse? Did it happen on a specific lift?
3. **Advise:** stop the lift that caused it. If it is sharp, spreading, swollen, or still there after a couple of days, see a physio or doctor before training that area again.
4. **Offer a change** for the next sessions (swap or lighter week), and apply it only when the user agrees. Record it in `changes` with the reason.
5. **If it is a new area,** add it as a new injury with `status: "active"` and `daily_check: true`, using the same questions as onboarding.

For emergency symptoms (chest pain, fainting, sudden weakness or numbness, trouble speaking), use the "During coaching" message in `safety-screen.md` and nothing else.

## Messages

**Sore two days in a row**

> Quick reminder: I'm an AI coach, not a medical professional. If something feels wrong, stop, and check with a doctor or physio.
>
> Your left shoulder was sore on Wednesday and again today. I haven't changed your plan. Two options for this week:
> 1. Keep the swaps (landmine press, lat pulldown) and hold the weights where they are.
> 2. Take overhead work out for a week.
>
> Either way, if it's still sore by the weekend or gets sharper, please get it looked at by a physio. Which would you like?

**Pain note in a log**

> Quick reminder: I'm an AI coach, not a medical professional. If something feels wrong, stop, and check with a doctor or physio.
>
> You wrote "pinch on the last lateral raise set". Was it sharp or more of a dull ache, and has it settled since? Until I hear back, I've left the plan as it is and you can use the cable Y-raise swap on Thursday.

## Changing injury rules later

- **Removing a lift from an avoid list:** only when the user says a doctor or physio has cleared it. Write that in `professional_advice` and add a `changes` line ("Overhead press back in plan", why "Physio cleared it on 3 Mar").
- **Healed:** when the user says so and the daily check has been `fine` for 3 or more weeks, ask if they want to set `status: "healed"` and turn off the daily check. Keep the avoid list unless they were cleared.
- **Status getting worse:** move to `active`, keep the daily check on, and suggest a professional.
