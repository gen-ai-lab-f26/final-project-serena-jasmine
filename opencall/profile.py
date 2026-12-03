"""The artist profile: what OpenCall knows about an artist's work.

A profile is either written by the artist ("manual") or drafted by an AI
model from their images ("ai"). Either way the artist can edit every field,
and nothing uses it for matching until they approve it.

Direct visual observations are kept separate from interpretations (themes,
interests) so the artist can see which is which.
"""

from opencall.filters import DISCIPLINES

LIST_FIELDS = {
    # field: (max items, max characters per item)
    "observations": (12, 300),
    "themes": (8, 200),
    "interests": (8, 200),
    "uncertainties": (8, 300),
}
MAX_STATEMENT = 2000

# What an artist can say matters to them (preferences form). Fit explanations
# may refer only to the goals the artist actually chose (see matching.py).
GOALS = {
    "artistic_alignment": "Work that fits my artistic interests",
    "exposure": "Professional exposure",
    "community": "Creative community",
    "funding": "Funding for my work",
    "first_steps": "A low-pressure first opportunity",
    "recognition": "Recognition or awards",
}

# JSON schema the AI must follow when drafting a profile (OpenAI
# structured outputs). Every field is required so a partial answer fails.
AI_PROFILE_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["observations", "themes", "interests", "suggested_disciplines", "uncertainties"],
    "properties": {
        "observations": {
            "type": "array", "items": {"type": "string"},
            "description": "Directly visible facts: medium cues, materials, colour, composition, scale cues, subject matter. No interpretation.",
        },
        "themes": {
            "type": "array", "items": {"type": "string"},
            "description": "Possible themes, each worded tentatively as an interpretation.",
        },
        "interests": {
            "type": "array", "items": {"type": "string"},
            "description": "Possible artistic interests or directions suggested by the work, worded tentatively.",
        },
        "suggested_disciplines": {
            "type": "array", "items": {"type": "string", "enum": sorted(DISCIPLINES)},
        },
        "uncertainties": {
            "type": "array", "items": {"type": "string"},
            "description": "What cannot be told from the images (for example scale, true medium, colour accuracy).",
        },
    },
}


def empty_profile(source="manual", statement="", disciplines=None, model=None):
    return {
        "source": source,
        "model": model,
        "statement": statement,
        "disciplines": clean_disciplines(disciplines or []),
        "observations": [], "themes": [], "interests": [], "uncertainties": [],
        "approved": False,
    }


def clean_disciplines(values):
    return [d for d in dict.fromkeys(values) if d in DISCIPLINES]


def clean_list(values, field):
    max_items, max_chars = LIST_FIELDS[field]
    out = []
    for value in values:
        if not isinstance(value, str):
            continue
        text = " ".join(value.split())[:max_chars]
        if text and text not in out:
            out.append(text)
    return out[:max_items]


def profile_from_ai(data, statement, disciplines, model):
    """Build a draft profile from a parsed AI answer. Raises ValueError if
    the answer doesn't have the required shape."""
    if not isinstance(data, dict):
        raise ValueError("answer is not an object")
    for field in ("observations", "themes", "interests", "suggested_disciplines", "uncertainties"):
        if not isinstance(data.get(field), list):
            raise ValueError(f"'{field}' missing or not a list")
    profile = empty_profile("ai", statement, disciplines, model)
    for field in LIST_FIELDS:
        profile[field] = clean_list(data[field], field)
    if not profile["observations"]:
        raise ValueError("no observations returned")
    # The artist's own choice of media wins; AI suggestions only fill a blank.
    if not profile["disciplines"]:
        profile["disciplines"] = clean_disciplines(data["suggested_disciplines"])
    return profile


def update_from_form(profile, form):
    """Apply the edit form. One list item per line. Editing un-approves."""
    updated = dict(profile)
    updated["statement"] = (form.get("statement") or "").strip()[:MAX_STATEMENT]
    updated["disciplines"] = clean_disciplines(form.getlist("disciplines"))
    for field in LIST_FIELDS:
        updated[field] = clean_list((form.get(field) or "").splitlines(), field)
    updated["approved"] = False
    return updated


def has_content(profile):
    return bool(profile["statement"] or any(profile[f] for f in LIST_FIELDS) or profile["disciplines"])


def profile_text_fields(profile):
    """Every piece of approved profile text, for evidence checks."""
    parts = [profile["statement"]] + [item for f in LIST_FIELDS for item in profile[f]]
    return [p for p in parts if p]
