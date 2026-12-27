"""Strict JSON for operator submissions, embedded packets and stored decisions."""

import json
import math
from typing import Any, Never


class InvalidJSON(ValueError):
    """A JSON error with a diagnostic safe to show to the operator."""


def _unique_keys(items: list[tuple[str, object]]) -> dict[str, object]:
    result = {}
    for key, value in items:
        if key in result:
            raise InvalidJSON("Duplicate JSON attribute")
        result[key] = value
    return result


def _invalid_constant(token: str) -> Never:
    raise InvalidJSON("Invalid JSON number")


def _finite_float(token: str) -> float:
    # A numeric literal such as 1e999 bypasses the JSON constant hook.
    value = float(token)
    if not math.isfinite(value):
        raise InvalidJSON("Invalid JSON number")
    return value


def _check_unicode(value: object) -> None:
    """JSON decoding can leave lone surrogates in both keys and values."""
    if isinstance(value, str):
        value.encode("utf-8")
    elif isinstance(value, list):
        for item in value:
            _check_unicode(item)
    elif isinstance(value, dict):
        for key, item in value.items():
            key.encode("utf-8")
            _check_unicode(item)


def parse_json(payload: str | bytes) -> Any:
    """Decode JSON before validating its shape. Reject ambiguous or unencodable data."""
    try:
        value = json.loads(payload, object_pairs_hook=_unique_keys, parse_constant=_invalid_constant,
                           parse_float=_finite_float)
        # Skip a second walk of the full ASCII form packet when no surrogate is possible.
        if not isinstance(payload, str) or not payload.isascii() or "\\ud" in payload or "\\uD" in payload:
            _check_unicode(value)
        return value
    except InvalidJSON:
        raise
    except (ValueError, TypeError, RecursionError):
        raise InvalidJSON("Invalid JSON input") from None


def serialize_decision(decision: dict[str, object]) -> str:
    """Return canonical v1 register text without reordering selections."""
    try:
        payload = json.dumps(decision, ensure_ascii=False, sort_keys=True, allow_nan=False)
        # SQLite binds TEXT as UTF-8. Fail here even for an in-memory decision.
        payload.encode("utf-8")
        return payload
    except (ValueError, TypeError, RecursionError):
        raise InvalidJSON("Invalid JSON decision") from None
