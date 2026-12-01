# AGENTS.md: rules for your coding agent

Your agent reads this file first. Keep it short and current.

## Project

- **What this builds:** OpenCall is an AI-powered discovery platform that helps emerging visual artists working in physical art and media find relevant, eligible, and affordable opportunities (exhibitions, residencies, grants/fellowships, competitions/prizes, publications and commissions) based on their artwork, preferences and budget.
- **Who it's for:** see `INTENT.md`
- **Stack:** Proposed: Python, Streamlit, a multimodal AI model through OpenRouter or an approved Icecube model, and a structured JSON opportunity dataset. Confirm environment compatibility before implementation.
- **Product Page:** `docs/index.md`, plain Markdown that GitHub Pages turns into the team's public page. Fill it only with facts from `INTENT.md` and `TEST_LOG.md`, and leave a [bracket] where the team has no answer yet.

## Commands

- **Install:** `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt` (the filters need only the Python standard library for now)
- **Run:** `python3 -m opencall.filters` (prints the rule-based filter results for an example artist profile; no interface yet)
- **Check:** `python3 tests/check.py`
- **Jasmine's app:** `streamlit run jasmine_app.py` (form and rule-based results; no AI yet). Check it with `python3 tests/check_jasmine_app.py`.

## Files

- `data/opportunities.json`: curated real opportunities of all six types. Field meanings are in its `schema_notes`. Set `human_verified` to true only after a person checks the listing against its `source_url`. Use `review_flags` for problems that still need checking (they block the listing) and `source_notes` for problems a person has already reviewed (shown as notes only).
- `opencall/filters.py`: rule-based checks (no AI) for opportunity type, media, eligibility, deadline and total-cost budget.
- `tests/check.py`: checks matching `TEST_LOG.md` section 2, run on synthetic listings.
- `jasmine_app.py`: Jasmine's Streamlit app (one of two team prototypes being compared).
- `tests/check_jasmine_app.py`: fills in Jasmine's app form automatically and checks the results match the filters.

## Rules

1. **Plan first.** Before changing more than one file, propose a short plan and wait for a yes.
2. **Small changes.** One change at a time, small enough to explain in a sentence.
3. **Explain it.** Say what changed, why, what could break, and how you checked it.
4. **Check your work.** Run the checks and record the results in `TEST_LOG.md`. Never invent a result.
5. **No secrets in code.** Read keys from `.env`. Add new variable names to `.env.example`, never their values.
6. **Ask before acting on the world.** Don't send messages, spend money or publish anything without a person's OK.
7. **Stop when stuck.** If a fix fails twice, stop, say what failed, and ask before trying a third way.
8. Use real opportunity data. Every recommended opportunity must come from the verified dataset and include an original source URL. Never invent opportunities, deadlines, fees, awards, or eligibility requirements.
9. Separate AI from deterministic checks. Use AI to interpret artwork and explain artistic fit. Use traditional code to enforce confirmed eligibility requirements, deadlines, and budget limits.
10. Handle uncertainty honestly. Flag missing or ambiguous requirements for human review. Never present unknown eligibility as confirmed eligibility or predict acceptance.
11. Protect artists' privacy. Do not commit private portfolios, personal information, or identifiable user-testing records. Do not publish artwork without permission.
12. Preserve human control. Artists must be able to review and correct AI interpretations and verify each opportunity's original requirements before applying.
13. Evaluate fairly. Use equivalent information for baseline comparisons. Distinguish planned tests from completed tests, synthetic cases from real users, technical verification from usability observations, and measured results from assumptions.
14. Use Git carefully. Inspect changes before committing, preserve teammates' work, and ask for approval before committing or pushing. Never rewrite shared history without authorization.

## Development Priorities

1. Verified opportunity and eligibility checks
2. Portfolio upload and AI visual interpretation
3. Artist review and correction of their profile
4. Personalized opportunity matching
5. A simple interactive interface
6. Independent user testing and evidence-driven improvements

Do not add accounts, payments, automated applications, social networking, or other nonessential features before the core workflow works reliably.
