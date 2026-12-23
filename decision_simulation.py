"""Simulate first-choice acceptance on paired, fully labeled development cases."""

import argparse
from collections import Counter
import json
from string import ascii_uppercase

from alaska_monitor import unique_keys


CONDITIONS = ("present", "absent")
METHODS = ("rule", "original", "strict")
LETTERS = tuple(ascii_uppercase[:15])


def validate_pairs(targets, attempts):
    expected = {(condition, key) for condition in CONDITIONS for key in targets}
    if not targets or attempts.keys() != expected:
        raise ValueError("Expected one present and one absent attempt per target")
    for key, target in targets.items():
        full = attempts["present", key]
        reduced = attempts["absent", key]
        for row in (full, reduced):
            if not {"letters", *METHODS} <= row.keys() or not isinstance(row["letters"], (tuple, list)):
                raise ValueError("Missing catalog or method")
            for prompt in ("original", "strict"):
                if not isinstance(row[prompt], dict) or "content" not in row[prompt]:
                    raise ValueError("Missing prompt attempt")
        letters = full["letters"]
        if (any(letter not in LETTERS for letter in letters)
                or len(set(letters)) != len(letters) or target not in letters):
            raise ValueError("Invalid catalog or target")
        retained = tuple(letter for letter in letters if letter != target)
        if tuple(reduced["letters"]) != retained:
            raise ValueError("Expected only the keyed target to be removed")


def prompt_candidates(content):
    """Reject duplicate JSON keys, extra text and extra fields."""
    if not isinstance(content, str):
        raise ValueError("Expected JSON text")
    obj = json.loads(content, object_pairs_hook=unique_keys)
    if not isinstance(obj, dict) or obj.keys() != {"candidates"}:
        raise ValueError("Expected only candidates")
    return obj["candidates"]


def grade(row, method, target):
    """Return the simulated outcome and whether the target occurs anywhere in the list."""
    if method == "rule":
        choices = row["rule"]
    else:
        content = row[method]["content"]
        if content is None:
            return "failed", False
        try:
            choices = prompt_candidates(content)
        except (ValueError, RecursionError):
            return "invalid", False

    limit = 1 if method == "rule" else 3
    if (not isinstance(choices, list) or len(choices) > limit
            or any(choice not in row["letters"] for choice in choices)
            or len(set(choices)) != len(choices)):
        return "invalid", False
    if not choices:
        return "abstained", False
    return ("correct" if choices[0] == target else "wrong"), target in choices


def summarize(counts, total, absent):
    accepted = counts["correct"] + counts["wrong"]
    return {
        "correct": counts["correct"],
        "wrong": counts["wrong"],
        "accepted": accepted,
        "coverage": accepted / total,
        "error_among_accepted": counts["wrong"] / accepted if accepted else None,
        "reviews": total - accepted,
        "review_rate": (total - accepted) / total,
        "false_accepts": counts["wrong"] if absent else None,
        "false_accept_rate": counts["wrong"] / total if absent else None,
    }


def evaluate(targets, attempts):
    """Consume load_frozen mappings. Aggregate by condition without exporting keys."""
    validate_pairs(targets, attempts)
    report = {}
    total = len(targets)
    for condition in CONDITIONS:
        absent = condition == "absent"
        counts = {method: Counter() for method in METHODS}
        for key, target in targets.items():
            row = attempts[condition, key]
            outcomes = {}
            for method in METHODS:
                outcome, hit = grade(row, method, target)
                outcomes[method] = outcome
                counts[method][outcome] += 1
                counts[method]["top_three"] += hit

            for method in ("original", "strict"):
                rule, other = outcomes["rule"], outcomes[method]
                counts[method]["gained_correct"] += other == "correct" and rule != "correct"
                counts[method]["lost_correct"] += rule == "correct" and other != "correct"
                counts[method]["extra_wrong"] += other == "wrong" and rule != "wrong"

        results = {"attempts_per_method": total}
        for method, tally in counts.items():
            results[method] = {
                "top_one": None if absent else tally["correct"],
                "top_three": None if absent else tally["top_three"],
                "abstained": tally["abstained"],
                "invalid": tally["invalid"],
                "failed": tally["failed"],
                **summarize(tally, total, absent),
            }
            if method != "rule":
                results[method]["vs_rule"] = {
                    name: tally[name] for name in ("gained_correct", "lost_correct", "extra_wrong")
                }
        results["review_all"] = summarize(Counter(), total, absent)
        report[condition] = results
    return report


def synthetic_example():
    """Fictional outputs for three offers. No method is executed."""
    targets = {"one": "A", "two": "B", "three": "C"}

    def row(letters, rule, original, strict):
        return {
            "letters": tuple(letters), "rule": rule,
            "original": {"content": original}, "strict": {"content": strict},
        }

    empty = '{"candidates":[]}'
    attempts = {
        ("present", "one"): row("ABC", ["A"], '{"candidates":["B","A"]}', empty),
        ("absent", "one"): row("BC", [], '{"candidates":["B"]}', empty),
        ("present", "two"): row("ABC", [], '{"candidates":["B"]}', '{"candidates":["B"]}'),
        ("absent", "two"): row("AC", [], empty, '{"candidates":["B"]}'),
        ("present", "three"): row("ABC", ["C"], None, '{"candidates":["C"]}'),
        ("absent", "three"): row("AB", [], "malformed", empty),
    }
    return {"source": "synthetic", "conditions": evaluate(targets, attempts)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--synthetic", action="store_true", required=True,
                        help="Print aggregates for fictional paired attempts")
    parser.parse_args()
    print(json.dumps(synthetic_example(), indent=2, allow_nan=False))
