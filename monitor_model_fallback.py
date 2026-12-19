"""Manual review with a whole-token fallback on an empty model lookup."""

from monitor_review_warnings import identifier_warnings, review_with_warnings
from monitor_shortlists import _model_name_code
from title_identifier_baseline import title_codes


def review_with_model_fallback(offer, catalog):
    """Run D, then try B only on an empty pre-limit lookup without title codes.

    Use the same projected records as D. The offer projection must have a
    single original model cell for B to search. Keep warnings for suppressed rows.
    """
    result = review_with_warnings(offer, catalog)
    if result["before_limit"] or title_codes(offer):
        return {**result, "fallback": False}

    models = offer["model"]
    tokens = {word.casefold() for word in models[0].split()} if len(models) == 1 else set()
    rows = []
    warnings = {}
    for row, reference in catalog.items():
        if _model_name_code(reference["title"]) in tokens:
            rows.append(row)
            conflicts = identifier_warnings(offer, reference)
            if conflicts:
                warnings[row] = conflicts

    return {
        "before_limit": rows,
        "rows": rows.copy() if len(rows) <= 3 else [],
        "warnings": warnings,
        "fallback": True,
    }
