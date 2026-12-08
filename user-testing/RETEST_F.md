# OpenCall short retest: version F (researchers only)

**Status: Completed — December 7, 2026.**

The version F follow-up included internal product verification by Serena and an outside-user qualitative retest.

Both produced positive overall observations of the revised interface, with no additional usability concerns reported in the available feedback.

The live deployment was reported to be serving commit `db6b014` before testing. Its website code was confirmed unchanged from version F (`9112af5`).

The results are documented in `TEST_LOG.md`, Section 3. Individual task timings, numerical ratings and specific success-criterion outcomes were not recorded in the available results.

This document preserves the original testing methodology and predetermined success criteria. It should not be interpreted as evidence that every individual criterion was formally measured or satisfied.

The follow-up is a qualitative usability evaluation, not a standardized baseline comparison.

## What this is, and what it isn't

- **Purpose:** check whether the Dec 7 changes in version F (`9112af5`, PR #8) fixed the problems outside testers reported: finding where to add your work, a long and hard-to-read preferences form, results that didn't use the screen, and unclear order among the three suggested calls.
- **Short:** about 15 minutes, OpenCall only, one person at a time.
- **Not the full protocol** (`PROTOCOL.md`): no manual or plain-AI comparison, no baseline, no 50%-faster claim. Report it as a qualitative retest, kept apart from the earlier tests. Earlier results stay with the versions they used.
- **No AI step:** testers choose "Write it myself" and nobody presses the AI fit button, so no artwork or text goes to Google and no Gemini quota is used (keep it for the demo).

## Who

- **2–3 people.** Best: Reviewer 4 and Reviewer 3 (they reported the problems; label them **R4-F** and **R3-F**), plus **one new person** who hasn't seen OpenCall (**N1-F**), so we see first-time use too.
- Returning testers already know the site, so they will be faster for that reason alone: note it, and don't compare their times with anyone's.
- Anonymous: role only (e.g. "NYU undergraduate, Studio Art minor"), no names, emails or exact ages.

## Before each session (2 minutes)

1. Render dashboard, Events: write down the live commit.
2. Website code unchanged since version F: `git diff --stat 9112af5 <live commit> -- opencall data render.yaml requirements-render.txt .python-version` prints nothing. If it prints anything, stop: it isn't version F.
3. Open https://opencall-beta.onrender.com in a **private window** (so nothing from earlier visits is remembered) and sign in with the beta password yourself. Never show or say the password.
4. Start on the homepage. Have a timer ready (a phone stopwatch is fine). Desktop or laptop for tasks 1–4; a phone for task 5 if the tester has time.

## Consent (read aloud, tick before starting)

"We're testing the website, not you. It takes about 15 minutes. We'll take written notes and time a few steps. No audio or video recording. We won't write down your name or contact details. Nothing you type is sent to an AI service, because we're skipping the AI step. You can skip anything, stop any time, and ask us to delete your notes."

- [ ] Agrees to take part
- [ ] OK to quote their words anonymously (optional)

## Script

Read each task exactly, then stay quiet. Start the timer when you finish reading; stop it when they say they're done or reach the stated end point. If they're stuck for **2 minutes**, or ask for help, give the smallest hint you can, note it as an **assist**, and carry on.

| # | Read aloud | Ends when | What it checks |
| --- | --- | --- | --- |
| 1 | "Starting here, tell OpenCall what kinds of opportunities you're looking for, for your own work, and get to your matches. Answer only what you'd normally answer." | Results page shown | The shorter form; whether they find or need "More about you" |
| 2 | "Now show me where you would add your own artwork to OpenCall. You don't need to finish it, just get there." | They reach the "Add your work" page, or say they can't find it | Discoverability of the work step (Reviewers 3 and 4) |
| 3 | "Go back to your matches. Without clicking yet, which call would you look at first, and why?" | They name one | The new "Where to start" order (Reviewer 4) |
| 4 | "Pick one call you'd genuinely consider applying to, open it, and tell me whether you think you can apply." | They say "I choose ___" | Using the results end to end |
| 5 *(optional)* | On a phone: "Do task 1 again on this phone." | Results page shown | Phone layout |

On task 2, if they go further: they may choose "Write it myself" and type a sentence, but stop them before they upload images or press any AI button.

## Questions afterwards (read aloud; write the number and their reason)

1. How easy was it to fill in your preferences? (1 = very hard, 5 = very easy) ___ Why?
2. How easy was it to find where to add your work? (1 = very hard, 5 = very easy) ___
3. Was it clear which call to look at first? (yes / partly / no) ___ Why?
4. *(R3-F, R4-F only)* Last time you mentioned [read their earlier point from `TEST_LOG.md`]. Is that better, the same, or worse? ___
5. Anything confusing, too long or hard to read?

## Observation sheet (one per tester)

| Item | Record |
| --- | --- |
| Tester label (R3-F / R4-F / N1-F) and role | |
| Date, start time (ET) | |
| Live commit (Render Events) / code unchanged since `9112af5`? | ________ / yes / no |
| Device and browser (task 5 device) | |
| Consent: take part / quotes | ___ / ___ |
| Task 1: time; opened "More about you"? (yes / no); assists | |
| Task 2: time; found it? (yes, unaided / with assist / no); path taken (e.g. "Add my work" button, step bar, nav) | |
| Task 3: call named first; was it the "Suggested starting point"? (yes / no); their reason | |
| Task 4: call chosen; said they can apply? ; time; assists | |
| Task 5 (phone): time; anything off-screen or hard to tap? | |
| Answers to questions 1–5 | |
| Unprompted comments, hesitations, wrong turns (short exact quotes only with consent) | |
| Deviations (wrong version, AI used by mistake, site asleep, interruptions) | |

## Decided before testing: what counts as fixed

Written before any session, so the results can't move the goalposts. With 2–3 people these are signs, not proof.

- **Work step:** every tester reaches the "Add your work" page in task 2 **without an assist**.
- **Preferences form:** every tester completes task 1 without an assist, and no one says it has too many questions or is hard to read.
- **Starting point:** most testers name the "Suggested starting point" first in task 3, or give a reason that shows the order made sense to them.
- Anything else they report is recorded as new feedback, not as a pass or fail.

## Reporting

In `TEST_LOG.md` section 3, "Version F retest": one row per tester with the label, date, live commit, the task results above, ratings with their reasons, and short quotes (only with consent). Then one line per criterion: met / not met / mixed, with the counts (e.g. "2 of 3 found it without help"). Say what wasn't tested (AI steps, real applications). Don't round, average or describe it as a measured improvement.
