"""Return an unranked shortlist for manual review using the frozen title rule."""

from title_identifier_baseline import field_conflict, title_codes


def suggest_for_review(offer, catalog):
    codes = title_codes(offer)
    if not codes:
        return []
    matches = [
        label for label, reference in catalog.items()
        if title_codes(reference) == codes and not field_conflict(offer, reference)
    ]
    return matches if len(matches) <= 3 else []
