"""Build the listing packet for usability testing (no API calls).

    .venv\\Scripts\\python tools\\make_listing_packet.py

Writes user-testing/listing_packet.md from data/opportunities.json: every
listing, with the same facts OpenCall itself uses (type, format, location,
deadline, fees, costs, award, eligibility, accepted media, requirements,
description, source link and notes). The manual and plain-AI baselines use
this packet, so all three methods work from equivalent opportunity
information. Nothing is added, summarised or ranked. Re-run it whenever the
dataset changes, and before each test day.
"""

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from opencall.filters import load_listings  # noqa: E402

OUT = ROOT / "user-testing" / "listing_packet.md"
TYPES = {"exhibition": "Exhibition", "residency": "Residency", "grant_fellowship": "Grant / fellowship",
         "competition": "Competition / prize", "publication": "Publication", "commission": "Commission"}
FORMATS = {"in_person": "In person", "online": "Online", "any": "In person or online"}
OPEN_TO = {"worldwide": "Artists anywhere", "us": "U.S.-based artists only", "nyc": "NYC-based artists only",
           "not_stated": "Not stated by the source"}


def dataset_fingerprint():
    """First 12 characters of the SHA-256 of data/opportunities.json (line endings normalised).
    Recorded on every test session so all methods are shown to use the same frozen dataset."""
    raw = (ROOT / "data" / "opportunities.json").read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(raw).hexdigest()[:12]


def money(value, unknown):
    return unknown if value is None else ("$0" if value == 0 else f"${value:,}")


def listing_block(n, l):
    media = ", ".join(l["disciplines"]) if l["disciplines"] else "Not limited by the source"
    lines = [
        f"## {n}. {l['title']}",
        "",
        f"- **Organizer:** {l['organizer']}",
        f"- **Type:** {TYPES[l['type']]}",
        f"- **Format:** {FORMATS[l['format']]}",
        f"- **Location:** {l['location']}",
        f"- **Deadline:** {l['deadline'] or 'Not published'}",
        f"- **Application fee:** {money(l['application_fee_usd'], 'Not published')}",
        f"- **Cost if selected:** {money(l['cost_if_selected_usd'], 'Not mentioned by the source')}",
        f"- **Award, stipend or prize:** {money(l['award_usd'], 'None stated')}",
    ]
    if l.get("fee_notes"):
        lines.append(f"- **Fee notes:** {l['fee_notes']}")
    lines += [
        f"- **Minimum age:** {l['min_age'] if l['min_age'] is not None else 'Not stated'}",
        f"- **Open to:** {OPEN_TO[l['open_to']]}",
        f"- **Media accepted (structured):** {media}",
    ]
    if l["requirements_to_confirm"]:
        lines.append("- **Requirements you must meet:** " + "; ".join(l["requirements_to_confirm"]))
    for field, label in (("accepted_media_text", "Accepted media (source wording)"),
                         ("application_requirements_text", "How to apply (source wording)"),
                         ("details_text", "Description (source wording)")):
        if l.get(field):
            lines.append(f"- **{label}:** {l[field]}")
    for note in l["source_notes"]:
        lines.append(f"- **Source note:** {note}")
    for flag in l["review_flags"]:
        lines.append(f"- **Unresolved source issue:** {flag}")
    lines += [
        f"- **Checked against the source by the team:** {'Yes' if l['human_verified'] else 'No'}, on {l['verified_on']}",
        f"- **Original listing:** {l['source_url']}",
        "",
    ]
    return "\n".join(lines)


def main():
    listings = load_listings()
    head = f"""# OpenCall usability test: opportunity listing packet

Used by the manual and plain-AI methods in the usability test (see `PROTOCOL.md`). It contains the same {len(listings)} opportunities, with the same facts, that OpenCall uses. Generated from `data/opportunities.json` by `tools/make_listing_packet.py`; nothing is added, ranked or summarised.

**Dataset fingerprint:** `{dataset_fingerprint()}` (must match the fingerprint recorded for the session; see `PROTOCOL.md`, section 3).

**Before you start, write today's date here: ____________** (some deadlines may already have passed).

The original listing (link at the end of each entry) is always the final word.

"""
    body = "\n".join(listing_block(i, l) for i, l in enumerate(listings, 1))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(head + body, encoding="utf-8")
    print(f"Wrote {OUT} ({len(listings)} listings, dataset fingerprint {dataset_fingerprint()})")


if __name__ == "__main__":
    main()
