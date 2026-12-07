# INTENT.md: one-page product brief

Keep it to one page. Write it first, then update it when testing changes your mind.

**Product:** OpenCall · **Team:** Serena Hu, Jasmine Lamba · **Product Page:** https://gen-ai-lab-f26.github.io/final-project-serena-jasmine/

## 1. Who is it for?

*A real person or group you can put the prototype in front of before December 8. Not "students" or "busy professionals."*

- **The person:** NYU undergraduate visual artists working in physical art and media (for example painting, sculpture, photography and video), particularly studio art students who want opportunities to show, fund or develop their work but have limited experience finding and applying to them.
- **How you'll reach them to test:** Recruit 2–3 students from my art classes and creative community to test the prototype using their own portfolios and preferences.

## 2. Their workflow today, and with your product

- **Today (before):** Artists manually search gallery, residency and grant websites, social media, and opportunity databases, review eligibility requirements, and determine whether their artwork aligns with an opportunity's theme, budget, and application requirements.
- **With your product (after):** Artists upload images of their artwork and provide their preferences. OpenCall analyzes their portfolio, filters real opportunity listings (exhibitions, residencies, grants and fellowships, competitions and prizes, publications, and commissions) based on eligibility and practical constraints such as total cost, and recommends relevant opportunities with personalized match explanations and application requirements.

## 3. Your core claim

OpenCall helps emerging artists find an eligible opportunity they would genuinely consider applying to in at least 50% less time than their existing search process.

## 4. Why not just use a plain AI chat?

OpenCall combines multimodal portfolio analysis with a curated collection of verified opportunity listings, rule-based eligibility and deadline checks, budget filters, and standardized comparisons. Instead of generating potentially unsupported recommendations, it grounds each match in an actual opportunity listing and explains its relevance to specific artwork.

## 5. Where a person checks the AI

Artists review the AI's interpretation of their portfolio, confirm their preferences, and verify each opportunity's requirements using the original source before applying or paying any fees. The tool does not automatically submit applications or publish artwork.

## 6. What one run costs

*Run it ten times and divide. In your cube, compare the "On me" credit before and after.*

- **Cost per run:** `$0.00` actual (Google Gemini free tier, `gemini-3.5-flash-lite`); about `$0.004` at paid prices (mean $0.004315 per run; range $0.002159–$0.007843).
- **How you measured it:** the app logs every AI call's tokens and computes the paid-price equivalent (`tools/usage_report.py`). Mean of **10 real runs** on Dec 7, 2026 (version F, all 48 listings), one per made-up artist with public-domain artwork, each one profile draft plus one fit explanation: 5,604 tokens and 8.14 s of AI time on average. 23 requests, 2 failed with Google server errors. Cost grows with how many listings the rules leave for the AI. The rule-based sorting itself uses no AI and costs nothing per run.
- **AI and hosting for 50 users a month (estimate, not measured):** about $8–9: $7 for an always-on Render Starter server (the free plan sleeps after 15 minutes and is capped at 8 AI calls a day), plus about $1.87 of AI at paid prices if each artist runs a full session twice a week (about 433 runs × $0.004315; up to about $3.40 at the costliest measured run). That volume is beyond the free tier's limits, so it assumes Gemini's paid tier. Jasmine's opportunity-finding agent costs under 1 cent a search ($0.0089 and $0.0116 on Dec 4).

## 7. Your first 50 users

Reach emerging artists through NYU studio art classes, student art organizations, creative communities, and referrals from initial testers. Begin with NYU students before expanding to other NYC universities and independent artists.

**Later growth (not for the Dec 8 MVP).** NYC is the first market, not a permanent limit. Expand to other cities once finding and checking listings can scale: Jasmine's opportunity-finding agent (`tools/find_opportunities.py`) can propose new listings, and a person still checks each one against its source before it goes in. The main value to lead with is cutting the time artists spend finding opportunities. This direction comes from one usability reviewer's qualitative feedback (section 10); it has not been measured.

## 8. Not building (yet)

- Automated applications, payments, or communication with galleries and other organizers.
- A comprehensive, real-time database of every art opportunity.
- Wider geographic coverage before the Dec 8 submission: the MVP stays focused on NYC artists (section 7 has the growth plan).
- Opportunities for disciplines outside physical art and media, such as writing, music or dance.
- AI-generated artwork or predictions of acceptance.

## 9. Riskiest assumption

AI can interpret an artist's portfolio and identify eligible opportunities that the artist would genuinely consider applying to, rather than simply matching broad keywords or superficial visual similarities.

## 10. Initial Customer Discovery

Interview 1: Student Filmmaker
- Began pursuing filmmaking in college and approaches film primarily through a business lens.
- Does not typically apply directly to exhibitions but has experience pursuing creative and professional opportunities.
- Reported that applying within the first 24 hours can improve the likelihood of receiving a response for the types of opportunities she pursues.
- Uses Instagram and YouTube and engages with photography primarily out of personal creative interest.
- May abandon an application if closer inspection reveals that the opportunity is not appropriate for her or her work will not be ready in time.
- Evaluates unfamiliar organizations by reviewing their websites, social media presence and overall impression.
Key insight: Timely discovery, personal relevance, application readiness and organizational credibility influence whether a creative opportunity is worth pursuing.

Interview 2: Multidisciplinary Student Artist
- Music business major minoring in studio art and creative writing, with experience in drawing, illustration, painting, media, writing and zines.
- Has not exhibited physical artwork because doing so feels intimidating but has successfully submitted written work and zines to smaller publications.
- Has had two works published through opportunities that used Google Forms for submissions.
- Discovers opportunities through design classes and Instagram open calls.
- Identified finding opportunities as the most difficult part of the process: “It's the hardest part is just finding out about it.”
- Evaluates opportunities based on the people, community and overall feel, while recognizing that other artists may prioritize prestige.
- Experienced frustration when repeated editorial requests substantially changed a short poem.
Key insight: Opportunity discovery, creative alignment, community and confidence are important considerations for emerging artists. Submission mechanics themselves may not be the primary barrier.

### Preliminary Research Findings
1. Creative opportunity discovery is fragmented across social media, educational networks and informal channels.
2. Artists assess opportunities using subjective factors such as artistic alignment, community and organizational credibility.
3. Application readiness and timing may influence whether an artist pursues an opportunity.
4. Emerging artists may experience psychological barriers when pursuing unfamiliar professional opportunities.
5. Artists' motivations vary, suggesting that personalized recommendations should incorporate individual goals rather than assume a universal definition of opportunity quality.

### Implications for OpenCall
- Prioritize centralized discovery and personalized artistic relevance.
- Allow artists to specify creative interests and professional goals in addition to practical eligibility constraints.
- Display original organizer links, application requirements, deadlines and relevant uncertainties prominently.
- Retain deterministic budget and eligibility checks while avoiding unsupported judgments about an organizer's prestige or legitimacy.

### Usability reviewer feedback on business value (Dec 7)
Reviewer 3 (a peer reviewer, anonymised; `TEST_LOG.md` section 3) gave qualitative feedback after using the beta:
- Responded positively to OpenCall's marketing and positioning.
- Suggested covering opportunities beyond NYC to reach a broader community of artists.
- Saw significant potential value if OpenCall can substantially reduce the time and effort artists spend researching open calls on their own.

Key insight: OpenCall's value may go beyond personalised recommendations. Bringing scattered opportunity information together could make it a discovery platform for emerging artists in different cities.

Implications:
- Treat NYC as the first market, not a permanent limit.
- Expand geographically once researching and checking listings can scale.
- Lead with less time spent finding opportunities as the main value.
- Use the existing opportunity-finding agent to help grow the database, with a person still checking every listing.

This is one person's opinion, not measured evidence of time saved, market demand or willingness to pay.

Consider film stills and zine pages as supported portfolio inputs where relevant to the available exhibition dataset.

Keep the initial MVP focused on exhibition opportunities rather than expanding into all creative jobs, festivals and publication submissions.
