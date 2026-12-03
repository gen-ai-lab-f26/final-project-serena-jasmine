"""Summarise OpenCall's AI usage log for evaluation.

    .venv\\Scripts\\python tools\\usage_report.py            (reads logs/ai_usage.jsonl)
    .venv\\Scripts\\python tools\\usage_report.py path\\to\\log.jsonl

Reports, per provider / model / task: number of calls, outcomes and error
types, token usage, latency, actual cost and the equivalent paid cost; and
per full run (one artist session with both a profile and a fit call that
succeeded): average tokens, time and cost. The log holds numbers only.
"""

import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

DEFAULT_LOG = Path(__file__).resolve().parent.parent / "logs" / "ai_usage.jsonl"


def load(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    pass
    return rows


def money(x):
    return "n/a" if x is None else f"${x:.6f}"


def total(rows, key):
    vals = [r.get(key) for r in rows if isinstance(r.get(key), (int, float))]
    return sum(vals) if vals else None


def summarise(rows):
    out = []
    if not rows:
        return "No AI calls logged yet."
    out.append(f"AI usage report: {len(rows)} calls, {rows[0].get('time_et')} to {rows[-1].get('time_et')} (ET)\n")
    groups = defaultdict(list)
    for r in rows:
        groups[(r.get("provider"), r.get("model"), r.get("task"))].append(r)
    for (provider, model, task), rs in sorted(groups.items(), key=lambda kv: str(kv[0])):
        ok = [r for r in rs if r.get("outcome") == "ok"]
        secs = [r["seconds"] for r in rs if isinstance(r.get("seconds"), (int, float))]
        out.append(f"{provider} / {model} / {task}")
        out.append(f"  calls {len(rs)} | ok {len(ok)} | outcomes {dict(Counter(r.get('outcome') for r in rs))}")
        for key in ("input_tokens", "output_tokens", "thought_tokens"):
            vals = [r[key] for r in ok if isinstance(r.get(key), (int, float))]
            if vals:
                out.append(f"  {key}: total {sum(vals)}, mean {statistics.mean(vals):.0f}, max {max(vals)}")
        if secs:
            out.append(f"  latency s: mean {statistics.mean(secs):.2f}, median {statistics.median(secs):.2f}, max {max(secs):.2f}")
        out.append(f"  actual cost {money(total(rs, 'actual_cost_usd'))} | paid-tier equivalent {money(total(rs, 'paid_equivalent_usd'))}"
                   f" | billing {sorted({str(r.get('billing')) for r in rs})}")
        out.append("")
    runs = defaultdict(list)
    for r in rows:
        if r.get("run"):
            runs[r["run"]].append(r)
    full = {k: v for k, v in runs.items()
            if any(r.get("task") == "portfolio_profile" and r.get("outcome") == "ok" for r in v)
            and any(r.get("task") == "fit_explanations" and r.get("outcome") == "ok" for r in v)}
    out.append(f"Full runs (profile + fit both succeeded): {len(full)}")
    if full:
        per = []
        for v in full.values():
            ok = [r for r in v if r.get("outcome") == "ok"]
            per.append({
                "tokens": sum((r.get("input_tokens") or 0) + (r.get("output_tokens") or 0) + (r.get("thought_tokens") or 0) for r in ok),
                "seconds": sum(r.get("seconds") or 0 for r in ok),
                "actual": sum(r.get("actual_cost_usd") or 0 for r in ok),
                "paid": sum(r.get("paid_equivalent_usd") or 0 for r in ok),
                "calls": len(v),
            })
        out.append(f"  per run: mean tokens {statistics.mean(p['tokens'] for p in per):.0f}, "
                   f"mean AI time {statistics.mean(p['seconds'] for p in per):.2f}s, "
                   f"mean calls {statistics.mean(p['calls'] for p in per):.1f}, "
                   f"mean actual cost {money(statistics.mean(p['actual'] for p in per))}, "
                   f"mean paid-tier equivalent {money(statistics.mean(p['paid'] for p in per))}")
    errors = Counter(r.get("outcome") for r in rows if r.get("outcome") != "ok")
    out.append(f"Errors overall: {dict(errors) if errors else 'none'}")
    return "\n".join(out)


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_LOG
    if not path.exists():
        print(f"No log at {path}. No AI calls have been logged yet.")
        sys.exit(0)
    print(summarise(load(path)))
