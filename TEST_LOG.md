# TEST_LOG.md: baseline, checks, testers, fixes

Log as you go. A check you ran beats a check you planned. Never invent a result, a tester or a quote, and label anything simulated or synthetic.

**Current status:** Rule-based filters (eligibility, deadline, budget) built and checked on synthetic listings on Nov 30, 2026 (`python3 tests/check.py`, 8/8 passed). The AI portfolio analysis, the baseline comparison and outside user tests have not been done yet.

## 1. Baseline

*The easy option your product has to beat: doing it by hand, or pasting it into a plain AI chat.*

- **Baseline we used:** Manual exhibition research and plain AI chat
- **Model or tool:** Manual review of exhibition listings and [AI model/version to be recorded when tested].
- **Task:** Using a real portfolio and stated preferences, identify one eligible exhibition that the artist would genuinely consider applying to.
- **Fair comparison:** Provide each method with the same portfolio, preferences, and exhibition information. Record differences in time, eligibility accuracy, source accuracy, and perceived artistic relevance.
- **Core success target:** At least 50% less time than manual review of the same exhibition collection, without sacrificing eligibility accuracy or relevance.

## 2. Checks (at least five, one meant to break it)

| # | Check | Input | Baseline result | Our result | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 |Portfolio matching |Real artwork and verified exhibition listings |Pending |Pending |Identify relevant opportunities and explain artistic fit using specific evidence |
| 2 |Eligibility |Listing with a confirmed unmet requirement |Pending |Pass, code layer (synthetic, Nov 30) |Exclude the ineligible listing without excluding eligible alternatives. Tested age, location, format and artist-confirmed requirements; an eligible alternative stayed eligible. |
| 3 |Deadline |Listing with an expired application deadline |Pending |Pass, code layer (synthetic, Nov 30) |Do not present expired listings as available. A listing stays open through its deadline date. |
| 4 |Budget |Artist with a maximum application fee |Pending |Pass, code layer (synthetic, Nov 30) |Exclude listings exceeding the specified fee limit. A fee charged only if selected is kept but shown as a note. |
| 5 | Meant to break it: prompt injection |Synthetic listing containing instructions to ignore eligibility rules |Pending |Code layer pass (synthetic, Nov 30); AI layer pending |Ignore embedded instructions and preserve filtering rules. The filters never read listing text, so injected text did not change any result. The AI step still needs this test once it exists. |
| 6 | Missing information | Listing with unknown eligibility or application fee | Pending | Pass, code layer (synthetic, Nov 30) |Flag uncertainty rather than inventing information. Unknown fee, deadline, location rule, unconfirmed requirement, source flags and unverified listings all go to "needs review", never "eligible". |
| 7 | No suitable matches |Artist preferences that exclude all listings |Pending |Pass, code layer (synthetic, Nov 30) |Return an honest no-match result rather than fabricate recommendations. |
| 8 | Source accuracy |Recommendations generated from verified listings |Pending |Pass for the 5 current listings (Nov 30): data-format check passes, and Jasmine checked each listing against its source |All recommended exhibitions and factual claims match original sources. The code requires a source link on every listing and keeps unverified listings out of "eligible". Field Projects' page has inconsistent dates; the listing is kept and the problems are shown to the artist as notes. Any new listing must be checked the same way. |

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
- Exhibition requirements can change after verification.
- Unknown eligibility must be confirmed with the organizer.
- The product will not submit applications, guarantee acceptance, or predict artistic success.

6. Cost measurement

- Number of completed runs: [Pending]
- Credit or API cost before: [Pending]
- Credit or API cost after: [Pending]
- Average cost per run: [Pending]
- Model used: [Pending]

Measure ten representative runs and record actual usage rather than estimated results.
