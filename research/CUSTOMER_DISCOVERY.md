# OpenCall — Customer Discovery and Qualitative Research

**Team:** Serena Hu and Jasmine Lamba  
**Research period:** November–December 2026

## Research objective

Understand how emerging visual artists discover creative opportunities, evaluate their suitability and decide whether to apply. Identify barriers that OpenCall could address through centralized discovery, personalized recommendations and reliable eligibility filtering.

## Initial Customer Discovery

### Interview 1 — Student Filmmaker

**Participant background:** Undergraduate student who began pursuing filmmaking in college and approaches film primarily through a business lens.

**Current behavior**

- Pursues creative and professional opportunities, although she does not typically apply directly to exhibitions.
- Uses Instagram and YouTube and engages with photography as a personal creative interest.
- Reported that applying within the first 24 hours can improve response likelihood for the types of opportunities she pursues.
- Evaluates unfamiliar organizations through their websites, social media presence and overall impression.

**Pain points**

- Opportunities may initially appear relevant but become unsuitable after further research.
- Application readiness and timing influence whether she pursues an opportunity.
- Organizational credibility and personal relevance require additional evaluation.

**Key insight**

Timely discovery, relevance, readiness and organizational credibility influence whether emerging creatives pursue opportunities.

**Product implication**

OpenCall should display deadlines, original organizer links and practical requirements prominently while allowing users to evaluate artistic relevance themselves.

**Research limitation**

This participant primarily pursues film-related professional opportunities rather than visual art exhibitions. Her feedback provides adjacent customer insight but does not independently validate demand among exhibition-focused artists.

### Interview 2 — Multidisciplinary Student Artist

**Participant background:** Undergraduate music business student minoring in Studio Art and Creative Writing, with experience in drawing, illustration, painting, media, writing and zines.

**Current behavior**

- Discovers opportunities through design classes and Instagram open calls.
- Has not exhibited physical artwork because the process feels intimidating.
- Has successfully submitted written work and zines to smaller publications.
- Has had two works published through opportunities using Google Forms.
- Evaluates opportunities based on the people involved, creative community and overall feel, while recognizing that other artists may prioritize prestige.

**Pain points**

- Discovering relevant opportunities is more challenging than the submission process itself.
- Unfamiliar professional opportunities may feel intimidating.
- Creative alignment matters; repeated editorial requests that substantially changed a short poem created frustration.

**Participant quote**

“It's the hardest part is just finding out about it.”

**Key insight**

Opportunity discovery, creative alignment, community and confidence are important considerations for emerging artists. Simplifying application mechanics alone would not solve the primary discovery problem.

**Product implication**

Provide centralized discovery, personalized creative interests, practical eligibility information and original organizer links without assuming every artist has the same professional goals.

## Outside Product Evaluation

Following initial customer discovery, four outside participants explored the OpenCall prototype. Two completed independent task explorations and two provided qualitative usability feedback.

### Artist 1 — NYU Mixed-Media Painter

**Researcher:** Jasmine

The participant created a manual artist profile using her own artwork and interests, reached her personalized results and found an opportunity she would consider applying to in approximately five minutes.

**Feedback:** “fast and easy and simple to follow.”

**Insight:** An artist could use the platform independently to identify a potentially relevant opportunity.

### Artist 2 — Recent UX Design Graduate

**Researcher:** Jasmine

The participant explored OpenCall independently and found an opportunity she would consider applying to in approximately five to ten minutes.

**Feedback**

- Appreciated the cohesive colors and typography.
- Saw value in quickly determining eligibility.
- Wanted opportunity names to be more prominent.
- Suggested starting with practical preferences before portfolio submission.
- Requested more browsing filters, saved opportunities and deadline reminders.
- Expressed hesitation about sharing original artwork with an external AI provider.

**Participant quote**

“I could definitely see myself using something like this especially to quickly figure out what im eligible for.”

**Product response**

Made manual profile creation the default, clarified the optional AI upload process, increased opportunity-name prominence and moved preferences before portfolio creation.

### Reviewer 3 — Peer Reviewer

**Researcher:** Serena

**Method:** Website exploration followed by qualitative written feedback.

**Feedback**

- The homepage did not clearly communicate where to begin.
- “Find yours” was an ambiguous navigation label.
- “Checked by hand” was unclear.
- Homepage messaging could communicate personalized discovery more directly.
- Four featured artwork examples could imply that only four media were supported.
- The profile creation interface was visually appealing.
- Artist-statement creation could benefit from conventional guiding questions.
- Preferences felt like a more intuitive starting point than portfolio creation.

**Business-value feedback**

The reviewer responded positively to OpenCall's marketing and positioning, suggested expanding beyond NYC and identified potential value if OpenCall significantly reduces artists' independent research burden.

**Product response**

Clarified navigation and homepage messaging, explicitly listed supported artistic media, introduced optional artist-statement questions and reordered onboarding to begin with preferences. These improvements were deployed in version E.

### Reviewer 4 — NYU Studio Art Minor

**Researcher:** Serena

**Participant background:** NYU undergraduate minoring in Studio Art who also independently creates artwork outside class.

**Method:** Website exploration followed by verbal qualitative feedback.

**Feedback**

- Difficulty locating where to add artwork.
- Interest in recently opened exhibitions and competitions.
- Personalized results did not effectively use the available screen width.
- The three featured recommendations needed a clearer visual hierarchy.
- The preferences form contained too many questions and too much text.
- Question-label font sizes were inconsistent.
- Additional whitespace and simpler wording would improve readability.

**Participant quotes**

“Tell us about your work area is not easy to find.”

“There were too many questions, and it was kind of hard to read.”

“I think the font should be the same, like sizing wise, and less questions”

**Product response**

Improved portfolio navigation, shortened questionnaire copy, standardized typography, increased spacing, introduced progressive disclosure for secondary eligibility questions, widened the desktop results layout and established a more prominent suggested starting point. These improvements were deployed in version F.

Recently opened opportunities remain a future feature because reliable opening-date information is not currently available.

## Consolidated Customer Insights

| Customer insight | Evidence | Product response |
| --- | --- | --- |
| Opportunity discovery is fragmented | Initial discovery interviews | Centralized verified opportunity database |
| Artistic priorities differ between artists | Initial discovery interviews | Personalized preferences and artistic-fit explanations |
| Users struggle to identify where to begin | Reviewers 3 and 4 | Clearer navigation and portfolio entry points |
| Practical preferences should come first | Artist 2 and Reviewer 3 | Preferences-first onboarding |
| Dense information creates friction | Reviewers 3 and 4 | Shorter copy and progressive disclosure |
| Recommendation hierarchy matters | Artist 2 and Reviewer 4 | Larger opportunity names and differentiated recommendations |
| Artists value control over their work | Artist 2 | Manual profile creation and optional AI upload |
| Additional discovery tools could improve usefulness | Artist 2 and Reviewer 4 | Future browsing, recency and saved-opportunity features |

## Business Implications

NYC is OpenCall's initial market rather than a permanent geographic constraint. Its long-term potential lies in reducing the research burden associated with discovering creative opportunities.

Geographic expansion would require scalable opportunity acquisition, verification and maintenance. The existing AI-assisted opportunity-finding agent provides a potential foundation for this process, with human verification retained.

## Research Limitations

The sample is small and convenience-based. Initial interviews and qualitative product reviews provide exploratory evidence, not statistically representative conclusions.

The standardized manual-versus-OpenCall discovery-time comparison has not been completed with documented comparable timings. Willingness to pay, long-term adoption and geographic demand remain unvalidated.

Raw messages, recordings, personal identifiers and private artwork are intentionally excluded from the repository.

See [TEST_LOG.md](../TEST_LOG.md) for technical evaluation, product changes, cost measurements and follow-up usability testing.
