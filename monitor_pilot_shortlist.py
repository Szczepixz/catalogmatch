"""Measure the unchanged M2 shortlist against the frozen synthetic M2.1B review."""

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

from deterministic_baseline import project
from monitor_batch import build_packet, PRODUCT_FIELDS
from monitor_pilot_freeze import verify
from title_identifier_baseline import field_conflict, title_codes


FREEZE = "3f1b6a10fedae4b004d2d677c52ace705606d22dc96caab214e8b3db909f4ebc"


def _rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, strict=True))


def _products(path, key):
    return {r[key]: {field: r[name] for name, field in PRODUCT_FIELDS.items()}
            for r in _rows(path)}


def _snapshot(packet, offers, catalog):
    """Validate the actual alias mappings against the ordered input records."""
    if packet["query_order"] != list(offers) or packet["cases"].keys() != offers.keys():
        raise ValueError("Offer membership or order mismatch")
    aliases = {f"R{i}": cid for i, cid in enumerate(catalog, 1)}
    references = {alias: catalog[cid] for alias, cid in aliases.items()}
    predictions = []
    for oid, offer in offers.items():
        case = packet["cases"][oid]
        if (case["offer"] != offer or list(case["catalog_ids"].items()) != list(aliases.items())
                or case["catalog"] != references):
            raise ValueError(f"Packet evidence or catalog mismatch for {oid}")
        suggestions = case["suggestions"]
        if (not isinstance(suggestions, list) or len(suggestions) > 3
                or any(not isinstance(s, str) or s not in aliases for s in suggestions)
                or len(set(suggestions)) != len(suggestions)):
            raise ValueError(f"Invalid shortlist for {oid}")
        predictions.append({"offer_id": oid, "suggestions": [aliases[s] for s in suggestions]})
    return {"packet": packet["version"], "catalog_ids": list(catalog), "offers": predictions}


def _write(path, value):
    data = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(data)
    return hashlib.sha256(data).hexdigest()


def capture(inputs, evidence, output):
    verify(inputs, evidence, FREEZE)
    output.mkdir()
    offers_path, catalog_path = inputs / "offers.csv", inputs / "catalog.csv"
    packet = build_packet(offers_path, catalog_path)
    snapshot = _snapshot(packet, _products(offers_path, "offer_id"),
                         _products(catalog_path, "catalog_id"))
    digest = _write(output / "suggestions.json", snapshot)
    with (output / "suggestions.sha256").open("xb") as stream:
        stream.write(f"{digest}  suggestions.json\n".encode())
    return digest


def _diagnose(offer, references, suggestions):
    """Explain a saved list, checking the rule before attributing an empty result."""
    codes = title_codes(offer)
    shared = [cid for cid, ref in references.items() if codes and title_codes(ref) == codes]
    qualified = [cid for cid in shared if not field_conflict(offer, references[cid])]
    expected = qualified if len(qualified) <= 3 else []
    if len(suggestions) != len(expected) or set(suggestions) != set(expected):
        raise ValueError("Rule diagnostics disagree with saved suggestions")
    if suggestions:
        reason = None
    elif not codes:
        reason = "no_code"
    elif not shared:
        reason = "no_title_match"
    elif not qualified:
        reason = "identifier_conflict"
    else:
        reason = "overflow"
    return {"codes": sorted(codes), "title_matches": shared, "qualified": qualified,
            "empty_reason": reason}


def _audit(inputs, evidence, snapshot):
    offers = _products(inputs / "offers.csv", "offer_id")
    catalog = _products(inputs / "catalog.csv", "catalog_id")
    if (snapshot["catalog_ids"] != list(catalog)
            or [r["offer_id"] for r in snapshot["offers"]] != list(offers)):
        raise ValueError("Saved membership or order mismatch")
    references = {cid: project(record) for cid, record in catalog.items()}
    ledger = json.loads((inputs / "construction.json").read_bytes())
    sources = {r["offer_id"]: r for r in ledger["offers"]}
    key = {r["offer_id"]: r for r in _rows(evidence / "answer_key.csv")}
    pairs = {(r["offer_id"], r["catalog_id"]): r for r in _rows(evidence / "judgments.csv")}
    cases = []
    for row in snapshot["offers"]:
        oid, suggestions = row["offer_id"], row["suggestions"]
        details = _diagnose(project(offers[oid]), references, suggestions)
        target = key[oid]["catalog_id"]
        source = sources[oid]
        cases.append({
            "offer_id": oid, "supplier": source["supplier"], "scenario": source["scenario"],
            "group": key[oid]["group"], "target": target or None,
            "suggested_pairs": [pairs[oid, cid] for cid in suggestions],
            **details,
        })
    return cases


def _summary(cases):
    sizes = Counter(len(r["suggested_pairs"]) for r in cases)
    reasons = Counter(r["empty_reason"] for r in cases if r["empty_reason"])
    labels = Counter(p["label"] for r in cases for p in r["suggested_pairs"])
    supported = [r for r in cases if r["group"] == "supported"]
    missed = [r for r in supported
              if r["target"] not in {p["catalog_id"] for p in r["suggested_pairs"]}]
    empty_misses = sum(not r["suggested_pairs"] for r in missed)

    def fraction(n, d):
        return {"count": n, "total": d, "rate": n / d if d else None}

    def with_suggestions(group):
        rows = [r for r in cases if r["group"] == group]
        return fraction(sum(bool(r["suggested_pairs"]) for r in rows), len(rows))

    # D15 eligibility and review-only policy are fixed for the verified batch.
    return {
        "input": len(cases), "eligible": len(cases), "excluded": 0, "uncertain_eligibility": 0,
        "sizes_0_to_3": [sizes[i] for i in range(4)], "empty_reasons": dict(reasons),
        "hits": fraction(len(supported) - len(missed), len(supported)),
        "misses": fraction(len(missed), len(supported)),
        "empty_misses": empty_misses, "nonempty_misses": len(missed) - empty_misses,
        "pairs": labels.total(),
        "pair_labels": {label: fraction(labels[label], labels.total()) for label in
                        ("same_variant", "different_variant", "insufficient_evidence")},
        "absent_with_suggestions": with_suggestions("absent"),
        "insufficient_with_suggestions": with_suggestions("insufficient"),
        "review_required": fraction(len(cases), len(cases)),
        "automatic": fraction(0, len(cases)), "automatic_error": fraction(0, 0),
    }


def score(inputs, evidence, output, digest):
    data = (output / "suggestions.json").read_bytes()
    seal = (output / "suggestions.sha256").read_bytes()
    if hashlib.sha256(data).hexdigest() != digest or seal != f"{digest}  suggestions.json\n".encode():
        raise ValueError("Changed suggestion snapshot or seal")
    verify(inputs, evidence, FREEZE)
    cases = _audit(inputs, evidence, json.loads(data))
    report = {"overall": _summary(cases)}
    for field in ("supplier", "scenario"):
        report[field] = {name: _summary([r for r in cases if r[field] == name])
                         for name in sorted({r[field] for r in cases})}
    audit_hash = _write(output / "audit.json", cases)
    report_hash = _write(output / "metrics.json", report)
    return _write(output / "run.json", {
        "freeze.json": FREEZE, "suggestions.json": digest, "audit.json": audit_hash,
        "metrics.json": report_hash,
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("output", type=Path, help="New private run directory")
    args = parser.parse_args()
    try:
        paths = args.inputs, args.evidence, args.output
        digest = capture(*paths)
        print(f"{digest}  suggestions.json", flush=True)
        print(f"{score(*paths, digest)}  run.json")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Shortlist evaluation failed: {error}\n")


if __name__ == "__main__":
    main()
