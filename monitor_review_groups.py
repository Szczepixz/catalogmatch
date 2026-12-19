"""Group frozen method D candidates for manual review only."""

from deterministic_baseline import identifier


def group_for_review(result, catalog):
    """Apply the three-item limit to groups, retaining per-row evidence.

    Pass the result of review_with_warnings and the same projected catalog.
    Row keys locate original certifications. Group membership implies no identity.
    """
    groups = []
    by_fields = {}
    for row in result["before_limit"]:
        reference = catalog[row]
        _, name = identifier([reference["title"] or ""])
        _, number = identifier(reference["model"])
        member = {
            "row": row,
            "reference": reference,
            "warnings": result["warnings"].get(row, {}),
        }
        if name is None or number is None:
            groups.append([member])
            continue

        key = (name, number)
        if key not in by_fields:
            by_fields[key] = []
            groups.append(by_fields[key])
        by_fields[key].append(member)

    return {
        "before_limit": groups,
        "groups": groups if len(groups) <= 3 else [],
    }
