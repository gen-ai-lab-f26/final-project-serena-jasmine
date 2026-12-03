"""Shared pieces for AI providers: the error type and its plain-English messages."""

import os

MESSAGES = {
    "not_configured": "AI analysis isn't set up on this computer (no API key), so you can write your profile yourself instead.",
    "auth": "The AI service didn't accept the API key. Check the key in the .env file.",
    "not_free": "This API key can't use the free tier (the project may need verification or a billing change). OpenCall won't switch to a paid service by itself.",
    "credits": "The AI account has no credit left or has reached its budget limit.",
    "quota": "Today's free AI limit has been reached. It resets at midnight Pacific time; meanwhile you can write your profile yourself.",
    "rate_limit": "The AI service's limit for this minute has been reached. Wait a minute and try again.",
    "daily_cap": "OpenCall's AI allowance for today has been used up. It resets at midnight Pacific time; meanwhile you can write your profile yourself, and all rule-based results still work.",
    "session_cap": "You've reached the number of AI requests available per visit in this beta. You can still edit your profile by hand, and all rule-based results still work.",
    "blocked": "The AI service declined this request, so nothing was generated.",
    "model": "The AI model named in the settings isn't available. Check OPENCALL_MODEL in the .env file.",
    "timeout": "The AI service took too long to respond. Please try again.",
    "too_large": "The images were too large for the AI service. Try fewer or smaller images.",
    "unavailable": "The AI service is temporarily unavailable. Please try again later.",
    "network": "OpenCall couldn't reach the AI service. Check the internet connection.",
    "invalid_response": "The AI's answer couldn't be read reliably, so it wasn't used.",
    "error": "Something went wrong with the AI service, so nothing was generated.",
}


class AIError(Exception):
    def __init__(self, kind, detail=""):
        super().__init__(f"{kind}: {detail}" if detail else kind)
        self.kind = kind
        self.user_message = MESSAGES.get(kind, MESSAGES["error"])


def key_from_env(name, placeholders):
    key = os.environ.get(name, "").strip()
    return "" if key in placeholders else key
