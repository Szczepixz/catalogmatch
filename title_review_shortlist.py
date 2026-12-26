"""Return an unranked shortlist for manual review using the frozen title rule."""

from title_identifier_baseline import conflicting_fields, title_codes


LIMIT = 3


def review_shortlist(offer, catalog):
    """Collect the list and its display context in one pass, preserving catalog order."""
    codes = title_codes(offer)
    title_match_count = 0
    qualified = []
    conflicts = set()
    if codes:
        for alias, reference in catalog.items():
            if title_codes(reference) != codes:
                continue
            title_match_count += 1
            fields = list(conflicting_fields(offer, reference))
            if fields:
                conflicts.update(fields)
            else:
                qualified.append(alias)

    if not codes:
        reason = "no_code"
    elif not title_match_count:
        reason = "no_title_match"
    elif not qualified:
        reason = "identifier_conflict"
    elif len(qualified) > LIMIT:
        reason = "overflow"
    else:
        reason = None

    return {
        "suggestions": qualified if reason is None else [],
        "shortlist_context": {
            "empty_reason": reason, "limit": LIMIT, "title_match_count": title_match_count,
            "qualified": qualified, "conflict_fields": sorted(conflicts),
        },
    }


def suggest_for_review(offer, catalog):
    return review_shortlist(offer, catalog)["suggestions"]
