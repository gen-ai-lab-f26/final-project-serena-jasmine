# OpenCall - Product Brief

**Team:** Serena Hu and Jasmine Lamba  
**Product Page:** https://gen-ai-lab-f26.github.io/final-project-serena-jasmine/  
**Live Beta:** https://opencall-beta.onrender.com

## 1. Who is it for?

Emerging NYU visual artists, particularly undergraduate studio art students seeking opportunities to exhibit, fund and develop their creative work.

## 2. Their workflow today, and with our product

**Today:** Artists search fragmented gallery websites, social media accounts and opportunity databases, manually evaluating artistic relevance, eligibility, deadlines and costs.

**With OpenCall:** Artists specify their preferences and optionally upload artwork or create a written artist profile. OpenCall filters 48 verified opportunities across six categories, distinguishes confirmed eligibility from uncertainty, and provides personalized artistic-fit explanations and original organizer links.

## 3. Our core claim

OpenCall reduces the complexity of creative opportunity discovery by combining verified opportunity data, deterministic eligibility filtering and personalized artistic-fit explanations in one workflow.

Our comparative evaluation demonstrates that verified data and explicit eligibility rules improve reliability and consistency relative to unconstrained AI discovery.

Our measurable product hypothesis is that OpenCall can reduce the time required to discover an eligible opportunity an artist would genuinely consider applying to by at least 50%.

Initial customer feedback supports the potential value of this workflow. However, the quantitative time-saving hypothesis remains subject to standardized manual baseline testing.

## 4. Why not just use a plain AI chat?

Our baseline demonstrates that the advantage of OpenCall is not simply access to a more capable AI model.

When provided with the same verified dataset, ChatGPT performed competitively, agreeing with approximately 89–91% of OpenCall's classifications and producing no false-eligible classifications in the evaluated decisions.

However, without that dataset, its recommendations included unsupported opportunities and incorrect eligibility and fee information.

OpenCall combines multimodal AI with verified opportunity data, deterministic eligibility filtering and source-grounded artistic-fit explanations. Unlike an unconstrained chatbot, it does not rely on AI to determine objective eligibility or generate new opportunity listings during matching.

## 5. Where a person checks the AI

Artists review and approve AI-generated profiles, confirm eligibility information and verify requirements with original organizers. Team members verify opportunities before adding them to the database. OpenCall never submits applications or guarantees acceptance.

## 6. What one run costs

Ten representative AI runs averaged $0.004315 in paid-equivalent API costs, with $0.00 in actual free-tier expenditure, 5,604 tokens and 8.14 seconds of AI processing.

At 50 active users completing two discovery sessions weekly, projected monthly discovery API and hosting costs total approximately $8.87, excluding opportunity research, human verification, database maintenance and additional infrastructure.

## 7. Our first 50 users

Reach emerging artists through NYU studio art classes, student art organizations and creative communities. Expand beyond NYC once opportunity acquisition and verification become scalable.

## 8. Not building yet

Automated applications, payments, acceptance predictions, comprehensive real-time opportunity coverage, deadline notifications or unrestricted geographic expansion.

## 9. Our riskiest assumption

Our riskiest assumption is that personalized discovery creates enough value for artists to adopt OpenCall instead of their existing research methods.

Two customer discovery interviews and four outside product reviewers identified fragmented information, eligibility uncertainty and onboarding friction. Their feedback informed changes to navigation, optional portfolio creation, questionnaire design and recommendation hierarchy.

Detailed evidence is available in [CUSTOMER_DISCOVERY.md](research/CUSTOMER_DISCOVERY.md) and [TEST_LOG.md](TEST_LOG.md).
