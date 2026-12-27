"""Compare product attributes and validate operator decisions in memory."""

import re
from typing import TypeGuard


type Record = dict[str, object]
type Attribute = dict[str, str | None]


def attribute(record: Record, field: str) -> Attribute:
    """Keep raw text, using a single title time only when response time is unavailable."""
    raw = record.get(field)
    if isinstance(raw, str) and raw.strip() and raw.strip() != "Item type:":
        return {"field": field, "value": raw}
    if field == "response time":
        title = record.get("<page title>", "")
        if not isinstance(title, str):
            raise ValueError("Invalid product title")
        times = re.findall(r"\b(\d+(?:[.,]\d+)?)\s*ms\b", title, re.I)
        if len(times) == 1:
            return {"field": "<page title>", "value": times[0] + " ms"}
    return {"field": None, "value": None}


def comparison(offer: Record, reference: Record) -> dict[str, dict[str, Attribute]]:
    """Build the v1 snapshot shared by form rendering and decision checks."""
    return {
        field: {"offer": attribute(offer, field), "reference": attribute(reference, field)}
        for field in ("response time", "condition")
    }


def _object(value: object, message: str) -> Record:
    if not isinstance(value, dict):
        raise ValueError(message)
    return value


def _strings(value: object) -> TypeGuard[list[str]]:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def _check_fields(fields: object, record: Record, required: bool) -> None:
    if not _strings(fields) or (required and not fields):
        raise ValueError("Invalid evidence fields")
    for field in fields:
        if field not in record:
            raise ValueError("Invalid evidence fields")
        value = record[field]
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Blank or invalid evidence value")


def validate(decision: object, packet: object) -> None:
    """Check a decoded v1 submission against the supplied packet without modifying either.

    Snapshots and match flags are optional. A selected pair (or the inspected
    unresolved pair) needs citations on both sides. Other drafts may be empty.
    """
    data = _object(decision, "Invalid decision")
    batch = _object(packet, "Invalid operator packet")
    if data.get("format") != "catalogmatch-decision-v1":
        raise ValueError("Unsupported decision format")
    version = batch.get("version")
    if not isinstance(version, str) or data.get("packet") != version:
        raise ValueError("Packet mismatch")
    cases = _object(batch.get("cases"), "Invalid operator packet")
    query = data.get("query")
    if not isinstance(query, str) or query not in cases:
        raise ValueError("Unknown offer in operator packet")
    case = _object(cases[query], "Invalid operator case")
    offer = _object(case.get("offer"), "Invalid offer")
    catalog = _object(case.get("catalog"), "Invalid catalog")
    if "catalog_ids" in case or "catalog_ids" in data:
        ids = _object(case.get("catalog_ids"), "Catalog ID mismatch")
        if not all(isinstance(v, str) for v in ids.values()) or data.get("catalog_ids") != ids:
            raise ValueError("Catalog ID mismatch")

    refs = data.get("references")
    if not _strings(refs):
        raise ValueError("Invalid selected references")
    selected = set(refs)
    if len(selected) != len(refs) or not selected <= catalog.keys():
        raise ValueError("Invalid selected references")
    if data.get("action") != ("match" if refs else "unresolved"):
        raise ValueError("Inconsistent action")
    inspected, reason = data.get("inspected"), data.get("reason")
    if (not isinstance(inspected, str) or inspected not in catalog
            or not isinstance(reason, str) or not reason.strip()):
        raise ValueError("Missing inspected reference or rationale")

    evidence = _object(data.get("evidence"), "Missing decision evidence")
    required = selected or {inspected}
    if not required <= evidence.keys():
        raise ValueError("Missing decision evidence")
    for alias, item in evidence.items():
        entry = _object(item, "Invalid evidence entry")
        reference = _object(catalog.get(alias), "Invalid evidence reference")
        if "match" in entry and entry["match"] is not (alias in selected):
            raise ValueError("Inconsistent evidence selection")
        _check_fields(entry.get("left"), offer, alias in required)
        _check_fields(entry.get("right"), reference, alias in required)

    if "comparisons" in data:
        expected = {
            alias: comparison(offer, _object(catalog[alias], "Invalid catalog reference"))
            for alias in selected | {inspected}
        }
        if data["comparisons"] != expected:
            raise ValueError("Comparison differs from packet")
