"""Replay the frozen ALASKA Monitor development comparison without running inference."""

import argparse
import hashlib
import json
from math import ceil, fsum
from pathlib import Path
from string import ascii_uppercase
import sys

from decision_simulation import evaluate


# Stage 000 seals. R46 had a local checksum index only, first pinned in Stage 001.
R45 = "fb4cfd5e25fb9733dffd4d333ff9c97c0b12df23f260b3e65384f082df9f3805"
R46_INDEX = "779b5b8acc6a8f5f06a6d48146e08270f0d15725e50de1a0d479914f553287ba"
R47 = "593ee1a25a3c29660aed018bb67ef2cb26a8a0141f080687bf8091b360863255"
R48 = "e120d2b7e2d7cafd67ff2ad8525f0e09e64a7f84d6a6271c858fd0957b1f9532"
R49_GRADES = "78916076c2fbb4e09f2311bebe0b09471f6aab624399186c1e80cb1911e58646"
R51 = "08ec3cfcf76808b134ba97ca35e9c26a3af801617a6c69276277e83dfc5a1b43"
R51_GRADES = "3fd0761a72d4794d73a5ddd52e1fb9537a2939b4c4f5b1e4812297481d4eaba9"
R53 = "71bb9080c805bbfc21fba0e983c646fb776b3fa5432a25ab8a11cf653c6a9a95"
R53_PREDICTIONS = "c672076b54f97a5dbd5626830a4097ca651b0744ba19a193c814c0515ce5b0df"


def require(condition):
    if not condition:
        raise ValueError("Frozen development inputs do not reconcile")


def verified(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Frozen development file failed SHA-256 verification")
    return json.loads(data)


def keyed(rows, expected, field="file"):
    index = {row[field]: row for row in rows}
    if len(index) != len(rows) or index.keys() != set(expected):
        raise ValueError("Duplicate, missing or unexpected development key")
    return index


def check_removal(full, reduced, target):
    """Only the keyed reference may disappear. JSON object equality ignores order."""
    original = json.loads(full["messages"][1]["content"])
    require(list(original["catalog"]) == list(ascii_uppercase[:15]) and target in original["catalog"])
    del original["catalog"][target]
    remaining = json.loads(reduced["messages"][1]["content"])
    require(original == remaining)
    require(list(original["catalog"]) == list(remaining["catalog"]))
    return tuple(remaining["catalog"])


def check_response(saved, body, tokens, choices, response_ids):
    response = saved["response"]
    require(response["id"] and response["id"] not in response_ids)
    require(response["model"] == body["model"])
    require(response["usage"]["prompt_tokens"] == tokens)
    require(response["usage"]["completion_tokens"] <= body["max_tokens"])
    choice, = response["choices"]
    content = choice["message"]["content"]
    require(json.loads(content) == {"candidates": choices})
    response_ids.add(response["id"])
    return {"content": content, "seconds": saved["seconds"]}


def check_target(name, request, case, removal, catalog_order, graded_target):
    target = case["removed_letter"]
    require(case["status"] == "qualified_absence" and len(set(case["retained_pairs"])) == 14)
    require(target == graded_target == removal["removed_letter"])
    require(catalog_order[ascii_uppercase.index(target)]
            == case["removed_handle"] == removal["removed_handle"])
    require(removal["original_sha256"] == request["sha256"])
    require(removal["file"] == "prepared/" + name and case["body"] == "eligible/" + name)
    return target


def load_frozen(*, r45: Path, r46: Path, r47: Path, r48: Path, r49: Path,
                r51_freeze: Path, r51_results: Path, r53: Path):
    """Return separate answer keys and saved attempts. Keep both mappings private."""
    full = verified(r45 / "manifest.json", R45)
    checksums = verified(r46 / "sha256.json", R46_INDEX)
    prepared = verified(r47 / "manifest.json", R47)
    reviewed = verified(r48 / "manifest.json", R48)
    strict = verified(r51_freeze / "manifest.json", R51)
    rule = verified(r53 / "freeze.json", R53)
    require(rule["input_manifest_sha256"] == R51)
    require(reviewed["source_freeze_sha256"] == R47)
    require(R45 in prepared["inputs"].values())
    require(len(set(full["catalog_order"])) == len(full["catalog_order"]) == 15)

    names = {f"request-{i:02}.json" for i in range(1, 18)}
    paired = {f"{condition}-{name}" for name in names for condition in ("present", "absent")}
    for directory, expected in ((r45, names), (r46, names), (r47 / "prepared", names),
                                (r48 / "eligible", names), (r49, names),
                                (r51_freeze, paired), (r51_results, paired)):
        require({p.name for p in directory.glob("*request-*.json")} == expected)

    requests = keyed(full["requests"], names)
    queries = {row["query"] for row in requests.values()}
    require(len(queries) == len(names))
    assignments = verified(r47 / "organizer/assignments.json",
                           prepared["files"]["organizer/assignments.json"])
    removed = keyed(assignments, queries, "query")
    review = verified(r48 / "reconciliation.json", reviewed["files"]["reconciliation.json"])
    cases = keyed(review["cases"], queries, "query")
    eligible = keyed(reviewed["eligible_requests"], {"eligible/" + n for n in names}, "body")
    present = keyed(verified(r46 / "grading.json", checksums["grading.json"]), names)
    absent = keyed(verified(r49 / "grading.json", R49_GRADES), names)
    prompts = keyed(strict["requests"], paired)
    grades = keyed(verified(r51_results / "grading.json", R51_GRADES), paired)
    predictions = keyed(verified(r53 / "predictions.json", R53_PREDICTIONS), paired)

    targets = {}
    attempts = {}
    response_ids = set()
    for name, request in requests.items():
        query = request["query"]
        case = cases[query]
        removal = removed[query]
        target = check_target(name, request, case, removal, full["catalog_order"],
                              present[name]["target"])
        reduced = eligible[case["body"]]
        require(reduced["sha256"] == case["sha256"] == removal["sha256"])
        original = verified(r45 / name, request["sha256"])
        smaller = verified(r48 / case["body"], case["sha256"])
        require(smaller == verified(r47 / removal["file"], removal["sha256"]))
        retained = check_removal(original, smaller, target)
        targets[name] = target

        for condition, body, source, directory, digest, selected in (
            ("present", original, request, r46, checksums[name], present[name]["selected"]),
            ("absent", smaller, reduced, r49, absent[name]["sha256"], absent[name]["candidates"]),
        ):
            key = f"{condition}-{name}"
            prompt = prompts[key]
            require(prompt["original_sha256"] == source["sha256"])
            changed = verified(r51_freeze / key, prompt["sha256"])
            require(changed["messages"][0]["content"] == strict["prompt"])
            changed["messages"][0]["content"] = original["messages"][0]["content"]
            require(changed == body)
            letters = tuple(ascii_uppercase[:15]) if condition == "present" else retained
            require(tuple(predictions[key]["reference_codes"]) == letters)
            attempt = {"letters": letters, "rule": predictions[key]["candidates"]}
            for method, path, seal, tokens, choices in (
                ("original", directory / name, digest, source["tokens"], selected),
                ("strict", r51_results / key, grades[key]["response_sha256"],
                 prompt["tokens"], grades[key]["candidates"]),
            ):
                attempt[method] = check_response(
                    verified(path, seal), body, tokens, choices, response_ids
                )
            attempts[condition, name] = attempt
    return targets, attempts


def request_timing(seconds):
    """Summarize recorded sequential requests using nearest-rank percentiles."""
    ordered = sorted(seconds)
    if not ordered:
        return None
    total = fsum(ordered)
    n = len(ordered)
    return {
        "requests": n,
        "total_seconds": round(total, 3),
        "p50_seconds": round(ordered[ceil(n * 0.50) - 1], 3),
        "p95_seconds": round(ordered[ceil(n * 0.95) - 1], 3),
        "requests_per_second": round(n / total, 3) if total else None,
    }


def replay_report(targets, attempts):
    conditions = evaluate(targets, attempts)
    for condition, results in conditions.items():
        for method in ("original", "strict"):
            results[method]["recorded_requests"] = request_timing(
                attempts[condition, key][method]["seconds"] for key in targets
            )
    return {
        "source": "ALASKA Monitor development, R45-R53",
        "simulation_only": True,
        "distinct_targets": len(set(targets.values())),
        "conditions": conditions,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("r45", "r46", "r47", "r48", "r49", "r51-freeze", "r51-results", "r53"):
        parser.add_argument("--" + option, required=True, type=Path, metavar="DIR")
    paths = vars(parser.parse_args(argv))
    try:
        report = replay_report(*load_frozen(**paths))
        output = json.dumps(report, indent=2, allow_nan=False)
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        print("Comparison unavailable. Check the frozen inputs and checksums.", file=sys.stderr)
        return 1
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
