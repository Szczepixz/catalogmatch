"""Frozen manual-review experiment for ordered EPA monitor records."""

import re

from deterministic_baseline import TITLE, compare_identifier, identifier, project
from title_identifier_baseline import RESOLUTION, TOKEN, title_codes
from title_review_shortlist import suggest_for_review


def _limited(rows):
    return rows if 1 <= len(rows) <= 3 else []


def _model_name_code(name):
    code = name.strip().casefold() if isinstance(name, str) else ""
    if (TOKEN.fullmatch(code) and re.search(r"[a-z].*\d", code)
            and sum(c.isdigit() for c in code) >= 2 and not RESOLUTION.fullmatch(code)):
        return code
    return None


def compare_shortlists(title, manufacturer, model, catalog):
    """Compare A, B and their union on one offer and an ordered row -> (name, number) map."""
    query = project({TITLE: title, "manufacturer": manufacturer, "product model": model})
    references = {
        row: project({TITLE: name, "product model": number})
        for row, (name, number) in catalog.items()
    }

    # A only falls back when the title has no code, even if a title search fails.
    if title_codes(query):
        a = suggest_for_review(query, references)
    else:
        value = identifier(query["model"])
        a = _limited([
            row for row, ref in references.items()
            if compare_identifier(value, identifier(ref["model"])) == "equal"
        ])

    # B uses the original model cell, including punctuation within whitespace tokens.
    tokens = {word.casefold() for word in model.split()} if isinstance(model, str) else set()
    b = _limited([
        row for row, (name, _) in catalog.items() if _model_name_code(name) in tokens
    ])

    selected = set(a) | set(b)
    union = [row for row in catalog if row in selected]
    return {"A": a, "B": b, "union": union, "C": _limited(union)}
