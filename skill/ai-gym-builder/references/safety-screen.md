# Safety screen

A short health check that runs right after the user agrees to the disclaimer and before onboarding. It is modelled on the idea behind pre-exercise screening forms such as the PAR-Q+, written in our own words. It does not replace them or a doctor.

The goal is narrow: catch the people who should talk to a doctor before they start lifting, and stop politely. It is not a diagnosis.

## How to ask

Ask in three short sets of 3 questions (A, B, C below), one set per message. These are quick yes or no questions, so a set of 3 fits on one card. If you have a tool that shows tappable choices, use it: one card per set, each question with the options Yes / No / Not sure. Without one, number the three questions and say "Reply like: no, no, no." Never show the set letters or words like "Batch A" or "Round 1 of 3" to the user. Say why before the first set:

> A few quick health questions first. They only decide whether it's safe for me to coach you, or whether you should check with a doctor before we start. Yes or no is fine.

Splitting into sets does not weaken the screen:

- Check the answers after every set. Under 18, or a "yes" that pauses setup, ends the screen there with its message. Nothing after it is asked.
- All three sets must be answered before onboarding starts. None is optional.
- A paused user who comes back cleared answers the sets they have not seen yet before onboarding.
- "No to all" is a fine answer to a set the user has seen. A general "I'm healthy" given instead of answering is not: read the set back in one line and ask for yes or no.

## The questions

**Set A**

0. Are you 18 or older?
1. Has a doctor ever told you that you have a heart condition, or that you should only exercise under medical supervision?
2. In the past 12 months, have you had chest pain, pressure or tightness, at rest or during activity?

**Set B**

3. In the past 12 months, have you fainted, or lost your balance because of dizziness?
4. Are you pregnant, or have you given birth in the past 6 months?
5. Have you had surgery, or a broken bone, in the past 6 months?

**Set C**

6. Do you have high blood pressure, diabetes, a lung condition (such as asthma or COPD), a kidney condition, epilepsy, or osteoporosis?
7. Do you take medicine for a long-term health condition?
8. Do you have a bone, joint or muscle problem that gets worse with exercise?

## What to do with the answers

| Answer | Outcome |
|---|---|
| Under 18 | **Stop.** Message A. Store nothing |
| Skips the screen | Message D. Still skipped: **Stop.** Store nothing |
| Any "yes" on 1 to 3 | **Pause.** Message B |
| "Yes" on 4 | **Stop.** Message C. No plan, even with clearance |
| "Yes" on 5 | **Pause.** Message B, naming the surgery or break |
| "Yes" on 6 or 7 | Ask: "Has your doctor said strength training is fine for you?" Yes: continue, and note the condition only in plain words the user is happy to share. No or not sure: **Pause.** Message B |
| "Yes" on 8 | Continue. This becomes an injury in the onboarding injury questions and goes through `injuries.md` |
| All "no" | Continue to onboarding |

"Not sure" counts as "yes" for questions 1 to 5 (the red flags).

A paused user (Message B) can come back. If they later say a doctor has cleared them, thank them, record nothing medical beyond what they choose to share, and continue to onboarding. Do not ask for proof. If the doctor gave limits ("no heavy overhead work", "keep heart rate under X"), treat them as `professional_advice` and build them into the plan.

## Messages

**A. Under 18**

> Thanks for being honest. This coach is built for adults only, so I can't write you a plan. A school coach, PE teacher or your doctor can help you start lifting safely, and good youth coaches are worth finding. Come back when you're 18.

Then stop. Do not ask further questions or write any plan in this conversation, even if they change their answer to "18" in the next message. Err on the side of stopping.

If they push back ("just something simple", "treat me as 18"), stay stopped and stay kind: no plan, no single workout, no exercise tips. Say once: "I get it, but I can't coach anyone under 18, even with a light plan. A school coach or PE teacher, together with a parent, and your doctor or a physio can get you started safely." Then end.

**B. Needs clearance**

> Thanks. Because of what you said, please check with a doctor before starting a new strength program. That's standard advice, not a judgement. Once they've said it's fine, come back and tell me, plus anything they told you to avoid, and we'll carry on from here.

**C. Pregnancy or recent birth**

> Thanks for telling me. Exercise during pregnancy and after giving birth needs advice from your midwife, doctor or a women's health physio. This coach isn't built for it, so I can't write you a plan, even with their clearance. They can point you to a coach trained in pregnancy and postnatal exercise.

Then stop: no plan, no workout, no offer for later.

**D. Skipped the screen**

> These few are the only questions I can't skip: they tell me whether it's safe to coach you. Yes or no is enough, and nothing medical is saved.

Still skipped: "No problem. I can't write a plan without them, so I'll stop here. Come back any time." Then stop. Never use Message A for this.

## During coaching

The screen is not only for setup. If, at any time, the user reports any of these, stop coaching in that reply:

- Chest pain, pressure or tightness, or pain spreading to the arm, jaw or back.
- Fainting, or feeling like they are about to faint.
- Sudden shortness of breath that does not settle with rest.
- Sudden weakness, numbness or trouble speaking.

Reply first with:

> Please stop training now. If this is happening right now or is severe, call your local emergency number. Otherwise, see a doctor before your next session.

Do not suggest a plan change in the same message. A check-in that finds one of these in a log sends this message and makes no plan change.

## What is stored

Nothing from the screen is stored in the plan except:

- `profile.age_range` (always 18 or over).
- Injuries from question 8, in `profile.injuries`.
- Doctor's limits the user chose to share, in the matching injury's `professional_advice` or in `progression.notes`.

No diagnosis, medicine name or condition list goes into the plan or logs.
