# AGENTS.md: rules for your coding agent

Your agent reads this file first. Keep it short and current.

## Project

- **What this builds:** OpenCall is an AI-powered discovery platform that helps emerging visual artists working in physical art and media find relevant, eligible, and affordable opportunities (exhibitions, residencies, grants/fellowships, competitions/prizes, publications and commissions) based on their artwork, preferences and budget.
- **Who it's for:** see `INTENT.md`
- **Stack:** Two prototypes are being compared before the team picks the final product. Both use Python, the structured JSON opportunity dataset and the same rule-based filters (`opencall/filters.py`).
  - **Jasmine's prototype:** Streamlit (`jasmine_app.py`). Preferences form and rule-based results; no AI yet.
  - **Jasmine's website:** plain HTML/CSS/JavaScript in `docs/app/`, served by GitHub Pages at https://gen-ai-lab-f26.github.io/final-project-serena-jasmine/app/. Runs the same rules in the browser (`filters.js`). Visitors never need an API key. It also shows opportunities found by Jasmine's AI web search agent (`data/ai_finds.json`), tagged "Found by AI, not verified".
  - **Jasmine's AI agent:** `tools/find_opportunities.py`, run in the Icecube cube with the class OpenRouter credits. Searches the web with OpenRouter's web plugin and saves checked, unverified finds to `data/ai_finds.json`.
  - **Serena's prototype:** Flask with hand-written HTML/CSS (Jinja templates, no JavaScript framework, no database), plus an AI provider layer (`opencall/providers/`). Default: Google Gemini on the free tier (official `google-genai` library, model `gemini-3.5-flash-lite`). OpenAI (`gpt-6-luna`, paid) remains available only if `.env` selects it; the app never falls back on its own.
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
- **Try Jasmine's website locally:** `.venv\Scripts\python -m http.server 8000`, then open http://localhost:8000/docs/app/?data=/data/opportunities.json
- **Run Jasmine's AI agent (in the cube; spends about 1 cent of class credit per search, asks first):** `python3 tools/find_opportunities.py`
- **Check (Jasmine's AI agent):** `.venv\Scripts\python tests\check_websearch.py` (fake server only: no AI calls, no credits)
- **Check (Jasmine's website):** `.venv\Scripts\python tests\check_website.py` (needs Node.js) and `.venv\Scripts\python tests\check_website_browser.py` (needs `pip install playwright` and Chrome). AI parts use a local fake server: nothing is sent and nothing is charged.
- **Check (Serena's prototype):** `.venv\Scripts\python tests\check_web.py` (website), `.venv\Scripts\python tests\check_gemini.py` (Gemini provider and provider layer) and `.venv\Scripts\python tests\check_ai.py` (uploads, profiles and AI steps via the OpenAI provider). All AI checks use fake responses: nothing is sent and nothing is charged.
- **AI usage report:** `.venv\Scripts\python tools\usage_report.py` (calls, outcomes, tokens, latency, actual and paid-equivalent cost, full runs).
- **AI key (Serena's prototype):** put `GEMINI_API_KEY=...` in `.env` (never committed), created in Google AI Studio in a Cloud project **without billing** so it stays free. Without a key the app runs in manual-profile mode. Optional: `OPENCALL_MODEL`, `AI_PROVIDER` (`gemini` default, `openai`), `OPENCALL_BILLING`, `OPENCALL_MAX_CALLS_PER_MINUTE` (default 10 on the free tier). Never use class-managed keys without permission. Gemini free-tier terms: content may be used to improve Google products and read by human reviewers; users must be 18+; the consent screen says so.
- On Windows, use `py` or the `.venv` Python, not `python`/`python3`, which may open the Microsoft Store instead.

## Files

- `data/opportunities.json`: curated real opportunities of all six types. Field meanings are in its `schema_notes`. Set `human_verified` to true only after a person checks the listing against its `source_url`. Use `review_flags` for problems that still need checking (they block the listing) and `source_notes` for problems a person has already reviewed (shown as notes only).
- `opencall/filters.py`: rule-based checks (no AI) for opportunity type, media, eligibility, deadline and total-cost budget. Shared by both prototypes. Listing text that gives orders to an AI (prompt injection) sends the listing to review; the AI step never receives it.
- `tests/check.py`: checks matching `TEST_LOG.md` section 2, run on synthetic listings.

Jasmine's prototype:

- `jasmine_app.py`: Jasmine's Streamlit app (one of two team prototypes being compared).
- `tests/check_jasmine_app.py`: fills in Jasmine's app form automatically and checks the results match the filters.
- `docs/app/`: Jasmine's website (`index.html`, `style.css`, `app.js`, `filters.js`, `router.js` for the About view). Design: sage gallery wall, Cormorant Garamond headings and Instrument Sans text (self-hosted in `docs/app/fonts/`, SIL Open Font License; never load fonts from outside services), three public-domain works from The Met (Bierstadt, Degas, Hokusai) in `docs/app/art/`, all credited on the About view. It reads `data/opportunities.json` from the repo on GitHub, so listings stay in one place. `filters.js` is a line-by-line copy of the rules in `opencall/filters.py`, including the prompt-injection check: **if you change a rule, change it in both files** (`tests/check_website.py` fails if they disagree). Visitors never see a key box: the optional "describe my work" AI step only appears on the presenter link (`?presenter=1`) and uses a key the presenter types in, kept in that browser tab only. The site also reads `data/ai_finds.json` and always treats those finds as unverified (it forces `human_verified` to false and skips malformed entries), so the rules can only put them in Needs review or Excluded.
- `opencall/websearch.py`, `tools/find_opportunities.py`: Jasmine's AI web search agent. Each find must link to a site the web search returned (OpenRouter citations), have complete, well-formed details, and not repeat a listing; at most 8 per search; every find gets `human_verified: false` and a review flag. The key comes from the cube (`OPENROUTER_API_KEY`, `.env`, or Pi's settings) and is never printed, logged or saved. The script asks before spending, logs each run's tokens and cost to `logs/ai_search_runs.jsonl` and saves the AI's raw answer to `logs/last_search_reply.json` (neither committed).
- `data/ai_finds.json`: AI finds, never verified. To verify one, check every field against its source and move it to `data/opportunities.json` with `human_verified: true`.
- `tests/check_websearch.py`: checks the agent with SIMULATED replies from the fake server (good and deliberately bad finds, key handling, cost log).
- `tests/check_website.py`, `tests/check_website_browser.py`, `tests/fake_openrouter.py`: website checks. The AI parts use a local fake server with simulated answers, so they make no real AI calls.

Serena's prototype:

- `opencall/web.py`: the Flask website. It calls `load_listings`, `filter_listings` and `check_listing` and never re-implements or overrides them. Preferences are kept only in the browser session.
- `opencall/templates/`, `opencall/static/opencall.css`: page layouts and styling. Design: one typeface (Inter), pill buttons, each call shown as a poster tile with its deadline set large and coloured by type, a Grid / Index switch on Open calls, and real, licensed artwork. Never draw fake artwork.
- `opencall/static/fonts/`: self-hosted Inter (SIL Open Font License; licence and README in the folder). Never load fonts from outside services.
- `opencall/static/art/` and `artwork.json`: artwork shown on the site. Only images the team owns, has the artist's written permission to show, or that the source marks public domain / openly licensed. Each entry needs `file`, `alt`, `credit`, `license` and an https `source_url`, or it isn't shown (checked by W10). Current images: six public-domain (CC0) works from the Art Institute of Chicago open-access collection.
- `opencall/portfolio.py`: checks uploaded images (1–5, JPEG/PNG/WebP, 8 MB each), removes metadata and resizes them, in memory only.
- `opencall/profile.py`: the editable artist profile; keeps visual observations separate from interpretations. Nothing is matched until the artist approves it.
- `opencall/ai.py`: provider-neutral AI layer (`call_json`, `analyze_portfolio`, consent text, local per-minute guard, usage log). Logs only numbers to `logs/ai_usage.jsonl`: provider, model, task, outcome, input/output/thinking tokens, seconds, billing tier, actual cost and paid-tier equivalent. Never images, text or keys.
- `opencall/providers/`: `gemini.py` (default, free tier; one attempt per call, no retries) and `openai_provider.py` (optional, paid). Same small interface; `AI_PROVIDER` picks one, with no fallback.
- `tools/usage_report.py`: summarises the usage log for evaluation.
- `tools/ai_smoke_test.py`: one REAL end-to-end AI run (public-domain image, synthetic artist). Makes real API calls: ask before running it.
- `tools/eval_runs.py`, `tools/eval_injection.py` (helper `tools/eval_common.py`): REAL evaluation runs on the Gemini free tier only (ten synthetic scenarios in `tools/eval_scenarios.json`; prompt-injection test on `tests/fixtures/injection_listings.json`). Make real API calls: ask before running. Results go to `logs/eval/` (not committed); completed runs are skipped. `tools/eval_report.py` summarises them (no API calls). `tools/make_test_illustration.py` makes the synthetic S03 test image.
- `tests/fixtures/eval_art/`: public-domain test images with `credits.json`, for evaluation only (not shown on the site).
- `opencall/matching.py`: AI fit explanations for listings the filters did not exclude. Code drops invented or excluded IDs, quotes not found word for word in the profile or listing, and scores, percentages, acceptance predictions or prestige claims. The AI never changes a status.
- `tests/check_web.py`: website checks (W1–W14 in `TEST_LOG.md`) using Flask's test client.
- `tests/check_ai.py`: checks A1–A14 in `TEST_LOG.md` (OpenAI provider, fake client).
- `tests/check_gemini.py`: checks G1–G13 in `TEST_LOG.md` (Gemini provider and provider layer, fake client).
- `run.py`: starts the website on this computer only (127.0.0.1:5000).
- `render.yaml`, `requirements-render.txt`, `.python-version`: the password-protected beta on Render's free plan (one gunicorn process; not deployed without approval). Secrets only in Render's dashboard. Settings: `OPENCALL_ENV=production`, `SECRET_KEY`, `BETA_PASSWORD`, `OPENCALL_MAX_CALLS_PER_DAY`, `OPENCALL_MAX_PROFILE_DRAFTS`, `OPENCALL_MAX_FIT_REQUESTS`, `OPENCALL_AI_ENABLED`, `OPENCALL_AUTH_MAX_FAILURES` (see `.env.example`).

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
