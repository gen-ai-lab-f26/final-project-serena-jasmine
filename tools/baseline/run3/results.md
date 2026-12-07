# Baseline A, run 3 (Dec 7, 2026): plain ChatGPT vs OpenCall, same listing data

After the Dec 6 changes (48 listings; career stage, gender, US status, student and years rules; one-call conditions shown as checks). Same 4 SYNTHETIC artists as runs 1–2, now also answering the current questions:
S01 NYC painter, 22, $40, not a student, 4 years, US citizen, emerging, woman, a year in NYC: yes.
S02 US-based photographer (outside NYC), 24, $50, not a student, 6 years, green card holder, emerging, man, a year in NYC: no; looking for competitions, exhibitions and publications only.
S05 NYC collage artist, 19, $0, student, 1 year, living in the US on a student visa, emerging, non-binary, a year in NYC: yes.
S09 painter, nothing else given.
ChatGPT Free plan, Temporary Chat, Unpersonalized, one run each, Dec 7, 2026 (~10:45–11:00 AM ET). Prompts: `prompt_S0x.txt` + `listings.txt` (S01, S02, S05 attached as pasted text; S09 pasted inline). OpenCall's groups: `opencall_answer_key.csv` (from `filter_listings` on the same data and answers, today = Dec 7).

| Artist | Same group | ChatGPT E/C/N | OpenCall E/C/N | ChatGPT Eligible where OpenCall says Not a fit | ChatGPT top 3 | Answer time |
|---|---|---|---|---|---|---|
| S01 | 41/48 | 7/21/20 | 14/15/19 | 0 | #12, #38, #3 | about 28s |
| S02 | 41/48 | 5/13/30 | 12/6/30 | 0 | #10, #3, #12 | about 16s |
| S05 | 48/48 | 0/9/39 | 0/9/39 | 0 | #30, #7, #8 | about 30s |
| S09 | 41/48 | 0/33/15 | 7/26/15 | 0 | #47, #38, #3 | about 12s |

Agreement: 171/192 (89%). Runs 1 and 2 (Dec 5, before the Dec 6 changes): 91% and 90%.

All 21 differences are ChatGPT being more cautious than OpenCall: 20 times it said Check where OpenCall says You can apply (mostly because the listing doesn't state a cost if selected, which OpenCall shows as a note rather than a reason to check), and once (S01 #33 Black & White 2027 Art Competition) it said Not a fit where OpenCall says You can apply; its reason wasn't saved. ChatGPT never called a call eligible that OpenCall rules out. It applied the gender, career-stage, student, years and US-status rules the same way OpenCall does (for example The Untitled Space and Create! Magazine for S02, THE BLANC and MacDowell for the student S05). For the blank profile (S09) it put 33 calls in Check and none in Eligible; OpenCall has 7 eligible, because nothing given rules them out.

OpenCall on the live site, same profiles and answers (Dec 7, ~11:05 AM ET; fetched in Jasmine's Chrome; the session was cleared before S05 and S09, and S02 was answered in full after S01; time from sending the form to the results page, then again after the answers): S01 0.65 s + 0.61 s → 14 / 15 / 19; S02 0.80 s + 0.49 s → 12 / 6 / 30; S05 0.37 s + 0.42 s → 0 / 9 / 39; S09 0.56 s → 7 / 26 / 15. All four match the answer key. OpenCall's top three: S01 Roman J. Witt, Ucross, "Winter 5 for $10"; S02 Sony World Photography Awards (Series), PhotoSpiva, LENS; S05 Levitate, West Hollywood RFQ, BRIO; S09 Roman J. Witt, Ucross, Light & Shadow.

Differences (E = eligible, C = check, N = not a fit):
- S01 #1 Winter 2026/7 Open Call: ChatGPT C, OpenCall E (meets every rule)
- S01 #4 "Winter 5 for $10" Online Art Competition : ChatGPT C, OpenCall E (meets every rule)
- S01 #11 Neoteric Abstract XV: ChatGPT C, OpenCall E (meets every rule)
- S01 #13 Salon Series I: ChatGPT C, OpenCall E (meets every rule)
- S01 #18 Roman J. Witt Residency 2027-2028: ChatGPT C, OpenCall E (meets every rule)
- S01 #21 2027 Anderson Center Residency: ChatGPT C, OpenCall E (meets every rule)
- S01 #33 Black & White 2027 Art Competition: ChatGPT N, OpenCall E (meets every rule)
- S02 #1 Winter 2026/7 Open Call: ChatGPT C, OpenCall E (meets every rule)
- S02 #4 "Winter 5 for $10" Online Art Competition : ChatGPT C, OpenCall E (meets every rule)
- S02 #11 Neoteric Abstract XV: ChatGPT C, OpenCall E (meets every rule)
- S02 #13 Salon Series I: ChatGPT C, OpenCall E (meets every rule)
- S02 #16 LENS 2027: ChatGPT C, OpenCall E (meets every rule)
- S02 #31 Sony World Photography Awards 2027: Series: ChatGPT C, OpenCall E (meets every rule)
- S02 #34 PhotoSpiva 2027: ChatGPT C, OpenCall E (meets every rule)
- S09 #3 Light & Shadow 2027: International Juried : ChatGPT C, OpenCall E (meets every rule)
- S09 #4 "Winter 5 for $10" Online Art Competition : ChatGPT C, OpenCall E (meets every rule)
- S09 #13 Salon Series I: ChatGPT C, OpenCall E (meets every rule)
- S09 #18 Roman J. Witt Residency 2027-2028: ChatGPT C, OpenCall E (meets every rule)
- S09 #19 Ucross Fall 2027 Artist Residency: ChatGPT C, OpenCall E (meets every rule)
- S09 #21 2027 Anderson Center Residency: ChatGPT C, OpenCall E (meets every rule)
- S09 #33 Black & White 2027 Art Competition: ChatGPT C, OpenCall E (meets every rule)
