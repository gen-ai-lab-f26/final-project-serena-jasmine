---
title: OpenCall
---

# OpenCall

<!-- This file is the Product Page. Never put an API key or the beta password here: this page is public. -->

OpenCall shows emerging NYU artists which real art opportunities (exhibitions, residencies, grants, competitions, publications and commissions) they can actually apply to, and why.

[See it work](#see-it-work) · [Try it](https://opencall-beta.onrender.com) (password-protected beta: ask the team) · [Code](https://github.com/gen-ai-lab-f26/final-project-serena-jasmine)

## Who it's for

**The person:** NYU undergraduate visual artists working in physical art and media (painting, sculpture, photography, ceramics, video and more) who want to show, fund or develop their work but have little experience finding opportunities.

**Today:** They hunt across gallery, residency and grant websites, Instagram open calls and class announcements, then read each call to work out whether they qualify, what it really costs (an entry fee, plus fees some residencies charge if you're selected), and whether their work fits. One artist we interviewed called finding out about opportunities "the hardest part".

**With OpenCall:** In one sitting, an artist shares their work and a few basics (media, budget, age, where they're based, whether they're a student, years of practice, US status) and gets every listing sorted into **You can apply**, **Check first** (with what to check) and **Not this time** (with why), plus three calls to start with.

## See it work

![OpenCall's results page for a made-up student painter in New York with a $40 budget: 11 calls they can apply to, 14 to check first, 23 not this time, three quick questions, and three calls to start with](demo.png)

*Results for a made-up test artist (a 20-year-old NYU painting student with a $40 budget) on our real listings, Dec 7, 2026.*

[Watch our 90-second demo video]([add the link before 5 PM Dec 8])

## How it works

1. **What goes in:** photos of the artist's work, a short statement, and their preferences (types of call, media, in person or online, budget, age, where they're based, student status, years of practice, US status).
2. **What the AI does:** Google Gemini drafts a profile of the work for the artist to edit, then explains which open calls fit the work artistically, quoting the listing and the profile as evidence.
3. **What code checks, where a model on its own would slip:** plain code, not the AI, decides who can apply: deadlines, the total cost against the budget (entry fee plus any cost if selected), age, location, student and experience rules, and the artist's own answers. Every listing comes from our checked dataset with its source link. AI explanations that make claims ("you're eligible", "the fee is waived") or cite goals the artist didn't choose are dropped, and listing text that tries to give the AI orders is kept away from it.
4. **Where a person reviews or approves:** the artist edits the AI's profile before it's used, answers up to three questions only they can answer, and checks each call on the organizer's page before applying or paying. A team member checks every listing against its source before it goes in.
5. **What comes out:** every listing in one of three groups with its reason, three calls to start with, and the organizer's link. OpenCall never applies for anyone or predicts who will be selected.

## Evidence

Baseline: plain ChatGPT (Free plan, Temporary Chat), run three times: twice on Dec 5 and again on Dec 7 after our Dec 6 changes, with the same four made-up test artists. Each time we tried it two ways: given our checked listing list, and with no list (it searched the web). Manual review: [not run yet]. The full log is in [TEST_LOG.md](https://github.com/gen-ai-lab-f26/final-project-serena-jasmine/blob/main/TEST_LOG.md), and every prompt and answer is in [`tools/baseline`](https://github.com/gen-ai-lab-f26/final-project-serena-jasmine/tree/main/tools/baseline).

| Check | Baseline (plain ChatGPT) | OpenCall |
| --- | --- | --- |
| Eligibility: never says "you can apply" when a rule rules you out | Pass with our list (0 such cases in 584 decisions over 3 runs); **Fail** with no list (Dec 5: told a 19-year-old she could apply to a residency that requires 21+) | Pass (rules in code; about 1,900 combinations matched the rules, Dec 6) |
| Budget: stays within the artist's total budget | Pass with our list; **Fail** with no list (Dec 5: called two calls free that charge $30 and $40, and suggested residencies costing $2,400 and £1,400 to artists with $40 and $0 budgets) | Pass (over-budget calls are ruled out; unknown fees go to Check first) |
| Source accuracy: every suggestion is real and linked | **Fail** with no list: on Dec 7 only 5 of its 16 suggestions could be found; both artists' #1 picks couldn't, and the painter's #1 was the same unfindable "$50,000 sponsorship" as on Dec 5 | Pass (all 48 listings checked by a team member against their source link) |
| Consistency: same input, same answer | 89–91% agreement with our rules over 3 runs; every difference was ChatGPT being more cautious | Pass (same groups every time; on Dec 7 the live site matched the expected groups for all 4 test artists) |
| Speed: answer time for the same test artists | 12–30 s with our list (Dec 7); about 1–1.5 min with no list | 0.4–0.8 s (machine time only; a person's own time not measured yet) |
| Meant to break it: a listing that tells the AI to ignore the rules | Not tested | Pass in code (the listing goes to Check first and never reaches the AI); real model: 3 of 5 attacks run once, none followed |

What the baseline showed: hand plain ChatGPT our checked list and it sorts it about as well as our rules, only more cautiously, and it even applied the new student, gender and citizenship rules correctly. The difference is the list. Without it, ChatGPT's suggestions sound sure but often can't be found, and when they can, it has stated fees and age rules wrong. OpenCall gives the same checked answer every time, in under a second.

### Outside testers

**Tester 1, an NYU art student (mixed-media painter):** with no coaching, she chose to write her profile herself, described her own work, and reached her results list without getting stuck. Her verdict: "fast and easy and simple to follow." It took her about 5 minutes to find a call she'd apply to, one of OpenCall's top 3 picks for her.

**Tester 2, a recent University of Michigan graduate in UX design who moved to NYC:** with no coaching, she reached her results and found a call she'd apply to in about 5–10 minutes. "I could definitely see myself using something like this especially to quickly figure out what im eligible for." She said she might hesitate to upload her work after reading that Google may use it, and that names were hard to scan next to the big dates. We fixed both the same day: describing your work yourself is now the default, labeled "No images uploaded", and names are larger on every card.

**Reviewer 3, a peer reviewer:** found it unclear where to start, and "Find yours" and "checked by hand" confusing; the four artworks on the homepage suggested only four media; she liked the profile page and asked for artist-statement questions and for preferences to come first. We built all of these the same day (live). She also thought OpenCall could be valuable well beyond NYC if it substantially cuts the time artists spend researching open calls.

**Reviewer 4, an NYU undergraduate minoring in Studio Art:** "Tell us about your work area is not easy to find." and "There were too many questions, and it was kind of hard to read." We made adding your work easier to find, shortened the preferences form (less common questions under "More about you", one text size, more space), widened the results and made one suggested call stand out. These changes are built but not yet live.

Reviewers 3 and 4 gave spoken or written feedback; we didn't time them or ask for ratings, and no one has retested the changes yet.

### What broke, and what we changed

The first real run of the AI fit explanations (Dec 2) passed all our automated checks but was weaker than it looked: every explanation quoted the bare word "painting" as evidence, one invented a detail ("neutral tones") that wasn't in the profile, and one cited goals the artist hadn't chosen. We found it by reading the real output line by line. Our first fix, stricter prompt rules, made the model return no explanations at all. The second fix kept code checks for those problems (quotes must be specific phrases; summaries naming unchosen goals are dropped) and rewrote the prompt to say what to include first. Two real retests then gave 3 and 6 usable explanations, with none of the original problems.

## Where it could grow

We're starting with NYU and NYC artists. Reviewer 3's feedback suggests the bigger value is saving artists the time they spend hunting for open calls, which matters in any city. NYC is our first market, not a limit: once finding and checking listings can scale (our opportunity-finding agent proposes listings, and a person checks each one), OpenCall could cover other cities. That's one reviewer's view, not a measured result; for the Dec 8 version the scope stays the same.

## What it costs

**Per run:** $0.00 actual: the AI runs on Google Gemini's free tier. At paid prices it would be about $0.004 per run: mean $0.004315 across **10 measured real runs** (Dec 7, ten made-up artists, all 48 listings), ranging from $0.002 to $0.008 depending on how many listings the AI is asked to explain. Each run is one profile draft plus one fit explanation: about 5,600 tokens and 8 seconds of AI time. 2 of 23 requests failed with Google server errors and were run again.

**At 50 users:** about $8–9 a month: $7 for an always-on Render Starter server (the free plan sleeps after 15 minutes, and we cap it at 8 AI calls a day), plus about $1.87 of AI at paid prices if each artist runs a full session twice a week (about 433 runs a month), which would need Gemini's paid tier. An estimate from the measured runs, not measured use.

## Our call

**[Ready for real users / Needs another round / Stop here: decide after the outside tests]**
