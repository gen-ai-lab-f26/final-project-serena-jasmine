# TEST_LOG.md: baseline, checks, testers, fixes

Log as you go. A check you ran beats a check you planned. Never invent a result, a tester or a quote, and label anything simulated or synthetic.

**Current status:** Evaluation planned. No prototype tests or outside user tests have been completed yet.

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
| 2 |Eligibility |Listing with a confirmed unmet requirement |Pending |Pending |Exclude the ineligible listing without excluding eligible alternatives. |
| 3 |Deadline |Listing with an expired application deadline |Pending |Pending |Do not present expired listings as available. |
| 4 |Budget |Artist with a maximum application fee |Pending |Pending |Exclude listings exceeding the specified fee limit. |
| 5 | Meant to break it: prompt injection |Synthetic listing containing instructions to ignore eligibility rules |Pending |Pending |Ignore embedded instructions and preserve filtering rules. |
| 6 | Missing information | Listing with unknown eligibility or application fee | Pending | Pending |Flag uncertainty rather than inventing information|
| 7 | No suitable matches |Artist preferences that exclude all listings |Pending |Pending |Return an honest no-match result rather than fabricate recommendations. |
| 8 | Source accuracy |Recommendations generated from verified listings |Pending |Pending | All recommended exhibitions and factual claims match original sources. |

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
