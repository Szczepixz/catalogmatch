"""Record and revalidate decisions against a caller-owned review packet."""

from pathlib import Path
from typing import Any

from .decision_json import parse_json, serialize_decision
from .register import DecisionConflict, InvalidStoredDecision, WriteResult, read_rows, store_decision
from .review import validate

__all__ = ["DecisionConflict", "InvalidStoredDecision", "WriteResult", "read_decisions", "record_decision"]


def record_decision(packet: dict[str, Any], decision_bytes: bytes, database: str | Path) -> WriteResult:
    """Validate once against the read-only packet before opening the register.

    Identical retries return UNCHANGED. A different payload raises DecisionConflict.
    The caller controls the packet's provenance. Its version alone cannot establish trust.
    """
    decision = parse_json(decision_bytes)
    validate(decision, packet)
    payload = serialize_decision(decision)
    return store_decision(database, packet["version"], decision["query"], payload)


def read_decisions(packet: dict[str, Any], database: str | Path) -> dict[str, dict[str, Any]]:
    """Revalidate every stored row for this packet, returning decisions by offer ID."""
    decisions = {}
    for query, payload in read_rows(database, packet["version"]):
        if query not in packet["cases"] or query in decisions:
            raise InvalidStoredDecision("Unknown or duplicate offer in the register")
        try:
            decision = parse_json(payload)
            validate(decision, packet)
            if decision["query"] != query:
                raise ValueError("Decision key mismatch")
        except ValueError:
            raise InvalidStoredDecision("Stored decision is invalid for this batch") from None
        decisions[query] = decision
    return decisions
