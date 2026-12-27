"""Shared operator comparisons and offline form rendering."""

import json
from pathlib import Path

from catalogmatch.review import attribute, comparison

__all__ = ["attribute", "comparison", "render_form"]


def render_form(packet):
    template = Path(__file__).with_name("operator-review.template.html").read_text(encoding="utf-8")
    # Use the importer's Unicode and whitespace rules when displaying evidence.
    cases = {}
    for query, case in packet["cases"].items():
        comparisons = {
            alias: comparison(case["offer"], record) for alias, record in case["catalog"].items()
        }
        cases[query] = {**case, "comparisons": comparisons}
    # A field containing </script> must stay inside the JSON data block.
    payload = json.dumps({**packet, "cases": cases}, separators=(",", ":"))
    return template.replace("PACKET_JSON", payload.replace("<", "\\u003c"))
