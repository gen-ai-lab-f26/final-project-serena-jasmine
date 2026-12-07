# OpenCall

### Your work belongs out in the world.

OpenCall helps emerging visual artists discover verified creative opportunities that fit their artistic practice, preferences and budget.

**Created by:** Serena Hu and Jasmine Lamba  
**Course:** Generative AI in Business Lab — Fall 2026

[Product Page](https://gen-ai-lab-f26.github.io/final-project-serena-jasmine/) · [Live Beta](https://opencall-beta.onrender.com) · [Evaluation Results](TEST_LOG.md)

The hosted application is currently an invitation-only beta. Access credentials are shared privately and are not stored in this repository.

## About OpenCall

Emerging artists often discover opportunities across fragmented gallery websites, social media accounts, independent databases and educational networks.

OpenCall simplifies this workflow through:

- 48 human-verified opportunities across six categories.
- Preferences-first discovery.
- Optional manual or AI-assisted portfolio profiles.
- Deterministic deadline, budget and eligibility filtering.
- Personalized artistic-fit explanations.
- Explicit treatment of uncertain requirements.
- Original organizer links.
- Responsive desktop and mobile interfaces.

## Architecture

OpenCall is a Flask web application using a curated opportunity dataset and optional Google Gemini integration.

The application separates three responsibilities:

**Deterministic code:** Evaluates objective eligibility, deadlines, costs, media and other practical requirements.

**Generative AI:** Interprets artist-provided artwork and statements, then explains potential connections to verified opportunities.

**Human oversight:** Verifies source listings, approves artist profiles and confirms final application requirements.

AI-generated output cannot override eligibility classifications or introduce new opportunity listings during matching.

A separate AI-assisted opportunity-finding agent supports database research, with human verification before proposed listings enter the collection.

## Evaluation Highlights

| Metric | Result |
| --- | --- |
| Initial customer discovery interviews | 2 |
| Outside product reviewers | 4 |
| Reported passing automated checks | 68 |
| Rule-consistency combinations | Approximately 1,900 |
| Plain-AI baseline rounds | 3 |
| Representative AI discovery runs | 10 |
| AI explanations retained after validation | 47 of 57 |
| Actual free-tier API expenditure | $0.00 |
| Mean paid-equivalent discovery cost | $0.004315 |

Customer feedback informed preferences-first onboarding, optional artwork submission, clearer navigation, simplified questionnaires and improved recommendation hierarchy.

The final ten-run evaluation used synthetic artist profiles and public-domain or team-generated artwork. The 50% discovery-time hypothesis remains unvalidated against standardized manual discovery timings.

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

## Getting Started

Clone the repository:

    git clone https://github.com/gen-ai-lab-f26/final-project-serena-jasmine.git
    cd final-project-serena-jasmine

OpenCall can run locally with or without an AI API key. Without AI, users can create manual profiles and receive deterministic eligibility results.

Never commit API keys, beta credentials, private artwork or raw participant records.

The project is submitted as a working educational prototype. Our final recommendation is to continue with a controlled beta and additional customer validation before a broader public release.
