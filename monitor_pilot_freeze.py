"""Reproduce and verify the M2.1B synthetic development key. No predictions."""

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import re

import monitor_pilot


ROOT = Path(__file__).resolve().parent
INPUTS = {
    "catalog.csv": "0196e1ee63e444602f774a74f7ce6833699227fe19b8b8de4b06c0fdd00cad45",
    "offers.csv": "2b4e12f28233b3a4dd62850f697d6f272fec76e03a5034443cb80fee42ba2058",
    "construction.json": "797907439ddf2704e53553bcd9aa9359bf0df114f8a5361a2907bd751f62a8d2",
    "manifest.json": "ab8bfbfc8c071abd80e42008953b33c3ba1bb949d4ccb96cdc2f4161c2f993f6",
}
# Recorded before opening the construction ledger. Replay cannot revise these judgments.
FIRST_PASS = {
    "pairs.csv": "bbc3604ba5e19ea88cf8e50484a8b82658b26f7c0f48ffe297975968260a6ea7",
    "outcomes.csv": "03d010fd134b79d4fb82023760e398ac6b4c8ec6bc4ae7260818c91000bb6f9f",
    "protocol.txt": "9e9c27c38422f0ce99ca354e7703d500fa6a1d4d8426843b5ee401215808e856",
}
LABELS = {
    "agree": "same_variant",
    "model": "different_variant", "condition": "different_variant",
    "package": "different_variant", "other_family": "different_variant",
    "suffix_unknown": "insufficient_evidence", "condition_unknown": "insufficient_evidence",
    "package_unknown": "insufficient_evidence", "refresh_conflict": "insufficient_evidence",
}


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _check(name, data, expected):
    if _digest(data) != expected:
        raise ValueError(f"SHA-256 mismatch for {name}")
    return data


def _csv(header, rows):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def _read_table(raw, key, size):
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""), strict=True))
    by_id = {row.pop(key): row for row in rows}
    if len(rows) != size or len(by_id) != size:
        raise ValueError(f"Incomplete or duplicate {key}")
    return by_id


def _reason(model, condition, package, refresh, ref):
    """Encode the reviewed distinctions only for the two pinned CSVs."""
    specs, contents = ref["description"].splitlines()
    if model != ref["model"]:
        return "suffix_unknown" if ref["model"].startswith(model + "-") else "model"
    if not condition:
        return "condition_unknown"
    if condition != ref["condition"]:
        return "condition"
    if package in {"Package unspecified", "Qty and extras TBD", "Accessory options on request"}:
        return "package_unknown"
    if package != contents:
        return "package"
    if refresh and refresh.replace(" ", "") != specs.split(", ")[1].replace(" ", ""):
        return "refresh_conflict"
    return "agree"


def _replay(offers, catalog):
    conditions = {row["condition"] for row in catalog.values()}
    pairs, outcomes, expanded = [], [], []
    for oid, offer in offers.items():
        title = offer["title"]
        lines = offer["description"].splitlines()
        brand = offer["manufacturer"] or title.split()[0]
        model = (offer["model"] or lines[0].split()[1]).upper()
        condition = offer["condition"] or next((x for x in lines if x in conditions), "")
        contents = lines[-2] if lines[-1].startswith("Resp.") else lines[-1]
        package = contents.removeprefix("Contents: ")
        rate = re.search(r"\d+ *Hz", title + "\n" + offer["description"])
        refresh = rate[0] if rate else ""
        siblings, same, uncertain = [], [], []
        for cid, ref in catalog.items():
            if brand != ref["manufacturer"] or model[2:5] != ref["model"][2:5]:
                reason = "other_family"
            else:
                reason = _reason(model, condition, package, refresh, ref)
                siblings.append(f"{cid}:{reason}")
            label = LABELS[reason]
            expanded.append((oid, cid, label, reason))
            if label == "same_variant":
                same.append(cid)
            elif label == "insufficient_evidence":
                uncertain.append(cid)
        if len(siblings) != 4 or len(same) > 1 or (same and uncertain):
            raise ValueError(f"Invalid evidence partition for {oid}")
        pairs.append((oid, brand, model, condition, package, refresh,
                      *sorted(siblings), "other_family"))
        finding = "insufficient" if uncertain else "all_different"
        if same:
            finding = "supported"
        outcomes.append((oid, finding, " ".join(same), " ".join(sorted(uncertain))))
    files = {
        "pairs.csv": _csv("offer_id manufacturer model condition package refresh "
                          "sibling_1 sibling_2 sibling_3 sibling_4 remaining_196", pairs),
        "outcomes.csv": _csv("offer_id finding same_variant insufficient_evidence", outcomes),
        "protocol.txt": _source("docs/data/monitor-pilot-review-v1.txt"),
    }
    for name, digest in FIRST_PASS.items():
        _check(name, files[name], digest)
    files["judgments.csv"] = _csv("offer_id catalog_id label reason", expanded)
    return files, outcomes


def _reconcile(offers, catalog, outcomes, ledger):
    # Construction validation checks all 220 identities for aliases and the 33 quotas.
    monitor_pilot.validate(ledger)
    inventory = ledger["inventory"]
    retained = {v["catalog_id"]: v["product"] for v in inventory.values() if v["catalog_id"]}
    sources = {o["offer_id"]: o for o in ledger["offers"]}
    if (retained != catalog or ledger["catalog_order"] != list(catalog)
            or list(sources) != list(offers) or [row[0] for row in outcomes] != list(offers)):
        raise ValueError("Membership or order mismatch")
    key, cells = [], Counter()
    for oid, finding, target, uncertain in outcomes:
        source = sources[oid]
        cid = inventory[source["source"]]["catalog_id"]
        scenario = source["scenario"]
        group = "absent" if finding == "all_different" else finding
        if scenario.startswith("removed_"):
            valid = group == "absent" and cid is None and not target and not uncertain
        elif scenario in {"truncated", "conflict", "missing_condition", "unclear_package"}:
            valid = group == "insufficient" and not target and cid in uncertain.split()
        else:
            valid = group == "supported" and target == cid and not uncertain
        if not valid or offers[oid] != source["product"]:
            raise ValueError(f"Construction disagrees with visible review for {oid}")
        key.append((oid, group, "match" if target else "unresolved", target))
        cells[scenario, group, source["supplier"]] += 1
    matrix = [(scenario, group, *(cells[scenario, group, supplier] for supplier in "ABC"))
              for scenario, group in sorted({(s, g) for s, g, _ in cells})]
    return {
        "answer_key.csv": _csv("offer_id group action catalog_id", key),
        "matrix.csv": _csv("scenario group A B C", matrix),
    }


def _source(name):
    return (ROOT / name).read_bytes().replace(b"\r\n", b"\n")


def _artifacts(inputs):
    def read(name):
        return _check(name, (inputs / name).read_bytes(), INPUTS[name])

    offers = _read_table(read("offers.csv"), "offer_id", 100)
    catalog = _read_table(read("catalog.csv"), "catalog_id", 200)
    files, outcomes = _replay(offers, catalog)
    read("manifest.json")
    files.update(_reconcile(offers, catalog, outcomes, json.loads(read("construction.json"))))
    sources = ("monitor_pilot.py", "monitor_pilot_freeze.py", "docs/EVALUATION.md")
    manifest = {
        "version": "monitor-pilot-freeze-v1", "recipe": monitor_pilot.RECIPE,
        "inputs": INPUTS, "sources_lf": {name: _digest(_source(name)) for name in sources},
        "artifacts": {name: _digest(data) for name, data in files.items()},
    }
    files["freeze.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    return files


def freeze(inputs, output):
    files = _artifacts(inputs)
    output.mkdir()
    for name, data in files.items():
        with (output / name).open("xb") as stream:
            stream.write(data)
    return _digest(files["freeze.json"])


def verify(inputs, output, digest):
    files = _artifacts(inputs)
    _check("freeze.json", files["freeze.json"], digest)
    if {p.name for p in output.iterdir()} != files.keys():
        raise ValueError("Unexpected freeze membership")
    for name, data in files.items():
        if (output / name).read_bytes() != data:
            raise ValueError(f"Changed frozen artifact: {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("freeze", "verify"):
        sub = commands.add_parser(command)
        sub.add_argument("inputs", type=Path)
        sub.add_argument("output", type=Path)
        if command == "verify":
            sub.add_argument("digest", help="Published SHA-256 of freeze.json")
    args = parser.parse_args()
    try:
        if args.command == "freeze":
            print(freeze(args.inputs, args.output))
        else:
            verify(args.inputs, args.output, args.digest)
            print("Verified M2.1B evidence and answer key.")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Pilot {args.command} failed: {error}\n")


if __name__ == "__main__":
    main()
