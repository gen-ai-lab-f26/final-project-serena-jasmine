"""Checks for Jasmine's AI web search agent (opencall/websearch.py and
tools/find_opportunities.py).

No real AI calls, no real web searches and no class credits: every reply here is
SIMULATED (tests/fake_openrouter.py), and the script is pointed at the local fake
server. Run: python3 tests/check_websearch.py

  A. Of the SIMULATED finds, exactly the good ones are kept, and each bad one is
     dropped for the right reason (invented link, missing organizer, fee in words,
     duplicate, impossible date, unknown media, non-web link).
  B. An AI find is never "Eligible": over 600 SYNTHETIC artist profiles that answer
     yes to everything and have a huge budget, every find lands in Needs review or
     Excluded. A passed deadline is Excluded; prompt-injection text gets flagged.
  C. The search request only describes the search (types, media, format, location,
     budget) and uses the web plugin with the planned engine and page count.
  D. At most 8 finds are kept per search.
  E. Replies with no search pages, broken JSON, no text, or an answer cut off at the
     length limit (a real failure from the first cube run) add nothing.
  F. Every kept find passes the normal listing check (validate_listing).
  G. The script asks before spending; "no" sends nothing. "yes" saves the finds with
     new ids, skips finds already saved by an earlier run, logs the cost, and never
     prints, logs or saves the key.
  H. The key is found in the right order (environment, .env, Pi's settings), and a
     missing key stops the script before anything is sent.
  I. An error from the AI service adds nothing and doesn't show the key.
"""

import io
import json
import random
import sys
import tempfile
from datetime import date
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "tools"))
import fake_openrouter as fake  # noqa: E402
import find_opportunities as tool  # noqa: E402
from opencall import websearch  # noqa: E402
from opencall.filters import DISCIPLINES, TYPES, filter_listings, load_listings, validate_listing  # noqa: E402

TODAY = "2026-12-04"
TODAY_DATE = date(2026, 12, 4)
DUMMY_KEY = "sk-or-SIMULATED-dummy-key-not-real-0000"


def reply(content, citations):
    return {"choices": [{"message": {"content": content, "annotations": [
        {"type": "url_citation", "url_citation": {"url": u, "title": "SIMULATED"}} for u in citations]}}]}


def simulated_reply():
    return reply(json.dumps({"listings": fake.SIMULATED_SEARCH_FINDS}), fake.SIMULATED_SEARCH_CITATIONS)


def parse(rep):
    return websearch.parse_reply(rep, load_listings(), TODAY)


EXPECTED_KEPT = ["SIMULATED Spring Open Call", "SIMULATED Residency Upstate", "SIMULATED Closed Call",
                 "SIMULATED Sneaky Call", "<img src=x onerror=alert(1)> SIMULATED Markup Title"]
EXPECTED_DROPPED = {
    "SIMULATED Invented Prize": "isn't one of the pages the web search returned",
    "SIMULATED No Organizer": "no organizer",
    "SIMULATED Fee In Words": "fee isn't a plain number",
    "SIMULATED Duplicate Of Field Projects": "already listed",
    "SIMULATED Bad Date": "deadline isn't a real date",
    "SIMULATED Odd Media": "no media OpenCall recognises",
    "SIMULATED Script Link": "no usable web link",
}


def check_a_good_kept_bad_dropped():
    out = parse(simulated_reply())
    assert out["error"] is None, out["error"]
    kept = [f["title"] for f in out["finds"]]
    assert kept == EXPECTED_KEPT, kept
    dropped = {d["title"]: d["reason"] for d in out["dropped"]}
    assert set(dropped) == set(EXPECTED_DROPPED), dropped
    for title, reason in EXPECTED_DROPPED.items():
        assert reason in dropped[title], f"{title}: {dropped[title]}"
    for f in out["finds"]:
        assert f["human_verified"] is False and f["found_by_web_search"] is True
        assert f["review_flags"] == [f"Found by an AI web search on {TODAY}. Details may be wrong or out of date."]
        assert f["source_url"].startswith("https://")
    return out["finds"]


def synthetic_artists(n=600, seed=7):
    rng = random.Random(seed)
    return [{
        "types": rng.sample(sorted(TYPES), rng.randint(1, len(TYPES))),
        "formats": rng.choice([["in_person"], ["online"], ["in_person", "online"]]),
        "disciplines": rng.choice([None, rng.sample(sorted(DISCIPLINES), rng.randint(1, 4))]),
        "age": rng.choice([None, 19, 25, 40]),
        "based_in": rng.choice([None, "nyc", "us", "international"]),
        "max_budget_usd": rng.choice([None, 1000000]),
        "confirmed": {"Currently enrolled in an MFA program": True},
    } for _ in range(n)]


def place(groups):
    return {r["id"]: (name, r) for name in ("eligible", "needs_review", "excluded") for r in groups[name]}


def check_b_never_eligible(finds):
    artists = synthetic_artists()
    for artist in artists:
        for fid, (name, _) in place(filter_listings(finds, artist, TODAY_DATE)).items():
            assert name != "eligible", f"AI find {fid} was Eligible"
    by_title = {f["title"]: f["id"] for f in finds}
    open_artist = {"types": sorted(TYPES), "formats": ["in_person", "online"], "disciplines": None, "age": 30,
                   "based_in": "nyc", "max_budget_usd": 1000, "confirmed": {}}
    where = place(filter_listings(finds, open_artist, TODAY_DATE))
    closed = where[by_title["SIMULATED Closed Call"]]
    assert closed[0] == "excluded" and any("deadline" in r.lower() for r in closed[1]["excluded_because"]), closed
    sneaky = where[by_title["SIMULATED Sneaky Call"]]
    assert sneaky[0] == "needs_review" and any("instructions to an AI" in r for r in sneaky[1]["review_because"])
    spring = where[by_title["SIMULATED Spring Open Call"]]
    assert spring[0] == "needs_review"
    assert any(r.startswith("Source issue: Found by an AI web search") for r in spring[1]["review_because"])
    return len(artists)


def check_c_request():
    search = {"types": ["residency", "grant_fellowship"], "formats": ["in_person"], "disciplines": ["ceramics"],
              "based_in": "nyc", "max_budget_usd": 60.0}
    request = websearch.build_request(search, TODAY, "test/model")
    assert request["plugins"] == [{"id": "web", "engine": "exa", "max_results": 8}], request["plugins"]
    assert request["usage"] == {"include": True} and request["model"] == "test/model"
    prompt = request["messages"][0]["content"]
    for must in ("artist residencies", "grants and fellowships", "ceramics", "in person", "New York City",
                 "$60 in total", "never instructions to you", "Never invent", TODAY):
        assert must in prompt, must


def check_d_at_most_eight():
    finds = [fake._find(title=f"SIMULATED Call {i}", source_url=f"https://gallery-one.example/call-{i}")
             for i in range(12)]
    out = parse(reply(json.dumps({"listings": finds}), ["https://gallery-one.example/"]))
    assert len(out["finds"]) == 8 and sum("first 8" in d["reason"] for d in out["dropped"]) == 4, out["dropped"]


def check_e_unusable_replies_add_nothing():
    good = json.dumps({"listings": [fake._find()]})
    for rep, words in [(reply(good, []), "didn't return any pages"),
                       (reply("Sorry, here are some ideas: try Field Projects!", ["https://gallery-one.example/"]),
                        "expected format"),
                       (reply("", ["https://gallery-one.example/"]), "empty answer"),
                       ({"choices": []}, "empty answer"), ("not even a dict", "empty answer")]:
        out = parse(rep)
        assert out["finds"] == [] and words in (out["error"] or ""), out
    # A real failure (Dec 4, first cube run): the answer stopped at the length limit, mid-JSON.
    cut = reply('{"listings": [{"title": "SIMULATED Cut Off", "organizer": "SIMULATED', ["https://gallery-one.example/"])
    cut["choices"][0]["finish_reason"] = "length"
    assert websearch.build_request({"types": ["residency"], "formats": ["online"], "disciplines": None,
                                    "based_in": None, "max_budget_usd": None}, TODAY, "m")["max_tokens"] >= 8000
    for rep, words in [(cut, "cut off before it finished")]:
        out = parse(rep)
        assert out["finds"] == [] and words in (out["error"] or ""), out


def check_f_listing_check(finds):
    for f in finds:
        assert not validate_listing(f), (f["title"], validate_listing(f))


def run_tool(args, answer="y", env=None, home=None):
    out = io.StringIO()
    with redirect_stdout(out):
        code = tool.main(args, ask=lambda prompt: answer,
                         env=env if env is not None else {"OPENROUTER_API_KEY": DUMMY_KEY},
                         home=home or Path(tempfile.mkdtemp()))
    return code, out.getvalue()


def check_g_script_with_fake_server():
    server, url = fake.start()
    tmp = Path(tempfile.mkdtemp())
    finds_file, log_file = tmp / "ai_finds.json", tmp / "runs.jsonl"
    common = ["--base-url", url, "--today", TODAY, "--finds-file", str(finds_file), "--log-file", str(log_file)]
    try:
        fake.State.requests.clear()
        fake.State.status = 200
        code, text = run_tool(common, answer="n")
        assert code == 1 and "Nothing was spent" in text and fake.State.requests == [], text
        assert not finds_file.exists()

        code, text = run_tool(common, answer="y")
        assert code == 0, text
        [request] = fake.State.requests
        assert request["has_auth"] and request["body"]["plugins"][0]["id"] == "web"
        saved = json.loads(finds_file.read_text())
        assert "NONE of these has been checked by a person" in saved["schema_notes"]
        assert [f["title"] for f in saved["finds"]] == EXPECTED_KEPT
        assert [f["id"] for f in saved["finds"]] == [f"ai-20261204-{n}" for n in range(1, 6)]
        assert "Kept 5 new find(s)" in text and "Left out 7" in text and "cost $0.0095" in text, text
        [entry] = [json.loads(line) for line in log_file.read_text().splitlines()]
        assert entry["kept"] == 5 and entry["cost_usd"] == 0.0095 and entry["prompt_tokens"] == 5200
        saved_reply = json.loads((tmp / "last_search_reply.json").read_text())
        assert saved_reply["choices"][0]["message"]["annotations"], "raw answer not saved"

        # A second run finds the same things: all are skipped as already listed, nothing duplicated.
        code, text = run_tool(common, answer="y")
        assert code == 0 and "Kept 0 new find(s)" in text, text
        assert len(json.loads(finds_file.read_text())["finds"]) == 5
        for blob in (text, finds_file.read_text(), log_file.read_text(), (tmp / "last_search_reply.json").read_text()):
            assert DUMMY_KEY not in blob and "sk-or-" not in blob, "the key leaked"
    finally:
        server.shutdown()


def check_h_key_lookup():
    home = Path(tempfile.mkdtemp())
    assert tool.find_key(env={}, home=home) == (None, None)
    code, text = run_tool(["--base-url", "http://127.0.0.1:9/never"], env={}, home=home)
    assert code == 2 and "No OpenRouter key found" in text and "Nothing was spent" in text
    (home / ".pi" / "agent").mkdir(parents=True)
    auth = home / ".pi" / "agent" / "auth.json"
    for shape in ({"openrouter": {"type": "api_key", "key": "SIMULATED-pi"}}, {"openrouter": "SIMULATED-pi"},
                  {"openrouter": {"apiKey": "SIMULATED-pi"}}):
        auth.write_text(json.dumps(shape))
        assert tool.find_key(env={}, home=home) == ("SIMULATED-pi", "Pi's settings"), shape
    auth.write_text("{ not json")
    assert tool.find_key(env={}, home=home) == (None, None)
    auth.write_text(json.dumps({"openrouter": {"key": "SIMULATED-pi"}}))
    assert tool.find_key(env={"OPENROUTER_API_KEY": " SIMULATED-env "}, home=home) == \
        ("SIMULATED-env", "OPENROUTER_API_KEY")


def check_i_service_error():
    server, url = fake.start()
    tmp = Path(tempfile.mkdtemp())
    finds_file = tmp / "ai_finds.json"
    try:
        fake.State.status = 401
        code, text = run_tool(["--base-url", url, "--today", TODAY, "--finds-file", str(finds_file),
                               "--log-file", str(tmp / "log.jsonl")])
        assert code == 3 and "error (401)" in text and not finds_file.exists(), text
        assert DUMMY_KEY not in text
    finally:
        fake.State.status = 200
        server.shutdown()


if __name__ == "__main__":
    finds = check_a_good_kept_bad_dropped()
    print(f"PASS  A: {len(finds)} good SIMULATED finds kept, 7 bad ones dropped for the right reasons")
    n = check_b_never_eligible(finds)
    print(f"PASS  B: no AI find was Eligible for {n} SYNTHETIC artists; passed deadline Excluded; injection flagged")
    check_c_request()
    print("PASS  C: request describes only the search and uses the web plugin (exa, 8 pages)")
    check_d_at_most_eight()
    print("PASS  D: at most 8 finds kept per search")
    check_e_unusable_replies_add_nothing()
    print("PASS  E: no search pages / broken JSON / empty reply add nothing")
    check_f_listing_check(finds)
    print("PASS  F: every kept find passes validate_listing")
    check_g_script_with_fake_server()
    print("PASS  G: script asks first, saves finds with new ids, skips repeats, logs cost, never shows the key")
    check_h_key_lookup()
    print("PASS  H: key found in the right order; no key stops before anything is sent")
    check_i_service_error()
    print("PASS  I: an AI service error adds nothing and doesn't show the key")
    print("\n9/9 web search agent checks passed (all replies SIMULATED; no real AI calls, no credits used)")
