"""Render offline review forms and locate the packet in a trusted local form."""

import json
import re
from typing import Any

from .review import comparison


def render_form(packet: dict[str, Any]) -> str:
    """Embed the packet and comparison snapshots without mutating the input."""
    # Importing a decision only needs the packet reader.
    from importlib.resources import files

    template = files("catalogmatch").joinpath("templates", "operator-review.template.html")
    html = template.read_text(encoding="utf-8")
    cases = {}
    for query, case in packet["cases"].items():
        comparisons = {
            alias: comparison(case["offer"], record) for alias, record in case["catalog"].items()
        }
        cases[query] = {**case, "comparisons": comparisons}
    # A field containing </script> must stay inside the JSON data block.
    payload = json.dumps({**packet, "cases": cases}, separators=(",", ":"))
    return html.replace("PACKET_JSON", payload.replace("<", "\\u003c"))


def extract_packet_json(html: str) -> str:
    """Return the embedded JSON text for strict decoding by the file importer."""
    match = re.search(r'<script type="application/json" id="packet">(.*?)</script>', html, re.S)
    if not match:
        raise ValueError("Missing operator packet")
    return match[1]
