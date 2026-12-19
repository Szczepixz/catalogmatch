"""Manual review with exact UPC membership after an empty pre-limit D lookup."""

from monitor_review_warnings import identifier_warnings, review_with_warnings


def usable_upc(value):
    """Return one trimmed GTIN-12 string or None, preserving leading zeros."""
    if not isinstance(value, str):
        return None
    code = value.strip()
    if len(code) != 12 or not code.isascii() or not code.isdigit() or code == "0" * 12:
        return None
    total = sum(int(digit) * (3 if i % 2 == 0 else 1) for i, digit in enumerate(code))
    return code if total % 10 == 0 else None


def review_with_upc_fallback(offer, catalog, offer_upc, catalog_upcs):
    """Use D projections and raw UPC cells keyed by the same catalog row IDs."""
    result = review_with_warnings(offer, catalog)
    if result["before_limit"]:
        return {**result, "fallback": False}

    code = usable_upc(offer_upc)
    rows = []
    warnings = {}
    if code is not None:
        for row, reference in catalog.items():
            cell = catalog_upcs.get(row)
            if isinstance(cell, str) and any(item.strip() == code for item in cell.split(";")):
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
