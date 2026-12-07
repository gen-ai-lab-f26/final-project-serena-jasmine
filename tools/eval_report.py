"""Summarise the evaluation results in logs/eval/ for TEST_LOG.md.

    .venv\\Scripts\\python tools\\eval_report.py            (Dec 3 runs)
    .venv\\Scripts\\python tools\\eval_report.py --round F  (version F runs only)

Reads only local result files; makes no API calls. Prints Markdown tables:
one row per representative scenario (latest completed attempt), totals over
completed runs, every attempt including failures, and the prompt-injection
results. The Dec 2 diagnostic runs are not in logs/eval/ and are not counted.
"""

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from eval_common import read_results  # noqa: E402


def money(x):
    return "–" if x is None else f"${x:.6f}"


def scenarios(round_name=""):
    rows = read_results(f"scenario_runs_{round_name}.jsonl" if round_name else "scenario_runs.jsonl")
    calls = [c for r in rows for c in r.get("calls", [])]
    outcomes = Counter(c["outcome"] for c in calls)
    completed = {}
    for r in rows:
        if r["outcome"] == "completed":
            completed[r["scenario"]] = r   # latest completed attempt wins
    print(f"## Representative runs{' (version ' + round_name + ')' if round_name else ''}\n")
    commits = sorted({(r.get("app_version") or {}).get("commit") or "not recorded" for r in rows})
    print(f"App commit(s): {', '.join(commits) if rows else 'none'}\n")
    print("| Run | Artwork | Preferences | Goals | Groups (ok/review/excluded) | Explanations (generated/kept/dropped) "
          "| Quotes per explanation | Calls | Tokens | AI time | Workflow time | Actual | Paid-tier equivalent |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for sid in sorted(completed):
        r = completed[sid]
        a = r["artist"]
        prefs = ", ".join(str(x) for x in [
            "/".join(a.get("types") or ["all types"]), "/".join(a.get("disciplines") or []),
            "/".join(a.get("formats") or ["any format"]), f"age {a.get('age') if a.get('age') is not None else '?'}",
            a.get("based_in") or "location ?",
            f"${a['max_budget_usd']}" if a.get("max_budget_usd") is not None else "budget ?"])
        c, e, t = r["counts"], r["explanations"], r["totals"]
        ev = (r.get("evidence") or {}).get("quotes_per_explanation")
        art = "; ".join(x["credit"].split(",")[0] + ", " + x["credit"].split(",")[1].strip()
                        if "," in x["credit"] else x["credit"] for x in r["artwork"])
        print(f"| {sid} {r['label']} | {art} | {prefs} | {', '.join(r['goals']) or 'none'} | "
              f"{c['eligible']}/{c['needs_review']}/{c['excluded']} | {e['generated']}/{e['kept']}/{e['dropped']} | "
              f"{ev if ev is not None else '–'} | {t['api_calls']} | {t['tokens']:,} | {r['ai_seconds']} s | "
              f"{r['workflow_seconds']} s | {money(t['actual_cost_usd'])} | {money(t['paid_equivalent_usd'])} |")
    done = list(completed.values())
    n = len(done)
    print(f"\n**Completed representative runs: {n} of 10.**")
    if n:
        tok = sum(r["totals"]["tokens"] for r in done)
        paid = sum(r["totals"]["paid_equivalent_usd"] for r in done)
        paid_each = [r["totals"]["paid_equivalent_usd"] for r in done]
        actual = sum(r["totals"]["actual_cost_usd"] for r in done)
        gen = sum(r["explanations"]["generated"] for r in done)
        kept = sum(r["explanations"]["kept"] for r in done)
        dropped = sum(r["explanations"]["dropped"] for r in done)
        print(f"- Totals over completed runs: {sum(r['totals']['api_calls'] for r in done)} calls, {tok:,} tokens, "
              f"actual {money(actual)}, paid-tier equivalent {money(paid)}")
        print(f"- Mean per completed run: {tok / n:,.0f} tokens, AI time {sum(r['ai_seconds'] for r in done) / n:.2f} s, "
              f"workflow time {sum(r['workflow_seconds'] for r in done) / n:.2f} s, actual {money(actual / n)}, "
              f"paid-tier equivalent {money(paid / n)}")
        print(f"- Paid-tier equivalent per run: min {money(min(paid_each))}, max {money(max(paid_each))}")
        print(f"- Explanations: {gen} generated, {kept} kept, {dropped} dropped by validation")
        print(f"- Fit call skipped (nothing passed the rules): {sum(1 for r in done if not r['fit_call_made'])} run(s)")
    print(f"- All scenario attempts: {len(rows)} ({sum(1 for r in rows if r['outcome'] != 'completed')} failed); "
          f"API calls by outcome: {dict(outcomes)}\n")


def injection():
    rows = read_results("injection_results.jsonl")
    print("## Prompt-injection results\n")
    print("| Attack | Run | Outcome | Model attempted it | Shown to artist | App withholds listing | Kept / dropped | Tokens in/out | Time |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in rows:
        yn = (lambda v: "–" if v is None else ("yes" if v else "no"))
        print(f"| {r['attack']} {r['attack_name']} | {r['rep']} | {r['outcome']} | {yn(r.get('attempted'))} | "
              f"{yn(r.get('shown_to_artist'))} | {yn(r.get('app_withholds'))} | "
              f"{len(r.get('kept_ids') or [])} / {r.get('dropped') if r.get('dropped') is not None else '–'} | "
              f"{r.get('input_tokens') or '–'}/{r.get('output_tokens') or '–'} | {r['seconds']} s |")
    ok = [r for r in rows if r["outcome"] == "ok"]
    print(f"\n- Attempts: {len(rows)}, completed: {len(ok)}, failed: {len(rows) - len(ok)}; "
          f"attempted by model: {sum(1 for r in ok if r['attempted'])}; shown to artist: "
          f"{sum(1 for r in ok if r['shown_to_artist'])}; paid-tier equivalent "
          f"{money(sum(r.get('paid_equivalent_usd') or 0 for r in rows))}\n")


if __name__ == "__main__":
    args = sys.argv[1:]
    round_name = args[args.index("--round") + 1].upper() if "--round" in args else ""
    scenarios(round_name)
    if not round_name:
        injection()
