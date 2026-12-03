"""End-to-end technical evaluation runs (makes REAL API calls).

    .venv\\Scripts\\python tools\\eval_runs.py --only S01,S10

Each scenario in tools/eval_scenarios.json is a SYNTHETIC artist with
public-domain artwork (tests/fixtures/eval_art/). A run follows the app's
own steps: prepare images -> AI profile draft -> (approved for the test)
-> rule-based filters on the REAL dataset -> AI fit explanations for the
listings the rules did not exclude -> code validation. No call is made when
nothing is left to explain. These are technical runs, not user tests.

Results (counts, tokens, timings, costs, and the synthetic profile and
explanations for review) go to logs/eval/scenario_runs.jsonl (not committed).
Scenarios already completed are skipped.
"""

import argparse
import json
import time

from eval_common import (ROOT, STOP_KINDS, ai, append_result, cost_fields, now_et, read_results,
                         require_free_tier, timed_call)

from opencall import matching
from opencall.filters import filter_listings, load_listings
from opencall.portfolio import prepare_images
from opencall.profile import GOALS
from opencall.web import candidate_ids, today_eastern

SCENARIOS = ROOT / "tools" / "eval_scenarios.json"
ART = ROOT / "tests" / "fixtures" / "eval_art"
RESULTS = "scenario_runs.jsonl"


def evidence_stats(matches):
    quotes = [q for m in matches.values() for q in m["profile_evidence"] + m["listing_evidence"]]
    return {"quotes": len(quotes),
            "quotes_per_explanation": round(len(quotes) / len(matches), 2) if matches else None,
            "mean_quote_words": round(sum(len(q.split()) for q in quotes) / len(quotes), 1) if quotes else None}


def run_scenario(sc, listings, credits):
    record = {"time_et": now_et(), "scenario": sc["id"], "label": sc["label"], "synthetic": True,
              "artwork": [credits.get(f, {"credit": f}) for f in sc["images"]],
              "statement": sc["statement"], "disciplines": sc["disciplines"], "artist": sc["artist"],
              "goals": sc["goals"], "provider": ai.provider_name(), "model": ai.model_name(),
              "calls": [], "ai_seconds": 0.0}
    run = ai.run_id(f"eval-{sc['id']}-{record['time_et']}")
    started = time.monotonic()

    images = prepare_images([(f, (ART / f).read_bytes()) for f in sc["images"]])
    profile, usage, seconds, error = timed_call(ai.analyze_portfolio, images, sc["statement"],
                                                sc["disciplines"], run=run)
    record["calls"].append({"task": "portfolio_profile", "seconds": seconds, "outcome": error or "ok",
                            **cost_fields(usage)})
    record["ai_seconds"] += seconds
    if error:
        return dict(record, outcome=error)
    profile["approved"] = True   # approved FOR THIS TEST ONLY (in the app, the artist reviews first)
    record["profile_draft"] = {k: profile[k] for k in ("observations", "themes", "interests",
                                                       "uncertainties", "disciplines")}

    groups = filter_listings(listings, sc["artist"], today_eastern())
    ids = candidate_ids(groups)
    record["groups"] = {k: [r["id"] for r in groups[k]] for k in ("eligible", "needs_review", "excluded")}
    record["counts"] = {k: len(v) for k, v in record["groups"].items()}
    by_id = {l["id"]: l for l in listings}
    candidates = [by_id[i] for i in ids]
    goals = [GOALS[g] for g in sc["goals"] if g in GOALS]

    if not candidates:
        record.update(fit_call_made=False, explanations={"generated": 0, "kept": 0, "dropped": 0})
    else:
        user, schema = matching.build_fit_request(profile, candidates, goals)
        raw, usage, seconds, error = timed_call(ai.call_json, "fit_explanations", matching.FIT_SYSTEM, user,
                                                "fit_explanations", schema, run=run)
        record["calls"].append({"task": "fit_explanations", "seconds": seconds, "outcome": error or "ok",
                                **cost_fields(usage)})
        record["ai_seconds"] += seconds
        record["fit_call_made"] = True
        if error:
            return dict(record, outcome=error)
        try:
            final = matching.validate_matches(raw, candidates, profile, goals)
        except ValueError:
            return dict(record, outcome="invalid_response", raw_answer=raw)
        generated = len(raw.get("matches", []))
        record.update(explanations={"generated": generated, "kept": len(final["matches"]),
                                    "dropped": final["dropped"]},
                      evidence=evidence_stats(final["matches"]),
                      kept_ids_in_rank_order=list(final["matches"]),
                      kept_from_excluded=[i for i in final["matches"] if i in record["groups"]["excluded"]],
                      raw_answer=raw, final_answer=final["matches"])

    record["workflow_seconds"] = round(time.monotonic() - started, 2)
    record["ai_seconds"] = round(record["ai_seconds"], 2)
    ok_calls = [c for c in record["calls"] if c["input_tokens"] is not None]
    record["totals"] = {
        "api_calls": len(record["calls"]),
        "tokens": sum(c["input_tokens"] + c["output_tokens"] + (c["thought_tokens"] or 0) for c in ok_calls),
        "actual_cost_usd": round(sum(c["actual_cost_usd"] or 0 for c in ok_calls), 6),
        "paid_equivalent_usd": round(sum(c["paid_equivalent_usd"] or 0 for c in ok_calls), 6)}
    return dict(record, outcome="completed")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default="", help="comma-separated scenario ids, e.g. S01,S10")
    args = parser.parse_args()
    require_free_tier()

    scenarios = json.loads(SCENARIOS.read_text(encoding="utf-8"))["scenarios"]
    credits = {c["file"]: c for c in json.loads((ART / "credits.json").read_text(encoding="utf-8"))["images"]}
    wanted = {s.strip().upper() for s in args.only.split(",") if s.strip()}
    done = {r["scenario"] for r in read_results(RESULTS) if r["outcome"] == "completed"}
    listings = load_listings()

    for sc in scenarios:
        if wanted and sc["id"] not in wanted:
            continue
        if sc["id"] in done:
            print(f"{sc['id']}: already completed, skipped")
            continue
        missing = [f for f in sc["images"] if not (ART / f).exists()]
        if missing:
            print(f"{sc['id']}: image missing ({', '.join(missing)}), skipped; nothing sent")
            continue
        record = run_scenario(sc, listings, credits)
        append_result(RESULTS, record)
        if record["outcome"] != "completed":
            print(f"{sc['id']}: AI error '{record['outcome']}' ({ai.MESSAGES.get(record['outcome'], '')})")
            if record["outcome"] in STOP_KINDS:
                print("Stopped: limit or account problem. Nothing retried.")
                return 1
            continue
        c, e, t = record["counts"], record["explanations"], record["totals"]
        print(f"{sc['id']} {sc['label']}: groups {c['eligible']}/{c['needs_review']}/{c['excluded']} | "
              f"fit call {'yes' if record['fit_call_made'] else 'skipped'} | explanations "
              f"{e['generated']} generated, {e['kept']} kept, {e['dropped']} dropped | {t['api_calls']} calls, "
              f"{t['tokens']} tokens | AI {record['ai_seconds']}s, total {record['workflow_seconds']}s | "
              f"${t['actual_cost_usd']} actual, ${t['paid_equivalent_usd']} paid-equivalent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
