"""Build a self-contained operator form for three fictional monitor offers."""

import argparse
import json
from pathlib import Path

from deterministic_baseline import project
from title_review_shortlist import suggest_for_review


CATALOG = {
    "A": {"<page title>": "Luma LX24 monitor", "model name": "LX24",
          "condition": "New", "response time": "5 ms"},
    "B": {"<page title>": "Luma LX24-P monitor", "model name": "LX24-P",
          "condition": "New", "response time": "1 ms"},
}
OFFERS = {
    "new-monitor": {"<page title>": "Luma LX24 display, 5 ms", "condition": "New"},
    "open-box": {"<page title>": "Luma LX24 display", "condition": "Open box"},
    "model-unknown": {"<page title>": "Luma office monitor", "condition": "New"},
}


def render_demo():
    catalog_features = {letter: project(record) for letter, record in CATALOG.items()}
    catalog_ids = {letter: record["model name"] for letter, record in CATALOG.items()}
    cases = {
        name: {
            "offer": offer,
            "catalog": CATALOG,
            "catalog_ids": catalog_ids,
            "suggestions": suggest_for_review(project(offer), catalog_features),
        }
        for name, offer in OFFERS.items()
    }
    packet = json.dumps({"version": "synthetic-monitors-v1", "cases": cases})
    template = Path(__file__).with_name("operator-review.template.html").read_text(encoding="utf-8")
    return template.replace("PACKET_JSON", packet.replace("<", "\\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New HTML file in an existing directory")
    args = parser.parse_args()
    html = render_demo()
    try:
        with args.output.open("x", encoding="utf-8") as output:
            output.write(html)
    except FileExistsError:
        parser.exit(1, f"File already exists. Open {args.output} or choose a new path.\n")
    except OSError as error:
        parser.exit(1, f"Could not write {args.output}: {error.strerror}\n")
