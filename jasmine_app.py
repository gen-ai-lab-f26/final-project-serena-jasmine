"""OpenCall (Jasmine's app), step 1: preferences form and rule-based results.

Run from the repo root:  streamlit run jasmine_app.py

No AI runs in this step. The artist fills in a form, and the rule-based
checks in opencall/filters.py sort every listing in data/opportunities.json
into eligible / needs review / excluded, with the reasons. Steps 2 and 3
(AI portfolio reading and AI ranking) will be added later.
"""

from datetime import date

import streamlit as st

from opencall.filters import DISCIPLINES, filter_listings, load_listings

TYPE_LABELS = {
    "exhibition": "Exhibitions / open calls",
    "residency": "Residencies",
    "grant_fellowship": "Grants and fellowships",
    "competition": "Competitions and prizes",
    "publication": "Publications",
    "commission": "Commissions",
}
DISCIPLINE_LABELS = {d: d.replace("_", " ").capitalize() for d in sorted(DISCIPLINES)}
BASED_IN_OPTIONS = {
    "New York City": "nyc",
    "Elsewhere in the US": "us",
    "Outside the US": "international",
}
ANSWERS = {"Yes": True, "No": False, "Not sure": None}


@st.cache_data
def get_listings():
    return load_listings()


def money(value, zero="Free"):
    """Format a dollar amount. zero is the word shown for $0 in that column."""
    if value is None:
        return "Not stated"
    return zero if value == 0 else f"${value:,}"


def nice_date(value):
    if value is None:
        return "Not published"
    return date.fromisoformat(value).strftime("%b %d, %Y").replace(" 0", " ")


def show_listing(result, listing):
    """One listing card: key facts first, then reasons, notes and the source."""
    st.markdown(f"**{listing['title']}**  \n{listing['organizer']} · "
                f"{TYPE_LABELS[listing['type']]} · {listing['location']}")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Deadline", nice_date(listing["deadline"]))
    col2.metric("To apply", money(listing["application_fee_usd"]))
    col3.metric("Costs if selected", money(listing["cost_if_selected_usd"], zero="Nothing"))
    col4.metric("Pays artist", money(listing["award_usd"], zero="Nothing"))

    for reason in result["excluded_because"]:
        st.error(reason)
    for reason in result["review_because"]:
        st.warning(reason)
    for note in result["notes"]:
        st.info(note)

    with st.expander("Details from the listing"):
        for label, field in [("Fees", "fee_notes"), ("Media", "accepted_media_text"),
                             ("How to apply", "application_requirements_text"),
                             ("Details", "details_text")]:
            if listing.get(field):
                st.markdown(f"**{label}:** {listing[field]}")
        st.caption(f"Checked against the source on {nice_date(listing['verified_on'])}.")
    st.link_button("Open the original listing", listing["source_url"])
    st.divider()


st.set_page_config(page_title="OpenCall", page_icon="🎨", layout="wide")
st.title("OpenCall")
st.write("Find real opportunities that fit your work, your eligibility and your budget. "
         "Every result links to the original listing. Always check it before applying.")

listings = get_listings()
by_id = {listing["id"]: listing for listing in listings}
requirements = sorted({r for listing in listings for r in listing["requirements_to_confirm"]})

with st.form("preferences"):
    st.subheader("1. What are you looking for?")
    types = st.multiselect("Opportunity types", list(TYPE_LABELS),
                           default=list(TYPE_LABELS), format_func=TYPE_LABELS.get)
    disciplines = st.multiselect("Media you work in", list(DISCIPLINE_LABELS),
                                 format_func=DISCIPLINE_LABELS.get,
                                 help="Some opportunities accept only certain media.")
    st.write("How you'd take part")
    in_person = st.checkbox("In person", value=True)
    online = st.checkbox("Online", value=True)

    st.subheader("2. About you")
    age = st.number_input("Age (optional)", min_value=0, max_value=120, value=None, step=1,
                          help="Only used for opportunities with an age requirement.")
    based_in_label = st.selectbox("Where you're based (optional)", list(BASED_IN_OPTIONS),
                                  index=None, placeholder="Prefer not to say")
    budget = st.number_input("Most you'd spend in total, in US dollars (application fee "
                             "plus any cost if selected). Leave blank for no limit.",
                             min_value=0, value=None, step=5)

    st.subheader("3. Requirements some opportunities ask about")
    st.caption("Answer only what you're comfortable with. 'Not sure' sends those "
               "opportunities to review instead of ruling them in or out.")
    answers = {}
    for requirement in requirements:
        choice = st.radio(requirement, list(ANSWERS), index=2, horizontal=True)
        answers[requirement] = ANSWERS[choice]

    submitted = st.form_submit_button("Find opportunities", type="primary")

if submitted:
    formats = [f for f, on in (("in_person", in_person), ("online", online)) if on]
    if not types:
        st.error("Choose at least one opportunity type.")
        st.stop()
    if not formats:
        st.error("Choose in person, online, or both.")
        st.stop()

    artist = {
        "types": types,
        "disciplines": disciplines or None,
        "formats": formats,
        "age": int(age) if age is not None else None,
        "based_in": BASED_IN_OPTIONS.get(based_in_label),
        "max_budget_usd": budget,
        "confirmed": {k: v for k, v in answers.items() if v is not None},
    }
    results = filter_listings(listings, artist, date.today())

    st.header("Your results")
    if results["no_match"]:
        st.warning(results["message"])

    tabs = st.tabs([f"Eligible ({len(results['eligible'])})",
                    f"Needs review ({len(results['needs_review'])})",
                    f"Excluded ({len(results['excluded'])})"])
    captions = [
        "Everything we know says you can apply. Still check the original listing.",
        "Nothing rules these out, but something is missing or needs your answer.",
        "At least one confirmed rule doesn't fit. The reason is shown on each.",
    ]
    for tab, group, caption in zip(tabs, ("eligible", "needs_review", "excluded"), captions):
        with tab:
            st.caption(caption)
            if not results[group]:
                st.write("None.")
            for result in results[group]:
                show_listing(result, by_id[result["id"]])

st.caption(f"{len(listings)} verified listings in the current dataset. OpenCall never "
           "applies, pays or publishes anything for you.")
