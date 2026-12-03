"""OpenAI provider (paid). Used only if AI_PROVIDER=openai is set in .env.

Responses API with strict JSON output (text.format json_schema),
store=False, low reasoning effort. Kept so the team can compare providers;
the app never falls back to it automatically.
"""

import json

from opencall.providers.base import AIError, key_from_env

NAME = "openai"
LABEL = "OpenAI"
KEY_ENV = "OPENAI_API_KEY"
DEFAULT_MODEL = "gpt-6-luna"
DEFAULT_BILLING = "paid"
REQUIRES_ADULT = False
TIMEOUT_SECONDS = 60
# Standard-tier prices per 1M tokens (input, output), from OpenAI's pricing
# page, checked 2026-11-30. Reasoning tokens are billed as output tokens.
PAID_PRICES = {"gpt-6-luna": (0.10, 0.50)}
PLACEHOLDERS = {"", "sk-replace-with-your-key"}

CONSENT = [
    "Your images and statement are sent to OpenAI and analysed by its model {model}. OpenAI says it doesn't train on data sent through its API, but may keep requests for up to 30 days to monitor for abuse.",
    "OpenCall doesn't save your images. They're checked, resized and stripped of hidden location and camera data, sent once, then discarded.",
    "The description is a draft, not a judgement of your work. It can be wrong, and you can change all of it.",
]


def api_key():
    return key_from_env(KEY_ENV, PLACEHOLDERS)


def make_client(key):
    """Build the OpenAI client. Tests replace this with a fake."""
    import openai
    return openai.OpenAI(api_key=key, timeout=TIMEOUT_SECONDS, max_retries=1)


def kind_for_error(error):
    import openai
    if isinstance(error, openai.APITimeoutError):
        return "timeout"
    if isinstance(error, openai.APIConnectionError):
        return "network"
    if isinstance(error, openai.APIStatusError):
        status = error.status_code
        if status == 401:
            return "auth"
        if status == 429:
            # OpenAI uses 429 both for "slow down" and for "out of credit".
            return "credits" if getattr(error, "code", None) == "insufficient_quota" else "rate_limit"
        if status == 403:
            return "blocked"
        if status == 413:
            return "too_large"
        if status == 400 and getattr(error, "code", None) in ("content_policy_violation", "content_filter"):
            return "blocked"
        if status in (408, 504):
            return "timeout"
        if status >= 500:
            return "unavailable"
    return "error"


def _input(parts):
    out = []
    for p in parts:
        if p["type"] == "text":
            out.append({"type": "input_text", "text": p["text"]})
        elif p["type"] == "image":
            out.append({"type": "input_image", "detail": "auto",
                        "image_url": f"data:{p['mime_type']};base64,{p['b64']}"})
    return out


def _parse(response):
    if getattr(response, "error", None):
        raise AIError("error")
    status = getattr(response, "status", None)
    if status == "incomplete":
        reason = getattr(getattr(response, "incomplete_details", None), "reason", None)
        raise AIError("blocked" if reason == "content_filter" else "invalid_response")
    if status not in (None, "completed"):
        raise AIError("error")
    texts = []
    for item in getattr(response, "output", None) or []:
        if getattr(item, "type", None) != "message":
            continue
        for part in getattr(item, "content", None) or []:
            kind = getattr(part, "type", None)
            if kind == "refusal":
                raise AIError("blocked")
            if kind == "output_text":
                texts.append(getattr(part, "text", "") or "")
    text = "".join(texts).strip()
    if not text:
        raise AIError("invalid_response")
    try:
        return json.loads(text)
    except ValueError:
        raise AIError("invalid_response") from None


def generate_json(model, instructions, parts, schema_name, schema, max_tokens):
    import openai
    try:
        response = make_client(api_key()).responses.create(
            model=model,
            instructions=instructions,
            input=[{"role": "user", "content": _input(parts)}],
            text={"format": {"type": "json_schema", "name": schema_name, "strict": True, "schema": schema}},
            reasoning={"effort": "low"},
            max_output_tokens=max_tokens,
            store=False,
        )
    except openai.OpenAIError as error:
        raise AIError(kind_for_error(error)) from None
    u = getattr(response, "usage", None)
    usage = {"model": getattr(response, "model", None) or model,
             "input_tokens": getattr(u, "input_tokens", None),
             "output_tokens": getattr(u, "output_tokens", None),
             "thought_tokens": 0}  # included in output_tokens by OpenAI
    try:
        return _parse(response), usage
    except AIError as error:
        error.usage = usage
        raise
