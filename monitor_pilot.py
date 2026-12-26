"""Generate the fictional M2.1 development batch without preparing predictions."""

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import platform
import random


RECIPE = "synthetic-monitors-v1"
SEED = 43
FIELDS = ("title", "manufacturer", "model", "part_number", "condition", "response_time",
          "description")
BRANDS = ("Veldiq", "Orivue", "Lumetra", "Nivoro", "Zerali")
ALTERNATE_RATE = {"75 Hz": "120 Hz", "120 Hz": "75 Hz", "144 Hz": "165 Hz", "165 Hz": "144 Hz"}
OPTIONS = {
    "model": ("A", "B", "C", "D", "E"),
    "region": ("-EU", "-UK", "-US", "-JP", "-AU"),
    "condition": ("New, sealed", "Open box, unused", "Used, private owner, no refurbishment",
                  "Factory refurbished", "Ex-display only, no refurbishment"),
    "package": ("Monitor only", "Monitor + dock", "Monitor + webcam",
                "Two monitors", "Monitor + extra desk arm"),
}
# Reserve constrained sources first. The remaining four scenarios can use any family.
QUOTAS = {
    "removed_model": (4, 4, 4),
    "removed_package_or_condition": (3, 3, 2),
    "truncated": (2, 2, 2),
    "conflict": (2, 2, 2),
    "missing_condition": (2, 1, 1),
    "unclear_package": (1, 1, 2),
    "sibling": (4, 4, 4),
    "clean": (4, 4, 4),
    "format": (4, 4, 4),
    "typo": (4, 4, 4),
    "partial": (4, 4, 4),
}


def _inventory(rng, ids):
    families = [(brand, f"{brand[:2].upper()}{size}{series}")
                for brand in BRANDS for size in (24, 27) for series in range(5)]
    rng.shuffle(families)
    inventory = {}
    for kind, count, removals in (("model", 15, 6), ("region", 15, 6),
                                  ("condition", 10, 4), ("package", 10, 4)):
        for index in range(count):
            brand, family = families.pop()
            options = rng.sample(OPTIONS[kind], 5 if index < removals else 4)
            resolution = rng.choice(("1920 × 1080", "2560 × 1440"))
            rate = rng.choice(tuple(ALTERNATE_RATE))
            response = rng.choice(("1 ms", "4 ms", "5 ms"))
            for position, option in enumerate(options):
                model = family + option if kind in ("model", "region") else family
                condition = option if kind == "condition" else "New"
                package = option if kind == "package" else "Monitor only"
                product = {
                    "title": f'{brand} {model}, {family[2:4]}" IPS',
                    "manufacturer": brand, "model": model, "part_number": f"PN-{model}",
                    "condition": condition, "response_time": response,
                    "description": f"{resolution}, {rate}\n{package}",
                }
                inventory[f"source-{len(inventory) + 1:03}"] = {
                    "family": family, "kind": kind, "product": product,
                    "catalog_id": ids.pop() if position < 4 else None,
                }
    return inventory


def _offer(source, supplier, scenario):
    """Apply the scenario before placing the remaining evidence in supplier fields."""
    original = source["product"]
    brand, model = original["manufacturer"], original["model"]
    part, condition = original["part_number"], original["condition"]
    specs, package = original["description"].split("\n")
    response = original["response_time"]
    steps = []
    if scenario == "truncated":
        model, part = source["family"], ""
        steps.append("drop_suffix_and_part")
    elif scenario == "conflict":
        resolution, rate = specs.split(", ")
        specs = f"{resolution}, {ALTERNATE_RATE[rate]}"
        steps.append("replace_refresh_rate")
    elif scenario == "missing_condition":
        condition = ""
        steps.append("omit_condition")
    elif scenario == "unclear_package":
        package = {"A": "Package unspecified", "B": "Accessory options on request",
                   "C": "Qty and extras TBD"}[supplier]
        steps.append("obscure_package")
    elif scenario == "format":
        model, part = model.lower(), part.replace("-", " ").lower()
        specs = specs.replace(" × ", "x").replace(" Hz", "Hz")
        response = response.replace(" ", "")
        steps.append("change_case_spacing_and_units")
    elif scenario == "partial":
        specs, response = "", ""
        steps.append("omit_specs_and_title_code")

    noun = "Monitr" if scenario == "typo" else "Monitor"
    if scenario == "typo":
        steps.append("misspell_monitor")
    partial = scenario == "partial"
    if supplier == "A":
        title = "" if partial else f"{noun} {model}"
        description = "\n".join(filter(None, (specs, package)))
        steps.append("compact_structured")
    elif supplier == "B":
        title = f'{noun} {source["family"][2:4]}" IPS, {brand}'
        if not partial:
            title += f" / {model} | {specs}"
        description = f"Contents: {package}"
        steps.append("retail_title")
    else:
        title = f"{brand} {noun}" if partial else f"{brand} {model}"
        lines = (f"{noun} {model}", specs, condition, package, f"Resp. {response}" if response else "")
        description = "\n".join(filter(None, lines))
        brand = model = part = condition = response = ""
        steps.append("free_text")
    return dict(zip(FIELDS, (title, brand, model, part, condition, response, description),
                    strict=True)), steps


def _eligible_source(source, scenario):
    kinds = {
        "removed_model": ("model", "region"),
        "removed_package_or_condition": ("condition", "package"),
        "truncated": ("region",), "conflict": ("model",),
        "missing_condition": ("condition",), "unclear_package": ("package",),
        "sibling": ("region", "package"),
    }
    removed = scenario.startswith("removed_")
    return ((source["catalog_id"] is None) == removed
            and source["kind"] in kinds.get(scenario, OPTIONS))


def construct():
    rng = random.Random(SEED)
    ids = [f"{number:08}" for number in rng.sample(range(100_000_000), 300)]
    inventory = _inventory(rng, ids)
    offers = []
    used = set()
    for scenario, quotas in QUOTAS.items():
        pool = [key for key, source in inventory.items()
                if key not in used and _eligible_source(source, scenario)]
        if len(pool) < sum(quotas):
            raise ValueError(f"Too few sources for {scenario}")
        rng.shuffle(pool)
        for supplier, count in zip("ABC", quotas, strict=True):
            for _ in range(count):
                key = pool.pop()
                used.add(key)
                product, steps = _offer(inventory[key], supplier, scenario)
                offers.append({"offer_id": ids.pop(), "source": key, "supplier": supplier,
                               "scenario": scenario, "steps": steps, "product": product})
    rng.shuffle(offers)
    catalog = [source for source in inventory.values() if source["catalog_id"] is not None]
    rng.shuffle(catalog)
    return {"inventory": inventory, "offers": offers,
            "catalog_order": [source["catalog_id"] for source in catalog]}


def validate(ledger):
    """Check construction invariants only. Never assign pair labels or review actions."""
    inventory, offers = ledger["inventory"], ledger["offers"]
    catalog = ledger["catalog_order"]
    retained = [row["catalog_id"] for row in inventory.values() if row["catalog_id"] is not None]
    if len(inventory) != 220 or len(catalog) != 200 or Counter(retained) != Counter(catalog):
        raise ValueError("Invalid catalog membership")
    families = Counter(row["family"] for row in inventory.values() if row["catalog_id"] is not None)
    removed = [row["family"] for row in inventory.values() if row["catalog_id"] is None]
    if (len(families) != 50 or set(families.values()) != {4}
            or len(set(removed)) != 20 or not set(removed) <= families.keys()):
        raise ValueError("Invalid family counts")
    ids = catalog + [offer["offer_id"] for offer in offers]
    if any(len(key) != 8 or not key.isascii() or not key.isdigit() for key in ids):
        raise ValueError("Invalid public ID")
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate public ID")
    identities = set()
    for row in inventory.values():
        product = row["product"]
        model = "".join(c for c in product["model"].casefold() if c.isalnum())
        identity = (model, product["condition"], product["description"].splitlines()[-1])
        if identity in identities:
            raise ValueError("Duplicate inventory variant")
        identities.add(identity)
    expected = {(name, supplier): n for name, counts in QUOTAS.items()
                for supplier, n in zip("ABC", counts, strict=True)}
    if Counter((o["scenario"], o["supplier"]) for o in offers) != expected:
        raise ValueError("Scenario count mismatch")
    used = set()
    for offer in offers:
        key, scenario = offer["source"], offer["scenario"]
        if key in used or key not in inventory or not _eligible_source(inventory[key], scenario):
            raise ValueError("Invalid source link")
        used.add(key)
        product, steps = _offer(inventory[key], offer["supplier"], scenario)
        if offer["product"] != product or offer["steps"] != steps:
            raise ValueError("Offer differs from recorded transformation")


def _csv(id_field, rows):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, [id_field, *FIELDS], lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({id_field: row[id_field], **row["product"]})
    return output.getvalue().encode("utf-8")


def _json(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def generate(directory):
    ledger = construct()
    validate(ledger)
    by_id = {row["catalog_id"]: row for row in ledger["inventory"].values()
             if row["catalog_id"] is not None}
    files = {
        "catalog.csv": _csv("catalog_id", (by_id[key] for key in ledger["catalog_order"])),
        "offers.csv": _csv("offer_id", ledger["offers"]),
        "construction.json": _json(ledger),
    }
    manifest = {
        "recipe": RECIPE, "seed": SEED, "python": platform.python_version(),
        "inventory": len(ledger["inventory"]), "catalog": len(by_id),
        "offers": len(ledger["offers"]),
        "sha256": {name: hashlib.sha256(data).hexdigest() for name, data in files.items()},
    }
    files["manifest.json"] = _json(manifest)
    directory.mkdir()
    for name, data in files.items():
        with (directory / name).open("xb") as file:
            file.write(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory under an existing private parent")
    args = parser.parse_args()
    try:
        generate(args.output)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Generation failed: {error}\n")


if __name__ == "__main__":
    main()
