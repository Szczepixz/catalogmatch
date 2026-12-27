"""Assemble monitor review packets and project validated decisions in input order."""

import hashlib
from typing import Any, Literal, TypedDict

from deterministic_baseline import project
from title_review_shortlist import review_shortlist

from .csv_input import Table


class ResultRow(TypedDict):
    offer_id: str
    status: Literal["pending", "match", "unresolved"]
    catalog_ids: list[str]
    reason: str | None


class BatchResults(TypedDict):
    format: Literal["catalogmatch-results-v1"]
    packet: str
    results: list[ResultRow]


def assemble_packet(offers_table: Table, catalog_table: Table) -> dict[str, Any]:
    """Share one catalog and alias map across offers. Callers must treat them as read-only."""
    offers, offers_hash = offers_table
    references, catalog_hash = catalog_table
    fingerprint = hashlib.sha256(f"{offers_hash}:{catalog_hash}".encode("ascii")).hexdigest()
    catalog_ids = {f"R{i}": key for i, key in enumerate(references, start=1)}
    catalog = {alias: references[key] for alias, key in catalog_ids.items()}
    features = {alias: project(record) for alias, record in catalog.items()}
    cases = {
        key: {
            "offer": offer,
            "catalog": catalog,
            "catalog_ids": catalog_ids,
            **review_shortlist(project(offer), features),
        }
        for key, offer in offers.items()
    }
    # JavaScript enumerates integer-like object keys in numeric order.
    return {"version": "monitor-batch-v1-" + fingerprint, "query_order": list(cases), "cases": cases}


def project_results(packet: dict[str, Any], decisions: dict[str, dict[str, Any]]) -> BatchResults:
    """Project validated decisions in offer order, with selected IDs in catalog order."""
    results = []
    for query in packet["query_order"]:
        decision = decisions.get(query)
        row: ResultRow = {"offer_id": query, "status": "pending", "catalog_ids": [], "reason": None}
        if decision is not None:
            selected = set(decision["references"])
            ids = packet["cases"][query]["catalog_ids"]
            row["status"] = decision["action"]
            row["catalog_ids"] = [key for alias, key in ids.items() if alias in selected]
            row["reason"] = decision["reason"]
        results.append(row)
    return {"format": "catalogmatch-results-v1", "packet": packet["version"], "results": results}
