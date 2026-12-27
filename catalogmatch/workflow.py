"""Prepare a monitor batch, record decisions and return revalidated results."""

from pathlib import Path
from typing import TYPE_CHECKING, Any

from .decision_json import parse_json, serialize_decision
from .register import DecisionConflict, InvalidStoredDecision, WriteResult, read_rows, store_decision
from .review import validate

# The file importer starts a process per decision and never prepares a batch.
if TYPE_CHECKING:
    from .batch import BatchResults

__all__ = [
    "DecisionConflict", "InvalidStoredDecision", "WriteResult",
    "build_results", "prepare_batch", "read_decisions", "record_decision",
]


def prepare_batch(offers_bytes: bytes, catalog_bytes: bytes) -> dict[str, Any]:
    """Build a reusable read-only packet from the two original CSV byte sequences."""
    from .batch import assemble_packet
    from .csv_input import read_table

    offers = read_table(offers_bytes, "offers", "offer_id")
    catalog = read_table(catalog_bytes, "catalog", "catalog_id")
    return assemble_packet(offers, catalog)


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


def build_results(packet: dict[str, Any], database: str | Path) -> "BatchResults":
    """Require a nonempty batch of decisions and revalidate every row before export."""
    from .batch import project_results

    decisions = read_decisions(packet, database)
    if not decisions:
        raise ValueError("No imported decisions for these CSV files")
    return project_results(packet, decisions)
