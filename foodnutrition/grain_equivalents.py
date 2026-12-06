"""Validate the FoodNutritionDB grain reference and export FSC review inputs.

A reference candidate is evidence, not approval. The approved selection, its
operation, and the matching model multiplier are generated from the same row.
Legacy coefficients accompany blocked rows only for compatibility; FSC's
review gate must refuse any positive input that would use one.
"""
from __future__ import annotations

import argparse
import csv
from datetime import date
from decimal import Decimal, InvalidOperation, localcontext
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

CATALOG = Path(__file__).resolve().parents[1] / "docs/reference/grain_equivalents.json"
UNITS = "metric_tons_target_per_metric_ton_input"
FACTOR_COLUMNS = ("crop", "cropid", "item", "in_production", "tonne_factor", "note")
REVIEW_COLUMNS = ("crop", "cropid", "status", "tonne_factor", "product_form", "target_basis",
                  "source", "reason", "reviewed_by", "reviewed_on", "operation", "source_rate")


def _text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be nonblank text")
    return value


def _number(value, label):
    if not isinstance(value, str):
        raise ValueError(f"{label} must be a decimal string")
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{label} is not a decimal: {value!r}") from exc
    if not result.is_finite() or result < 0:
        raise ValueError(f"{label} must be finite and nonnegative")
    return result


def _source(value, label):
    text = _text(value, label)
    url = urlsplit(text)
    if url.scheme != "https" or not url.hostname or url.username or url.password:
        raise ValueError(f"{label} must be a public-form HTTPS reference")
    return text


def multiplier(operation, rate):
    """Return target mass / input mass, never an energy-density ratio."""
    x = _number(rate, "source_rate")
    if x <= 0:
        raise ValueError("source_rate must be positive")
    with localcontext() as ctx:
        ctx.prec = 36
        if operation == "identity":
            if x != 1:
                raise ValueError("identity requires source_rate 1")
            return x
        if operation == "multiply":
            return x
        if operation == "divide":
            return 1 / x
    raise ValueError(f"Unrecognized operation: {operation!r}")


def validate(catalog):
    if catalog.get("schema_version") != 1 or catalog.get("factor_units") != UNITS:
        raise ValueError("Unrecognized grain registry format or unit basis")
    if not re.fullmatch(r"\d+\.\d+\.\d+", _text(catalog.get("version"), "version")):
        raise ValueError("Catalogue version must be major.minor.patch")
    if catalog.get("units") != {
        "display_mass":"metric tons", "million_metric_tons":"MMT", "metric_tons_per_MMT":1000000
    }:
        raise ValueError("Invalid display unit convention")
    items = catalog.get("items")
    if not isinstance(items, list) or not items:
        raise ValueError("Empty grain registry")
    seen_items, seen_candidates = set(), set()
    for row in items:
        code = row["cropid"]
        if type(code) is not int or code <= 0 or code in seen_items:
            raise ValueError(f"Invalid or duplicate FAOSTAT item code: {code!r}")
        seen_items.add(code)
        if row["crop"] not in {"rice","wheat","maize","soybean"}:
            raise ValueError(f"Item {code}: invalid crop family")
        for key in ("item", "input_form", "target_basis"):
            _text(row[key], f"Item {code} {key}")
        if type(row["in_production"]) is not bool:
            raise ValueError(f"Item {code}: in_production must be boolean")
        _number(row["legacy_factor"], f"Item {code} legacy factor")
        _source(row["legacy_factor_source"], f"Item {code} legacy source")
        candidates = row["candidates"]
        if not isinstance(candidates, list):
            raise ValueError(f"Item {code}: candidates must be a list")
        selected = set()
        for candidate in candidates:
            key = _text(candidate["id"], f"Item {code} candidate id")
            if key in seen_candidates:
                raise ValueError(f"Duplicate candidate id {key!r}")
            seen_candidates.add(key)
            selected.add(key)
            _text(candidate["scope"], f"{key} scope")
            _text(candidate["evidence"], f"{key} evidence")
            _text(candidate["source"]["title"], f"{key} source title")
            _source(candidate["source"]["url"], f"{key} source URL")
            actual = _number(candidate["factor"], f"{key} factor")
            expected = multiplier(candidate["operation"], candidate["source_rate"])
            if actual <= 0 or abs(actual - expected) > Decimal("0.0000000000005"):
                raise ValueError(f"{key}: factor contradicts source rate or direction")
        review = row["review"]
        state = review["status"]
        _text(review["reason"], f"Item {code} review reason")
        if state == "blocked":
            if review["selected_candidate"] is not None:
                raise ValueError(f"Item {code}: blocked review cannot select a model factor")
        elif state in {"vetted", "excluded"}:
            _text(review["reviewed_by"], f"Item {code} reviewer")
            stamped = _text(review["reviewed_on"], f"Item {code} review date")
            if date.fromisoformat(stamped).isoformat() != stamped:
                raise ValueError(f"Item {code}: use a YYYY-MM-DD review date")
            if state == "vetted" and review["selected_candidate"] not in selected:
                raise ValueError(f"Item {code}: vetted factor must select a sourced candidate")
            if state == "excluded":
                if row["in_production"] or review["selected_candidate"] is not None:
                    raise ValueError(f"Item {code}: invalid exclusion")
                _source(review.get("source"), f"Item {code} exclusion source")
        else:
            raise ValueError(f"Item {code}: unknown review status {state!r}")
    return catalog


def load(path=CATALOG):
    return validate(json.loads(Path(path).read_bytes()))


def fsc_tables(catalog):
    """Compile the effective multipliers and scientific review rows together."""
    validate(catalog)
    factors, reviews = [], []
    for item in catalog["items"]:
        review = item["review"]
        state = review["status"]
        effective = item["legacy_factor"]
        declared, operation, source_rate = "", "", ""
        source = item["candidates"][0]["source"]["url"] if item["candidates"] else item["legacy_factor_source"]
        factor_note = "Archived compatibility value only. Blocked in the reviewed FSC workflow."
        if state == "vetted":
            pick = next(c for c in item["candidates"] if c["id"] == review["selected_candidate"])
            effective = declared = pick["factor"]
            source, operation, source_rate = pick["source"]["url"], pick["operation"], pick["source_rate"]
            factor_note = f"FoodNutritionDB {catalog['version']}, selected candidate {pick['id']}."
        elif state == "excluded":
            effective = declared = "0"
            operation, source = "exclude", review["source"]
            factor_note = "Excluded by documented review. Not a physical zero."
        factors.append(dict(crop=item["crop"],cropid=item["cropid"],item=item["item"],
                             in_production=int(item["in_production"]),tonne_factor=effective,note=factor_note))
        reviews.append(dict(crop=item["crop"],cropid=item["cropid"],status=state,tonne_factor=declared,
                            product_form=item["input_form"],target_basis=item["target_basis"],source=source,
                            reason=review["reason"],reviewed_by=review["reviewed_by"] or "",
                            reviewed_on=review["reviewed_on"] or "",operation=operation,source_rate=source_rate))
    return factors, reviews


def export(catalog_path, output, *, allow_review_draft=False):
    raw = Path(catalog_path).read_bytes()
    catalog = validate(json.loads(raw))
    factors, reviews = fsc_tables(catalog)
    counts = {state: sum(r["status"] == state for r in reviews) for state in ("blocked","vetted","excluded")}
    if not counts["vetted"] and not allow_review_draft:
        raise ValueError("No model-approved factors. Use --allow-review-draft for review only.")
    target = Path(output)
    target.mkdir(parents=True, exist_ok=False)
    output_hashes = {}
    for name, columns, rows in (
        ("mass_equivalent_factors.csv", FACTOR_COLUMNS, factors),
        ("conversion_review.csv", REVIEW_COLUMNS, reviews),
    ):
        p = target / name
        with p.open("x", encoding="utf-8", newline="") as fp:
            out = csv.DictWriter(fp, fieldnames=columns, lineterminator="\n")
            out.writeheader()
            out.writerows(rows)
        output_hashes[name] = hashlib.sha256(p.read_bytes()).hexdigest()
    receipt = dict(schema_version=1,grain_registry_version=catalog["version"],grain_registry_sha256=hashlib.sha256(raw).hexdigest(),
                   status="review_draft" if not counts["vetted"] else "contains_reviewed_selections",
                   review_counts=counts,files=output_hashes)
    (target/"grain_registry_receipt.json").write_text(json.dumps(receipt,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    return receipt


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--catalog", type=Path, default=CATALOG)
    p.add_argument("--output", type=Path, help="new output directory for the matching FSC factor and review CSVs")
    p.add_argument("--allow-review-draft", action="store_true", help="export an unapproved registry for review only")
    args = p.parse_args()
    try:
        if args.output:
            print(json.dumps(export(args.catalog, args.output, allow_review_draft=args.allow_review_draft),sort_keys=True))
        else:
            d = load(args.catalog)
            print(f"Grain registry {d['version']}: {len(d['items'])} items, "
                  f"{sum(len(row['candidates']) for row in d['items'])} sourced candidates.")
    except (ValueError, OSError, KeyError, TypeError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
