"""Jasmine's cube agent: search the web for new opportunities with AI.

Run it in the Icecube cube (it uses the cube's class OpenRouter credits):

    python3 tools/find_opportunities.py

What it does:
  1. Asks you to confirm before it spends anything (one search is about 1 cent:
     $0.007 for the web search plus the model's tokens; the exact cost is printed).
  2. Asks an AI model, with OpenRouter's web search, for open calls that fit the
     project's scope (all six opportunity types, NYC and online, any media).
  3. Checks every find with opencall/websearch.py: it must link to a site the
     search returned, have complete details, and not repeat a listing we have.
  4. Adds the new finds to data/ai_finds.json, each marked "not verified".
     The website doesn't show them; a person checks each one against its
     source before moving it into data/opportunities.json.
  5. Prints what it kept, what it left out and why, and what the search cost,
     and adds one line about the run to logs/ai_search_runs.jsonl (not on GitHub).

The key is read from the cube and never printed, logged or saved:
  OPENROUTER_API_KEY in the environment, else in a .env file at the repo root,
  else the OpenRouter key Pi uses (~/.pi/agent/auth.json).

Options:
  --types residency grant_fellowship   only search these types (default: all six)
  --based-in nyc|us|international      where the artist is based (default: nyc)
  --formats in_person online           (default: both)
  --media painting photography         (default: any media)
  --budget 50                          total budget in dollars (default: none)
  --model MODEL                        (default: deepseek/deepseek-v4.1-flash)
  --yes                                don't ask before spending
  --base-url URL                       for tests: a fake server instead of OpenRouter
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from opencall import websearch  # noqa: E402
from opencall.filters import DISCIPLINES, TYPES, load_listings  # noqa: E402

FINDS_FILE = ROOT / "data" / "ai_finds.json"
LOG_FILE = ROOT / "logs" / "ai_search_runs.jsonl"
REPLY_FILE_NAME = "last_search_reply.json"   # the AI's raw answer, saved next to the log (not on GitHub)
OPENROUTER = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "deepseek/deepseek-v4.1-flash"
SCHEMA_NOTE = (
    "Opportunities found by Jasmine's AI web search (tools/find_opportunities.py). Same fields as "
    "data/opportunities.json. NONE of these has been checked by a person: human_verified is false and "
    "each has a review flag, so the rules can only put them in Needs review or Excluded. To verify one, "
    "check every field against source_url and move it to data/opportunities.json with human_verified true."
)


# --------------------------------------------------------------------- key
def find_key(env=os.environ, root=ROOT, home=Path.home()):
    """Return (key, where it came from). The key itself is never printed."""
    if env.get("OPENROUTER_API_KEY", "").strip():
        return env["OPENROUTER_API_KEY"].strip(), "OPENROUTER_API_KEY"
    dotenv = root / ".env"
    if dotenv.exists():
        for line in dotenv.read_text().splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "OPENROUTER_API_KEY" and value.strip().strip('"\''):
                return value.strip().strip('"\''), ".env file"
    auth = home / ".pi" / "agent" / "auth.json"
    if auth.exists():
        try:
            data = json.loads(auth.read_text())
        except ValueError:
            data = {}
        entry = data.get("openrouter") if isinstance(data, dict) else None
        if isinstance(entry, str) and entry.strip():
            return entry.strip(), "Pi's settings"
        if isinstance(entry, dict):
            for field in ("key", "apiKey", "api_key", "access"):
                if isinstance(entry.get(field), str) and entry[field].strip():
                    return entry[field].strip(), "Pi's settings"
    return None, None


# ------------------------------------------------------------------- files
def load_finds():
    if not FINDS_FILE.exists():
        return []
    return json.loads(FINDS_FILE.read_text())["finds"]


def save_finds(finds):
    FINDS_FILE.write_text(json.dumps({"schema_notes": SCHEMA_NOTE, "finds": finds}, indent=2,
                                     ensure_ascii=False) + "\n")


def save_reply(reply):
    """Keep the AI's raw answer (never the key) so a failed run can be looked at afterwards."""
    LOG_FILE.parent.mkdir(exist_ok=True)
    (LOG_FILE.parent / REPLY_FILE_NAME).write_text(json.dumps(reply, indent=2, ensure_ascii=False) + "\n")


def log_run(entry):
    LOG_FILE.parent.mkdir(exist_ok=True)
    with LOG_FILE.open("a") as f:
        f.write(json.dumps(entry) + "\n")


# ------------------------------------------------------------------- main
def parse_args(argv):
    p = argparse.ArgumentParser(description="Search the web for new opportunities with AI (uses class credits).")
    p.add_argument("--types", nargs="+", choices=sorted(TYPES), default=websearch.TYPE_ORDER)
    p.add_argument("--based-in", choices=["nyc", "us", "international"], default="nyc")
    p.add_argument("--formats", nargs="+", choices=["in_person", "online"], default=["in_person", "online"])
    p.add_argument("--media", nargs="+", choices=sorted(DISCIPLINES), default=None)
    p.add_argument("--budget", type=float, default=None)
    p.add_argument("--model", default=DEFAULT_MODEL)
    p.add_argument("--yes", action="store_true")
    p.add_argument("--base-url", default=OPENROUTER)
    p.add_argument("--today", default=None, help=argparse.SUPPRESS)        # for tests
    p.add_argument("--finds-file", default=None, help=argparse.SUPPRESS)   # for tests
    p.add_argument("--log-file", default=None, help=argparse.SUPPRESS)     # for tests
    return p.parse_args(argv)


def main(argv=None, ask=input, env=os.environ, home=None):
    global FINDS_FILE, LOG_FILE
    args = parse_args(argv)
    if args.finds_file:
        FINDS_FILE = Path(args.finds_file)
    if args.log_file:
        LOG_FILE = Path(args.log_file)
    today = args.today or datetime.now().date().isoformat()
    key, where = find_key(env=env, home=home or Path.home())
    if not key:
        print("No OpenRouter key found in the cube. Set OPENROUTER_API_KEY, add it to a .env file "
              "(never commit .env), or check that Pi is set up. Nothing was spent.")
        return 2
    search = {"types": args.types, "formats": args.formats, "disciplines": args.media,
              "based_in": args.based_in, "max_budget_usd": args.budget}
    print(f"Key: found in {where} (not shown). Model: {args.model}.")
    print(f"Searching for: {', '.join(args.types)} | {' / '.join(args.formats)} | based in {args.based_in}"
          f" | media: {', '.join(args.media) if args.media else 'any'}"
          f" | budget: {'none' if args.budget is None else '$' + str(args.budget)}")
    if not args.yes:
        answer = ask("This makes 1 paid AI web search (about 1 cent of class credit). Continue? [y/N] ")
        if answer.strip().lower() not in ("y", "yes"):
            print("Cancelled. Nothing was spent.")
            return 1

    body = json.dumps(websearch.build_request(search, today, args.model)).encode()
    request = urllib.request.Request(args.base_url.rstrip("/") + "/chat/completions", data=body, method="POST",
                                     headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                                              "X-Title": "OpenCall (Jasmine)"})
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            reply = json.loads(response.read())
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")[:300].replace(key, "[key]")
        print(f"The AI service returned an error ({error.code}). {detail}")
        return 3
    except (urllib.error.URLError, TimeoutError, ValueError) as error:
        print(f"Couldn't get an answer from the AI service ({type(error).__name__}). Nothing was added.")
        return 3

    save_reply(reply)
    finds = load_finds()
    result = websearch.parse_reply(reply, load_listings() + finds, today)
    usage = reply.get("usage") or {}
    cost = usage.get("cost")
    if result["error"]:
        print(result["error"])
    else:
        stamp = today.replace("-", "")
        taken = {f["id"] for f in finds}
        n = 1
        for find in result["finds"]:
            while f"ai-{stamp}-{n}" in taken:
                n += 1
            find["id"] = f"ai-{stamp}-{n}"
            taken.add(find["id"])
        save_finds(finds + result["finds"])
        print(f"\nKept {len(result['finds'])} new find(s), added to data/ai_finds.json (not verified):")
        for f in result["finds"]:
            print(f"  + {f['title']} ({f['organizer']}), deadline {f['deadline'] or 'not stated'}: {f['source_url']}")
        if result["dropped"]:
            print(f"Left out {len(result['dropped'])}:")
            for d in result["dropped"]:
                print(f"  - {d['title']}: {d['reason']}.")
        print(f"The web search returned {len(result['cited'])} page(s).")
    print(f"\nUsage: {usage.get('prompt_tokens', '?')} input + {usage.get('completion_tokens', '?')} output tokens; "
          f"cost {('$%.4f' % cost) if isinstance(cost, (int, float)) else 'not reported'} (model: {reply.get('model', args.model)}).")
    choices = reply.get("choices") or [{}]
    log_run({"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), "model": reply.get("model", args.model),
             "finish_reason": choices[0].get("finish_reason") if isinstance(choices[0], dict) else None,
             "search": search, "kept": len(result["finds"]), "dropped": len(result["dropped"]),
             "pages": len(result["cited"]), "error": result["error"],
             "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens"),
             "cost_usd": cost})
    print(f"The AI's raw answer is saved in {LOG_FILE.parent.name}/{REPLY_FILE_NAME} (not on GitHub).")
    if not result["error"]:
        print("Next: open data/ai_finds.json to look over the finds; move a find into data/opportunities.json only after checking it against its source.")
    return 0 if not result["error"] else 4


if __name__ == "__main__":
    sys.exit(main())
