"""Review-only monitor retrieval with structured disagreements exposed to the caller."""

from deterministic_baseline import IDENTIFIER_FIELDS, compare_identifier, identifier
from title_identifier_baseline import title_codes


def identifier_warnings(offer, reference):
    """Report only comparable disagreements, retaining the projected source strings."""
    warnings = {}
    for field in IDENTIFIER_FIELDS:
        left = identifier(offer[field])
        right = identifier(reference[field])
        if compare_identifier(left, right) == "disagreement":
            warnings[field] = {
                "offer": offer[field].copy(),
                "reference": reference[field].copy(),
                "normalized_offer": left[1],
                "normalized_reference": right[1],
            }
    return warnings


def review_with_warnings(offer, catalog):
    """Method D on a projected offer and an ordered row -> projection mapping.

    Warnings cover all title candidates, including rows suppressed by the cap.
    No variant judgment or acceptance decision is made here.
    """
    codes = title_codes(offer)
    if codes:
        rows = [row for row, ref in catalog.items() if title_codes(ref) == codes]
    else:
        model = identifier(offer["model"])
        rows = [
            row for row, ref in catalog.items()
            if compare_identifier(model, identifier(ref["model"])) == "equal"
        ]

    warnings = {}
    if codes:
        for row in rows:
            conflicts = identifier_warnings(offer, catalog[row])
            if conflicts:
                warnings[row] = conflicts
    return {
        "before_limit": rows,
        "rows": rows.copy() if len(rows) <= 3 else [],
        "warnings": warnings,
    }
