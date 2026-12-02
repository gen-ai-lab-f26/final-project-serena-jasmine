"""AI providers behind one small interface.

Each provider module exposes the same names:

    NAME, LABEL            short id ("gemini") and display name ("Google Gemini")
    KEY_ENV                environment variable holding its API key
    DEFAULT_MODEL          model used unless OPENCALL_MODEL is set
    PAID_PRICES            {model: (input $/1M tokens, output $/1M tokens)} at the
                           provider's published paid rate, for cost comparison
    DEFAULT_BILLING        "free" or "paid": how calls are normally billed
    REQUIRES_ADULT         True if the provider's terms require users to be 18+
    CONSENT                list of plain-English points shown before upload
    api_key()              the key, or "" if missing / still the placeholder
    generate_json(model, instructions, parts, schema_name, schema, max_tokens)
                           -> (parsed JSON, usage dict); raises AIError

`parts` is provider-neutral: {"type": "text", "text": ...} or
{"type": "image", "mime_type": ..., "b64": ...}. The app never picks a
provider by itself: AI_PROVIDER in .env decides, and there is no fallback.
"""
