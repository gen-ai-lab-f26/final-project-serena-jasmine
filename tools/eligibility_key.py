"""Answer key for scoring eligibility in the usability test (no API calls).

    .venv\\Scripts\\python tools\\eligibility_key.py tester-data\\artist1_preferences.json 2026-12-07

Runs the site's rule-based filters (opencall/filters.py) on one tester's
answers from the Artist information form, for the test date, and prints
every listing's group with its reasons. Each exclusion reason is labelled:

  ELIGIBILITY  an organizer's rule the artist doesn't meet (deadline passed,
               media not accepted, too young, student, years of practice,
               career stage, US status, gender identity, wrong location,
               a requirement the artist answered "no" to)
  BUDGET       known costs over the artist's own total budget
  PREFERENCE   a choice the artist made (opportunity type or format); picking
               such a listing is a change of mind, not an error

Keep the preferences file and the output in tester-data/ (not committed).
See user-testing/preferences_example.json for the file format.
"""

import hashlib
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from opencall.filters import filter_listings, load_listings  # noqa: E402

PREFERENCE_PREFIXES = ("Type is", "Format is")
BUDGET_PREFIXES = ("Application fee $", "Known costs")


def dataset_fingerprint():
    """First 12 characters of the SHA-256 of data/opportunities.json (line endings normalised).
    Recorded on every test session so all methods are shown to use the same frozen dataset."""
    raw = (ROOT / "data" / "opportunities.json").read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(raw).hexdigest()[:12]


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    prefs = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    test_day = date.fromisoformat(sys.argv[2])
    artist = {k: prefs.get(k) for k in ("types", "disciplines", "formats", "age", "based_in", "max_budget_usd",
                                    "student", "years_practicing", "career_stage", "us_status", "gender")}
    artist["confirmed"] = prefs.get("confirmed") or {}
    groups = filter_listings(load_listings(), artist, test_day)
    print(f"Eligibility key for {Path(sys.argv[1]).name}, test date {test_day}, "
          f"dataset fingerprint {dataset_fingerprint()}\n")
    for key, title in (("eligible", "ELIGIBLE (rules met, nothing to check)"),
                       ("needs_review", "NEEDS CHECKING (no rule known to fail; something to confirm)"),
                       ("excluded", "EXCLUDED")):
        print(f"== {title}: {len(groups[key])}")
        for r in groups[key]:
            print(f"- {r['id']}: {r['title']}")
            for reason in r["excluded_because"]:
                kind = ("PREFERENCE" if reason.startswith(PREFERENCE_PREFIXES)
                        else "BUDGET" if reason.startswith(BUDGET_PREFIXES) else "ELIGIBILITY")
                print(f"    {kind}: {reason}")
            for reason in r["review_because"]:
                print(f"    CHECK: {reason}")
        print()


if __name__ == "__main__":
    main()
