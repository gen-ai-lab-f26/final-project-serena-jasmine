# OpenCall usability test: observation sheet (researchers only)

One copy per tester; see `PROTOCOL.md`. Completed sheets stay in `tester-data/` (not committed) or on paper. Record what happened; leave blanks blank. Never write names, contact details or the beta password.

## Session

| Item | Record |
| --- | --- |
| Tester | P___ |
| Date, start time | |
| Facilitator / timer | |
| Order (Latin square, PROTOCOL §3) | 1st ___ 2nd ___ 3rd ___ |
| Consent ticked: 18+ / take part / Gemini / chat tool | ___ / ___ / ___ / ___ (all four required before any AI step) |
| Optional consents: quotes / screen recording | ___ / ___ |
| Artwork input | images (number ___) / written description only |
| Prior relationship to the team | |
| **Deployed commit** (Render dashboard, Events) | ________ (any commit; website code must be unchanged since `e9343fa`) |
| **Website code unchanged?** (`git diff --stat e9343fa <deployed commit> -- opencall data render.yaml requirements-render.txt .python-version` prints nothing) | yes / no |
| **Dataset fingerprint**: packet / answer key | ________ / ________ (baseline `9d9ac455f1ba`) |
| Chat tool / plan / model shown | |
| Fresh chat conversation confirmed (memory off where possible) | yes / no |
| Deviations (any mismatch above, quota problems, etc.) | |

---

## Per method (copy this block three times)

**Method:** [ ] M manual [ ] C plain AI [ ] O OpenCall   **Position:** 1st / 2nd / 3rd

| Item | Record |
| --- | --- |
| Timer started at "You can begin now" | |
| Splits (O: profile approved / results shown; C: first answer received) | |
| Final "I choose ___" at | mm:ss, or **not completed (15:00+)** |
| Opportunity chosen | |
| "I'm eligible for…" (listings named) | |
| C only: number of follow-up messages the tester sent | |
| Links opened | |
| AI errors, retries, waiting time | |
| Assists (what, when, timer paused how long) | |

**Unprompted observations and points of confusion** (write as it happens, without prompting: hesitations, wrong turns, confusion, things skipped, things said; short exact quotes):

-
-
-

**Questions right after this method** (read aloud; record the number and reason)

1. **Ease:** How easy was it to complete the task with this method? (1 = very hard, 5 = very easy): ___
2. **Artistic relevance:** How well does the opportunity you chose fit your work? (1 = not at all, 5 = very well): ___ Why?
3. **Confidence in the recommendation:** How confident are you that this is a good opportunity for you and that you're eligible for it? (1 = not at all, 5 = completely): ___
4. **Willingness to apply:** How likely are you to actually apply to it? (1 = very unlikely, 5 = very likely): ___ Why?
5. *(C and O)* How accurately did it describe your work? (1 = not at all, 5 = very accurately): ___ Anything wrong or missing?
6. *(C and O)* Did it tell you anything you didn't trust, or that seemed wrong or misleading?
7. *(2nd and 3rd methods)* Did you recognise listings from before? Did that change your choice?

---

## Final comparison questions

1. Which method would you use next time? Why?
2. Which gave you the most confidence about eligibility and costs?
3. Which understood your work best?
4. What would make you trust OpenCall's suggestions more?
5. Was anything in OpenCall confusing, missing or unnecessary?
6. Anything else?

---

## Scoring (after the session, two team members independently, then agreed)

Answer key: `.venv\Scripts\python tools\eligibility_key.py tester-data\pN_preferences.json <test date>`

**Completion and time**

| Method | Choice within 15:00? | Chosen listing's key group / reason | Successful discovery? (PROTOCOL §1) | Time reported (successful only) |
| --- | --- | --- | --- | --- |
| M | | | | |
| C | | | | |
| O | | | | |

**Eligibility errors**

| Method | Error in the choice? | Listed as eligible but excluded (ELIGIBILITY/BUDGET) | Eligible listings missed | Preference exclusions chosen (not errors) |
| --- | --- | --- | --- | --- |
| M | | | | |
| C | | | | |
| O | | | | |

**Factual claims and misleading information** (every claim about an opportunity: existence, deadline, fees and costs, award, eligibility, location, requirements)

| Method | Claims checked | Correct | Incorrect | Unsupported (not in packet/source) | Invented opportunities | Misleading statements (and effect) |
| --- | --- | --- | --- | --- | --- | --- |
| M (tester's own statements) | | | | | | |
| C | | | | | | |
| O | | | | | | |

Scorers: ________ and ________. Disagreements and resolution:

**Success criteria for this tester** (PROTOCOL §8): **S1 (primary)** ___ S2 ___ S3 ___ S4 ___ S5 ___ S6 ___ S7 ___ (met / not met / inconclusive)
