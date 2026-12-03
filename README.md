# [Product name]

> **One line:** [Who is it for, and what job does it do for them?]

- **Team:** [Names]
- **Product Page:** `https://gen-ai-lab-f26.github.io/[your-repo]/`
- **Live app or demo:** [Link, if you have one]

## Start here

1. **Turn on your Product Page:** Settings → Pages → Deploy from a branch → main → /docs → Save. About a minute later it's live at the address above.
2. **Add your teammates:** Settings → Collaborators and teams → Add people, with the Write role.
3. **Start [`INTENT.md`](./INTENT.md) during Week 5 (November 24):** who it's for, their workflow today, and your riskiest assumption.
4. **Build the smallest version that runs on a real case,** and start testing it early.
5. **Log your checks and testers in [`TEST_LOG.md`](./TEST_LOG.md) as you go,** not the night before.
6. **Keep your Product Page current** in [`docs/index.md`](./docs/index.md). It's plain text: replace everything in [brackets].

## Make your commits count

Everyone on the team commits to this repo on at least two different days every week. It's part of your own grade. Git only knows a commit is yours if it knows who you are, so run this once in your cube or on your laptop, with your own name and the email on your GitHub account:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

If GitHub keeps your email private, use the noreply address it shows under Settings → Emails. Commits you make on GitHub's website count automatically.

## The easiest way to edit

You don't need to install anything. On GitHub, open a file, press the pencil to edit it, then press **Commit changes**. Your Product Page updates about a minute later.

To add your screenshot, open the `docs` folder, choose **Add file → Upload files**, and upload a picture named `demo.png`. It replaces the placeholder.

## Let your agent help

Clone this repo into your cube or onto your laptop, start your agent (Pi, Claude Code or Codex) inside the folder, and try:

- "Read INTENT.md and TEST_LOG.md, then fill in docs/index.md. Don't make anything up: leave a [bracket] wherever we don't have the answer yet."
- "Show me what changed, write a short commit message that says why, then commit and push."

## What's in this repo

| File | What it's for | Hand in? |
| --- | --- | --- |
| [`docs/index.md`](./docs/index.md) | Your public Product Page: pitch, demo, evidence | Its link |
| [`INTENT.md`](./INTENT.md) | Your one-page product brief | Yes |
| [`TEST_LOG.md`](./TEST_LOG.md) | Baseline, five checks, testers, fixes | Yes |
| [`AGENTS.md`](./AGENTS.md) | The rules your agent reads first | |
| [`.env.example`](./.env.example) | Where API keys go. Your real `.env` stays off GitHub. | |

The [Final Project brief](https://www.icerynk.com/c/fa26-tech-ub-41-7w2-001/content/final-project-ai-product-and-demo) in Icerynk has the rubric and the submission box.

## Working from your cube or laptop

```bash
git clone https://github.com/gen-ai-lab-f26/<your-repo>.git
cd <your-repo>
```

Pull before you start (`git pull`), commit when something works, and push when you're done (`git push`). Pushing from your cube asks for your GitHub username and a password: use a personal access token (GitHub → Settings → Developer settings → Personal access tokens), never your GitHub password. Treat the token like a password and keep it out of the repo.

## Running it

OpenCall has **two prototypes** that the team is comparing before choosing the final product. Both use the same opportunity data (`data/opportunities.json`) and the same rule-based filters (`opencall/filters.py`).

| Prototype | Built with | What it does now | Start it |
| --- | --- | --- | --- |
| Jasmine's | Streamlit (`jasmine_app.py`) | Preferences form and rule-based results; no AI yet | `streamlit run jasmine_app.py` |
| Serena's | Flask (`opencall/web.py`) | Designed website, artwork upload, editable artist profile, rule-based results, AI profile drafting and fit explanations (free Google Gemini key, optional) | `python run.py` |

### Install once (covers both)

You need Python 3.11 or newer. From the repo folder:

**Windows**

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

**Mac/Linux**

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

### Run Jasmine's prototype

- Windows: `.venv\Scripts\python -m streamlit run jasmine_app.py`
- Mac/Linux: `.venv/bin/streamlit run jasmine_app.py`

Streamlit opens it in your browser (usually http://localhost:8501).

### Run Serena's prototype

- Windows: `.venv\Scripts\python run.py`
- Mac/Linux: `.venv/bin/python run.py`

Then open http://127.0.0.1:5000. Stop either app with Ctrl+C.

**AI features (Serena's prototype, optional):** the default AI provider is Google Gemini on the free tier, model `gemini-3.5-flash-lite` (change it with `OPENCALL_MODEL` in `.env`; the app never switches model or provider on its own).

1. In Google AI Studio choose **Get API key** and create the key in a Google Cloud project **without a billing account** (a key on a billing-enabled project is charged at paid rates).
2. Copy `.env.example` to `.env`, open `.env` in a text editor, paste the key after `GEMINI_API_KEY=` and save. Never paste the key into chats, issues or code.
3. Restart the app.

Without a key the site still works: artists write their profile themselves and results are sorted by deadline. The free tier has limits Google shows only in AI Studio; when they're reached the app says so and keeps working without AI. On the free tier Google may use what is sent to improve its products and human reviewers may read it, and users must be 18+; the upload page explains this before anything is sent. `.env` is ignored by Git and must never be committed. To use OpenAI instead (paid), set `AI_PROVIDER=openai` and `OPENAI_API_KEY`.

**Real AI test:** `.venv\Scripts\python tools\ai_smoke_test.py` runs one full profile + fit run with a public-domain image and a synthetic artist. It makes real API calls (free on Gemini's free tier, but data goes to Google), so run it only when you mean to.

**Usage report:** `.venv\Scripts\python tools\usage_report.py` summarises AI calls, errors, tokens, latency and cost from `logs/ai_usage.jsonl` (numbers only, not committed).

### Checks

| Command (Windows) | Checks |
| --- | --- |
| `.venv\Scripts\python tests\check.py` | Shared rule-based filters |
| `.venv\Scripts\python tests\check_jasmine_app.py` | Jasmine's prototype |
| `.venv\Scripts\python tests\check_web.py` | Serena's prototype: website pages |
| `.venv\Scripts\python tests\check_gemini.py` | Serena's prototype: Gemini provider and AI provider layer, using fake responses (nothing sent to Google) |
| `.venv\Scripts\python tests\check_ai.py` | Serena's prototype: uploads and AI steps via the OpenAI provider, using fake responses (no paid calls) |

Results are recorded in [`TEST_LOG.md`](./TEST_LOG.md). Both apps run on your own computer; Serena's prototype is also hosted as a password-protected beta (below).

### Deploying the beta (Serena's prototype, Render free plan)

**Status (Dec 3, 2026): hosted, not yet verified end to end.** Render reports the service as Live at https://opencall-beta.onrender.com (Blueprint from `render.yaml`, branch `main`, commit `0c67d46`, Free plan, first deploy 45.1 s). Testers need the beta password, which is shared privately and never written in this repository. Whether the pages, password, security settings, AI steps and limits work on the live site is still to be checked (`TEST_LOG.md`, "Post-deployment verification").

`render.yaml` describes the service; `requirements-render.txt` lists what it installs (no Streamlit); `.python-version` pins Python 3.14.

- **Server:** gunicorn with **one** process and 4 threads. Keep one process: profiles and AI limits live in that process's memory.
- **Secrets go only in Render's dashboard,** never in files or chats: `GEMINI_API_KEY` (free-tier key, project without billing) and `BETA_PASSWORD` (12+ characters, shared privately with testers). Render generates `SECRET_KEY`. With `OPENCALL_ENV=production` the app refuses to start if `SECRET_KEY` or `BETA_PASSWORD` is missing or too short.
- **Access:** every page asks for the beta password (any user name) through the browser's sign-in prompt over HTTPS. Only `/healthz` (the host's health check, which returns "ok") is open. Pages ask search engines not to index them. After 10 wrong passwords from one address within 15 minutes (`OPENCALL_AUTH_MAX_FAILURES`), that address is paused for 15 minutes.
- **AI quota protection:** at most 8 AI calls a day for the whole site (resets at midnight Pacific), 10 a minute, and 2 profile drafts and 3 fit requests per visitor. `OPENCALL_AI_ENABLED=false` switches AI off (manual mode). These counters live in memory and reset when the server restarts; Google's own free limit is the final stop.
- **Free plan behaviour:** the site sleeps after 15 minutes without visitors and takes about a minute to wake. Restarts erase in-progress profiles (visitors see a short "session ended" note) and the usage log file; usage numbers are also printed to Render's log viewer.
- **Security:** debug mode can't be on in production (the app refuses to start if `FLASK_DEBUG` is set), HTTPS-only cookies, security headers (including a policy that blocks inline scripts and framing), forms accepted only from OpenCall's own pages, and a plain error page without technical details.
- Gunicorn doesn't run on Windows, so the production server itself can only be tried on Render; `tests/check_web.py` W11–W13 and `tests/check_gemini.py` G12 check these settings locally (W14 and G13 cover the password pause and simultaneous requests).
