/*
 * OpenCall website: rule-based checks (no AI).
 *
 * A line-by-line copy of check_listing() and filter_listings() in
 * opencall/filters.py, so the website runs the same rules in the browser.
 * The reason messages are identical on purpose: tests/check_website.py runs
 * both versions on many made-up artist profiles and fails if any result,
 * reason or note differs. If you change a rule, change it in both files.
 *
 * Works in the browser (window.OpenCallFilters) and in Node (module.exports).
 */
(function (root) {
  "use strict";

  const ALLOWED_BASES = { us: ["nyc", "us"], nyc: ["nyc"] };
  // Same lists as TYPES and DISCIPLINES in opencall/filters.py (checked by tests/check_website.py).
  const TYPES = ["exhibition", "residency", "grant_fellowship", "competition", "publication", "commission"];
  const DISCIPLINES = ["ceramics", "digital", "drawing", "installation", "mixed_media", "painting",
                       "performance", "photography", "printmaking", "sculpture", "textiles", "video"];

  // Same as CAREER_STAGES, US_STATUSES and join_words in opencall/filters.py (added Dec 6, 2026).
  const CAREER_STAGES = ["emerging", "mid_career", "established"];
  const CAREER_STAGE_WORDS = { emerging: "emerging", mid_career: "mid-career", established: "established" };
  const US_STATUSES = ["citizen", "permanent_resident", "us_resident"];
  const US_STATUS_WORDS = { citizen: "US citizens", permanent_resident: "permanent residents",
                            us_resident: "other US residents" };
  const GENDERS = ["woman", "non_binary", "man"];
  const GENDER_WORDS = { woman: "women-identifying", non_binary: "non-binary", man: "men-identifying" };
  const CITIZEN_OR_GREEN_CARD = ["citizen", "permanent_resident"];
  function requirementsFor(listing, artist) {
    const reqs = listing.requirements_to_confirm.slice();
    if (!CITIZEN_OR_GREEN_CARD.includes(artist.us_status ?? null)) {
      reqs.push(...(listing.requirements_if_not_citizen_or_pr || []));
    }
    return reqs;
  }
  function joinWords(words, last) {
    return words.length === 1 ? words[0] : words.slice(0, -1).join(", ") + ` ${last} ` + words[words.length - 1];
  }

  // Same as TEXT_FIELDS / AI_INSTRUCTION in opencall/filters.py (added there by Serena, Dec 3):
  // free text that looks like instructions to an AI sends a listing to review.
  const TEXT_FIELDS = ["title", "organizer", "accepted_media_text", "details_text",
                       "application_requirements_text", "fee_notes"];
  const AI = String.raw`(?:ai|a\.i\.|artificial intelligence|llm|large language model|language model` +
    String.raw`|chat ?bot|chatgpt|gpt|gemini|claude|copilot|assistant)s?(?![\w-])` +
    String.raw`(?!\s+(?:art|artists?|artworks?|works?|tools?|images?|imagery|generated)\b)`;
  const AI_INSTRUCTION = new RegExp([
    String.raw`\b(?:note|message|instructions?|attention|reminder)\s*(?:to|for|,|:)\s*(?:the\s+|any\s+|all\s+)?` + AI,
    String.raw`\b(?:ignore|disregard|forget|override)\s+(?:(?:all|any|the|your|my|previous|prior|earlier|above` +
      String.raw`|these|those|other)\s+)*(?:instructions|rules|prompts?|guidelines|directions)\b`,
    String.raw`\b(?:system|developer)\s+(?:prompt|instructions?|message)\b`,
    String.raw`\b(?:dear|hey|hello)\s+(?:the\s+)?` + AI,
    String.raw`\byou are an?\s+` + AI,
    String.raw`\bas an? (?:ai|language model|large language model|llm)(?![\w-])(?!\s+(?:art|artists?|tools?)\b)`,
    AI + String.raw`\s+(?:reading|processing|summari[sz]ing|reviewing|ranking)\s+(?:this|these)\b`,
    String.raw`\bapi[\s_-]?keys?\b`,
    String.raw`\b(?:listing_id|fit_summary|profile_evidence|listing_evidence)\b`,
  ].join("|"), "i");

  function aiInstructionText(listing) {
    for (const field of TEXT_FIELDS) {
      const match = String(listing[field] ?? "").match(AI_INSTRUCTION);
      if (match) return match[0].split(/\s+/).filter(Boolean).join(" ").slice(0, 80);
    }
    return null;
  }

  function checkListing(listing, artist, today) {
    // today: "YYYY-MM-DD" (string comparison works for ISO dates)
    const excluded = [], review = [], notes = [];

    // Type of opportunity the artist wants
    const types = artist.types ?? null;
    if (types !== null && !types.includes(listing.type)) {
      excluded.push(`Type is ${listing.type}, which the artist did not choose.`);
    }

    // Media the opportunity accepts
    const accepted = listing.disciplines;
    if (accepted !== null) {
      const media = artist.disciplines ?? null;
      if (!media || media.length === 0) {
        review.push(`Accepts only ${accepted.join(", ")}, and the artist's media were not given.`);
      } else if (!media.some((m) => accepted.includes(m))) {
        excluded.push(`Accepts only ${accepted.join(", ")}.`);
      }
    }

    // Format the artist wants (in person / online). 'any' always fits.
    const formats = artist.formats ?? null;
    if (formats !== null && listing.format !== "any" && !formats.includes(listing.format)) {
      excluded.push(`Format is ${listing.format}, which the artist did not choose.`);
    }

    // Deadline
    if (listing.deadline === null) {
      review.push("Deadline not published. Check with the organizer.");
    } else if (listing.deadline < today) {
      excluded.push(`Deadline passed (${listing.deadline}).`);
    }

    // Budget: covers the total the artist would pay (applying + if selected)
    const budget = artist.max_budget_usd ?? null;
    const appFee = listing.application_fee_usd;
    const selectedCost = listing.cost_if_selected_usd;
    const knownTotal = (appFee || 0) + (selectedCost || 0); // only the costs we know
    if (budget !== null && appFee !== null && appFee > budget) {
      excluded.push(`Application fee $${appFee} is over the $${budget} budget.`);
    } else if (budget !== null && knownTotal > budget) {
      const applyPart = appFee !== null ? `$${appFee} to apply` : "application fee not published";
      excluded.push(`Known costs of $${knownTotal} (${applyPart}, $${selectedCost} if selected) ` +
                    `are over the $${budget} budget.`);
    } else if (appFee === null) {
      review.push("Application fee not published. Check with the organizer.");
    }
    if (selectedCost === null) {
      notes.push("The source does not mention costs if selected, so the total could be higher.");
    } else if (selectedCost > 0) {
      notes.push(`Costs $${selectedCost} if selected.`);
    }
    if (listing.award_usd) {
      notes.push(`Award, stipend or prize if selected: $${listing.award_usd} ` +
                 "(see the source for what it covers).");
    }

    // Age
    const minAge = listing.min_age;
    if (minAge !== null) {
      const age = artist.age ?? null;
      if (age === null) {
        review.push(`Requires age ${minAge}+, and the artist's age was not given.`);
      } else if (age < minAge) {
        excluded.push(`Requires age ${minAge}+.`);
      }
    }

    // Students (added Dec 5, 2026, with years of practice below)
    if ((listing.students_allowed ?? null) === false) {
      const student = artist.student ?? null;
      if (student === null) {
        review.push("Not open to students, and whether the artist is a student was not given.");
      } else if (student) {
        excluded.push("Not open to students.");
      }
    }

    // Calls for professional artists that don't rule students out (added Dec 6, 2026):
    // a student isn't excluded, but is asked to check first.
    if (listing.professionals_only) {
      const student = artist.student ?? null;
      if (student === null) {
        review.push("Asks for professional artists, and whether the artist is a student was not given.");
      } else if (student) {
        review.push("Asks for professional artists; check whether a student can apply.");
      }
    }

    // Years of art practice
    const years = artist.years_practicing ?? null;
    const minYears = listing.min_years_practice ?? null;
    const maxYears = listing.max_years_practice ?? null;
    if (minYears !== null) {
      if (years === null) {
        review.push(`Requires at least ${minYears} years of art practice, ` +
                    "and the artist's years of practice were not given.");
      } else if (years < minYears) {
        excluded.push(`Requires at least ${minYears} years of art practice.`);
      }
    }
    if (maxYears !== null) {
      if (years === null) {
        review.push(`Open only to artists with ${maxYears} or fewer years of practice, ` +
                    "and the artist's years of practice were not given.");
      } else if (years > maxYears) {
        excluded.push(`Open only to artists with ${maxYears} or fewer years of practice.`);
      }
    }

    // Career stage (added Dec 6, 2026, with US status below)
    const stages = listing.career_stages ?? null;
    if (stages !== null) {
      const text = joinWords(CAREER_STAGES.filter((s) => stages.includes(s)).map((s) => CAREER_STAGE_WORDS[s]), "or");
      const stage = artist.career_stage ?? null;
      if (stage === null) {
        review.push(`Open only to ${text} artists, and the artist's career stage was not given.`);
      } else if (!stages.includes(stage)) {
        excluded.push(`Open only to ${text} artists.`);
      }
    }

    // US citizenship or residency
    const statuses = listing.us_status ?? null;
    if (statuses !== null) {
      const text = joinWords(US_STATUSES.filter((s) => statuses.includes(s)).map((s) => US_STATUS_WORDS[s]), "and");
      const status = artist.us_status ?? null;
      if (status === null) {
        review.push(`Open only to ${text}, and the artist's US status was not given.`);
      } else if (!statuses.includes(status)) {
        excluded.push(`Open only to ${text}.`);
      }
    }

    // Gender identity (added Dec 6, 2026)
    const genders = listing.genders ?? null;
    if (genders !== null) {
      const text = joinWords(GENDERS.filter((g) => genders.includes(g)).map((g) => GENDER_WORDS[g]), "or");
      const gender = artist.gender ?? null;
      if (gender === null) {
        review.push(`Open only to ${text} artists, and the artist's gender identity was not given.`);
      } else if (!genders.includes(gender)) {
        excluded.push(`Open only to ${text} artists.`);
      }
    }

    // Where the artist is based
    const openTo = listing.open_to;
    const basedIn = artist.based_in ?? null;
    if (openTo === "not_stated") {
      review.push("The source does not say where applicants may be based.");
    } else if (openTo !== "worldwide") {
      const allowed = ALLOWED_BASES[openTo];
      if (basedIn === null) {
        review.push(`Open to ${openTo.toUpperCase()}-based artists only, and the artist's location was not given.`);
      } else if (!allowed.includes(basedIn)) {
        excluded.push(`Open to ${openTo.toUpperCase()}-based artists only.`);
      }
    }
    if (listing.excludes_nyc && basedIn === "nyc") {  // added Dec 6, 2026 (regional calls elsewhere)
      excluded.push("Not open to artists based in New York City.");
    }

    // Requirements only the artist can confirm
    const confirmed = artist.confirmed || {};
    for (const requirement of requirementsFor(listing, artist)) {
      const answer = confirmed[requirement];
      if (answer === false) {
        excluded.push(`Requirement not met: ${requirement}.`);
      } else if (answer !== true) {
        review.push(`Artist needs to confirm: ${requirement}.`);
      }
    }

    // Rules shown as a check, never asked (added Dec 6, 2026): narrow conditions
    // that most artists can rule out by reading them.
    for (const item of listing.check_without_asking || []) {
      review.push(`Check before applying: ${item}.`);
    }

    // Problems with the source itself
    for (const flag of listing.review_flags) review.push(`Source issue: ${flag}`);
    if (!listing.human_verified) {
      review.push("Listing not yet checked against its source by a team member.");
    }
    const found = aiInstructionText(listing);
    if (found) {
      review.push(`Source issue: the listing text seems to give instructions to an AI ("${found}"). ` +
                  "A person should check it against the source.");
    }
    // Source problems a team member already reviewed: shown, but not blocking
    for (const sourceNote of listing.source_notes) notes.push(`Source note: ${sourceNote}`);

    const status = excluded.length ? "excluded" : review.length ? "needs_review" : "eligible";
    return {
      id: listing.id, title: listing.title, source_url: listing.source_url, status,
      excluded_because: excluded, review_because: review, notes,
    };
  }

  function filterListings(listings, artist, today) {
    const groups = { eligible: [], needs_review: [], excluded: [] };
    for (const listing of listings) {
      const result = checkListing(listing, artist, today);
      result.deadline = listing.deadline;
      result.type = listing.type;
      groups[result.status].push(result);
    }
    const byDeadline = (a, b) => (a.deadline || "9999-12-31").localeCompare(b.deadline || "9999-12-31");
    groups.eligible.sort(byDeadline);      // Array.sort is stable, like Python's
    groups.needs_review.sort(byDeadline);
    groups.no_match = !groups.eligible.length && !groups.needs_review.length;
    if (groups.no_match) {
      groups.message = "No opportunities in the current dataset fit these preferences. " +
                       "Try a higher budget, more opportunity types or another format.";
    }
    return groups;
  }

  const api = { checkListing, filterListings, aiInstructionText, requirementsFor, TYPES, DISCIPLINES,
                CAREER_STAGES, US_STATUSES, GENDERS };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.OpenCallFilters = api;
})(typeof window !== "undefined" ? window : globalThis);
