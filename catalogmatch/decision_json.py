"""Strict JSON for operator submissions, embedded packets and stored decisions."""

from itertools import chain
import json
import math
from typing import Any, Never


_MAX_NESTING = 1000  # Count open arrays and objects, including the root.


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


def _check_unicode_and_nesting(value: object) -> None:
    """Check decoded keys and values independently of JSON escapes and caller stack depth."""
    stack = [iter((value,))]
    while stack:
        try:
            item = next(stack[-1])
        except StopIteration:
            stack.pop()
            continue
        if isinstance(item, str):
            item.encode("utf-8")
        elif isinstance(item, (list, dict)):
            if len(stack) > _MAX_NESTING:
                raise InvalidJSON("Invalid JSON input")
            stack.append(iter(item) if isinstance(item, list) else chain(item, item.values()))


def parse_json(payload: str | bytes) -> Any:
    """Decode JSON before validating its shape. Reject ambiguous or unencodable data."""
    try:
        value = json.loads(payload, object_pairs_hook=_unique_keys, parse_constant=_invalid_constant,
                           parse_float=_finite_float)
        _check_unicode_and_nesting(value)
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
