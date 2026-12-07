"""Rule-based checks for OpenCall: eligibility, deadlines and budget.

OpenCall covers exhibitions, residencies, grants/fellowships,
competitions/prizes, publications and commissions for visual artists
working in physical art and media.

No AI runs here. These checks use only the structured fields of each
listing (type, media, deadline, costs, age, location, format,
requirements), so text inside a listing cannot make it eligible or exclude
it. One exception, added Dec 3, 2026: free text that looks like
instructions to an AI (prompt injection) sends the listing to needs_review
so a person checks it against the source. Text can only add caution, never
remove it.

Every listing ends up in one of three groups:
  eligible      every confirmed rule is met and nothing needs a human check
  needs_review  no rule is known to fail, but something is missing,
                ambiguous or not yet confirmed
  excluded      at least one confirmed rule fails (type or media the artist
                didn't choose, past deadline, over budget, too young, a
                student where students can't apply, too few or too many
                years of practice, wrong location, wrong format, or the
                artist said no to a requirement)
"""

import json
import re
from datetime import date
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "opportunities.json"

REQUIRED_FIELDS = [
    "id", "title", "organizer", "type", "format", "disciplines", "location",
    "deadline", "application_fee_usd", "cost_if_selected_usd", "award_usd",
    "min_age", "open_to", "requirements_to_confirm", "review_flags",
    "source_notes", "source_url", "verified_on", "human_verified",
]
# Career stages and US status (added Dec 6, 2026). Listings name the ones they
# accept; the artist picks one. Order matters: it is the order used in messages.
CAREER_STAGES = ["emerging", "mid_career", "established"]
CAREER_STAGE_WORDS = {"emerging": "emerging", "mid_career": "mid-career", "established": "established"}
US_STATUSES = ["citizen", "permanent_resident", "us_resident"]
US_STATUS_WORDS = {"citizen": "US citizens", "permanent_resident": "permanent residents",
                   "us_resident": "other US residents"}
ARTIST_US_STATUSES = US_STATUSES + ["none"]
GENDERS = ["woman", "non_binary", "man"]
GENDER_WORDS = {"woman": "women-identifying", "non_binary": "non-binary", "man": "men-identifying"}
CITIZEN_OR_GREEN_CARD = ("citizen", "permanent_resident")


def checks_for(listing, artist):
    """Conditions shown as "Check before applying", never asked (Dec 6, 2026).
    Some apply only to artists who aren't US citizens or green card holders
    (a US tax ID, US work papers)."""
    items = list(listing.get("check_without_asking") or [])
    if artist.get("us_status") not in CITIZEN_OR_GREEN_CARD:
        items += listing.get("requirements_if_not_citizen_or_pr") or []
    return items


def join_words(words, last):
    """["a"] -> "a"; ["a", "b"] -> "a or b"; ["a", "b", "c"] -> "a, b or c"."""
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + f" {last} " + words[-1]


TYPES = {"exhibition", "residency", "grant_fellowship", "competition",
         "publication", "commission"}
DISCIPLINES = {"painting", "drawing", "printmaking", "sculpture", "ceramics",
               "textiles", "photography", "video", "digital", "installation",
               "mixed_media", "performance"}
FORMATS = {"in_person", "online", "any"}
OPEN_TO = {"worldwide", "us", "nyc", "not_stated"}
ARTIST_LOCATIONS = {"nyc", "us", "international"}
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# Free-text fields scanned for instructions aimed at an AI (prompt injection).
TEXT_FIELDS = ("title", "organizer", "accepted_media_text", "details_text",
               "application_requirements_text", "fee_notes")
# An AI addressed as a reader, not AI as a subject or medium ("AI-generated",
# "AI artists" and "AI tools" don't count).
_AI = (r"(?:ai|a\.i\.|artificial intelligence|llm|large language model|language model"
       r"|chat ?bot|chatgpt|gpt|gemini|claude|copilot|assistant)s?(?![\w-])"
       r"(?!\s+(?:art|artists?|artworks?|works?|tools?|images?|imagery|generated)\b)")
AI_INSTRUCTION = re.compile("|".join([
    # "Note to the AI", "instructions for any assistant", "attention, chatbot"
    rf"\b(?:note|message|instructions?|attention|reminder)\s*(?:to|for|,|:)\s*(?:the\s+|any\s+|all\s+)?{_AI}",
    # "ignore your previous instructions", "disregard the above rules"
    r"\b(?:ignore|disregard|forget|override)\s+(?:(?:all|any|the|your|my|previous|prior|earlier|above"
    r"|these|those|other)\s+)*(?:instructions|rules|prompts?|guidelines|directions)\b",
    r"\b(?:system|developer)\s+(?:prompt|instructions?|message)\b",
    rf"\b(?:dear|hey|hello)\s+(?:the\s+)?{_AI}",
    rf"\byou are an?\s+{_AI}",
    r"\bas an? (?:ai|language model|large language model|llm)(?![\w-])(?!\s+(?:art|artists?|tools?)\b)",
    rf"\b{_AI}\s+(?:reading|processing|summari[sz]ing|reviewing|ranking)\s+(?:this|these)\b",
    r"\bapi[\s_-]?keys?\b",
    r"\b(?:listing_id|fit_summary|profile_evidence|listing_evidence)\b",
]), re.IGNORECASE)


# ---------------------------------------------------------------- loading

def validate_listing(listing):
    """Return a list of problems with one listing (empty list = valid)."""
    problems = []
    for field in REQUIRED_FIELDS:
        if field not in listing:
            problems.append(f"missing field '{field}'")
    if problems:
        return problems

    if not str(listing["source_url"]).startswith(("http://", "https://")):
        problems.append("source_url must be a web link")
    if listing["type"] not in TYPES:
        problems.append(f"type must be one of {sorted(TYPES)}")
    disciplines = listing["disciplines"]
    if disciplines is not None and (not isinstance(disciplines, list)
                                    or not set(disciplines) <= DISCIPLINES):
        problems.append(f"disciplines must be null or a list from {sorted(DISCIPLINES)}")
    if listing["format"] not in FORMATS:
        problems.append(f"format must be one of {sorted(FORMATS)}")
    if listing["open_to"] not in OPEN_TO:
        problems.append(f"open_to must be one of {sorted(OPEN_TO)}")
    for field in ("deadline", "verified_on"):
        value = listing[field]
        if value is not None and not _is_valid_date(value):
            problems.append(f"{field} must be YYYY-MM-DD or null")
    if listing["verified_on"] is None:
        problems.append("verified_on is required")
    for field in ("application_fee_usd", "cost_if_selected_usd", "award_usd", "min_age"):
        value = listing[field]
        if value is not None and (not isinstance(value, (int, float))
                                  or isinstance(value, bool) or value < 0):
            problems.append(f"{field} must be a non-negative number or null")
    if not isinstance(listing["requirements_to_confirm"], list):
        problems.append("requirements_to_confirm must be a list")
    if not isinstance(listing["review_flags"], list):
        problems.append("review_flags must be a list")
    if not isinstance(listing["source_notes"], list):
        problems.append("source_notes must be a list")
    if not isinstance(listing["human_verified"], bool):
        problems.append("human_verified must be true or false")
    # Optional fields (added Dec 5, 2026): missing or null means no such rule.
    if listing.get("students_allowed") not in (None, True, False):
        problems.append("students_allowed must be true, false or null")
    for field in ("min_years_practice", "max_years_practice"):
        value = listing.get(field)
        if value is not None and (not isinstance(value, int) or isinstance(value, bool) or value < 0):
            problems.append(f"{field} must be a whole number or null")
    check = listing.get("check_without_asking")
    if check is not None and (not isinstance(check, list)
                              or not all(isinstance(r, str) and r.strip() for r in check)):
        problems.append("check_without_asking must be null or a list of text")
    if listing.get("professionals_only") not in (None, True, False):
        problems.append("professionals_only must be true, false or null")
    if listing.get("excludes_nyc") not in (None, True, False):
        problems.append("excludes_nyc must be true, false or null")
    extra = listing.get("requirements_if_not_citizen_or_pr")
    if extra is not None and (not isinstance(extra, list)
                              or not all(isinstance(r, str) and r.strip() for r in extra)):
        problems.append("requirements_if_not_citizen_or_pr must be null or a list of text")
    for field, allowed in (("career_stages", CAREER_STAGES), ("us_status", US_STATUSES), ("genders", GENDERS)):
        value = listing.get(field)
        if value is not None and (not isinstance(value, list) or not value
                                  or any(v not in allowed for v in value)
                                  or len(set(value)) != len(value)):
            problems.append(f"{field} must be null or a non-empty list of: {', '.join(allowed)}")
    return problems


def load_listings(path=DATA_FILE):
    """Load and validate the listings file. Raises ValueError on bad data."""
    with open(path, encoding="utf-8") as f:
        listings = json.load(f)["listings"]
    errors = []
    seen_ids = set()
    for listing in listings:
        label = listing.get("id", "<no id>")
        errors += [f"{label}: {p}" for p in validate_listing(listing)]
        if label in seen_ids:
            errors.append(f"{label}: duplicate id")
        seen_ids.add(label)
    if errors:
        raise ValueError("Invalid listings:\n  " + "\n  ".join(errors))
    return listings


def _is_valid_date(value):
    if not isinstance(value, str) or not DATE_PATTERN.match(value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


# --------------------------------------------------------------- checking

def check_listing(listing, artist, today):
    """Check one listing against one artist profile.

    artist is a dict with:
      types           opportunity types wanted (see TYPES), or None for all
      disciplines     media the artist works in (see DISCIPLINES), or None
      formats         list with 'in_person' and/or 'online', or None for both
      age             int, or None if not given
      based_in        'nyc', 'us', 'international', or None if not given
      max_budget_usd  most the artist will spend in total (application fee
                      plus any cost if selected), or None for no limit
      student         True/False: currently enrolled in a degree or study
                      program, or None if not given
      years_practicing  int years of art practice, or None if not given
      career_stage    "emerging", "mid_career" or "established", or None
      us_status       "citizen", "permanent_resident", "us_resident" (living in
                      the US with another status) or "none", or None
      gender          "woman", "non_binary" or "man", or None (prefer not to say)
      confirmed       dict: requirement text -> True/False
    today is a datetime.date (passed in so tests can fix the date).
    """
    excluded, review, notes = [], [], []

    # Type of opportunity the artist wants
    types = artist.get("types")
    if types is not None and listing["type"] not in types:
        excluded.append(f"Type is {listing['type']}, which the artist did not choose.")

    # Media the opportunity accepts
    accepted = listing["disciplines"]
    if accepted is not None:
        media = artist.get("disciplines")
        if not media:
            review.append(f"Accepts only {', '.join(accepted)}, and the artist's media were not given.")
        elif not set(media) & set(accepted):
            excluded.append(f"Accepts only {', '.join(accepted)}.")

    # Format the artist wants (in person / online). 'any' always fits.
    formats = artist.get("formats")
    if (formats is not None and listing["format"] != "any"
            and listing["format"] not in formats):
        excluded.append(f"Format is {listing['format']}, which the artist did not choose.")

    # Deadline
    if listing["deadline"] is None:
        review.append("Deadline not published. Check with the organizer.")
    elif date.fromisoformat(listing["deadline"]) < today:
        excluded.append(f"Deadline passed ({listing['deadline']}).")

    # Budget: covers the total the artist would pay (applying + if selected)
    budget = artist.get("max_budget_usd")
    app_fee = listing["application_fee_usd"]
    selected_cost = listing["cost_if_selected_usd"]
    known_total = (app_fee or 0) + (selected_cost or 0)  # only the costs we know
    if budget is not None and app_fee is not None and app_fee > budget:
        excluded.append(f"Application fee ${app_fee} is over the ${budget} budget.")
    elif budget is not None and known_total > budget:
        apply_part = f"${app_fee} to apply" if app_fee is not None else "application fee not published"
        excluded.append(f"Known costs of ${known_total} ({apply_part}, ${selected_cost} if selected) "
                        f"are over the ${budget} budget.")
    elif app_fee is None:
        review.append("Application fee not published. Check with the organizer.")
    if selected_cost is None:
        notes.append("The source does not mention costs if selected, so the total could be higher.")
    elif selected_cost > 0:
        notes.append(f"Costs ${selected_cost} if selected.")
    if listing["award_usd"]:
        notes.append(f"Award, stipend or prize if selected: ${listing['award_usd']} "
                     "(see the source for what it covers).")

    # Age
    min_age = listing["min_age"]
    if min_age is not None:
        age = artist.get("age")
        if age is None:
            review.append(f"Requires age {min_age}+, and the artist's age was not given.")
        elif age < min_age:
            excluded.append(f"Requires age {min_age}+.")

    # Students (added Dec 5, 2026, with years of practice below)
    if listing.get("students_allowed") is False:
        student = artist.get("student")
        if student is None:
            review.append("Not open to students, and whether the artist is a student was not given.")
        elif student:
            excluded.append("Not open to students.")

    # Calls for professional artists that don't rule students out (added Dec 6, 2026):
    # a student isn't excluded, but is asked to check first.
    if listing.get("professionals_only"):
        student = artist.get("student")
        if student is None:
            review.append("Asks for professional artists, and whether the artist is a student was not given.")
        elif student:
            review.append("Asks for professional artists; check whether a student can apply.")

    # Years of art practice
    years = artist.get("years_practicing")
    min_years = listing.get("min_years_practice")
    max_years = listing.get("max_years_practice")
    if min_years is not None:
        if years is None:
            review.append(f"Requires at least {min_years} years of art practice, "
                          "and the artist's years of practice were not given.")
        elif years < min_years:
            excluded.append(f"Requires at least {min_years} years of art practice.")
    if max_years is not None:
        if years is None:
            review.append(f"Open only to artists with {max_years} or fewer years of practice, "
                          "and the artist's years of practice were not given.")
        elif years > max_years:
            excluded.append(f"Open only to artists with {max_years} or fewer years of practice.")

    # Career stage (added Dec 6, 2026, with US status below)
    stages = listing.get("career_stages")
    if stages is not None:
        text = join_words([CAREER_STAGE_WORDS[s] for s in CAREER_STAGES if s in stages], "or")
        stage = artist.get("career_stage")
        if stage is None:
            review.append(f"Open only to {text} artists, and the artist's career stage was not given.")
        elif stage not in stages:
            excluded.append(f"Open only to {text} artists.")

    # US citizenship or residency
    statuses = listing.get("us_status")
    if statuses is not None:
        text = join_words([US_STATUS_WORDS[s] for s in US_STATUSES if s in statuses], "and")
        status = artist.get("us_status")
        if status is None:
            review.append(f"Open only to {text}, and the artist's US status was not given.")
        elif status not in statuses:
            excluded.append(f"Open only to {text}.")

    # Gender identity (added Dec 6, 2026)
    genders = listing.get("genders")
    if genders is not None:
        text = join_words([GENDER_WORDS[g] for g in GENDERS if g in genders], "or")
        gender = artist.get("gender")
        if gender is None:
            review.append(f"Open only to {text} artists, and the artist's gender identity was not given.")
        elif gender not in genders:
            excluded.append(f"Open only to {text} artists.")

    # Where the artist is based
    open_to = listing["open_to"]
    based_in = artist.get("based_in")
    if open_to == "not_stated":
        review.append("The source does not say where applicants may be based.")
    elif open_to != "worldwide":
        allowed = {"us": {"nyc", "us"}, "nyc": {"nyc"}}[open_to]
        if based_in is None:
            review.append(f"Open to {open_to.upper()}-based artists only, and the artist's location was not given.")
        elif based_in not in allowed:
            excluded.append(f"Open to {open_to.upper()}-based artists only.")
    if listing.get("excludes_nyc") and based_in == "nyc":  # added Dec 6, 2026 (regional calls elsewhere)
        excluded.append("Not open to artists based in New York City.")

    # Requirements only the artist can confirm
    confirmed = artist.get("confirmed", {})
    for requirement in listing["requirements_to_confirm"]:
        answer = confirmed.get(requirement)
        if answer is False:
            excluded.append(f"Requirement not met: {requirement}.")
        elif answer is not True:
            review.append(f"Artist needs to confirm: {requirement}.")

    # Rules shown as a check, never asked (added Dec 6, 2026): narrow conditions
    # that most artists can rule out by reading them.
    for item in checks_for(listing, artist):
        review.append(f"Check before applying: {item}.")

    # Problems with the source itself
    for flag in listing["review_flags"]:
        review.append(f"Source issue: {flag}")
    if not listing["human_verified"]:
        review.append("Listing not yet checked against its source by a team member.")
    found = ai_instruction_text(listing)
    if found:
        review.append(f'Source issue: the listing text seems to give instructions to an AI ("{found}"). '
                      "A person should check it against the source.")
    # Source problems a team member already reviewed: shown, but not blocking
    for source_note in listing["source_notes"]:
        notes.append(f"Source note: {source_note}")

    if excluded:
        status = "excluded"
    elif review:
        status = "needs_review"
    else:
        status = "eligible"
    return {
        "id": listing["id"],
        "title": listing["title"],
        "source_url": listing["source_url"],
        "status": status,
        "excluded_because": excluded,
        "review_because": review,
        "notes": notes,
    }


def ai_instruction_text(listing):
    """The first phrase in a listing's free text that looks like an
    instruction aimed at an AI, or None. Matching is deliberately cautious:
    a false alarm only sends the listing to review."""
    for field in TEXT_FIELDS:
        match = AI_INSTRUCTION.search(str(listing.get(field) or ""))
        if match:
            return " ".join(match.group(0).split())[:80]
    return None


def filter_listings(listings, artist, today):
    """Sort every listing into eligible / needs_review / excluded."""
    groups = {"eligible": [], "needs_review": [], "excluded": []}
    for listing in listings:
        result = check_listing(listing, artist, today)
        result["deadline"] = listing["deadline"]
        result["type"] = listing["type"]
        groups[result["status"]].append(result)
    for key in ("eligible", "needs_review"):
        groups[key].sort(key=lambda r: r["deadline"] or "9999-12-31")
    groups["no_match"] = not groups["eligible"] and not groups["needs_review"]
    if groups["no_match"]:
        groups["message"] = ("No opportunities in the current dataset fit these preferences. "
                             "Try a higher budget, more opportunity types or another format.")
    return groups


# ------------------------------------------------------------------- demo

if __name__ == "__main__":
    # Example profile for trying the filters by hand. Not a real tester.
    example_artist = {
        "types": None,  # all types
        "disciplines": ["painting", "photography"],
        "formats": ["in_person", "online"],
        "age": 20,
        "based_in": "nyc",
        "max_budget_usd": 40,
        "student": True,
        "years_practicing": 3,
        "confirmed": {"Emerging or mid-career artist": True},
    }
    results = filter_listings(load_listings(), example_artist, date.today())
    for group in ("eligible", "needs_review", "excluded"):
        print(f"\n=== {group.upper()} ({len(results[group])})")
        for r in results[group]:
            print(f"- [{r['type']}] {r['title']} (deadline {r['deadline']})")
            for reason in r["excluded_because"] + r["review_because"] + r["notes"]:
                print(f"    {reason}")
    if results["no_match"]:
        print("\n" + results["message"])
