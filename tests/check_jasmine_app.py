"""Checks for Jasmine's app (jasmine_app.py), step 1.

Run from the repo root:  python3 tests/check_jasmine_app.py

Uses Streamlit's built-in app tester to fill in the form and press the
button, then compares what the app shows with what opencall/filters.py
returns for the same answers. Artist answers are SYNTHETIC; listings are
the real data/opportunities.json.
"""

import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from streamlit.testing.v1 import AppTest  # noqa: E402

from opencall.filters import filter_listings, load_listings  # noqa: E402

APP = str(ROOT / "jasmine_app.py")


def start():
    app = AppTest.from_file(APP, default_timeout=30).run()
    assert not app.exception, app.exception
    return app


def submit(app):
    [button] = [b for b in app.button if b.label == "Find opportunities"]
    button.click().run()
    assert not app.exception, app.exception
    return app


def tab_counts(app):
    """Read the three result-tab labels, e.g. 'Eligible (4)' -> 4."""
    return [int(t.label.split("(")[1].rstrip(")")) for t in app.tabs]


def expected_counts(artist):
    results = filter_listings(load_listings(), artist, date.today())
    return [len(results[g]) for g in ("eligible", "needs_review", "excluded")]


def check_a_app_loads():
    app = start()
    assert app.title[0].value == "OpenCall"
    assert len(app.tabs) == 0  # no results before submitting


def check_b_default_answers_match_filters():
    app = submit(start())
    artist = {"types": None, "disciplines": None, "formats": ["in_person", "online"],
              "age": None, "based_in": None, "max_budget_usd": None, "confirmed": {}}
    assert tab_counts(app) == expected_counts(artist), (tab_counts(app), expected_counts(artist))
    assert sum(tab_counts(app)) == len(load_listings())
    # Nothing is pre-filled: location wasn't given, so the NYC-only grant asks for it.
    assert any("location was not given" in w.value for w in app.warning)


def check_c_filled_in_answers_match_filters():
    app = start()
    app.multiselect[1].set_value(["painting", "photography"])
    app.number_input[0].set_value(20)          # age
    app.selectbox[0].set_value("New York City")
    app.number_input[1].set_value(40)          # budget
    for radio in app.radio:
        if radio.label == "Emerging or mid-career artist":
            radio.set_value("Yes")
    submit(app)
    artist = {"types": None, "disciplines": ["painting", "photography"],
              "formats": ["in_person", "online"], "age": 20, "based_in": "nyc",
              "max_budget_usd": 40, "confirmed": {"Emerging or mid-career artist": True}}
    assert tab_counts(app) == expected_counts(artist), (tab_counts(app), expected_counts(artist))
    # The excluded tab must show the over-budget reason.
    assert any("over the $40 budget" in e.value for e in app.error)


def check_d_answering_no_excludes():
    app = start()
    for radio in app.radio:
        if radio.label == "Has lived in New York City for at least one year":
            radio.set_value("No")
    submit(app)
    assert any("Requirement not met: Has lived in New York City for at least one year" in e.value for e in app.error)


def check_e_no_types_or_formats_shows_error():
    app = start()
    app.multiselect[0].set_value([])
    submit(app)
    assert any("at least one opportunity type" in e.value for e in app.error)
    assert len(app.tabs) == 0

    app = start()
    app.checkbox[0].uncheck()
    app.checkbox[1].uncheck()
    submit(app)
    assert any("in person, online, or both" in e.value for e in app.error)


def check_f_no_match_message():
    app = start()
    # Every commission in the dataset is in person, so commissions taken part in
    # online only match nothing.
    assert all(l["format"] == "in_person" for l in load_listings() if l["type"] == "commission")
    app.multiselect[0].set_value(["commission"])
    app.checkbox[0].uncheck()  # in person off, online stays on
    submit(app)
    # Nothing eligible or in review; every listing is excluded with its reason shown.
    assert tab_counts(app) == [0, 0, len(load_listings())]
    assert any("No opportunities" in w.value for w in app.warning)
    assert any("did not choose" in e.value for e in app.error)


def check_g_every_card_links_to_its_source():
    app = submit(start())
    sources = {listing["source_url"] for listing in load_listings()}
    shown = [el for el in app.get("link_button")]
    assert len(shown) == len(sources), (len(shown), len(sources))
    assert {el.proto.url for el in shown} == sources


def check_h_media_answer_is_used():
    app = start()
    app.multiselect[1].set_value(["painting"])  # Sony accepts photography only
    submit(app)
    assert any("Accepts only photography" in e.value for e in app.error)


def check_i_zero_amounts_are_worded_per_column():
    app = submit(start())
    labels = {(m.label, m.value) for m in app.metric}
    assert ("Pays artist", "Free") not in labels and ("Costs if selected", "Free") not in labels
    assert ("Pays artist", "Nothing") in labels      # Apricity pays $0
    assert ("To apply", "Free") in labels            # free-to-enter listings


CHECKS = [check_a_app_loads, check_b_default_answers_match_filters,
          check_c_filled_in_answers_match_filters, check_d_answering_no_excludes,
          check_e_no_types_or_formats_shows_error, check_f_no_match_message,
          check_g_every_card_links_to_its_source, check_h_media_answer_is_used,
          check_i_zero_amounts_are_worded_per_column]

if __name__ == "__main__":
    failures = 0
    for check in CHECKS:
        try:
            check()
            print(f"PASS  {check.__name__}")
        except Exception as error:  # noqa: BLE001 - report any failure
            failures += 1
            print(f"FAIL  {check.__name__}  {type(error).__name__}: {error}")
    print(f"\n{len(CHECKS) - failures}/{len(CHECKS)} app checks passed")
    sys.exit(1 if failures else 0)
