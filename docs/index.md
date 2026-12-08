---
title: OpenCall
---

# OpenCall

### Your work belongs out in the world.

OpenCall helps emerging artists discover real opportunities that fit their creative practice, preferences and budget.

[Try OpenCall](https://opencall-beta.onrender.com) · [See it work](#see-it-work) · [View the code](https://github.com/gen-ai-lab-f26/final-project-serena-jasmine)

*Created by Serena Hu and Jasmine Lamba. OpenCall is currently an invitation-only beta; access credentials are shared privately.*

## The problem

Emerging artists face a fragmented opportunity-discovery process. Exhibitions, residencies, grants and competitions are scattered across gallery websites, social media accounts, educational networks and independent databases.

Finding an opportunity is only the beginning. Artists must then determine whether they qualify, whether the costs are manageable and whether their work aligns with the organizer's interests.

As one artist explained during our customer discovery interviews:

> “It's the hardest part is just finding out about it.”

## Who it's for

Our initial users are NYU undergraduate visual artists, particularly studio art students seeking opportunities to exhibit, fund and develop their work.

These artists have creative ambitions but may lack the professional networks, experience or time needed to navigate the opportunity landscape independently.

## The solution

OpenCall brings verified opportunities and personalized discovery into one experience.

Our current collection contains **48 human-verified opportunities** across six categories:

- Exhibitions
- Residencies
- Grants and fellowships
- Competitions and prizes
- Publications
- Commissions

Artists begin with their practical preferences and optionally upload artwork or describe their creative practice in their own words.

OpenCall organizes opportunities into three groups:

- **You can apply:** the known requirements are satisfied.
- **Check first:** additional information or eligibility confirmation is needed.
- **Not this time:** a known requirement does not match the artist's preferences or circumstances.

Artists receive a suggested starting point, relevant opportunity details and original organizer links.

## See it work

![OpenCall personalized opportunity results for a synthetic student artist](demo.png)

*Version F results page (website code `9112af5`, the version deployed for submission), rendered locally on Dec 7, 2026 with the same code and dataset, for a synthetic 20-year-old student painter in New York City with a $40 budget. No artwork or artist profile was added.*

**[Try the live beta](https://opencall-beta.onrender.com)**

**[Watch our 90-second product demonstration](https://drive.google.com/file/d/1H_RSSwkRHWEQ68FS8M4RuVzKPYghaNhS/view?usp=drive_link)**

**[View our final pitch presentation](https://docs.google.com/presentation/d/12oWBlnVn0op7TmxOFko4q2vBOPMwe0Da/edit?usp=drive_link&ouid=110444637290401389774&rtpof=true&sd=true)**

## How it works

### 1. Practical preferences

Artists specify opportunity types, artistic media, location preferences, budget and relevant eligibility information.

Secondary eligibility questions are grouped to reduce onboarding friction without assuming answers or weakening filtering accuracy.

### 2. Optional artist profile

Artists can describe their practice manually or consent to AI-assisted analysis of uploaded artwork.

Google Gemini creates an editable artist profile based on observable artwork characteristics and artist-provided information.

The artist reviews and approves this profile before personalized AI matching.

### 3. Deterministic eligibility filtering

Code evaluates deadlines, budgets, location, artistic media and known eligibility requirements.

Unlike the AI model, these rules consistently determine whether an opportunity belongs in an eligible, uncertain or excluded group.

Unknown information is surfaced rather than guessed.

### 4. AI-assisted artistic fit

Gemini explains potential artistic connections between an approved artist profile and verified opportunity descriptions.

The model cannot change eligibility classifications or introduce new opportunity listings during matching.

Automated validation checks supporting evidence and rejects certain unsupported or disallowed claims.

### 5. Human oversight

Team members verify opportunities against source information before adding them to the database.

Artists review AI-generated profiles and confirm final requirements with original organizers before applying.

OpenCall never automatically submits applications or guarantees acceptance.

## Why not just use ChatGPT?

Our baseline demonstrates that the advantage of OpenCall is not simply access to a more capable AI model.

When provided with the same verified dataset, ChatGPT performed competitively, agreeing with approximately 89–91% of OpenCall's classifications and producing no false-eligible classifications in the evaluated decisions.

However, without that dataset, its recommendations included unsupported opportunities and incorrect eligibility and fee information.

OpenCall's differentiation therefore comes from combining curated opportunity data, reproducible deterministic rules, explicit uncertainty handling and a purpose-built artist workflow. Generative AI adds personalized interpretation without controlling objective eligibility decisions.

| Evaluation | Plain ChatGPT | OpenCall |
| --- | --- | --- |
| Eligibility with verified data | No ruled-out opportunity classified as eligible across 584 decisions | Deterministic eligibility rules |
| Eligibility without supplied data | Observed incorrect age and eligibility claims | Only verified database listings are considered |
| Budget | Incorrect fee and cost claims observed without supplied data | Known over-budget opportunities excluded; uncertainty flagged |
| Source reliability | In one run, only 5 of 16 suggestions could be located | 48 listings checked against their source information |
| Consistency | Approximately 89–91% agreement with our rules across three rounds | Identical rule-based classifications for identical inputs |
| Rule-based processing time | 12–30 seconds in the Dec 7 supplied-data comparison | Approximately 0.4–0.8 seconds |

The baseline showed that plain ChatGPT performed reasonably well when given reliable information. The largest problems appeared when it had to discover and verify opportunities independently.

OpenCall's differentiation is therefore not simply access to AI. It is the combination of verified information, deterministic decision rules, personalized interpretation and human oversight.

Machine-processing times are not equivalent to the time artists spend completing the entire discovery process.

## Customer validation

We conducted two initial customer discovery interviews and evaluated our prototype with four outside participants.

### Artist 1 — NYU Mixed-Media Painter

The participant independently created a manual artist profile and identified an opportunity she would consider applying to in approximately five minutes.

> “fast and easy and simple to follow.”

### Artist 2 — Emerging UX Designer

The participant independently identified an opportunity she would consider applying to in approximately five to ten minutes.

> “I could definitely see myself using something like this especially to quickly figure out what im eligible for.”

Her feedback highlighted the importance of prominent opportunity names, practical preferences and control over sharing original artwork with external AI services.

### Reviewer 3 — Peer Reviewer

The reviewer suggested clearer navigation, stronger homepage messaging, artist-statement guiding questions and preferences-first onboarding.

She also responded positively to the product's marketing and identified potential value in expanding beyond NYC if OpenCall substantially reduces artists' research burden.

### Reviewer 4 — NYU Studio Art Minor

The reviewer identified difficulties locating artwork submission, reading dense questionnaires and understanding the hierarchy of personalized recommendations.

> “There were too many questions, and it was kind of hard to read.”

Her feedback reinforced the need to balance comprehensive eligibility filtering with a simple and accessible experience.

## From feedback to product improvements

| What we heard | What we changed |
| --- | --- |
| It is unclear where to begin | Clearer “Find my matches” navigation |
| Practical questions should come first | Preferences-first onboarding |
| Artists may hesitate to upload original work | Manual profile creation as the default |
| Artist statements are difficult to write | Optional guiding questions |
| Artwork examples imply limited media coverage | Explicit supported-media information |
| Questionnaires are overwhelming | Shorter copy and progressive disclosure |
| Question typography is inconsistent | Standardized labels and greater spacing |
| Recommendation hierarchy is unclear | One prominent suggested starting point |
| Results do not effectively use screen width | Responsive desktop and mobile layouts |

These improvements were implemented and deployed in versions E and F.

Following these improvements, we conducted internal product verification and a short outside-user follow-up on version F. Both produced positive overall qualitative observations, with no additional usability concerns reported in the available feedback.

The results provide preliminary support for the revised interface. However, the follow-up was not a controlled comparative experiment, and standardized task timings and numerical ratings were not established.

Our follow-up evaluation provided positive qualitative feedback on the revised interface, supporting continued testing through a controlled beta.

Our initial feedback supports the potential value of OpenCall, but the sample remains small. Our target of reducing discovery time by 50% has not yet been established through standardized manual comparisons.

## Technical evaluation

Our final evaluation includes:

- 68 passing automated checks, re-run in clean environments on Dec 8.
- Approximately 1,900 rule-consistency combinations with no inconsistencies identified.
- Three plain-AI baseline evaluation rounds.
- Simulated and selected real-model adversarial tests.
- Ten completed representative AI discovery runs.

### What broke, and what we changed

Our first real AI matching run produced explanations that appeared grounded but contained weak evidence and unsupported descriptions.

We initially added stricter prompt instructions and validation rules. However, the model responded by returning no explanations at all.

Our second iteration retained the validation safeguards while restructuring the prompt to prioritize meaningful artistic connections.

Two subsequent real tests produced three and six retained explanations respectively, with improved evidence grounding. Some borderline logistical evidence and limitations in validating descriptive claims remained.

### Why guardrails matter

Across the final ten representative scenarios:

| AI explanation outcome | Count |
| --- | ---: |
| Generated | 57 |
| Passed automated validation | 47 |
| Rejected before reaching the user | 10 |
| Concerned deterministically excluded opportunities | 0 |

Rejected explanations contained unsupported source quotations, unsupported artist-profile quotations or disallowed wording.

This illustrates why AI-generated recommendations require safeguards. Passing validation does not independently establish artistic relevance.

## What it costs

We measured ten full representative discovery runs using Gemini's free tier and the final 48-opportunity dataset.

| Metric | Result |
| --- | ---: |
| Completed representative runs | 10 |
| Actual API expenditure | $0.00 |
| Total paid-equivalent cost | $0.043153 |
| Mean paid-equivalent cost per run | $0.004315 |
| Average tokens per run | 5,604 |
| Average AI processing time | 8.14 seconds |
| Successful API requests | 21 of 23 |

Two requests failed due to provider server errors. The affected scenarios were subsequently completed.

### Projected cost for our first 50 users

Assuming two full discovery sessions per user each week:

| Monthly expense | Estimate |
| --- | ---: |
| AI discovery | $1.87 |
| Always-on hosting | $7.00 |
| **Total** | **$8.87** |

These are preliminary projections based on measured token usage and an assumed hosting expense. They exclude human verification labor, opportunity acquisition, database maintenance and additional infrastructure.

## Where it could grow

We are starting with NYU and NYC artists, but fragmented opportunity discovery is not unique to New York.

Our AI-assisted opportunity-finding agent provides a potential foundation for expanding the database, while human verification remains important for maintaining reliability.

Future development could include:

- Expansion to additional cities and creative communities.
- More advanced browsing and filtering options.
- Saved opportunities and deadline reminders.
- Recently opened opportunities when reliable opening dates are available.
- More extensive user evaluation and artistic-fit assessment.

Our long-term opportunity is to reduce the research burden emerging artists face when pursuing creative opportunities.

## Our call: Needs another round

**OpenCall is ready for a controlled beta, but not an unrestricted public launch.**

Our initial customer research identified a meaningful discovery problem, and outside usability feedback directly influenced the product's development.

Technical evaluation demonstrated consistent eligibility filtering, useful AI validation safeguards and low preliminary discovery API costs.

Before broader deployment, we would validate end-to-end time savings against manual discovery, evaluate artistic relevance with a larger and more diverse artist population, and establish a scalable process for maintaining verified opportunity information.

NYC is our initial market, not a permanent geographic constraint.

## Team

**Serena Hu:** product design and user experience; the artist-profile and AI-matching workflow; AI validation and deployment safeguards; customer research and usability-driven iterations; representative AI evaluation, cost analysis and the final presentation.

**Jasmine Lamba:** opportunity discovery and dataset verification; deterministic eligibility filtering; the AI-assisted opportunity-research agent; the ChatGPT baseline evaluations and outside-user testing; product development and iteration.

Individual contributions are recorded in the repository's commit history.

## Project documentation

- [Product brief — INTENT.md](https://github.com/gen-ai-lab-f26/final-project-serena-jasmine/blob/main/INTENT.md)
- [Customer discovery and qualitative research](https://github.com/gen-ai-lab-f26/final-project-serena-jasmine/blob/main/research/CUSTOMER_DISCOVERY.md)
- [Complete evaluation — TEST_LOG.md](https://github.com/gen-ai-lab-f26/final-project-serena-jasmine/blob/main/TEST_LOG.md)
- [Source code and setup instructions](https://github.com/gen-ai-lab-f26/final-project-serena-jasmine)
