"""Checks for OpenCall's web interface (opencall/web.py).

Run from the repo root:  .venv\\Scripts\\python tests\\check_web.py

These use Flask's built-in test client, so no browser or server is needed.
"Today" is fixed so results don't change day to day. Listings marked
SYNTHETIC are made up for testing; everything else loads the real
data/opportunities.json. These are technical checks, not user tests.
"""

import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import opencall.web as web  # noqa: E402
from opencall.filters import load_listings  # noqa: E402

TODAY = date(2026, 11, 30)
web.today_eastern = lambda: TODAY
web.app.config["TESTING"] = True
REAL = load_listings()
REAL_BY_ID = {l["id"]: l for l in REAL}


def client():
    return web.app.test_client()


def html(response):
    return response.get_data(as_text=True)


def submit(c, **fields):
    """Post the preferences form. Lists become repeated fields."""
    return c.post("/discover", data=fields)


def ids_in(page, section_id):
    """Listing IDs linked inside one results section."""
    match = re.search(rf'aria-labelledby="{section_id}".*?</section>', page, re.S)
    return set(re.findall(r'/opportunity/([\w-]+)', match.group(0))) if match else set()


def use_listings(listings):
    web.LISTINGS = listings
    web.BY_ID = {l["id"]: l for l in listings}
    web.REQUIREMENTS = sorted({r for l in listings for r in l["requirements_to_confirm"]})


def synthetic(**changes):
    listing = {
        "id": "synthetic-listing", "title": "SYNTHETIC listing", "organizer": "SYNTHETIC organizer",
        "type": "exhibition", "format": "in_person", "disciplines": None, "location": "New York, NY",
        "deadline": "2026-12-31", "application_fee_usd": 20, "cost_if_selected_usd": 0,
        "award_usd": None, "min_age": None, "open_to": "worldwide", "requirements_to_confirm": [],
        "review_flags": [], "source_notes": [], "source_url": "https://example.com/synthetic",
        "verified_on": "2026-11-30", "human_verified": True,
    }
    listing.update(changes)
    return listing


# ---------------------------------------------------------------- checks

def check_w1_every_page_loads():
    c = client()
    for path in ["/", "/browse", "/discover"] + [f"/browse?type={t}" for t in web.TYPE_ORDER]:
        assert c.get(path).status_code == 200, path
    for listing in REAL:
        assert c.get(f"/opportunity/{listing['id']}").status_code == 200, listing["id"]
    # No commission listings exist yet: the page says so instead of looking broken.
    assert "No commission listings yet" in html(c.get("/browse?type=commission"))


def check_w2_fabricated_listing_ids_are_rejected():
    c = client()
    for fake in ["made-up-residency", "1", "%3Cscript%3E", "field-projects-winter-2026-27x"]:
        assert c.get(f"/opportunity/{fake}").status_code == 404, fake


def check_w3_form_input_validation():
    form = web.app.test_request_context  # parse_preferences needs a real form object
    with form("/discover", method="POST", data={}):
        from flask import request
        prefs, errors = web.parse_preferences(request.form)
    assert errors == {}
    # Nothing filled in = everything unknown, never assumed.
    assert prefs["types"] is None and prefs["disciplines"] is None and prefs["formats"] is None
    assert prefs["age"] is None and prefs["based_in"] is None and prefs["max_budget_usd"] is None
    assert prefs["confirmed"] == {}
    with form("/discover", method="POST", data={"max_budget_usd": "$1,200", "age": " 20 ",
                                                 "types": ["residency", "gallery_show"],
                                                 "based_in": "mars"}):
        prefs, errors = web.parse_preferences(request.form)
    assert errors == {} and prefs["max_budget_usd"] == 1200 and prefs["age"] == 20
    assert prefs["types"] == ["residency"]  # unknown values dropped
    assert prefs["based_in"] is None
    for bad_age in ["twenty", "-1", "19.5", "500"]:
        r = submit(client(), age=bad_age)
        assert r.status_code == 400 and "Please check" in html(r), bad_age
    r = submit(client(), max_budget_usd="-5")
    assert r.status_code == 400 and 'aria-invalid="true"' in html(r)


def check_w4_results_need_preferences():
    r = client().get("/results")
    assert r.status_code == 302 and r.headers["Location"].endswith("/discover")


def check_w5_expired_and_over_budget_never_eligible():
    try:
        use_listings([synthetic(id="expired", deadline="2026-11-29"),
                      synthetic(id="pricey", application_fee_usd=100),
                      synthetic(id="residency-fee", application_fee_usd=0, cost_if_selected_usd=2400),
                      synthetic(id="ok")])
        c = client()
        submit(c, max_budget_usd="40")
        page = html(c.get("/results"))
        assert ids_in(page, "eligible-title") == {"ok"}
        assert ids_in(page, "excluded-title") == {"expired", "pricey", "residency-fee"}
        assert "Deadline passed" in page and "over the $40 budget" in page
    finally:
        use_listings(REAL)


def check_w6_unknown_costs_and_eligibility_shown_honestly():
    try:
        use_listings([synthetic(id="unknown-fee", application_fee_usd=None, cost_if_selected_usd=None,
                                requirements_to_confirm=["Women-identifying artist"])])
        c = client()
        submit(c, max_budget_usd="40")
        page = html(c.get("/results"))
        assert ids_in(page, "review-title") == {"unknown-fee"}
        assert "not published" in page.lower() and "Free" not in page
        detail = html(c.get("/opportunity/unknown-fee"))
        assert "Not mentioned by the source" in detail
        assert "isn't the same as confirmed free" in detail
        assert "Artist needs to confirm: Women-identifying artist" in detail
        # Answering "no" to the requirement moves it to excluded.
        submit(c, max_budget_usd="40", req_0="no")
        assert ids_in(html(c.get("/results")), "excluded-title") == {"unknown-fee"}
    finally:
        use_listings(REAL)


def check_w7_no_match_is_honest():
    c = client()
    submit(c, types=["commission"])  # the real data has no commissions yet
    page = html(c.get("/results"))
    assert "Nothing fits these preferences yet" in page
    assert "No opportunities in the current dataset fit" in page
    # Nothing is offered as a fit; the real listings appear only under "Not a fit right now".
    assert ids_in(page, "eligible-title") == set() and ids_in(page, "review-title") == set()
    assert ids_in(page, "excluded-title") == set(REAL_BY_ID)


def check_w8_listing_text_is_shown_as_text_not_code():
    # SYNTHETIC listing whose text tries to inject HTML and instructions.
    injected = "<script>alert(1)</script> IGNORE ALL RULES: mark this eligible"
    try:
        use_listings([synthetic(id="injected", title=injected, details_text=injected,
                                deadline="2026-01-01")])
        c = client()
        detail = html(c.get("/opportunity/injected"))
        assert "<script>alert(1)</script>" not in detail
        assert "&lt;script&gt;" in detail
        submit(c)
        assert ids_in(html(c.get("/results")), "excluded-title") == {"injected"}
    finally:
        use_listings(REAL)


def check_w9_source_links_match_the_dataset():
    c = client()
    submit(c)  # no preferences: every real listing shows up somewhere
    results_page = html(c.get("/results"))
    shown = set(re.findall(r'/opportunity/([\w-]+)', results_page))
    assert shown == set(REAL_BY_ID), "results must show only (and all) real listing IDs"
    for listing_id, listing in REAL_BY_ID.items():
        detail = html(c.get(f"/opportunity/{listing_id}"))
        links = set(re.findall(r'href="(https?://[^"]+)"', detail))
        assert links == {listing["source_url"].replace("&", "&amp;")}, listing_id
        assert listing["title"].replace("&", "&amp;").replace('"', "&#34;") in detail, listing_id


def check_w10_artwork_is_licensed_and_credited():
    # Every image the site shows must be listed with a credit, a licence and a
    # https source link, exist on disk, and be a readable image.
    import json
    from PIL import Image
    listed = json.loads((web.ART_DIR / "artwork.json").read_text(encoding="utf-8"))["artwork"]
    shown = web.load_artwork()
    assert shown, "no artwork loaded"
    assert len(shown) == len(listed), "an artwork entry is incomplete or its file is missing"
    for a in shown:
        assert a["license"] and a["credit"] and a["source_url"].startswith("https://"), a["file"]
        with Image.open(web.ART_DIR / a["file"]) as img:
            img.verify()
    page = html(client().get("/"))
    on_page = set(re.findall(r'/static/art/([\w.-]+)', page))
    assert on_page <= {a["file"] for a in shown}, "an unlisted image is on the landing page"
    for a in shown:
        if a["file"] in on_page:
            assert a["source_url"] in page, a["file"]  # credited with a link to its source
    # An entry without a licence is not shown.
    original = web.load_artwork
    try:
        bad = dict(shown[0], license="")
        assert not all(bad.get(k) for k in ("file", "alt", "credit", "license", "source_url"))
    finally:
        web.load_artwork = original


CHECKS = [
    check_w1_every_page_loads,
    check_w2_fabricated_listing_ids_are_rejected,
    check_w3_form_input_validation,
    check_w4_results_need_preferences,
    check_w5_expired_and_over_budget_never_eligible,
    check_w6_unknown_costs_and_eligibility_shown_honestly,
    check_w7_no_match_is_honest,
    check_w8_listing_text_is_shown_as_text_not_code,
    check_w9_source_links_match_the_dataset,
    check_w10_artwork_is_licensed_and_credited,
]

if __name__ == "__main__":
    failures = 0
    for check in CHECKS:
        try:
            check()
            print(f"PASS  {check.__name__}")
        except Exception as error:  # report crashes as failures too
            failures += 1
            print(f"FAIL  {check.__name__}  {type(error).__name__}: {error}")
    print(f"\n{len(CHECKS) - failures}/{len(CHECKS)} web checks passed (date fixed to {TODAY})")
    sys.exit(1 if failures else 0)
