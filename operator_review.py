"""Shared operator comparisons and offline form rendering."""

import json
from pathlib import Path
import re


def attribute(record, field):
    raw = record.get(field)
    if isinstance(raw, str) and raw.strip() and raw.strip() != "Item type:":
        return {"field": field, "value": raw}
    if field == "response time":
        times = re.findall(r"\b(\d+(?:[.,]\d+)?)\s*ms\b", record.get("<page title>", ""), re.I)
        if len(times) == 1:
            return {"field": "<page title>", "value": times[0] + " ms"}
    return {"field": None, "value": None}


def comparison(offer, reference):
    return {
        field: {"offer": attribute(offer, field), "reference": attribute(reference, field)}
        for field in ("response time", "condition")
    }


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
