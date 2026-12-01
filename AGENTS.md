# AGENTS.md: rules for your coding agent

Your agent reads this file first. Keep it short and current.

## Project

- **What this builds:** OpenCall is an AI-powered discovery platform that helps emerging visual artists working in physical art and media find relevant, eligible, and affordable opportunities (exhibitions, residencies, grants/fellowships, competitions/prizes, publications and commissions) based on their artwork, preferences and budget.
- **Who it's for:** see `INTENT.md`
- **Stack:** Two prototypes are being compared before the team picks the final product. Both use Python, the structured JSON opportunity dataset and the same rule-based filters (`opencall/filters.py`).
  - **Jasmine's prototype:** Streamlit (`jasmine_app.py`). Preferences form and rule-based results; no AI yet.
  - **Serena's prototype:** Flask with hand-written HTML/CSS (Jinja templates, no JavaScript framework, no database), plus the OpenAI API (Responses API, official `openai` library, default model `gpt-6-luna`) for image-based profile drafting and fit explanations.
- **Product Page:** `docs/index.md`, plain Markdown that GitHub Pages turns into the team's public page. Fill it only with facts from `INTENT.md` and `TEST_LOG.md`, and leave a [bracket] where the team has no answer yet.

## Commands

One environment and one `requirements.txt` cover both prototypes.

- **Install (Windows):** `py -m venv .venv` then `.venv\Scripts\python -m pip install -r requirements.txt`
- **Install (Mac/Linux):** `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`
- **Run Jasmine's prototype:** `.venv\Scripts\python -m streamlit run jasmine_app.py` (Mac/Linux: `.venv/bin/streamlit run jasmine_app.py`)
- **Run Serena's prototype:** `.venv\Scripts\python run.py` (Mac/Linux: `.venv/bin/python run.py`), then open http://127.0.0.1:5000
- **Run the filters alone:** `.venv\Scripts\python -m opencall.filters` (prints results for an example artist profile)
- **Check (filters):** `.venv\Scripts\python tests\check.py`
- **Check (Jasmine's prototype):** `.venv\Scripts\python tests\check_jasmine_app.py`
- **Check (Serena's prototype):** `.venv\Scripts\python tests\check_web.py` (website) and `.venv\Scripts\python tests\check_ai.py` (uploads, profiles and AI steps with fake responses: no paid calls)
- **AI key (Serena's prototype):** put `OPENAI_API_KEY=...` in `.env` (never committed). Without it the app runs in manual-profile mode. Optional `OPENCALL_MODEL` (default `gpt-6-luna`). Never use class-managed keys without permission.
- On Windows, use `py` or the `.venv` Python, not `python`/`python3`, which may open the Microsoft Store instead.

## Files

- `data/opportunities.json`: curated real opportunities of all six types. Field meanings are in its `schema_notes`. Set `human_verified` to true only after a person checks the listing against its `source_url`. Use `review_flags` for problems that still need checking (they block the listing) and `source_notes` for problems a person has already reviewed (shown as notes only).
- `opencall/filters.py`: rule-based checks (no AI) for opportunity type, media, eligibility, deadline and total-cost budget. Shared by both prototypes.
- `tests/check.py`: checks matching `TEST_LOG.md` section 2, run on synthetic listings.

Jasmine's prototype:

- `jasmine_app.py`: Jasmine's Streamlit app (one of two team prototypes being compared).
- `tests/check_jasmine_app.py`: fills in Jasmine's app form automatically and checks the results match the filters.

Serena's prototype:

- `opencall/web.py`: the Flask website. It calls `load_listings`, `filter_listings` and `check_listing` and never re-implements or overrides them. Preferences are kept only in the browser session.
- `opencall/templates/`, `opencall/static/opencall.css`: page layouts and styling.
- `opencall/static/art/artwork.json`: landing-page artwork. Only list images the team owns or has permission to show, with alt text and a credit. Empty slots show OpenCall's own abstract tiles (`_art_tiles.html`).
- `opencall/portfolio.py`: checks uploaded images (1–5, JPEG/PNG/WebP, 8 MB each), removes metadata and resizes them, in memory only.
- `opencall/profile.py`: the editable artist profile; keeps visual observations separate from interpretations. Nothing is matched until the artist approves it.
- `opencall/ai.py`: OpenAI client (key from `.env`, strict JSON output, `store=False`, plain-English errors). Logs only numbers (tokens, estimated cost from the published price, outcome) to `logs/ai_usage.jsonl`, never content.
- `opencall/matching.py`: AI fit explanations for listings the filters did not exclude. Code drops invented or excluded IDs, quotes not found word for word in the profile or listing, and scores, percentages, acceptance predictions or prestige claims. The AI never changes a status.
- `tests/check_web.py`: website checks (W1–W9 in `TEST_LOG.md`) using Flask's test client.
- `tests/check_ai.py`: checks A1–A11 in `TEST_LOG.md`, using a fake AI client.
- `run.py`: starts the website on this computer only (127.0.0.1:5000).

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
