"""Google Gemini (Google AI Studio API key) provider.

Uses the official `google-genai` library: client.models.generate_content with
response_mime_type="application/json" and response_json_schema for strict
JSON output. Images are sent inline (already resized by opencall/portfolio.py).

Free tier notes (Google's docs and Gemini API Additional Terms, read
2026-12-02): free ("Unpaid Services") content may be used to improve Google
products and read by human reviewers; users must be 18+; rate limits are not
published per model and are shown only in AI Studio. A key from a Cloud
project with an active billing account is billed at paid rates, so the key
must come from a project without billing. OpenCall never switches models or
providers on its own.
"""

import base64
import json

from opencall.providers.base import AIError, key_from_env

NAME = "gemini"
LABEL = "Google Gemini"
KEY_ENV = "GEMINI_API_KEY"
DEFAULT_MODEL = "gemini-3.5-flash-lite"
DEFAULT_BILLING = "free"
REQUIRES_ADULT = True
TIMEOUT_MS = 60_000
# Paid Standard rates per 1M tokens (input, output) from Google's pricing page,
# checked 2026-12-02. Only used to show what the same calls would cost on the
# paid tier; free-tier calls cost nothing.
PAID_PRICES = {"gemini-3.5-flash-lite": (0.30, 2.50)}
# Thinking: flash-lite already defaults to "minimal". Other models get "low"
# (gemini-3.8-flash rejects "minimal").
THINKING_LEVEL = {"gemini-3.5-flash-lite": None}
PLACEHOLDERS = {"", "replace-with-your-gemini-key", "your-gemini-api-key"}

CONSENT = [
    "Your images and statement are sent to Google and analysed by its Gemini model {model}, on Google's free tier.",
    "On the free tier, Google says it may use what you send to improve its products, and that human reviewers may read it (after it is disconnected from the account). Google asks people not to send sensitive, confidential or personal information.",
    "So only upload work you're comfortable having seen this way, and don't include photos of people or private details. If you'd rather not, choose \"Write it myself\": nothing is sent.",
    "OpenCall doesn't save your images. They're checked, resized and stripped of hidden location and camera data, sent once, then discarded.",
    "The description is a draft, not a judgement of your work. It can be wrong, and you can change all of it.",
]

BLOCKED_FINISH = {"SAFETY", "RECITATION", "BLOCKLIST", "PROHIBITED_CONTENT", "SPII", "IMAGE_SAFETY",
                  "IMAGE_PROHIBITED_CONTENT", "IMAGE_RECITATION", "MODEL_ARMOR", "LANGUAGE"}


def api_key():
    return key_from_env(KEY_ENV, PLACEHOLDERS)


def make_client(key):
    """Build the Gemini client. Tests replace this with a fake."""
    from google import genai
    from google.genai import types
    return genai.Client(api_key=key, http_options=types.HttpOptions(
        timeout=TIMEOUT_MS,
        # One attempt only: retries would spend scarce free-tier quota.
        retry_options=types.HttpRetryOptions(attempts=1)))


def _contents(parts):
    from google.genai import types
    out = []
    for p in parts:
        if p["type"] == "text":
            out.append(types.Part.from_text(text=p["text"]))
        elif p["type"] == "image":
            out.append(types.Part.from_bytes(data=base64.b64decode(p["b64"]), mime_type=p["mime_type"]))
    return out


def _config(model, instructions, schema, max_tokens):
    from google.genai import types
    level = THINKING_LEVEL.get(model, "LOW")
    return types.GenerateContentConfig(
        system_instruction=instructions,
        response_mime_type="application/json",
        response_json_schema=schema,
        max_output_tokens=max_tokens,
        thinking_config=types.ThinkingConfig(thinking_level=level) if level else None,
    )


def kind_for_error(error):
    """Map a google.genai / network exception to one of our error kinds."""
    from google.genai import errors
    if isinstance(error, errors.APIError):
        code, status = getattr(error, "code", None), str(getattr(error, "status", "") or "")
        detail = f"{status} {getattr(error, 'message', '')} {getattr(error, 'details', '')}".lower()
        if code == 400 and "api key not valid" in detail:
            return "auth"  # Gemini reports a bad key as 400 INVALID_ARGUMENT
        if code == 400 and "failed_precondition" in detail:
            return "not_free"
        if code == 401:
            return "auth"
        if code == 403:
            return "not_free" if ("free_tier" in detail or "billing" in detail) else "auth"
        if code == 404:
            return "model"
        if code == 413:
            return "too_large"
        if code == 429:
            return "quota" if ("perday" in detail or "per day" in detail or "quota_exceeded" in detail) else "rate_limit"
        if code in (408, 499, 504):
            return "timeout"
        if code and code >= 500:
            return "unavailable"
        return "error"
    name = type(error).__name__.lower()
    if "timeout" in name:
        return "timeout"
    if any(w in name for w in ("connect", "network", "transport", "remoteprotocol")):
        return "network"
    return "error"


def _parse(response):
    feedback = getattr(response, "prompt_feedback", None)
    if feedback is not None and getattr(feedback, "block_reason", None):
        raise AIError("blocked")
    candidates = getattr(response, "candidates", None) or []
    if not candidates:
        raise AIError("invalid_response")
    cand = candidates[0]
    finish = str(getattr(getattr(cand, "finish_reason", None), "value", getattr(cand, "finish_reason", None)) or "")
    finish = finish.split(".")[-1]
    if finish in BLOCKED_FINISH:
        raise AIError("blocked")
    if finish and finish not in ("STOP", "FINISH_REASON_UNSPECIFIED"):
        raise AIError("invalid_response")  # e.g. MAX_TOKENS: answer cut off
    content = getattr(cand, "content", None)
    text = "".join(getattr(p, "text", None) or "" for p in (getattr(content, "parts", None) or [])
                   if not getattr(p, "thought", False)).strip()
    if not text:
        raise AIError("invalid_response")
    try:
        return json.loads(text)
    except ValueError:
        raise AIError("invalid_response") from None


def _usage(response, model):
    u = getattr(response, "usage_metadata", None)
    return {
        "model": getattr(response, "model_version", None) or model,
        "input_tokens": getattr(u, "prompt_token_count", None),
        "output_tokens": getattr(u, "candidates_token_count", None),
        "thought_tokens": getattr(u, "thoughts_token_count", None) or 0,
    }


def generate_json(model, instructions, parts, schema_name, schema, max_tokens):
    client = make_client(api_key())
    try:
        response = client.models.generate_content(
            model=model, contents=_contents(parts), config=_config(model, instructions, schema, max_tokens))
    except AIError:
        raise
    except Exception as error:  # google.genai.errors.*, httpx2 timeouts, etc.
        raise AIError(kind_for_error(error)) from None
    usage = _usage(response, model)
    try:
        return _parse(response), usage
    except AIError as error:
        error.usage = usage  # tokens were still used
        raise
