"""Paired retrieval diagnostic for documented model-field roles."""

from deterministic_baseline import TITLE, compare_identifier, identifier, project
from title_identifier_baseline import field_conflict, title_codes


def compare_model_conflict(title, manufacturer, model, catalog, *,
                           offer_is_product_number, commercial_model_rows):
    """Return ordered survivors and review lists for A and the role-aware variant.

    The caller supplies independently frozen field roles, never pair labels.
    Omit unknown reference roles from commercial_model_rows. A false or unknown
    offer role retains every conflict check.
    """
    commercial_model_rows = set(commercial_model_rows)
    if not commercial_model_rows.issubset(catalog):
        raise ValueError("Unknown worksheet row in commercial model evidence")
    query = project({TITLE: title, "manufacturer": manufacturer, "product model": model})
    codes = title_codes(query)
    value = identifier(query["model"])
    survivors = {"A": [], "role_aware": []}
    for row, (name, number) in catalog.items():
        ref = project({TITLE: name, "product model": number})
        if not codes:
            accept = compare_identifier(value, identifier(ref["model"])) == "equal"
        elif title_codes(ref) == codes:
            accept = not field_conflict(query, ref)
        else:
            continue

        if accept:
            survivors["A"].append(row)
            survivors["role_aware"].append(row)
        elif codes and offer_is_product_number is True and row in commercial_model_rows:
            # Only the model comparison is inapplicable. Keep the original record intact.
            if not field_conflict(query, {**ref, "model": []}):
                survivors["role_aware"].append(row)

    return {
        method: {"before_limit": rows, "rows": rows.copy() if len(rows) <= 3 else []}
        for method, rows in survivors.items()
    }
