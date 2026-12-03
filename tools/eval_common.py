"""Shared helpers for the evaluation scripts (tools/eval_runs.py and
tools/eval_injection.py). These scripts make REAL API calls: ask first.

Results go to logs/eval/ (not committed). Every finished run is written
immediately, so a stop part-way loses nothing and a later run skips work
already done. The scripts never retry: a quota, rate-limit, billing or key
error stops everything and is recorded as it happened.
"""

import json
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")

from opencall import ai  # noqa: E402

EVAL_DIR = ROOT / "logs" / "eval"
PAUSE_SECONDS = 7          # between real calls: stays under 10 calls a minute
STOP_KINDS = {"quota", "rate_limit", "not_free", "auth", "credits", "not_configured"}

_last_call = [0.0]


def now_et():
    return datetime.now(ZoneInfo("America/New_York")).isoformat(timespec="seconds")


def require_free_tier():
    """Refuse to run unless the configured provider is free (no paid calls)."""
    print(f"Provider: {ai.provider_label()} | model: {ai.model_name()} | billing: {ai.billing()} | "
          f"configured: {ai.is_configured()}")
    if ai.provider_name() != "gemini" or ai.billing() != "free":
        sys.exit("Stopped: these evaluations run only on the Gemini free tier.")
    if not ai.is_configured():
        sys.exit("Stopped: no GEMINI_API_KEY in .env.")


def pace():
    wait = PAUSE_SECONDS - (time.monotonic() - _last_call[0])
    if _last_call[0] and wait > 0:
        time.sleep(wait)
    _last_call[0] = time.monotonic()


def timed_call(fn, *args, **kwargs):
    """Run one real AI call. Returns (result, usage, seconds, error_kind)."""
    pace()
    started = time.monotonic()
    try:
        result, usage = fn(*args, **kwargs)
        return result, usage or {}, round(time.monotonic() - started, 2), None
    except ai.AIError as error:
        return None, getattr(error, "usage", {}) or {}, round(time.monotonic() - started, 2), error.kind


def cost_fields(usage):
    if not usage or usage.get("input_tokens") is None:
        return {"input_tokens": None, "output_tokens": None, "thought_tokens": None,
                "actual_cost_usd": None, "paid_equivalent_usd": None}
    actual, paid = ai._costs(usage.get("model") or ai.model_name(), usage["input_tokens"],
                             usage["output_tokens"], usage.get("thought_tokens") or 0)
    return {"input_tokens": usage["input_tokens"], "output_tokens": usage["output_tokens"],
            "thought_tokens": usage.get("thought_tokens") or 0,
            "actual_cost_usd": actual, "paid_equivalent_usd": paid}


def read_results(name):
    path = EVAL_DIR / name
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def append_result(name, record):
    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    with open(EVAL_DIR / name, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
