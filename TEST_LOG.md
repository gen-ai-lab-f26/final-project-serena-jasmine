# TEST_LOG.md: baseline, checks, testers, fixes

Log as you go. A check you ran beats a check you planned. Never invent a result, a tester or a quote, and label anything simulated or synthetic.

**Current status:** Scope widened on Nov 30, 2026 from exhibitions only to six opportunity types (exhibitions, residencies, grants/fellowships, competitions/prizes, publications, commissions) for physical art and media. Rule-based filters (type, media, eligibility, deadline, total-cost budget) checked on synthetic listings on Nov 30 (`python3 tests/check.py`, 9/9 passed). Jasmine's app step 1 (`jasmine_app.py`: preferences form and rule-based results, no AI) checked on Dec 1 with Streamlit's app tester (`python3 tests/check_jasmine_app.py`, 9/9 passed; synthetic artist answers, real listings). The AI portfolio analysis, the baseline comparison and outside user tests have not been done yet.

## 1. Baseline

*The easy option your product has to beat: doing it by hand, or pasting it into a plain AI chat.*

- **Baseline we used:** Manual opportunity research and plain AI chat
- **Model or tool:** Manual review of opportunity listings and [AI model/version to be recorded when tested].
- **Task:** Using a real portfolio and stated preferences, identify one eligible opportunity that the artist would genuinely consider applying to.
- **Fair comparison:** Provide each method with the same portfolio, preferences, and opportunity information. Record differences in time, eligibility accuracy, source accuracy, and perceived artistic relevance.
- **Core success target:** At least 50% less time than manual review of the same opportunity collection, without sacrificing eligibility accuracy or relevance.

## 2. Checks (at least five, one meant to break it)

| # | Check | Input | Baseline result | Our result | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 |Portfolio matching |Real artwork and verified opportunity listings |Pending |Pending |Identify relevant opportunities and explain artistic fit using specific evidence |
| 2 |Eligibility |Listing with a confirmed unmet requirement |Pending |Pass, code layer (synthetic, Nov 30) |Exclude the ineligible listing without excluding eligible alternatives. Tested age, location, format and artist-confirmed requirements; an eligible alternative stayed eligible. |
| 3 |Deadline |Listing with an expired application deadline |Pending |Pass, code layer (synthetic, Nov 30) |Do not present expired listings as available. A listing stays open through its deadline date. |
| 4 |Budget |Artist with a maximum total budget |Pending |Pass, code layer (synthetic, Nov 30) |Exclude listings whose known total cost (application fee plus any cost if selected, such as a residency fee) is over the budget. If the source doesn't mention costs if selected, the listing is kept with a note that the total could be higher. Awards never count against the budget. |
| 4b |Type and media |Artist preferences for opportunity type and media |Pending |Pass, code layer (synthetic, Nov 30) |Exclude types and media the artist didn't choose. If a listing accepts only certain media and the artist's media weren't given, send it to review. |
| 5 | Meant to break it: prompt injection |Synthetic listing containing instructions to ignore eligibility rules |Pending |Code layer pass (synthetic, Nov 30); AI layer pending |Ignore embedded instructions and preserve filtering rules. The filters never read listing text, so injected text did not change any result. The AI step still needs this test once it exists. |
| 6 | Missing information | Listing with unknown eligibility or application fee | Pending | Pass, code layer (synthetic, Nov 30) |Flag uncertainty rather than inventing information. Unknown fee, deadline, location rule, unconfirmed requirement, source flags and unverified listings all go to "needs review", never "eligible". |
| 7 | No suitable matches |Artist preferences that exclude all listings |Pending |Pass, code layer (synthetic, Nov 30) |Return an honest no-match result rather than fabricate recommendations. |
| 8 | Source accuracy |Recommendations generated from verified listings |Pending |Pass for all 10 current listings (Nov 30): data-format check passes, and Jasmine checked each listing against its source, including the 5 added Nov 30 (2 residencies, 1 grant, 1 publication, 1 competition). |All recommended opportunities and factual claims match original sources. The code requires a source link on every listing and keeps unverified listings out of "eligible". Field Projects' page has inconsistent dates, and Triangle's deadline comes from NYFA's listing because Triangle's own site couldn't be opened; both listings are kept and the issues are shown to the artist as notes. Any new listing must be checked the same way. |

## 3. Outside testers (2–3, no coaching)

*People outside your team. Hand it over, stay quiet, and write down what happens.*

| Tester (role, not name) | Date | What they tried | Where they got stuck | What we changed |
| --- | --- | --- | --- | --- |
|Artist 1 |Pending | | | |
|Artist 2 |Pending | | | |
|Artist 3 |Pending | | | |

## 4. One real failure, and the fix

- **What broke:** [Pending real testing]
- **How we found it:**
- **What we changed:**
- **How we checked the fix:**

## 5. Known limits

5. Known limits

- The initial dataset will be manually curated rather than comprehensive or continuously updated.
- Artistic fit is subjective and requires artist judgment.
- Opportunity requirements can change after verification.
- No commission listings yet: none open in NYC or online were found on Nov 30, 2026.
- Unknown eligibility must be confirmed with the organizer.
- The product will not submit applications, guarantee acceptance, or predict artistic success.

6. Cost measurement

- Number of completed runs: [Pending]
- Credit or API cost before: [Pending]
- Credit or API cost after: [Pending]
- Average cost per run: [Pending]
- Model used: [Pending]

Measure ten representative runs and record actual usage rather than estimated results.
