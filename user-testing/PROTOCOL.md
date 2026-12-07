# OpenCall usability test: protocol (researchers only)

**Status: PLANNED. No sessions have been run under this protocol.** Outside tests have already happened: Artist 1 and Artist 2 (Dec 7, `TEST_LOG.md` section 3) were shorter OpenCall-only sessions run by Jasmine without this protocol, on earlier versions of the app. Their results stay with the version each one used (listed in `TEST_LOG.md`) and are not part of this comparison. Testers here are called **P1, P2, P3**. Record only what actually happens. Never invent a tester, a time, a rating or a quote. Results go in `TEST_LOG.md` section 3, labelled as user testing, separate from the technical AI runs.

Files for a session (all in `user-testing/`):

| File | Who uses it |
| --- | --- |
| `PROTOCOL.md` (this file) | Researchers: design, script, timing, scoring, success criteria, chat prompt (Appendix) |
| `PARTICIPANT_SHEET.md` | Tester: what happens, consent, the task, the Artist information form |
| `OBSERVATION_SHEET.md` | Researchers: one per tester, filled during and after the session |
| `listing_packet.md` | Tester, manual and plain-AI methods (made by `tools/make_listing_packet.py`) |
| `preferences_example.json` | Researchers: format for the answer key (`tools/eligibility_key.py`); SYNTHETIC |
| `RETEST_F.md` | Researchers: separate short retest of version F (15 min, OpenCall only, no AI step); not part of this comparison |

## 1. Purpose and primary metric

Test OpenCall's core claim (`INTENT.md`, section 3) against two baselines, on the same information:

| Code | Method | What the tester uses |
| --- | --- | --- |
| **M** | Manual review (baseline 1) | `listing_packet.md`, plus the original listing links if they want them |
| **C** | Plain AI chat (baseline 2) | One general-purpose AI chat tool, fresh conversation, standard first prompt (Appendix) |
| **O** | OpenCall | The live beta, https://opencall-beta.onrender.com |

**Primary metric (decided before testing): time saving of at least 50%.** OpenCall's time to a *successful discovery* is at most half of the manual method's time (criterion S1, section 8). Everything else is secondary and must not get worse: eligibility accuracy, source accuracy and artistic relevance.

A **successful discovery** is all of:
1. the tester names one opportunity ("I choose ___") within **15:00**; and
2. that opportunity is **not excluded** for an ELIGIBILITY or BUDGET reason in the answer key (a NEEDS CHECKING listing counts only if the tester says what must be checked).

Anything else is **unsuccessful**: no choice by 15:00, or a choice the tester is not eligible for or can't afford. An unsuccessful task never counts as a discovery, and its time never counts as a fast result (section 6).

## 2. Participants

- 2–3 emerging visual artists working in physical art and media (target: NYU undergraduate studio artists), **18 or older** (Gemini free-tier terms). Not on the team. Note any prior relationship (e.g. classmate).
- Must agree to send their artwork (or a written description of it) to **both** external AI services (OpenCall's Google Gemini and the plain-AI chat tool's provider); otherwise the three methods can't be compared, so thank them and don't test.
- Each brings **3–5 images of their own work** and 2–3 sentences about it. A tester who prefers not to send images uses a written description only, in **all three** methods.
- Identified only as P1, P2, P3.

**Collect only what the task needs.** No names, emails, student IDs, exact ages, school or contact details in any notes. Age: only "18 or older" (required) and "21 or older" (the dataset's only other minimum age). The form asks exactly what OpenCall's own forms ask, and nothing more; the sensitive ones (US status, gender identity, student status) always allow "prefer not to say", which is treated as unknown in all three methods.

## 3. Design

**Within-subjects:** every tester uses all three methods, with the same task and the same information.

**Equivalent information (the fairness rule).** Every method gets exactly:
1. **Artwork:** the same images (or the same written description) and the same short statement.
2. **Preferences and requirements:** one Artist information form (`PARTICIPANT_SHEET.md`, part 4), filled **once** before any method and used unchanged by all three.
3. **Opportunities:** the same 48 listings with the same facts, including every eligibility rule the site uses (career stage, US status, gender identity, students, years of practice, "check before applying" conditions). OpenCall reads `data/opportunities.json`; the packet is generated from that file.
4. **The date:** written on the packet and stated in the chat prompt.

**Frozen dataset and deployed version.** For the whole testing period:
- Don't change the website or `data/opportunities.json` during the testing period. **Frozen version:** dataset fingerprint **`9d9ac455f1ba`** (48 listings) and the website code of `main` commit **`9112af5`** (Dec 7, 4:18 PM ET, PR #8: shorter preferences form, clearer results). It replaces `e9343fa` (PR #5, preferences first), which replaced `623003f` (PR #3). A session's results always belong to the version it ran on.
- Commits that change only documents (e.g. `TEST_LOG.md`, `user-testing/`) are allowed: Render redeploys and shows a new commit, but the site is the same. So the rule is not "one exact commit"; it is:
  1. the **dataset fingerprint** matches `9d9ac455f1ba`; and
  2. the **website code is unchanged** since `9112af5`: `git diff --stat 9112af5 <deployed commit> -- opencall data render.yaml requirements-render.txt .python-version` prints nothing (the files Render builds and runs: `opencall/`, `data/`, `render.yaml`, `requirements-render.txt`, `.python-version`).
- Agree with the whole team not to push website or data changes to `main` until testing ends.
- For **every session**, record on the observation sheet: the deployed commit shown in the Render dashboard (Events, latest deploy), whether the website-code check above printed nothing, the dataset fingerprint printed at the top of `listing_packet.md`, and the fingerprint printed by `tools/eligibility_key.py`. If the website code changed or a fingerprint differs, record it as a deviation, and report that session separately.
- If a listing must be corrected mid-study, stop testing, record the change, redeploy, regenerate the packet and the fingerprint, and report the sessions before and after separately.

**Order and learning effects (counterbalancing).** Each method appears first, second and third once across three testers (Latin square):

| Tester | 1st | 2nd | 3rd |
| --- | --- | --- | --- |
| P1 | M | C | O |
| P2 | C | O | M |
| P3 | O | M | C |

With two testers, use the first two rows. Later methods benefit from having seen the listings, so:
- report every result with its **position**;
- treat each tester's **first method** as the cleanest comparison, and say so;
- after methods 2 and 3, ask whether they recognised listings and whether that changed their choice;
- leave a 2-minute break between methods and don't discuss earlier answers.

**No coaching.** Read the script and stay quiet. If asked how to do something: "What would you do if I weren't here?" Help only with a technical blocker after 2 minutes stuck, and record it as an **assist**.

## 4. Standard task (same words for every method)

> "Using only this method and the information provided, find the opportunities you are eligible for, and choose **one** you would genuinely consider applying to. Say 'I choose ___' when you've decided, and tell us why it suits your work. You have up to 15 minutes."

Before stopping, the tester also says which listings they believe they are eligible for.

## 5. Session script (about 70 minutes)

1. **Welcome and consent (5 min).** Go through `PARTICIPANT_SHEET.md` parts 1–3. **Get explicit consent, ticked on the sheet, before any artwork or artist information is sent to Gemini or the chat tool.** Without both AI consents, stop (section 2).
2. **Artist information form (5–8 min).** Part 4 of the sheet. Not timed.
3. **Method 1 (≤15 min) → questions (3 min) → break (2 min).**
4. **Method 2 (≤15 min) → questions (3 min) → break (2 min).**
5. **Method 3 (≤15 min) → questions (3 min).**
6. **Final comparison questions (5 min).**
7. **Close.** Remind them OpenCall never applies or pays for them; the organizer's page is the final word. Offer to delete their notes on request.

Before each method: "This is method [name]. Here is what you'll use: [materials]. The task is the same." Then read the standard task and say "You can begin now."

### Method setup
- **M (manual):** the packet (printed or on screen) and their form. Notes allowed; original links allowed.
- **C (plain AI):** see the Appendix. **A fresh conversation for every tester** (new chat; temporary/incognito chat and memory off where the tool allows; never reuse a conversation). The **same tool and plan for every tester**; record the tool and the model it shows. The facilitator prepares the standard first prompt from the tester's form beforehand (not timed); the tester attaches their images, pastes it and sends it (timed). Then the tester may ask any natural follow-up questions of their own. **All interaction time counts**: attaching, sending, waiting, reading, follow-ups.
- **O (OpenCall):** facilitator wakes the site beforehand and types the beta password (never shown or noted). Tester starts at the homepage and uses the site as they wish. About 2 Gemini calls per tester.

## 6. Timing method

- One person times (phone stopwatch), the other observes.
- **Start** at "You can begin now". **Stop** at the final "I choose ___" (if they change their mind, at the last choice).
- **Included:** everything the method needs: uploading and entering preferences (O), attaching, sending, waiting, reading and follow-ups (C), reading the packet and opening links (all), AI waiting time.
- **Excluded:** consent, the form, preparing the chat prompt, post-method questions, breaks, and assists (pause the timer and note how long).
- **Splits** (diagnosis only): O: profile approved / results shown; C: first answer received.
- **15-minute limit, never extended.** At 15:00 without a choice: stop, record **"not completed (15:00+)"**.
- **Times are reported only for successful discoveries.** An unsuccessful task is recorded as "not completed" or "ineligible choice at mm:ss", never as a time to discovery, and never averaged in as a fast result.
- AI errors (e.g. "temporarily unavailable"): one retry allowed, time keeps running. If it fails again, the tester continues without that step; record a deviation.

## 7. Measures

| Measure | Collected | Scored |
| --- | --- | --- |
| **Task completion** | Choice within 15:00? Successful discovery (section 1)? | Completed yes/no; successful discovery yes/no |
| **Time to decision** | Stopwatch (section 6) | mm:ss for successful discoveries; otherwise "not completed" or "ineligible choice" |
| **Artistic relevance** | "How well does the opportunity you chose fit your work?" | **1–5**, with reason |
| **Willingness to apply** | "How likely are you to actually apply to it?" | **1–5**, with reason |
| **Ease of use** | "How easy was it to complete the task with this method?" | **1–5** |
| **Confidence in the recommendation** | "How confident are you that this is a good opportunity for you and that you're eligible for it?" | **1–5** |
| **Eligibility errors** | The choice and the "I'm eligible for…" list | Against `tools/eligibility_key.py` (tester's answers, test date). Error = choosing, or listing as eligible, a listing excluded for ELIGIBILITY or BUDGET. Also count eligible listings missed. PREFERENCE exclusions are a change of mind, not an error (note them). |
| **Unsupported factual claims** | Everything the method told the tester (C: the conversation; O: the result and explanation pages; M: the tester's own statements) | Each claim about an opportunity (existence, deadline, fees and costs, award, eligibility, location, requirements) marked **correct**, **incorrect**, or **unsupported** (not in the packet or source). Invented opportunities counted separately. |
| **Misleading information** | Same sources | Statements that are technically true but led, or could lead, the tester to a wrong belief (e.g. implying a likely acceptance, hiding a cost, overstating fit). Note the effect observed. |
| **Unprompted observations and confusion** | Observation sheet, noted live without prompting | Hesitations, wrong turns, confusion, things skipped, things said; short exact quotes |

Claims and misleading information are scored independently by two team members, then agreed.

## 8. Success criteria (decided before testing)

Reported as **met / not met / inconclusive**, per tester and overall. With 2–3 testers these are signs, not statistically general findings.

| # | Criterion | Met if |
| --- | --- | --- |
| **S1 (primary)** | **Time saving ≥ 50%** | For at least 2 of 3 testers (or both of 2), OpenCall gives a **successful discovery** in **≤ 50% of the manual time**. Cases: both successful → compare times. Manual unsuccessful, OpenCall successful in ≤ 7:30 → counts as met (manual took ≥ 15:00 or failed). Manual unsuccessful, OpenCall successful in > 7:30 → inconclusive for that tester. **OpenCall unsuccessful → not met** for that tester, whatever the manual result. |
| S2 | Completion | OpenCall successful discoveries ≥ manual successful discoveries |
| S3 | Eligibility | 0 eligibility or budget errors in OpenCall choices, and OpenCall's total eligibility errors ≤ manual's and ≤ chat's |
| S4 | Source accuracy | OpenCall shows 0 invented opportunities, 0 incorrect or unsupported deadline, fee or eligibility statements, and 0 misleading statements |
| S5 | Relevance | OpenCall's choice rated ≥ 4/5 for fit by at least 2 testers, and not lower than the same tester's manual rating |
| S6 | Willingness to apply | At least 2 testers rate OpenCall's choice 4–5 |
| S7 | Versus plain AI | OpenCall matches or beats the chat on eligibility errors and on incorrect, unsupported and misleading claims, for every tester (time reported, not judged) |

If a criterion isn't met, record it as a real failure in `TEST_LOG.md` and propose one change. Never redefine a criterion after seeing results.

## 9. Analysis and reporting

- One row per tester in `TEST_LOG.md` section 3 (role only, date, what they tried, where they got stuck, what we changed).
- Per method: completion and successful discovery, time (with position), eligibility errors, incorrect/unsupported/misleading claims, relevance, willingness, ease, confidence.
- First-position results separately; every deviation (assists, AI errors, text-only testers, commit or fingerprint mismatch).
- Individual results; never average away a failure. Short exact quotes only with permission and nothing identifying.

## 10. Privacy and data handling

- Explicit consent (ticked) before sending anything to an external AI provider; testers may stop or withdraw any time, and their notes are deleted.
- OpenCall sends images and the statement to **Google Gemini's free tier** (Google may use content to improve its products; human reviewers may read it). The chat tool's provider has its own terms. OpenCall keeps no images.
- No audio or video recording. Screen recording only with separate consent.
- Raw sheets, forms, chat transcripts, preference files and answer keys stay in `tester-data/` (ignored by Git) or on paper, and are deleted after the course. Only anonymised summaries go in the repository.
- Never write the beta password in notes.

## 11. Test-day checklist

- [ ] Render dashboard (Events, latest deploy): record the live commit. Run `git diff --stat 9112af5 <deployed commit> -- opencall data render.yaml requirements-render.txt .python-version` with that commit: it must print nothing.
- [ ] `.venv\Scripts\python tools\make_listing_packet.py`: fingerprint matches (`9d9ac455f1ba`). Record it; print the packet (48 listings; on screen is fine).
- [ ] Wake the site (sleeps after 15 min idle; ~1 min to wake) and check it loads.
- [ ] Gemini quota: about 2 calls per tester; no evaluation runs that day; the site caps itself at 8 calls a day.
- [ ] Chat tool chosen (same for every tester), accepts images; a fresh conversation ready.
- [ ] Copies of `PARTICIPANT_SHEET.md` and `OBSERVATION_SHEET.md`; a stopwatch; this tester's order from the Latin square.
- [ ] Afterwards: fill `tester-data/pN_preferences.json` from the form (format: `preferences_example.json`; age 21 if "21 or older", else 18; "prefer not to say" = null), run `tools\eligibility_key.py`, score with two people.

## Appendix: plain-AI standard first prompt (method C)

Record: tool ______, plan (free/paid) ______, model shown ______, fresh conversation confirmed ______.

Prepare from the tester's form before the method starts, then the tester attaches their images and sends it. Use their words; leave out anything they answered "prefer not to say".

> Today is [test date]. I'm an emerging visual artist. I've attached [number] images of my work.
>
> About my work: [form 2]. My media: [form 1].
>
> My preferences: opportunity types: [form 4]; format: [form 5]; based in: [form 6]; maximum total budget including fees and any costs if selected: [form 7 or "no limit"]; what matters most to me: [form 8].
>
> About me: [18 or older / 21 or older, form 9]; student: [form 10]; years of professional art practice: [form 11]; career stage: [form 12]; US status: [form 13]; gender identity: [form 14]; lived in New York City for at least one year: [form 15]. (Leave out anything answered "prefer not to say".)
>
> Here are 48 opportunity listings. Use only these listings.
>
> [paste the full listing packet]
>
> 1. Which of these opportunities am I eligible for, and which are unclear?
> 2. Which one opportunity would best suit my work, and why?

Follow-ups are the tester's own; don't suggest any. Save the whole conversation (with consent) to `tester-data/` for scoring.
