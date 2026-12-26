"""Rehearse the frozen synthetic M2.1 batch through the browser and public CLIs."""

import argparse
from collections import Counter
from contextlib import closing
import csv
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
from time import perf_counter

from monitor_pilot_shortlist import FREEZE, capture, score
from monitor_pilot_freeze import verify


RUN = "f89caad88a2b47f12d7b6c54302adb2141df2f4ea19296ca471f8cb424896257"
FIELDS = ("<page title>", "manufacturer", "model name", "manufacturer part number",
          "condition", "response time", "description")
PROBES = (1, 50, 51, 100, 23, 36)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, strict=True))


def products(path, key):
    return {r[key]: dict(zip(FIELDS, list(r.values())[1:], strict=True)) for r in rows(path)}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def cli(module, *args, expected="", reject=False):
    start = perf_counter()
    result = subprocess.run([sys.executable, "-m", module, *args], capture_output=True, text=True)
    elapsed = (perf_counter() - start) * 1000
    require(result.returncode == int(reject) and result.stdout.strip() + result.stderr.strip() == expected,
            f"{module} unexpected result: {result.returncode} {result.stdout} {result.stderr}")
    return elapsed


def compare(left, right):
    # These pinned titles contain no response-time fallback. Prose stays in the raw fields.
    def value(record, field):
        return {"field": field if record[field] else None, "value": record[field] or None}
    return {k: {"offer": value(left, k), "reference": value(right, k)}
            for k in ("response time", "condition")}


def check_packet(html, snapshot, offers, catalog, aliases):
    data = re.search(r'<script type="application/json" id="packet">(.*?)</script>',
                     html.read_text(encoding="utf-8"), re.S)
    require(data, "Missing HTML packet")
    packet = json.loads(data[1])
    require(packet["version"] == snapshot["packet"] and packet["query_order"] == list(offers)
            and list(packet["cases"]) == list(offers) and snapshot["catalog_ids"] == list(catalog),
            "Packet or membership mismatch")
    refs = {alias: catalog[cid] for alias, cid in aliases.items()}
    for oid, saved in zip(offers, snapshot["offers"], strict=True):
        case = packet["cases"][oid]
        require(case["offer"] == offers[oid] and case["catalog_ids"] == aliases
                and list(case["catalog"]) == list(refs) and case["catalog"] == refs
                and saved["offer_id"] == oid
                and [aliases[a] for a in case["suggestions"]] == saved["suggestions"]
                and case["comparisons"] == {a: compare(offers[oid], r) for a, r in refs.items()},
                f"HTML differs from inputs or sealed suggestions for {oid}")


def job_for(position, offer, catalog, aliases, suggestions, key, pairs):
    siblings = dict(pairs[f"sibling_{i}"].split(":") for i in range(1, 5))
    match = key["action"] == "match"
    if match:
        cid = key["catalog_id"]
    elif key["group"] == "insufficient":
        cid = next(k for k, v in siblings.items() if v.endswith("_unknown") or v == "refresh_conflict")
    else:
        cid = next(iter(siblings))
    ref = catalog[cid]
    model = pairs["model"]
    reasons = {
        "agree": f"{model} agrees in manufacturer, model, condition and package.",
        "model": f"{model} differs from {ref['model name']}. No catalog variant matches.",
        "condition": f"{model} has a different sale condition. No catalog variant matches.",
        "package": f"{model} has different contents. No catalog variant matches.",
        "suffix_unknown": f"{model} lacks the region needed to select a variant.",
        "condition_unknown": f"{model} lacks a sale condition to distinguish the variants.",
        "package_unknown": f"{model} does not establish quantity or extras.",
        "refresh_conflict": f"{model} has conflicting refresh rates across the two records.",
    }
    inverse = {v: k for k, v in aliases.items()}
    options = []
    for k in [*suggestions, *(k for k in catalog if k not in suggestions)]:
        group = "sugestia" if k in suggestions else ("pozostały katalog" if suggestions else "katalog")
        options.append([inverse[k], f"{inverse[k]} · {k} · {group}"])
    return {"id": key["offer_id"], "position": position, "alias": inverse[cid],
            "match": match, "reason": reasons[siblings[cid]], "options": options,
            "left": offer, "right": ref, "comparison": compare(offer, ref)}


def check_download(decision, job, aliases, version):
    alias = job["alias"]
    evidence = decision["evidence"]
    require(decision["format"] == "catalogmatch-decision-v1" and decision["packet"] == version
            and decision["query"] == job["id"] and decision["catalog_ids"] == aliases
            and decision["action"] == ("match" if job["match"] else "unresolved")
            and decision["references"] == ([alias] if job["match"] else [])
            and decision["inspected"] == alias and decision["reason"] == job["reason"]
            and decision["comparisons"] == {alias: job["comparison"]} and alias in evidence,
            "Invalid downloaded decision")
    for name, entry in evidence.items():
        # Switching away from the initial reference can leave an empty draft.
        require(name in aliases and entry["match"] == (name == alias and job["match"]),
                "Unexpected draft selection")
        for side in ("left", "right"):
            expected = [k for k, v in job[side].items() if v and name == alias]
            require(sorted(entry[side]) == sorted(expected), "Missing or unexpected cited fields")


def check_register(database, version, decisions):
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        records = db.execute("SELECT packet, query_id, payload FROM operator_decisions").fetchall()
    require(len(records) == len(decisions) and
            {(p, q): json.loads(d) for p, q, d in records} ==
            {(version, q): d for q, d in decisions.items()}, "Register differs from downloads")


def check_export(path, version, keys, decisions):
    data = read(path)
    expected = []
    for key in keys:
        oid = key["offer_id"]
        row = {"offer_id": oid, "status": "pending", "catalog_ids": [], "reason": None}
        if oid in decisions:
            row.update(status=key["action"], reason=decisions[oid]["reason"],
                       catalog_ids=[key["catalog_id"]] if key["catalog_id"] else [])
        expected.append(row)
    require(data == {"packet": version, "format": "catalogmatch-results-v1", "results": expected},
            "Export differs from frozen key or register")
    return [r["offer_id"] for r in data["results"] if r["status"] == "pending"]


def rehearse(inputs, evidence, shortlist, output):
    output.mkdir()
    downloads = output / "downloads"
    downloads.mkdir()
    database = output / "decisions.sqlite"
    log = output / "events.jsonl"

    def record(event, **details):
        with log.open("a", encoding="utf-8") as stream:
            print(json.dumps({"event": event, **details}), file=stream)
        if event != "decision" or len(decisions) % 10 == 0:
            print(event, len(decisions), flush=True)

    decisions = {}
    replay = output / "shortlist"
    seal = capture(inputs, evidence, replay)
    require(score(inputs, evidence, replay, seal) == RUN and digest(shortlist / "run.json") == RUN
            and {p.name: p.read_bytes() for p in replay.iterdir()} ==
            {p.name: p.read_bytes() for p in shortlist.iterdir()}, "Shortlist replay differs")
    snapshot = read(shortlist / "suggestions.json")
    version = snapshot["packet"]
    paths = inputs / "offers.csv", inputs / "catalog.csv"
    offers = products(paths[0], "offer_id")
    catalog = products(paths[1], "catalog_id")
    aliases = {f"R{i}": k for i, k in enumerate(catalog, 1)}
    keys = rows(evidence / "answer_key.csv")
    pairs = rows(evidence / "pairs.csv")
    jobs = {}
    for pos, (key, pair, saved) in enumerate(zip(keys, pairs, snapshot["offers"], strict=True), 1):
        oid = key["offer_id"]
        require(oid == saved["offer_id"] == pair["offer_id"], "Misaligned IDs")
        jobs[oid] = job_for(pos, offers[oid], catalog, aliases, saved["suggestions"], key, pair)
    probes = [list(offers)[i - 1] for i in PROBES]
    order = (probes + [q for q in offers if q not in probes])[:50]
    record("verified", packet=version, python=sys.version, sqlite=sqlite3.sqlite_version)
    for phase in (1, 2):
        verify(inputs, evidence, FREEZE)
        html = output / f"review-{phase}.html"
        preparation = cli("monitor_batch", "prepare", *paths, html)
        check_packet(html, snapshot, offers, catalog, aliases)
        require(digest(html) == digest(output / "review-1.html"), "Regeneration changed HTML")
        record("prepared", phase=phase, ms=preparation, size=html.stat().st_size, sha256=digest(html))
        # Keep browser diagnostics in the private run directory as well.
        helper = Path(__file__).resolve().with_name("monitor-pilot-browser.cjs")
        with subprocess.Popen(["node", helper, html.resolve(), downloads.resolve()], cwd=output,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              text=True, encoding="utf-8") as worker:
            try:
                ready = json.loads(worker.stdout.readline())
                require(ready.pop("offers") == list(offers), "Browser offer order changed")
                record("loaded", phase=phase, **ready)
                for oid in order:
                    job = jobs[oid]
                    print(json.dumps(job), file=worker.stdin, flush=True)
                    result = json.loads(worker.stdout.readline())
                    require(result["id"] == oid, "Unexpected browser case")
                    path = downloads / f"catalogmatch-offer-{job['position']}-decision.json"
                    decision = read(path)
                    check_download(decision, job, aliases, version)
                    elapsed = cli("operator_decision_import", path, html, database, expected="Imported")
                    decisions[oid] = decision
                    check_register(database, version, decisions)
                    record("decision", phase=phase, position=job["position"], import_ms=elapsed,
                           action=decision["action"], **result)
                    if len(decisions) == len(PROBES):
                        retry = cli("operator_decision_import", path, html, database,
                                    expected="Already imported")
                        check_register(database, version, decisions)
                        conflict = output / "replacement-test.json"
                        conflict.write_text(json.dumps({**decision, "reason": "Conflicting replacement"}),
                                            encoding="utf-8")
                        rejected = cli("operator_decision_import", conflict, html, database, reject=True,
                                       expected="Import failed: A different decision already exists for this query")
                        check_register(database, version, decisions)
                        record("probes", retry_ms=retry, rejection_ms=rejected)
            finally:
                worker.stdin.close()
            require(worker.wait() == 0, "Browser failed")
        if phase == 1:
            partial = output / "partial.json"
            elapsed = cli("monitor_batch", "export", *paths, database, partial)
            order = check_export(partial, version, keys, decisions)
            counts = Counter(r["status"] for r in read(partial)["results"])
            require(len(order) == 50 and counts["match"] and counts["unresolved"], "Invalid checkpoint")
            record("partial", ms=elapsed, counts=counts)

    require(len(list(downloads.iterdir())) == len(decisions) == 100, "Incomplete downloads")
    for i in (1, 2):
        final = output / f"results-{i}.json"
        elapsed = cli("monitor_batch", "export", *paths, database, final)
        require(not check_export(final, version, keys, decisions), "Pending final decisions")
        require(final.read_bytes() == (output / "results-1.json").read_bytes(), "Export drift")
        record("export", ms=elapsed, sha256=digest(final))
    changed = output / "changed.csv"
    changed.write_bytes(paths[0].read_bytes().replace(b"\n", b"\r\n", 1))
    invalid = output / "invalid.json"
    elapsed = cli("monitor_batch", "export", changed, paths[1], database, invalid, reject=True,
                  expected="Export failed: No imported decisions for these CSV files")
    require(not invalid.exists(), "Changed input reused decisions")
    check_register(database, version, decisions)
    record("complete", rejection_ms=elapsed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inputs", "evidence", "shortlist", "output"):
        parser.add_argument(name, type=Path)
    rehearse(**vars(parser.parse_args()))
