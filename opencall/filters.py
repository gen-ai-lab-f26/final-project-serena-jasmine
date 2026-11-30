"""Rule-based checks for OpenCall: eligibility, deadlines and budget.

No AI runs here. These checks use only the structured fields of each
listing (deadline, fees, age, location, format, requirements). They never
read free-text fields such as descriptions, so text inside a listing cannot
change the result.

Every listing ends up in one of three groups:
  eligible      every confirmed rule is met and nothing needs a human check
  needs_review  no rule is known to fail, but something is missing,
                ambiguous or not yet confirmed
  excluded      at least one confirmed rule fails (past deadline, over
                budget, too young, wrong location, wrong format, or the
                artist said no to a requirement)
"""

import json
import re
from datetime import date
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "exhibitions.json"

REQUIRED_FIELDS = [
    "id", "title", "organizer", "format", "location", "deadline",
    "entry_fee_usd", "fee_if_selected_usd", "min_age", "open_to",
    "requirements_to_confirm", "review_flags", "source_notes", "source_url",
    "verified_on", "human_verified",
]
FORMATS = {"in_person", "online"}
OPEN_TO = {"worldwide", "us", "nyc", "not_stated"}
ARTIST_LOCATIONS = {"nyc", "us", "international"}
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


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
    for field in ("entry_fee_usd", "fee_if_selected_usd", "min_age"):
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
      age                int, or None if not given
      based_in           'nyc', 'us', 'international', or None if not given
      formats            list containing 'in_person' and/or 'online'
      max_entry_fee_usd  number, or None for no budget limit
      confirmed          dict: requirement text -> True/False
    today is a datetime.date (passed in so tests can fix the date).
    """
    excluded, review, notes = [], [], []

    # Format the artist wants (in person / online)
    if listing["format"] not in artist.get("formats", []):
        excluded.append(f"Format is {listing['format']}, which the artist did not choose.")

    # Deadline
    if listing["deadline"] is None:
        review.append("Deadline not published. Check with the organizer.")
    elif date.fromisoformat(listing["deadline"]) < today:
        excluded.append(f"Deadline passed ({listing['deadline']}).")

    # Budget
    max_fee = artist.get("max_entry_fee_usd")
    entry_fee = listing["entry_fee_usd"]
    selected_fee = listing["fee_if_selected_usd"]
    if entry_fee is None:
        review.append("Entry fee not published. Check with the organizer.")
    elif max_fee is not None and entry_fee > max_fee:
        excluded.append(f"Entry fee ${entry_fee} is over the ${max_fee} limit.")
    elif (max_fee is not None and selected_fee is not None
          and entry_fee + selected_fee > max_fee):
        notes.append(f"Entry is within budget, but selection adds a ${selected_fee} fee "
                     f"(${entry_fee + selected_fee} total), which is over the ${max_fee} limit.")
    if entry_fee is not None and selected_fee is None:
        notes.append("The source does not mention a fee if selected.")

    # Age
    min_age = listing["min_age"]
    if min_age is not None:
        age = artist.get("age")
        if age is None:
            review.append(f"Requires age {min_age}+, and the artist's age was not given.")
        elif age < min_age:
            excluded.append(f"Requires age {min_age}+.")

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

    # Requirements only the artist can confirm
    confirmed = artist.get("confirmed", {})
    for requirement in listing["requirements_to_confirm"]:
        answer = confirmed.get(requirement)
        if answer is False:
            excluded.append(f"Requirement not met: {requirement}.")
        elif answer is not True:
            review.append(f"Artist needs to confirm: {requirement}.")

    # Problems with the source itself
    for flag in listing["review_flags"]:
        review.append(f"Source issue: {flag}")
    if not listing["human_verified"]:
        review.append("Listing not yet checked against its source by a team member.")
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


def filter_listings(listings, artist, today):
    """Sort every listing into eligible / needs_review / excluded."""
    groups = {"eligible": [], "needs_review": [], "excluded": []}
    for listing in listings:
        result = check_listing(listing, artist, today)
        result["deadline"] = listing["deadline"]
        groups[result["status"]].append(result)
    for key in ("eligible", "needs_review"):
        groups[key].sort(key=lambda r: r["deadline"] or "9999-12-31")
    groups["no_match"] = not groups["eligible"] and not groups["needs_review"]
    if groups["no_match"]:
        groups["message"] = ("No listings in the current dataset fit these preferences. "
                             "Try a higher fee limit or another format.")
    return groups


# ------------------------------------------------------------------- demo

if __name__ == "__main__":
    # Example profile for trying the filters by hand. Not a real tester.
    example_artist = {
        "age": 20,
        "based_in": "nyc",
        "formats": ["in_person", "online"],
        "max_entry_fee_usd": 40,
        "confirmed": {"Emerging or mid-career artist": True},
    }
    results = filter_listings(load_listings(), example_artist, date.today())
    for group in ("eligible", "needs_review", "excluded"):
        print(f"\n=== {group.upper()} ({len(results[group])})")
        for r in results[group]:
            print(f"- {r['title']} (deadline {r['deadline']})")
            for reason in r["excluded_because"] + r["review_because"] + r["notes"]:
                print(f"    {reason}")
    if results["no_match"]:
        print("\n" + results["message"])
