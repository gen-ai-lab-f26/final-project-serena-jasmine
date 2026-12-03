"""One real end-to-end AI run, for testing (makes real API calls).

    .venv\\Scripts\\python tools\\ai_smoke_test.py

Uses the provider configured in .env (Gemini free tier by default). Sends:
  1. one PUBLIC-DOMAIN image already in the project (Mondrian, Art Institute
     of Chicago, CC0) plus a SYNTHETIC artist statement -> draft profile;
  2. that draft, approved for this test only, plus SYNTHETIC preferences and
     goals -> fit explanations for the REAL listings the rules allow.
Never sends anyone's private artwork. Prints results and usage (never the key).
Each run is logged to logs/ai_usage.jsonl like any other AI call.
"""

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")

from opencall import ai, matching  # noqa: E402
from opencall.filters import filter_listings, load_listings  # noqa: E402
from opencall.portfolio import prepare_images  # noqa: E402
from opencall.web import GOALS, today_eastern  # noqa: E402

IMAGE = ROOT / "opencall" / "static" / "art" / "mondrian-lozenge-composition.jpg"
STATEMENT = ("SYNTHETIC test statement: I make geometric abstract paintings about balance, "
             "using primary colour and black lines on white grounds.")
ARTIST = {"types": None, "disciplines": ["painting"], "formats": None, "age": 21,
          "based_in": "nyc", "max_budget_usd": 40, "confirmed": {}}
GOAL_CODES = ["artistic_alignment", "community"]


def show(title, value):
    print(f"\n== {title}")
    print(json.dumps(value, indent=1, ensure_ascii=False) if not isinstance(value, str) else value)


def main():
    print(f"Provider: {ai.provider_label()} | model: {ai.model_name()} | billing: {ai.billing()} | "
          f"configured: {ai.is_configured()}")
    if not ai.is_configured():
        print("No API key configured; nothing sent.")
        return 1
    run = ai.run_id(f"smoke-{time.time()}")

    images = prepare_images([(IMAGE.name, IMAGE.read_bytes())])
    try:
        profile, usage1 = ai.analyze_portfolio(images, STATEMENT, ["painting"], run=run)
    except ai.AIError as e:
        print(f"\nPROFILE STEP FAILED: {e.kind} | {e.user_message}")
        return 1
    show("Step 1: AI-drafted profile (unapproved draft)",
         {k: profile[k] for k in ("observations", "themes", "interests", "uncertainties", "disciplines", "model")})
    show("Step 1 usage", usage1)
    profile["approved"] = True  # approved FOR THIS TEST ONLY (in the app, the artist approves)

    listings = load_listings()
    groups = filter_listings(listings, ARTIST, today_eastern())
    ids = [r["id"] for k in ("eligible", "needs_review") for r in groups[k]]
    excluded = [r["id"] for r in groups["excluded"]]
    by_id = {l["id"]: l for l in listings}
    show("Rule-based groups (code, no AI)", {"eligible": [r["id"] for r in groups["eligible"]],
                                             "needs_review": [r["id"] for r in groups["needs_review"]],
                                             "excluded (never sent)": excluded})
    goals = [GOALS[g] for g in GOAL_CODES]
    try:
        result, usage2 = matching.explain_fit(profile, [by_id[i] for i in ids], goals=goals, run=run)
    except ai.AIError as e:
        print(f"\nFIT STEP FAILED: {e.kind} | {e.user_message}")
        return 1
    show("Step 2: fit explanations kept after validation", result["matches"])
    print(f"\nExplanations dropped by validation: {result['dropped']}")
    assert set(result["matches"]) <= set(ids), "an explanation for a listing that wasn't a candidate"
    assert not set(result["matches"]) & set(excluded), "an explanation for an excluded listing"
    show("Step 2 usage", usage2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
