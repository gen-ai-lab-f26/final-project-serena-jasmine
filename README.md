# OpenCall

### Your work belongs out in the world.

OpenCall helps emerging visual artists discover verified creative opportunities that fit their artistic practice, preferences and budget.

**Created by:** Serena Hu and Jasmine Lamba  
**Course:** Generative AI in Business Lab — Fall 2026

[Product Page](https://gen-ai-lab-f26.github.io/final-project-serena-jasmine/) · [Live Beta](https://opencall-beta.onrender.com) · [Evaluation Results](TEST_LOG.md)

[90-Second Demo Video](https://drive.google.com/file/d/1H_RSSwkRHWEQ68FS8M4RuVzKPYghaNhS/view?usp=drive_link) · [Final Pitch Presentation](https://docs.google.com/presentation/d/12oWBlnVn0op7TmxOFko4q2vBOPMwe0Da/edit?usp=drive_link)

The hosted application is currently an invitation-only beta. Access credentials are shared privately and are not stored in this repository.

## About OpenCall

Emerging artists often discover opportunities across fragmented gallery websites, social media accounts, independent databases and educational networks. Finding an opportunity is only the beginning: artists must also determine whether they qualify, whether the costs are manageable and whether their work aligns with the organizer's interests.

OpenCall simplifies this workflow through:

- 48 human-verified opportunities across six categories: exhibitions, residencies, grants and fellowships, competitions and prizes, publications, and commissions.
- Preferences-first discovery.
- Optional manual or AI-assisted portfolio profiles.
- Deterministic deadline, budget and eligibility filtering.
- Personalized artistic-fit explanations.
- Explicit treatment of uncertain requirements.
- Original organizer links.
- Responsive desktop and mobile interfaces.

## How It Works

1. **Set preferences:** Artists specify their preferred opportunity types, artistic media, budget, location and relevant eligibility information.
2. **Optionally add artwork:** Artists can describe their practice manually or consent to AI-assisted portfolio analysis.
3. **Review the artist profile:** Artists review and approve AI-generated interpretations before they are used for personalized matching.
4. **Discover opportunities:** OpenCall separates opportunities into confirmed eligibility, additional review and exclusion groups.
5. **Explore recommendations:** Artists receive suggested starting points, optional artistic-fit explanations and original organizer links.

Artists can receive rule-based matches without uploading artwork or using AI.

## Architecture

OpenCall is a Flask web application using a curated opportunity dataset and optional Google Gemini integration.

The application separates three responsibilities:

**Deterministic code:** Evaluates objective eligibility, deadlines, costs, media and other practical requirements.

**Generative AI:** Interprets artist-provided artwork and statements, then explains potential connections to verified opportunities.

**Human oversight:** Verifies source listings, approves artist profiles and confirms final application requirements.

AI-generated output cannot override eligibility classifications or introduce new opportunity listings during matching. Automated validation rejects certain unsupported evidence and disallowed claims.

A separate AI-assisted opportunity-finding agent supports database research, with human verification before proposed listings enter the collection.

## Evaluation Highlights

| Metric | Result |
| --- | --- |
| Initial customer discovery interviews | 2 |
| Outside product reviewers | 4 |
| Passing automated checks (re-run Dec 8 in clean environments) | 68 |
| Rule-consistency combinations | Approximately 1,900 |
| Plain-AI baseline rounds | 3 |
| Representative AI discovery runs | 10 |
| AI explanations generated | 57 |
| AI explanations retained after validation | 47 |
| AI explanations rejected | 10 |
| Successful API requests | 21 of 23 |
| Actual free-tier API expenditure | $0.00 |
| Mean paid-equivalent discovery cost | $0.004315 |
| Mean tokens per completed run | 5,604 |
| Mean AI processing time | 8.14 seconds |

Customer feedback informed preferences-first onboarding, optional artwork submission, clearer navigation, simplified questionnaires and improved recommendation hierarchy.

Following the deployment of version F, the team conducted internal verification and an outside-user follow-up. Both produced positive qualitative observations of the revised interface, with no new usability concerns reported in the available feedback.

The final ten-run AI evaluation used synthetic artist profiles and public-domain or team-generated artwork. Automated validation outcomes do not independently establish artistic relevance.

The 50% discovery-time hypothesis remains unvalidated against standardized manual discovery timings.

Detailed results, failure cases, development iterations and limitations are documented in [TEST_LOG.md](TEST_LOG.md).

## Operating Costs

Ten completed representative discovery runs produced a total paid-equivalent API cost of $0.043153, averaging approximately $0.004315 per run. Actual expenditure was $0.00 because the evaluation used Gemini's free tier.

Assuming 50 active users complete two full discovery sessions per week:

| Monthly expense | Estimate |
| --- | ---: |
| AI discovery | $1.87 |
| Always-on hosting | $7.00 |
| **Combined monthly estimate** | **$8.87** |

This preliminary projection excludes opportunity acquisition, human verification labor, database maintenance, research-agent expenditure and additional infrastructure.

## Repository Guide

| File or directory | Purpose |
| --- | --- |
| [INTENT.md](INTENT.md) | One-page product brief |
| [TEST_LOG.md](TEST_LOG.md) | Evaluation methodology, evidence and development iterations |
| [research/CUSTOMER_DISCOVERY.md](research/CUSTOMER_DISCOVERY.md) | Anonymized customer discovery and qualitative feedback |
| [docs/index.md](docs/index.md) | Public Product Page |
| [user-testing/PROTOCOL.md](user-testing/PROTOCOL.md) | Standardized evaluation methodology |
| [user-testing/RETEST_F.md](user-testing/RETEST_F.md) | Follow-up usability retest protocol |
| [opencall/](opencall/) | Flask application, AI integration and deterministic matching |
| [data/](data/) | Verified opportunity dataset |
| [tests/](tests/) | Automated technical and adversarial checks |
| [tools/](tools/) | Evaluation, reporting and opportunity-research scripts |
| [AGENTS.md](AGENTS.md) | Development and agent instructions |
| [.env.example](.env.example) | Environment configuration template |
| [render.yaml](render.yaml) | Hosted beta deployment configuration |

## Git Configuration and Collaboration

Each contributor should configure Git with their own name and email before making commits.

    git config user.name "Your Full Name"
    git config user.email "Your University Email"

Verify the configuration:

    git config user.name
    git config user.email

Development contributions are attributed individually through Git commit history. Team members use separate branches for development and integrate completed changes into the main branch.

AI coding assistance is acknowledged through commit co-author attribution where applicable. All changes are reviewed by the team before inclusion in the final prototype.

## Getting Started

Clone the repository:

    git clone https://github.com/gen-ai-lab-f26/final-project-serena-jasmine.git
    cd final-project-serena-jasmine

OpenCall can run locally with or without an AI API key. Without AI, users can still create manual profiles and receive deterministic eligibility results.

## Running It Locally

The application uses Flask, with `run.py` as its local entry point. Python 3.14 is used for the hosted deployment.

### Windows

Create a virtual environment and install dependencies:

    py -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt

Start the application:

    .venv\Scripts\python run.py

### Mac or Linux

Create a virtual environment and install dependencies:

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt

Start the application:

    .venv/bin/python run.py

Open http://127.0.0.1:5000 in a browser.

Press Ctrl+C in the terminal to stop the application.

## Optional AI Configuration

OpenCall's default AI provider is Google Gemini, using `gemini-3.5-flash-lite`.

To enable Gemini functionality:

1. Obtain an API key through Google AI Studio.
2. For free-tier testing, use a Google Cloud project without an attached billing account.
3. Copy `.env.example` to `.env`.
4. Enter the Gemini API key under `GEMINI_API_KEY`.
5. Set `AI_PROVIDER=gemini`.
6. Restart the application.

The application does not automatically switch models or providers.

OpenAI is supported as an optional paid provider through `AI_PROVIDER=openai` and `OPENAI_API_KEY`.

The application remains functional without an AI API key or when AI functionality is unavailable.

Users must explicitly consent before sending artwork or artist information to an external AI provider. Gemini's free-tier terms may allow submitted content to be used for product improvement and reviewed by humans. AI upload is restricted to users aged 18 or older. Manual profile creation provides an alternative.

Never commit API keys or the actual `.env` file.

## Automated Testing

The checks need Python 3.14 and every package in `requirements.txt`, including `httpx2`, which `tests/check_ai.py` and `tests/check_gemini.py` import directly. Install them first, as in "Running It Locally" above:

    py -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt

No `.env` file or API key is needed to run the checks. (`requirements-render.txt` is only for the Render deployment and doesn't include the optional OpenAI library, so the checks need `requirements.txt`.)

Run the following commands from the repository directory on Windows:

| Command | Purpose |
| --- | --- |
| `.venv\Scripts\python tests\check.py` | Deterministic filtering checks |
| `.venv\Scripts\python tests\check_web.py` | Website functionality and security |
| `.venv\Scripts\python tests\check_ai.py` | AI output and upload validation |
| `.venv\Scripts\python tests\check_gemini.py` | Gemini provider integration using simulated responses |
| `.venv\Scripts\python tests\check_websearch.py` | Opportunity-finding agent checks |

For Mac or Linux, replace `.venv\Scripts\python` with `.venv/bin/python`.

These automated checks use synthetic inputs or simulated responses and do not require additional paid API calls.

Expected result: 68 checks in total (`check.py` 12, `check_web.py` 20, `check_ai.py` 14, `check_gemini.py` 13, `check_websearch.py` 9). On Dec 8, 2026, all 68 passed in two newly created virtual environments on Windows with Python 3.14.3, installed only from `requirements.txt`, with no `.env` file (details in `TEST_LOG.md`).

## Representative AI Evaluation

The representative evaluation scenarios are stored in `tools/eval_scenarios.json`. Each scenario uses synthetic artist information and evaluation artwork.

To run representative scenarios:

    .venv\Scripts\python tools\eval_runs.py --round F --only S01,S02,S03

This command makes real Gemini API calls for incomplete scenarios. Review provider usage limits before executing it.

The ten completed version F scenarios are recorded in `TEST_LOG.md`.

To generate a report from existing local version F results without making API calls:

    .venv\Scripts\python tools\eval_report.py --round F

To summarize existing API usage:

    .venv\Scripts\python tools\usage_report.py

To perform an additional real AI smoke test:

    .venv\Scripts\python tools\ai_smoke_test.py

The smoke test makes real API requests. It should only be executed when intended.

Raw evaluation and usage logs remain local and are excluded from version control.

## Deploying the Beta

OpenCall is hosted on Render:

https://opencall-beta.onrender.com

The deployment is configured through `render.yaml`, with dependencies in `requirements-render.txt` and the Python version specified in `.python-version`.

The production application uses Gunicorn with one worker and four threads. A single worker is required because temporary profiles and AI usage limits are maintained in process memory.

### Production configuration

The following sensitive environment variables are configured privately in Render:

- `GEMINI_API_KEY`
- `BETA_PASSWORD`
- `SECRET_KEY`

Render generates `SECRET_KEY` through the deployment configuration.

Production mode requires `OPENCALL_ENV=production`, a secret key of at least 32 characters and a beta password of at least 12 characters.

The application must never expose these credentials publicly.

### Access and security

- Password-protected beta access.
- HTTPS-only session cookies.
- Security headers and cross-site form restrictions.
- Search engine indexing disabled.
- Generic error messages without internal technical details.
- Production debug mode disabled.
- Temporary pause after repeated incorrect passwords.
- Public health-check endpoint at `/healthz`.

### AI usage controls

The deployed configuration includes:

| Limit | Default |
| --- | ---: |
| Site-wide AI requests per day | 8 |
| AI requests per minute | 10 |
| Profile drafts per visitor | 2 |
| Fit requests per visitor | 3 |

The production AI off switch, `OPENCALL_AI_ENABLED=false`, allows the website to operate without external AI requests.

Usage counters are maintained in memory and may reset after a server restart. The underlying provider's limits continue to apply.

### Hosting limitations

The current Render free plan may enter an inactive state and require a cold start when accessed again. Server restarts can reset temporary artist profiles and usage counters.

The current deployment is suitable for a controlled educational beta, not an unrestricted production release.

## Privacy and Responsible AI

OpenCall is designed to support artist decisions rather than replace them.

- Artists control whether they share artwork with AI.
- AI-generated artist profiles require human approval.
- Objective eligibility decisions are handled through deterministic code.
- Uncertain requirements are explicitly identified.
- Artists receive original organizer links for verification.
- OpenCall does not automatically submit applications, predict acceptance or process payments.

Private artwork, API credentials, raw participant recordings and identifiable testing information are not included in the repository.

## Future Development

Potential next steps include:

- Expanding verified opportunity coverage beyond NYC.
- Measuring end-to-end discovery time against manual research.
- Evaluating artistic relevance with a larger artist population.
- Developing saved opportunities and deadline reminders.
- Adding more advanced browsing and filtering options.
- Supporting recently opened opportunities when reliable opening-date information becomes available.
- Improving the scalability of opportunity research and human verification.

## Final Assessment

**Needs another round — ready for a controlled beta.**

OpenCall demonstrates the potential to reduce the research burden emerging artists face when discovering creative opportunities.

Customer discovery and outside usability testing informed meaningful product improvements. Technical evaluation demonstrated consistent deterministic filtering, useful AI validation safeguards and low preliminary discovery API costs.

Before broader deployment, additional customer validation, standardized manual baseline measurement and a scalable opportunity-verification process are needed.

NYC is our initial market, not a permanent geographic constraint.

## Team Contributions

**Serena Hu:** Led product design and user experience, developed the artist-profile and AI-matching workflow, implemented AI validation and deployment safeguards, conducted customer research and usability-driven iterations, and led representative AI evaluation, cost analysis and final presentation development.

**Jasmine Lamba:** Led opportunity discovery and dataset verification, developed deterministic eligibility filtering and the AI-assisted opportunity-research agent, conducted comparative ChatGPT baseline evaluations and outside-user testing, and contributed to product development and iteration.
