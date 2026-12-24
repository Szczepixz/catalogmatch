"""Reproduce the sealed M1.1 development aggregates without a model or network."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from decision_simulation import CONDITIONS, evaluate, grade, prompt_candidates
from development_replay import load_frozen, request_timing, require, verified
from model_comparison_run import FREEZE, load_batch


SEALS = {
    "4b": "1d3f5dca463ad503bae02c25c47882e8de77fb6af6baee7167fca888c3be7653",
    "27b": "44fdc52e35990248e60000790d23f2e1bab3f6bc8480a11a323a613df0148aa8",
}
PROMPTS = ("original", "strict")


def load_session(freeze, results, tag, historical):
    seal = verified(results / "seal.json", SEALS[tag])
    manifest, batch = load_batch(freeze, tag)
    require(seal["mode"] == "Measure" and seal["model"] == tag)
    require(seal["freeze_sha256"] == FREEZE and seal["server_args"] == manifest["server_args"])
    samples = verified(results / "gpu.json", seal["telemetry_sha256"])
    require(seal["response_sha256"].keys() == {r["file"] for r, _ in batch})
    attempts = {key: {"rule": row["rule"], "letters": row["letters"]}
                for key, row in historical.items()}
    response_ids = set()
    times = []
    for row, body in batch:
        condition, name = row["source"].split("-", 1)
        attempt = attempts[condition, name]
        prompt, filename = row["prompt"], row["file"]
        require(prompt in PROMPTS and prompt not in attempt)
        user = json.loads(body)["messages"][1]["content"]
        require(tuple(json.loads(user)["catalog"]) == attempt["letters"])
        saved = verified(results / filename, seal["response_sha256"][filename])
        response = saved["response"]
        require(response["id"] and response["id"] not in response_ids)
        response_ids.add(response["id"])
        require(response["model"] == "local-qwen35-" + tag)
        require(response["usage"]["prompt_tokens"] == row["tokens"])
        require(0 < response["usage"]["completion_tokens"] <= manifest["output_reserve"])
        choice, = response["choices"]
        attempt[prompt] = {"content": choice["message"]["content"], "seconds": saved["seconds"]}
        times.append(saved["seconds"])

    performance = {
        "device": seal["baseline"]["device"],
        "driver": seal["baseline"]["driver"],
        "server_args": seal["server_args"],
        "sample_target_ms": seal["sample_target_ms"],
        "session_peak_mib": max(row["used_mib"] for row in samples),
        "batch_gpu": seal["batch_gpu"],
    }
    for phase in ("startup_seconds", "warmup_seconds", "batch_seconds"):
        performance[phase] = round(seal[phase], 3)
    performance["requests"] = request_timing(times)
    performance["batch_requests_per_second"] = round(len(times) / seal["batch_seconds"], 3)
    return attempts, performance


def paired_changes(targets, reference, current, condition, prompt):
    """Count first-choice and abstention transitions on the same offer."""
    changes = Counter()
    for name, target in targets.items():
        before, after = reference[condition, name], current[condition, name]
        old = grade(before, prompt, target)[0]
        new = grade(after, prompt, target)[0]
        if old != new:
            changes["lost_" + old] += 1
            changes["gained_" + new] += 1
        if {old, new}.isdisjoint({"invalid", "failed"}):
            a = prompt_candidates(before[prompt]["content"])
            b = prompt_candidates(after[prompt]["content"])
            changes["changed_list"] += a != b
            changes["changed_first"] += a[:1] != b[:1]
    return {key: changes[key] for key in (
        "gained_correct", "lost_correct", "gained_wrong", "lost_wrong",
        "gained_abstained", "lost_abstained", "changed_first", "changed_list",
    )}


def report(freeze, run_4b, run_27b, **history):
    targets, saved = load_frozen(**history)
    replay, timing_4b = load_session(freeze, run_4b, "4b", saved)
    larger, timing_27b = load_session(freeze, run_27b, "27b", saved)
    result = {"source": "ALASKA Monitor development M1.1", "simulation_only": True,
              "historical_4b": evaluate(targets, saved)}
    for tag, attempts, timing in (("4b", replay, timing_4b), ("27b", larger, timing_27b)):
        conditions = evaluate(targets, attempts)
        for condition in CONDITIONS:
            for prompt in PROMPTS:
                metrics = conditions[condition][prompt]
                metrics["timing"] = request_timing(
                    attempts[condition, name][prompt]["seconds"] for name in targets
                )
                metrics["vs_historical_4b"] = paired_changes(
                    targets, saved, attempts, condition, prompt
                )
                if tag == "27b":
                    metrics["vs_replay_4b"] = paired_changes(
                        targets, replay, attempts, condition, prompt
                    )
        result[tag] = {"conditions": conditions, "performance": timing}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("freeze", "run-4b", "run-27b", "r45", "r46", "r47", "r48", "r49",
                   "r51-freeze", "r51-results", "r53"):
        parser.add_argument("--" + option, required=True, type=Path, metavar="DIR")
    args = parser.parse_args()
    try:
        output = json.dumps(report(**vars(args)), indent=2, allow_nan=False)
    except (OSError, ValueError, KeyError, TypeError, IndexError, RuntimeError):
        print("Comparison unavailable. Check the sealed inputs.", file=sys.stderr)
        return 1
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
