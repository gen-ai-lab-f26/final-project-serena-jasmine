"""OpenCall web interface (Flask).

This module is only the interface. Every eligibility, deadline and budget
decision comes from Jasmine's rule-based layer in opencall/filters.py, which
this file calls but never changes. AI is used only to draft an editable
artist profile (opencall/ai.py) and to explain artistic fit for listings the
rules did not exclude (opencall/matching.py); it never changes a status.

Run from the repo root:  .venv\\Scripts\\python run.py
"""

import hashlib
import hmac
import json
import os
import secrets
import threading
import time
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from flask import Flask, Response, abort, redirect, render_template, request, session, url_for
from werkzeug.middleware.proxy_fix import ProxyFix

from opencall import ai, matching
from opencall.filters import (
    ARTIST_LOCATIONS, ARTIST_US_STATUSES, CAREER_STAGES, DISCIPLINES, GENDERS, TYPES, check_listing,
    filter_listings, load_listings,
)
from opencall.portfolio import MAX_BYTES, MAX_FILES, ImageProblem, prepare_images
from opencall.profile import (
    LIST_FIELDS, MAX_STATEMENT, clean_disciplines, empty_profile, has_content, update_from_form,
)

# Read AI_PROVIDER, GEMINI_API_KEY / OPENAI_API_KEY and optional OPENCALL_MODEL from the repo's .env.
# Values already set in the environment win.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

EASTERN = ZoneInfo("America/New_York")

# ------------------------------------------------------------ labels (UI)

TYPE_LABELS = {
    "exhibition": "Exhibition",
    "residency": "Residency",
    "grant_fellowship": "Grant / fellowship",
    "competition": "Competition / prize",
    "publication": "Publication",
    "commission": "Commission",
}
TYPE_ORDER = ["exhibition", "residency", "grant_fellowship", "competition",
              "publication", "commission"]
DISCIPLINE_LABELS = {
    "painting": "Painting", "drawing": "Drawing", "printmaking": "Printmaking",
    "sculpture": "Sculpture", "ceramics": "Ceramics", "textiles": "Textiles",
    "photography": "Photography", "video": "Video / film", "digital": "Digital",
    "installation": "Installation", "mixed_media": "Mixed media",
    "performance": "Performance",
}
FORMAT_LABELS = {"in_person": "In person", "online": "Online", "any": "In person or online"}
LOCATION_LABELS = {"nyc": "New York City", "us": "Elsewhere in the U.S.",
                   "international": "Outside the U.S."}
# Added Dec 6, 2026. Codes match opencall.filters. US status is asked on the
# preferences form; career stage and gender on the results page.
CAREER_LABELS = {"emerging": "Emerging", "mid_career": "Mid-career", "established": "Established"}
US_STATUS_LABELS = {"citizen": "US citizen", "permanent_resident": "Green card holder",
                    "us_resident": "Living in the US on a visa or other status", "none": "None of these"}
GENDER_LABELS = {"woman": "Woman", "non_binary": "Non-binary", "man": "Man"}
GENDER_RULE_LABELS = {"woman": "women-identifying", "non_binary": "non-binary", "man": "men-identifying"}
US_STATUS_RULE_LABELS = {"citizen": "US citizens", "permanent_resident": "green card holders",
                         "us_resident": "other US residents"}

OPEN_TO_LABELS = {"worldwide": "Artists anywhere", "us": "U.S.-based artists",
                  "nyc": "NYC-based artists", "not_stated": "Not stated by the source"}
from opencall.profile import GOALS  # noqa: E402  (shared with matching.py)

# The label dicts must cover exactly what the filters accept.
assert set(TYPE_LABELS) == TYPES and set(TYPE_ORDER) == TYPES
assert set(DISCIPLINE_LABELS) == DISCIPLINES
assert set(LOCATION_LABELS) == ARTIST_LOCATIONS

# ------------------------------------------------------------------- data

LISTINGS = load_listings()
BY_ID = {listing["id"]: listing for listing in LISTINGS}
# Every requirement an artist may need to confirm, in a stable order.
REQUIREMENTS = sorted({r for l in LISTINGS for r in l["requirements_to_confirm"]})


ART_DIR = Path(__file__).resolve().parent / "static" / "art"


def load_artwork():
    """Artwork the site may show: owned by the team, shown with the artist's
    permission, or openly licensed / public domain at its source.

    Listed in static/art/artwork.json. An entry is used only if it has a
    file, alt text, credit, licence and source link, and the file exists.
    """
    try:
        entries = json.loads((ART_DIR / "artwork.json").read_text(encoding="utf-8"))["artwork"]
    except (OSError, ValueError, KeyError):
        return []
    usable = []
    for entry in entries[:8]:
        if (isinstance(entry, dict)
                and all(entry.get(k) for k in ("file", "alt", "credit", "license", "source_url"))
                and str(entry["source_url"]).startswith("https://")
                and "/" not in entry["file"] and "\\" not in entry["file"]
                and (ART_DIR / entry["file"]).is_file()):
            usable.append(entry)
    return usable


def today_eastern():
    """Today's date in New York, whatever timezone the computer uses."""
    return datetime.now(EASTERN).date()


# ------------------------------------------------------ form -> artist dict

def _int_or_none(raw, field, errors, low, high):
    raw = (raw or "").strip().replace("$", "").replace(",", "")
    if raw == "":
        return None
    try:
        value = float(raw)
    except ValueError:
        errors[field] = "Enter a number, or leave it blank."
        return None
    if value != int(value) or not low <= value <= high:
        errors[field] = f"Enter a whole number from {low} to {high}, or leave it blank."
        return None
    return int(value)


def parse_preferences(form):
    """Turn the preferences form into (prefs, errors).

    prefs holds only short codes and numbers so it fits in the session
    cookie. Anything left blank stays None ("unknown"), which the filters
    treat as "needs review" rather than as a pass or a fail.
    """
    errors = {}

    def picked(name, allowed):
        values = [v for v in form.getlist(name) if v in allowed]
        return values or None  # nothing ticked = no preference

    based_in = form.get("based_in") or None
    if based_in is not None and based_in not in ARTIST_LOCATIONS:
        based_in = None

    prefs = {
        "types": picked("types", TYPES),
        "disciplines": picked("disciplines", DISCIPLINES),
        "formats": picked("formats", {"in_person", "online"}),
        "age": _int_or_none(form.get("age"), "age", errors, 0, 120),
        "based_in": based_in,
        "max_budget_usd": _int_or_none(form.get("max_budget_usd"), "max_budget_usd",
                                       errors, 0, 100000),
        "student": {"yes": True, "no": False}.get(form.get("student")),
        "years_practicing": _int_or_none(form.get("years_practicing"), "years_practicing",
                                         errors, 0, 100),
        # Requirement, career-stage and gender answers are asked on the
        # results page (Dec 6, 2026); discover() keeps any already given.
        "confirmed": {},
        "career_stage": None,
        "gender": None,
        "us_status": form.get("us_status") if form.get("us_status") in ARTIST_US_STATUSES else None,
        "goals": picked("goals", set(GOALS)) or [],
    }
    return prefs, errors


def artist_from_prefs(prefs):
    """The artist dict that opencall.filters expects."""
    return {
        "types": prefs["types"],
        "disciplines": prefs["disciplines"],
        "formats": prefs["formats"],
        "age": prefs["age"],
        "based_in": prefs["based_in"],
        "max_budget_usd": prefs["max_budget_usd"],
        # .get: preferences saved before Dec 5, 2026 don't have these two
        "student": prefs.get("student"),
        "years_practicing": prefs.get("years_practicing"),
        "career_stage": prefs.get("career_stage"),
        "us_status": prefs.get("us_status"),
        "gender": prefs.get("gender"),
        "confirmed": {REQUIREMENTS[int(i)]: answer
                      for i, answer in prefs["confirmed"].items()
                      if i.isdigit() and int(i) < len(REQUIREMENTS)},
    }


# ---------------------------------------------------------- display helpers

MONEY_WORDS = {
    # kind: (text when the source gives no figure, text when it says 0)
    "fee": ("Not published", "Free"),
    "cost": ("Not mentioned by the source", "None, per the source"),
    "award": ("Not stated", "None"),
}


def money(value, kind="fee"):
    unknown, zero = MONEY_WORDS[kind]
    if value is None:
        return unknown
    if value == 0:
        return zero
    return f"${value:,.0f}"


def time_left(deadline, today):
    if deadline is None:
        return "no deadline published"
    days = (date.fromisoformat(deadline) - today).days
    if days < 0:
        return "closed"
    if days == 0:
        return "closes today"
    if days == 1:
        return "1 day left"
    if days < 60:
        return f"{days} days left"
    return f"{days // 7} weeks left"


def nice_date(iso):
    if not iso:
        return "Not published"
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b')} {d.year}"


def short_date(iso):
    if not iso:
        return "—"
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b')}"


NUMBER_WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
                "eleven", "twelve"]


def number_word(n):
    return NUMBER_WORDS[n] if 0 <= n < len(NUMBER_WORDS) else str(n)


ROMAN = ["", "i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x"]


def is_closed(listing, today):
    return listing["deadline"] is not None and date.fromisoformat(listing["deadline"]) < today


# ------------------------------------------------------------------- app

app = Flask(__name__)
app.config.update(
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_HTTPONLY=True,
    MAX_CONTENT_LENGTH=MAX_FILES * MAX_BYTES + 1024 * 1024,  # whole upload request
)


def apply_settings(environ=os.environ):
    """Settings that differ between a developer's computer and the deployed
    beta (OPENCALL_ENV=production, e.g. on Render). In production OpenCall
    refuses to start without a SECRET_KEY and a BETA_PASSWORD, so it can
    never go live open to everyone or with a throwaway key."""
    production = environ.get("OPENCALL_ENV", "").strip().lower() == "production"
    key = environ.get("SECRET_KEY", "").strip()
    password = environ.get("BETA_PASSWORD", "")
    if production:
        missing = []
        if len(key) < 32:
            missing.append("SECRET_KEY (at least 32 characters)")
        if len(password) < 12:
            missing.append("BETA_PASSWORD (at least 12 characters)")
        if missing:
            raise RuntimeError("OpenCall won't start in production without: " + ", ".join(missing))
        if environ.get("FLASK_DEBUG", "").strip().lower() not in ("", "0", "false", "no", "off"):
            raise RuntimeError("OpenCall won't start in production with FLASK_DEBUG on "
                               "(debug mode would show code and allow running it in the browser).")
    # Locally: a fresh random key each start, so sessions end when the server stops.
    app.secret_key = key or secrets.token_hex(32)
    app.config.update(SESSION_COOKIE_SECURE=production, TEMPLATES_AUTO_RELOAD=not production,
                      PRODUCTION=production, BETA_PASSWORD=password or None)
    if production:
        app.debug = False   # never debug mode in production, whatever starts the app
    raw = environ.get("OPENCALL_AUTH_MAX_FAILURES", "").strip()
    app.config["AUTH_MAX_FAILURES"] = int(raw) if raw.isdigit() else 10
    return production


if apply_settings():
    # Render sits in front of the app as a proxy: trust its one hop so
    # request.host, https and the visitor's address are seen correctly.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

# Repeated wrong beta passwords from one address are paused for a while.
# Only requests that send a password count (a browser's first request,
# before it shows the sign-in box, sends none).
AUTH_WINDOW_SECONDS = 15 * 60
_auth_failures = {}          # client address -> [failures, time of first failure]
_AUTH_LOCK = threading.Lock()


def _auth_blocked(address, now):
    limit = app.config.get("AUTH_MAX_FAILURES", 10)
    with _AUTH_LOCK:
        if len(_auth_failures) > 5000:   # keep memory bounded
            for key in [k for k, v in _auth_failures.items() if now - v[1] > AUTH_WINDOW_SECONDS]:
                _auth_failures.pop(key, None)
        record = _auth_failures.get(address)
        if record and now - record[1] > AUTH_WINDOW_SECONDS:
            _auth_failures.pop(address, None)
            return False
        return bool(limit and record and record[0] >= limit)


def _auth_failed(address, now):
    with _AUTH_LOCK:
        record = _auth_failures.get(address)
        if not record or now - record[1] > AUTH_WINDOW_SECONDS:
            _auth_failures[address] = [1, now]
        else:
            record[0] += 1


CSP = ("default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; "
       "font-src 'self'; connect-src 'self'; form-action 'self'; frame-ancestors 'none'; "
       "base-uri 'none'; object-src 'none'")


@app.before_request
def beta_gate_and_origin_check():
    # 1. Password-protected beta: one shared password (no accounts), checked
    #    by the browser's own sign-in prompt over HTTPS. /healthz stays open
    #    for the host's health check and shows nothing else.
    password = app.config.get("BETA_PASSWORD")
    if password and request.path != "/healthz":
        address, now = request.remote_addr or "unknown", time.time()
        if _auth_blocked(address, now):
            return Response("Too many wrong passwords from this network. Please wait 15 minutes and try again.",
                            429, {"Retry-After": str(AUTH_WINDOW_SECONDS),
                                  "Content-Type": "text/plain; charset=utf-8"})
        auth = request.authorization
        given = (auth.password or "") if auth and auth.type == "basic" else ""
        if not hmac.compare_digest(given.encode("utf-8"), password.encode("utf-8")):
            if auth is not None:
                _auth_failed(address, now)
            return Response("OpenCall is in a private beta. Sign in with the beta password you were given "
                            "(any user name).", 401,
                            {"WWW-Authenticate": 'Basic realm="OpenCall beta", charset="UTF-8"',
                             "Content-Type": "text/plain; charset=utf-8"})
    # 2. Forms may only be submitted from OpenCall's own pages.
    if request.method == "POST":
        source = request.headers.get("Origin") or request.headers.get("Referer")
        if source and urlsplit(source).netloc != request.host:
            abort(403)


@app.after_request
def security_headers(response):
    headers = response.headers
    headers.setdefault("Content-Security-Policy", CSP)
    headers.setdefault("X-Content-Type-Options", "nosniff")
    headers.setdefault("X-Frame-Options", "DENY")
    headers.setdefault("Referrer-Policy", "same-origin")
    headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    if not request.path.startswith("/static/"):
        headers["Cache-Control"] = "no-store"   # pages can show a private profile
    if app.config.get("PRODUCTION"):
        headers.setdefault("Strict-Transport-Security", "max-age=31536000")
    if app.config.get("PRODUCTION") or app.config.get("BETA_PASSWORD"):
        headers.setdefault("X-Robots-Tag", "noindex, nofollow")
    return response


@app.route("/healthz")
def healthz():
    return Response("ok", 200, {"Content-Type": "text/plain; charset=utf-8"})


@app.errorhandler(403)
def forbidden(_error):
    return render_template("error.html", code=403, title="That form came from somewhere else.",
                           message="For your safety, OpenCall only accepts forms sent from its own pages. "
                                   "Go back and try again."), 403


@app.errorhandler(500)
def server_error(_error):
    # Never show technical details to visitors.
    return render_template("error.html", code=500, title="Something went wrong on our side.",
                           message="Your rule-based results are unaffected. Please try again in a moment."), 500

# ----------------------------------------------- server-side session store
# Profiles and fit explanations are too large for a cookie, so they live in
# this process's memory, keyed by a random ID in the signed cookie. Nothing
# is written to disk, and everything is gone when the server restarts.
# Uploaded images are never stored here: they are discarded after analysis.

STORE = {}
STORE_TTL_SECONDS = 3 * 3600
STORE_MAX = 500
STORE_LOCK = threading.Lock()   # the server answers several requests at once


def state(create=False):
    now = time.time()
    sid = session.get("sid")
    with STORE_LOCK:
        for key in [k for k, v in STORE.items() if now - v["t"] > STORE_TTL_SECONDS]:
            STORE.pop(key, None)
        if sid in STORE:
            STORE[sid]["t"] = now
            return STORE[sid]
        if sid:
            # The browser had a profile here, but the server restarted or the
            # 3 hours ran out. Say so once instead of failing silently.
            session.pop("sid", None)
            session["notice"] = "expired"
        if not create:
            return None
        if len(STORE) >= STORE_MAX:
            STORE.pop(min(STORE, key=lambda k: STORE[k]["t"]), None)
        sid = secrets.token_urlsafe(24)
        session["sid"] = sid
        STORE[sid] = {"t": now}
        return STORE[sid]


# AI requests per visitor on the deployed beta (0 = no limit). Counted in the
# signed cookie, so "Clear everything" doesn't reset them; the app-wide daily
# cap in opencall/ai.py is the backstop.
VISIT_LIMITS = {"profile": ("OPENCALL_MAX_PROFILE_DRAFTS", 2), "fit": ("OPENCALL_MAX_FIT_REQUESTS", 3)}


def visit_limit(kind):
    name, default = VISIT_LIMITS[kind]
    raw = os.environ.get(name, "").strip()
    if raw.isdigit():
        return int(raw)
    return default if ai.production() else 0


def allowance_left(kind):
    limit = visit_limit(kind)
    return not limit or session.get(f"n_{kind}", 0) < limit


def use_allowance(kind):
    session[f"n_{kind}"] = session.get(f"n_{kind}", 0) + 1


def current_profile():
    s = state()
    return s.get("profile") if s else None


# Globals are visible in every template, including imported macros (_card.html).
def extra_rules(listing):
    """Rows for the opportunity page's facts table: rules added Dec 5–6, 2026."""
    rows = []
    if listing.get("excludes_nyc"):
        rows.append(("Not open to", "Artists based in New York City"))
    if listing.get("students_allowed") is False:
        rows.append(("Students", "Can't apply"))
    if listing.get("professionals_only"):
        rows.append(("Who it's for", "Professional artists (the call doesn't say whether students can apply)"))
    low, high = listing.get("min_years_practice"), listing.get("max_years_practice")
    if low is not None or high is not None:
        parts = ([f"at least {low}"] if low is not None else []) + ([f"at most {high}"] if high is not None else [])
        rows.append(("Years of practice", ", ".join(parts).capitalize()))
    if listing.get("career_stages"):
        words = [CAREER_LABELS[s].lower() for s in CAREER_STAGES if s in listing["career_stages"]]
        rows.append(("Career stage", " or ".join(words).capitalize()))
    if listing.get("genders"):
        words = [GENDER_RULE_LABELS[g] for g in GENDERS if g in listing["genders"]]
        rows.append(("Open to", (" or ".join(words) + " artists").capitalize()))
    if listing.get("us_status"):
        words = [US_STATUS_RULE_LABELS[s] for s in US_STATUS_RULE_LABELS if s in listing["us_status"]]
        text = words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]
        rows.append(("US status", text[0].upper() + text[1:]))
    return rows


app.jinja_env.globals.update(
    TYPE_LABELS=TYPE_LABELS, DISCIPLINE_LABELS=DISCIPLINE_LABELS,
    FORMAT_LABELS=FORMAT_LABELS, OPEN_TO_LABELS=OPEN_TO_LABELS,
    extra_rules=extra_rules,
    money=money, nice_date=nice_date, short_date=short_date, number_word=number_word, ROMAN=ROMAN,
)


@app.context_processor
def inject_session_state():
    profile = current_profile()
    notice = session.pop("notice", None)
    return {"has_prefs": "prefs" in session, "profile": profile, "session_notice": notice,
            "profile_approved": bool(profile and profile["approved"]),
            "ai_ready": ai.is_configured(), "ai_label": ai.provider_label()}


# ------------------------------------------------------- your work (step 1)

@app.route("/portfolio", methods=["GET", "POST"])
def portfolio():
    form_values = {"statement": "", "disciplines": [], "mode": "manual"}  # describing it yourself is the default (tester 2, Dec 7)
    if request.method == "GET":
        profile = current_profile()
        if profile:
            form_values.update(statement=profile["statement"], disciplines=profile["disciplines"])
        elif (session.get("prefs") or {}).get("disciplines"):
            form_values["disciplines"] = session["prefs"]["disciplines"]  # media already given on the preferences page
        return render_portfolio(form_values, [])

    statement = (request.form.get("statement") or "").strip()[:MAX_STATEMENT]
    disciplines = clean_disciplines(request.form.getlist("disciplines"))
    mode = request.form.get("mode")
    form_values.update(statement=statement, disciplines=disciplines, mode=mode or form_values["mode"])
    errors = []
    profile = None
    if mode == "manual":
        # Manual mode never reads the uploaded files.
        profile = empty_profile("manual", statement, disciplines)
    elif mode == "ai":
        if not ai.is_configured():
            errors.append(ai.MESSAGES["not_configured"])
        elif request.form.get("consent") != "yes":
            errors.append("Please tick the box to confirm you agree to send your images to the AI service, "
                          "or choose to write your profile yourself.")
        elif ai.requires_adult() and request.form.get("adult") != "yes":
            errors.append("This AI service may only be used by people aged 18 or over. "
                          "Please confirm your age, or write your profile yourself.")
        elif not allowance_left("profile"):
            errors.append(ai.MESSAGES["session_cap"])
        else:
            state(create=True)  # so this run's calls share one (hashed) session id
            use_allowance("profile")
            files = [(f.filename, f.read()) for f in request.files.getlist("images")]
            try:
                images = prepare_images(files)
                profile, _usage = ai.analyze_portfolio(images, statement, disciplines,
                                                        run=ai.run_id(session.get("sid")))
            except ImageProblem as problem:
                errors.append(str(problem))
            except ai.AIError as error:
                errors.append(error.user_message + " You can try again, or write your profile yourself.")
            finally:
                files = images = None  # drop image data now
    else:
        errors.append("Choose how you'd like to build your profile.")
    if errors:
        return render_portfolio(form_values, errors), 400
    s = state(create=True)
    s["profile"] = profile
    s.pop("fit", None)
    return redirect(url_for("profile_page"))


def render_portfolio(values, errors):
    return render_template("portfolio.html", values=values, errors=errors,
                           disciplines=sorted(DISCIPLINES, key=list(DISCIPLINE_LABELS).index),
                           max_files=MAX_FILES, max_mb=MAX_BYTES // (1024 * 1024),
                           model=ai.model_name(), consent_points=ai.consent_points(),
                           requires_adult=ai.requires_adult(), ai_label=ai.provider_label())


@app.route("/profile", methods=["GET", "POST"])
def profile_page():
    s = state()
    if not s or not s.get("profile"):
        return redirect(url_for("portfolio"))
    errors = []
    if request.method == "POST":
        updated = update_from_form(s["profile"], request.form)
        if request.form.get("action") == "approve":
            if not has_content(updated):
                errors.append("Add at least your media, a statement or one observation before approving.")
            else:
                updated["approved"] = True
        s["profile"] = updated
        s.pop("fit", None)
        if not errors and updated["approved"]:
            return redirect(url_for("results") if session.get("prefs") else url_for("discover"))
        if not errors:
            return redirect(url_for("profile_page", saved=1))
    return render_template("profile.html", p=s["profile"], errors=errors, list_fields=LIST_FIELDS,
                           saved=request.args.get("saved"),
                           disciplines=sorted(DISCIPLINES, key=list(DISCIPLINE_LABELS).index)), (400 if errors else 200)


@app.errorhandler(413)
def too_large(_error):
    return render_portfolio({"statement": "", "disciplines": [], "mode": "manual"},
                            [f"That upload was too large. Use up to {MAX_FILES} images of "
                             f"{MAX_BYTES // (1024 * 1024)} MB or less each."]), 413


@app.route("/")
def landing():
    today = today_eastern()
    open_now = [l for l in LISTINGS if not is_closed(l, today)]
    types_present = [t for t in TYPE_ORDER if any(l["type"] == t for l in open_now)]
    verified = [l["verified_on"] for l in LISTINGS if l["human_verified"]]
    closing = sorted(open_now, key=lambda l: l["deadline"] or "9999-12-31")[:5]
    counts = {t: sum(1 for l in open_now if l["type"] == t) for t in TYPE_ORDER}
    return render_template(
        "landing.html", open_count=len(open_now), total=len(LISTINGS),
        types_present=types_present, artwork=load_artwork(), counts=counts,
        closing=[card(l, today) for l in closing],
        last_verified=nice_date(max(verified)) if verified else None,
    )


@app.route("/browse")
def browse():
    today = today_eastern()
    chosen = request.args.get("type")
    if chosen not in TYPES:
        chosen = None
    shown = [l for l in LISTINGS if chosen is None or l["type"] == chosen]
    shown.sort(key=lambda l: (is_closed(l, today), l["deadline"] or "9999-12-31"))
    counts = {t: sum(1 for l in LISTINGS if l["type"] == t) for t in TYPE_ORDER}
    cards = [card(l, today) for l in shown]
    view = "index" if request.args.get("view") == "index" else "grid"
    return render_template("browse.html", cards=cards, chosen=chosen, view=view,
                           counts=counts, type_order=TYPE_ORDER)


@app.route("/discover", methods=["GET", "POST"])
def discover():
    if request.method == "POST":
        prefs, errors = parse_preferences(request.form)
        if errors:
            return render_template("discover.html", prefs=prefs, errors=errors,
                                   **form_options()), 400
        old = session.get("prefs") or {}
        for key in ("confirmed", "career_stage", "gender"):  # answered on the results page
            if old.get(key):
                prefs[key] = old[key]
        session["prefs"] = prefs
        # Preferences come first (peer feedback, Dec 7). With no profile yet, the
        # artist chooses: add their work next (optional) or go straight to matches.
        if request.form.get("next") == "work" and not current_profile():
            return redirect(url_for("portfolio"))
        return redirect(url_for("results"))
    prefs = session.get("prefs") or {}
    profile = current_profile()
    if not prefs and profile and profile["approved"] and profile["disciplines"]:
        prefs = {"disciplines": profile["disciplines"]}  # start from the approved profile
    return render_template("discover.html", prefs=prefs, errors={}, **form_options())


def form_options():
    return {"type_order": TYPE_ORDER, "disciplines": sorted(DISCIPLINES, key=list(DISCIPLINE_LABELS).index),
            "location_labels": LOCATION_LABELS, "us_status_labels": US_STATUS_LABELS, "goals": GOALS}


QUESTIONS_SHOWN = 5


def questions_for(prefs, today):
    """The questions only the artist can answer, asked on the results page.

    Only for calls still open to them: a call already ruled out by their type,
    media, location, budget, age, student or years answers (or its deadline)
    asks nothing. Each question appears once, however many calls ask it, and
    the answer counts for all of them. Added Dec 6, 2026.
    """
    artist = artist_from_prefs(prefs)
    base = dict(artist, confirmed={}, career_stage=None, gender=None)
    in_play = [l for l in LISTINGS if check_listing(l, base, today)["status"] != "excluded"]

    def asked_by(has):
        return sorted({l["organizer"] for l in in_play if has(l)})

    career = asked_by(lambda l: l.get("career_stages"))
    gender = asked_by(lambda l: l.get("genders"))
    confirmed = prefs.get("confirmed") or {}
    reqs = []
    for i, r in enumerate(REQUIREMENTS):
        orgs = asked_by(lambda l, r=r: r in l["requirements_to_confirm"])
        if orgs:
            calls = sum(r in l["requirements_to_confirm"] for l in in_play)
            reqs.append({"i": i, "text": r, "asked_by": orgs, "answer": confirmed.get(str(i)), "calls": calls})
    reqs.sort(key=lambda q: -q["calls"])  # questions that settle the most calls first (stable: A-Z after)
    choice_open = ((bool(career) and prefs.get("career_stage") is None)
                   + (bool(gender) and prefs.get("gender") is None))
    total = bool(career) + bool(gender) + len(reqs)
    unanswered = choice_open + sum(q["answer"] is None for q in reqs)
    shown = max(0, QUESTIONS_SHOWN - bool(career) - bool(gender))  # the rest wait behind "More questions"
    unanswered_shown = choice_open + sum(q["answer"] is None for q in reqs[:shown])
    return {"career": career, "gender": gender, "reqs": reqs[:shown], "more": reqs[shown:],
            "total": total, "unanswered": unanswered, "unanswered_shown": unanswered_shown,
            "career_stage": prefs.get("career_stage"), "gender_answer": prefs.get("gender")}


@app.post("/results/answers")
def save_answers():
    """Save answers from the results page's questions, then show the results again."""
    prefs = session.get("prefs")
    if not prefs:
        return redirect(url_for("discover"))
    prefs = dict(prefs)
    confirmed = dict(prefs.get("confirmed") or {})
    for i in range(len(REQUIREMENTS)):
        answer = request.form.get(f"req_{i}")
        if answer is None:
            continue  # not asked this time: keep any earlier answer
        if answer in ("yes", "no"):
            confirmed[str(i)] = answer == "yes"
        else:
            confirmed.pop(str(i), None)
    prefs["confirmed"] = confirmed
    if "career_stage" in request.form:
        value = request.form["career_stage"]
        prefs["career_stage"] = value if value in CAREER_STAGES else None
    if "gender" in request.form:
        value = request.form["gender"]
        prefs["gender"] = value if value in GENDERS else None
    session["prefs"] = prefs
    return redirect(url_for("results") + "#questions")


@app.route("/results")
def results():
    prefs = session.get("prefs")
    if not prefs:
        return redirect(url_for("discover"))
    today = today_eastern()
    groups = filter_listings(LISTINGS, artist_from_prefs(prefs), today)
    fit = current_fit(groups)
    for key in ("eligible", "needs_review", "excluded"):
        groups[key] = [dict(card(BY_ID[r["id"]], today), check=r,
                            fit=(fit["result"]["matches"].get(r["id"]) if fit and fit.get("result")
                                 and key != "excluded" else None))
                       for r in groups[key]]
        if fit and fit.get("result") and key != "excluded":
            # Ranked explanations first (AI order), the rest stay in deadline order.
            groups[key].sort(key=lambda item: item["fit"]["rank"] if item["fit"] else 10_000)
    return render_template("results.html", groups=groups, prefs=prefs, picks=top_picks(groups, prefs, fit),
                           questions=questions_for(prefs, today), CAREER_LABELS=CAREER_LABELS,
                           GENDER_LABELS=GENDER_LABELS,
                           summary=prefs_summary(prefs), goals=GOALS, fit=fit,
                           candidate_count=len(candidate_ids(groups)))


# ------------------------------------------------------------- top picks

def top_picks(groups, prefs, fit, limit=3):
    """Up to three calls to look at first, each with plain reasons (added Dec 5, 2026).

    Picks come only from calls the rules did not exclude: "You can apply" first,
    and "Check first" only if nothing passed every rule. When the artist has an
    AI fit explanation, its order and summary are used. Otherwise calls are
    ranked by facts in the listing (free to apply, pays an award, asks for the
    artist's media, deadline coming up) so every reason can be checked against
    the source. Never a prediction of being selected.
    """
    if groups["eligible"]:
        pool, kind = groups["eligible"], "eligible"
    else:
        pool, kind = groups["needs_review"], "needs_review"
    if not pool:
        return None
    media = set(prefs.get("disciplines") or [])
    budget = prefs.get("max_budget_usd")
    ai_on = bool(fit and fit.get("result"))

    def facts(item):
        l = item["listing"]
        reasons, score = [], 0
        fee = l["application_fee_usd"]
        if fee == 0:
            reasons.append("Free to apply")
            score += 2
        elif fee is not None and budget is not None:
            reasons.append(f"${fee:,.0f} to apply, within your ${budget:,} budget")
            score += 1
        if l["award_usd"]:
            reasons.append(f"Pays ${l['award_usd']:,.0f} if selected")
            score += 2 + (l["award_usd"] >= 1000) + (l["award_usd"] >= 10000)
        overlap = [d for d in (l["disciplines"] or []) if d in media]
        if overlap:
            reasons.append("Asks for your media: " + ", ".join(DISCIPLINE_LABELS[d].lower() for d in overlap))
            score += 1
        if item["urgent"]:
            reasons.append(f"Deadline {item['deadline']} ({item['time_left']}), so start soon")
            score += 1
        elif l["deadline"]:
            reasons.append(f"Deadline {item['deadline']} ({item['time_left']})")
        reasons = reasons[:3]
        if kind == "needs_review" and item["check"]["review_because"]:
            reasons = reasons[:2] + ["First check: " + item["check"]["review_because"][0]]
        return score, reasons

    scored = []
    for position, item in enumerate(pool):  # pool is already in deadline order
        score, reasons = facts(item)
        rank = item["fit"]["rank"] if ai_on and item.get("fit") else 10_000
        scored.append((rank, -score, position, item, reasons))
    scored.sort(key=lambda row: row[:3])
    return {"kind": kind, "ai": ai_on and any(row[0] < 10_000 for row in scored[:limit]),
            "items": [{"item": item, "reasons": reasons,
                       "fit_summary": item["fit"]["summary"] if ai_on and item.get("fit") else None}
                      for _rank, _score, _pos, item, reasons in scored[:limit]]}


# ------------------------------------------------- artistic-fit explanations

def candidate_ids(groups):
    """Listings the rules did not exclude: the only ones AI may see."""
    return [item["id"] if "id" in item else item["check"]["id"]
            for key in ("eligible", "needs_review") for item in groups[key]]


def fit_key(profile, ids):
    raw = json.dumps({"profile": profile, "ids": sorted(ids)}, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def current_fit(groups):
    """The stored explanation for this exact profile and candidate set."""
    s = state()
    profile = s.get("profile") if s else None
    if not profile or not profile["approved"] or not s.get("fit"):
        return None
    if s["fit"]["key"] != fit_key(profile, candidate_ids(groups)):
        return None  # preferences or profile changed since: offer to re-run
    return s["fit"]


@app.post("/results/explain")
def explain():
    prefs = session.get("prefs")
    s = state()
    profile = s.get("profile") if s else None
    if not prefs:
        return redirect(url_for("discover"))
    if not profile or not profile["approved"]:
        return redirect(url_for("profile_page") if profile else url_for("portfolio"))
    groups = filter_listings(LISTINGS, artist_from_prefs(prefs), today_eastern())
    ids = candidate_ids(groups)
    entry = {"key": fit_key(profile, ids), "model": ai.model_name()}
    if ids and not allowance_left("fit"):
        entry["error"] = ai.MESSAGES["session_cap"]
        s["fit"] = entry
        return redirect(url_for("results") + "#fit")
    if ids:
        use_allowance("fit")
    try:
        goals = [GOALS[g] for g in prefs.get("goals") or [] if g in GOALS]
        result, usage = matching.explain_fit(profile, [BY_ID[i] for i in ids], goals=goals,
                                             run=ai.run_id(session.get("sid")))
        entry["result"] = result
        entry["model"] = (usage or {}).get("model") or entry["model"]
    except ai.AIError as error:
        entry["error"] = error.user_message
    s["fit"] = entry
    return redirect(url_for("results") + "#fit")


def prefs_summary(prefs):
    def join(values, labels, none_text):
        return ", ".join(labels[v] for v in values) if values else none_text
    budget = prefs["max_budget_usd"]
    return [
        ("Types", join(prefs["types"], TYPE_LABELS, "All types")),
        ("Media", join(prefs["disciplines"], DISCIPLINE_LABELS, "Not given")),
        ("Format", join(prefs["formats"], FORMAT_LABELS, "In person or online")),
        ("Based in", LOCATION_LABELS.get(prefs["based_in"], "Not given")),
        ("Age", str(prefs["age"]) if prefs["age"] is not None else "Not given"),
        ("Student", {True: "Yes", False: "No"}.get(prefs.get("student"), "Not given")),
        ("Years of practice", str(prefs["years_practicing"])
         if prefs.get("years_practicing") is not None else "Not given"),
        ("US status", US_STATUS_LABELS.get(prefs.get("us_status"), "Not given")),
        ("Total budget", f"${budget:,}" if budget is not None else "No limit"),
    ]


@app.route("/opportunity/<listing_id>")
def opportunity(listing_id):
    listing = BY_ID.get(listing_id)
    if listing is None:
        abort(404)
    today = today_eastern()
    prefs = session.get("prefs")
    check = check_listing(listing, artist_from_prefs(prefs), today) if prefs else None
    fit, fit_entry = None, None
    if prefs:
        fit_entry = current_fit(filter_listings(LISTINGS, artist_from_prefs(prefs), today))
        if fit_entry and fit_entry.get("result") and check["status"] != "excluded":
            fit = fit_entry["result"]["matches"].get(listing_id)
    return render_template("opportunity.html", item=card(listing, today), listing=listing,
                           check=check, fit=fit, fit_entry=fit_entry)


@app.post("/reset")
def reset():
    """Forget preferences, profile and explanations for this browser."""
    session.pop("prefs", None)
    sid = session.pop("sid", None)
    with STORE_LOCK:
        STORE.pop(sid, None)
    return redirect(url_for("landing"))


@app.errorhandler(404)
def not_found(_error):
    return render_template("not_found.html"), 404


def card(listing, today):
    """The fields every listing card shows."""
    days = (date.fromisoformat(listing["deadline"]) - today).days if listing["deadline"] else None
    return {
        "listing": listing,
        "closed": is_closed(listing, today),
        "urgent": days is not None and 0 <= days <= 14,
        "time_left": time_left(listing["deadline"], today),
        "deadline": nice_date(listing["deadline"]),
        "deadline_short": short_date(listing["deadline"]),
        "day": date.fromisoformat(listing["deadline"]).day if listing["deadline"] else None,
        "month": date.fromisoformat(listing["deadline"]).strftime("%b") if listing["deadline"] else None,
        "month_long": date.fromisoformat(listing["deadline"]).strftime("%B") if listing["deadline"] else None,
        "place": place(listing),
    }


def place(listing):
    """A short location for index rows (the full one is on the detail page)."""
    if listing["format"] == "online":
        return "Online"
    loc = listing["location"]
    if "(" in loc and ")" in loc:
        inside = loc.split("(", 1)[1].split(")", 1)[0].strip()
        if len(inside) <= 30 and not inside.lower().startswith("the source"):
            return inside  # e.g. "Chelsea", "Tribeca"
    first = loc.split("(")[0].split(",")[0].strip()
    return first if len(first) <= 30 else first[:28].rstrip() + "…"
