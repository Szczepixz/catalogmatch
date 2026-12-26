"""Verify the read-only M2.2C browser observations against the sealed M2.1C pilot."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess

from monitor_pilot_freeze import verify
from monitor_pilot_rehearsal import RUN, check_packet, cli, digest, products, read, require
from monitor_pilot_shortlist import FREEZE


# Visible English row headings and the original source keys, in display order.
FIELDS = (
    ("Title\n<page title>", "<page title>"), ("Description", "description"),
    ("Product Condition\ncondition", "condition"), ("Response Time", "response time"),
    ("Manufacturer", "manufacturer"), ("Model\nmodel name", "model name"),
    ("Part Number\nmanufacturer part number", "manufacturer part number"),
)
GUIDANCE = ("Check the title and description for refresh rate (Hz). Review response time (ms) "
            "separately. Inspecting a reference does not mark it as a match.")


def explanation(case):
    reason = case["empty_reason"]
    count = len(case["qualified"])
    if reason == "identifier_conflict":
        # All vetoes in this frozen batch are part-number formatting differences.
        excluded = len(case["title_matches"]) - count
        noun = "reference" if excluded == 1 else "references"
        return (f"No suggestions. Identifier differences (part number) excluded {excluded} {noun}.\n"
                "Check spelling, spaces and hyphens in the source fields.")
    if reason == "overflow":
        return (f"No suggestions. {count} references qualify, but the limit is 3.\n"
                "Compare product condition, quantity and package contents. "
                "You can also browse the full catalog.")
    if reason == "no_code":
        return ("No suggestions. No model code was detected in the offer title.\n"
                "Check the model, part number and description, then browse the full catalog.")
    if reason == "no_title_match":
        return ("No suggestions. No catalog title has the same set of model codes.\n"
                "Check the full model code and regional suffix. The product may still be in the catalog.")
    noun = "suggestion" if count == 1 else "suggestions"
    return (f"{count} {noun} to review.\n"
            "Check the specifications, product condition and package contents before deciding.")


def differences(observed, case, offer, catalog, aliases):
    """Return all failing checks for one offer, keeping the raw capture for diagnosis."""
    failures = []
    oid = case["offer_id"]
    suggested = [p["catalog_id"] for p in case["suggested_pairs"]]
    order = suggested + [cid for cid in catalog if cid not in suggested]
    options = []
    for cid in order:
        group = "Suggestion" if cid in suggested else ("Other Reference" if suggested else "Catalog")
        options.append([aliases[cid], f"{aliases[cid]} · {cid} · {group}"])
    if observed["label"] != oid or observed["explanation"] != explanation(case):
        failures.append("offer or explanation")
    if not observed["available"] or observed["options"] != options:
        failures.append("catalog or suggestion order")

    def state(cid, opened):
        return {"inspected": aliases[cid], "open": opened, "rows": len(FIELDS) + 1 if opened else 0,
                "checked": [], "summary": "No matches selected.", "reason": "", "status": "", "stored": 0}

    if observed["state"] != state(order[0], False) or observed["closed"] != state(order[-1], False):
        failures.append("initial or closed decision state")
    qualified = case["qualified"]
    for stage, current in (("expanded", order[0]), ("manual", order[-1])):
        view = observed[stage]
        if view["state"] != state(current, True):
            failures.append(f"{stage} decision state")
        ids = list(qualified)
        scope = f"{len(ids)} in this group" if ids else "Offer and current reference"
        if current not in ids:
            if ids:
                scope += f" · {aliases[current]} outside the group"
            ids.append(current)
        if stage == "expanded" and observed["toggle"] != f"Compare Variants {scope}":
            failures.append("comparison toggle")
        if view["scope"] != scope or view["guidance"] != GUIDANCE:
            failures.append(f"{stage} guidance")
        headers = ["Source Field", f"Supplier Offer\n{oid}"]
        for cid in ids:
            prefix = "Outside the Group\n" if qualified and cid not in qualified else ""
            action = "Currently Viewing" if cid == current else "Inspect"
            headers.append(f"{prefix}{aliases[cid]} · {cid}\n{action}")
        if view["headers"] != headers:
            failures.append(f"{stage} comparison headers")
        records = [offer, *(catalog[cid] for cid in ids)]
        if len(view["fields"]) != len(FIELDS):
            failures.append(f"{stage} field count")
        for cells, (heading, field) in zip(view["fields"], FIELDS):
            if cells != [heading, *(r[field] or "Not Provided" for r in records)]:
                failures.append(f"{stage} {field}")
    return failures


def verify_sources(inputs, evidence, shortlist):
    verify(inputs, evidence, FREEZE)
    manifest = shortlist / "run.json"
    require(digest(manifest) == RUN, "Unrecognized M2.1C run")
    for name, expected in read(manifest).items():
        path = (evidence if name == "freeze.json" else shortlist) / name
        require(digest(path) == expected, f"Changed {name}")
    seal = f"{digest(shortlist / 'suggestions.json')}  suggestions.json\n"
    require((shortlist / "suggestions.sha256").read_bytes() == seal.encode(), "Changed shortlist seal")


def displayed_rates(observed):
    """Read the literal Hz values from the verified singleton title and description cells."""
    title, description = observed["expanded"]["fields"][:2]
    rates = []
    for column in (1, 2):
        values = re.findall(r"\b\d+ Hz\b", title[column] + "\n" + description[column])
        require(len(values) == 1, f"Unexpected refresh evidence for {observed['id']}")
        rates.append(values[0])
    return " vs ".join(rates)


def displayed_shortlist(observed, audit, snapshot):
    """Rebuild the M2.1C lists from verified option labels, excluding comparison columns."""
    lists = []
    hits = supported = 0
    for row, case in zip(observed, audit, strict=True):
        suggestions = [label.split(" · ")[1] for _, label in row["options"]
                       if label.endswith(" · Suggestion")]
        lists.append({"offer_id": row["id"], "suggestions": suggestions})
        if case["group"] == "supported":
            supported += 1
            hits += case["target"] in suggestions
    # Packet version and catalog order were checked separately against the HTML and CSV.
    data = (json.dumps({**snapshot, "offers": lists}, indent=2, sort_keys=True) + "\n").encode()
    return {"sha256": hashlib.sha256(data).hexdigest(), "hits": hits, "supported": supported}


def reconcile(inputs, evidence, shortlist, output):
    verify_sources(inputs, evidence, shortlist)
    browser = read(output / "browser.json")
    capture = output / "observations.jsonl"
    observed = [json.loads(line) for line in capture.read_bytes().splitlines()]
    offers = products(inputs / "offers.csv", "offer_id")
    catalog = products(inputs / "catalog.csv", "catalog_id")
    aliases = {cid: f"R{i}" for i, cid in enumerate(catalog, 1)}
    audit = read(shortlist / "audit.json")
    snapshot = read(shortlist / "suggestions.json")
    check_packet(output / "review.html", snapshot, offers, catalog,
                 {alias: cid for cid, alias in aliases.items()})
    require(browser["lang"] == "en", "Expected English UI")
    require([r["id"] for r in observed] == list(offers) == [r["offer_id"] for r in audit]
            == [t["id"] for t in browser["timings"]], "Offer membership or order changed")
    failures = {}
    rates = Counter()
    for result, case in zip(observed, audit, strict=True):
        oid = result["id"]
        issues = differences(result, case, offers[oid], catalog, aliases)
        if issues:
            failures[oid] = issues
        elif case["scenario"] == "conflict":
            rates[displayed_rates(result)] += 1
    passed = [r for r in audit if r["offer_id"] not in failures]
    overflow = [r for r in passed if r["empty_reason"] == "overflow"]
    times = sorted(t["expand_ms"] for t in browser["timings"])
    report = {
        "html_sha256": digest(output / "review.html"), "observations_sha256": digest(capture),
        "offers": len(observed), "failures": failures,
        "failure_counts": Counter(issue for group in failures.values() for issue in group),
        "verified_states": Counter(r["empty_reason"] or "suggestions" for r in passed),
        "verified_overflow": Counter(r["group"] for r in overflow),
        "verified_overflow_rows": sum(len(r["qualified"]) for r in overflow),
        "verified_refresh_conflicts": rates,
        "expand_ms_p50_p95": [times[49], times[94]],
    }
    if not failures:
        report["shortlist"] = displayed_shortlist(observed, audit, snapshot)
        require(report["shortlist"]["sha256"] == digest(shortlist / "suggestions.json"),
                "Displayed suggestions differ from the M2.1C seal")
    with (output / "report.json").open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)
    require(not failures, f"Failed offers: {len(failures)}. See {output / 'report.json'}")
    return report


def check_form(inputs, evidence, shortlist, output):
    verify_sources(inputs, evidence, shortlist)
    output.mkdir()
    html = output / "review.html"
    cli("monitor_batch", "prepare", inputs / "offers.csv", inputs / "catalog.csv", html)
    worker = Path(__file__).resolve().with_name("monitor-pilot-form.cjs")
    with (output / "browser.log").open("xb") as log:
        subprocess.run(["node", worker, html.resolve()], cwd=output, stderr=log, check=True)
    # Only decode the audit once the browser has finished saving every observation.
    return reconcile(inputs, evidence, shortlist, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inputs", "evidence", "shortlist", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(check_form(**vars(args)), indent=2))
    except subprocess.CalledProcessError:
        parser.exit(1, f"Browser capture failed. See {args.output / 'browser.log'}\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Form verification failed: {error}\n")
