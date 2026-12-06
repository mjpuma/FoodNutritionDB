"""Append illustrative kcal equivalents to model outputs; never edit source CSVs."""
import argparse
import csv
import json
import math
from pathlib import Path

FACTORS = Path(__file__).resolve().parents[1] / "reference_metadata/model_energy_factors_v1.json"
FSC_FIELDS = (
    "production_loss_mt", "world_consumption_loss_mt", "direct_consumption_loss_mt",
    "abroad_consumption_loss_mt", "consumption_loss_mt",
)
FSC_FORMS = {"rice_milled": "rice_milled", "wheat": "wheat_grain", "maize": "maize_grain"}
TRADE_KEYS = ("ReporterISO3", "PartnerISO3", "cropid", "year", "element")
TRADE_COLUMNS = (*TRADE_KEYS, "value", "Extraction_Rate", "value_primary", "source_water_rows")
REPORT_FIELDS = (
    "energy_status", "energy_measure", "energy_input_basis", "energy_input_t",
    "energy_composition_basis_t", "energy_recovery_fraction", "energy_recovery_source", "energy_paddy_scenario",
    "energy_equivalent_kcal", "energy_factor_kcal_per_100g", "energy_fdc_food_id",
    "energy_fdc_observation_id", "energy_fdc_nutrient_id", "energy_fdc_release",
    "energy_fdc_archive_sha256", "energy_factors_version",
)

def number(value):
    try:
        x = float(value)
    except (ValueError, TypeError):
        return None
    return x if math.isfinite(x) and x >= 0 else None

def flag(value):
    return str(value or "").strip().lower() in {"t", "true", "1"}

def annotate(row, mode, factors, column, scenario):
    out = {key: "" for key in REPORT_FIELDS}
    out.update(energy_measure=column, energy_factors_version=factors["version"], energy_paddy_scenario=scenario or "")
    crop = (row.get("crop") or "").strip().lower()
    if mode == "fsc":
        if row.get("converged") and not flag(row["converged"]):
            return {**row, **out, "energy_status": "skipped_nonconverged"}
        key = FSC_FORMS.get(crop)
        fraction = 1.0
        recovery_source = ""
        basis = "milled_rice_t" if key == "rice_milled" else "grain_equivalent_t"
        status = "illustrative_composition_equivalent"
        if not key:
            return {**row, **out, "energy_status": "unsupported_crop_or_basis"}
    elif mode == "watershed":
        if row["variable"] != "production" or row["technology"] != "all":
            return {**row, **out, "energy_status": "not_total_production"}
        if flag(row["is_residual"]):
            return {**row, **out, "energy_status": "unassigned_boundary_residual"}
        iso = (row["iso3_clean"] or "").strip().upper()
        if not iso:
            return {**row, **out, "energy_status": "missing_country_code"}
        if crop != "rice":
            return {**row, **out, "energy_status": "unsupported_harvest_to_edible_form"}
        recovery = factors["paddy_scenarios"][scenario].get(iso)
        if not recovery:
            return {**row, **out, "energy_status": "missing_country_recovery"}
        key = "rice_milled"
        fraction = recovery["fraction"]
        recovery_source = recovery["source"]
        basis = "paddy_rice_t"
        status = "illustrative_potential_milled_output"
    elif mode == "agrichter":
        if row["role"] != "national_or_territorial_production_not_an_event_loss":
            return {**row, **out, "energy_status": "not_national_production_context"}
        if row["presence"] != "production_value" or row["production_unit"] != "t":
            return {**row, **out, "energy_status": "missing_production_or_wrong_unit"}
        key = {("15", "wheat"): "wheat_grain", ("56", "maize"): "maize_grain"}.get((row["item_code"], crop))
        if not key:
            return {**row, **out, "energy_status": "unsupported_historical_crop_or_basis"}
        fraction = 1.0
        recovery_source = ""
        basis = "national_production_grain_t"
        status = "illustrative_national_production_not_event_loss"
    elif mode == "virtualwater":
        key = {"15": "wheat_grain", "31": "rice_milled", "56": "maize_grain"}.get(row["cropid"])
        if not key:
            return {**row, **out, "energy_status": "unsupported_trade_commodity_form"}
        fraction = 1.0
        recovery_source = ""
        basis = "original_bilateral_export_commodity_t"
        status = "illustrative_shipment_equivalent_not_consumption"
    else:
        raise ValueError(f"unknown adapter: {mode}")

    value = number(row[column])
    if value is None:
        return {**row, **out, "energy_status": "missing_or_invalid_mass"}
    source = factors["factors"][key]
    composition_t = value * fraction
    energy = composition_t * source["kcal_per_100g"] * 10_000
    if not math.isfinite(energy):
        raise ValueError("energy calculation overflow")
    out.update(
        energy_status=status, energy_input_basis=basis, energy_input_t=value,
        energy_composition_basis_t=composition_t, energy_recovery_fraction=fraction,
        energy_recovery_source=recovery_source, energy_equivalent_kcal=energy,
        energy_factor_kcal_per_100g=source["kcal_per_100g"], energy_fdc_food_id=source["food_id"],
        energy_fdc_observation_id=source["observation_id"], energy_fdc_nutrient_id=factors["nutrient_id"],
        energy_fdc_release=factors["source"], energy_fdc_archive_sha256=factors["source_archive_sha256"],
    )
    return dict(row, **out)

def unique_shipments(rows):
    # The reviewed Virtual Water pipeline converts original FAOSTAT tonnes to
    # primary-equivalent kg before repeating each shipment across water types.
    groups = {}
    for row in rows:
        key = tuple(row[k] for k in TRADE_KEYS)
        quantity, recovery, primary = (number(row[k]) for k in ("value", "Extraction_Rate", "value_primary"))
        if (not all(key) or row["element"] != "Export Quantity" or not row["Water_Type"]
                or quantity is None or not recovery or primary is None
                or not math.isclose(primary, quantity / recovery * 1000, rel_tol=1e-8, abs_tol=1e-5)):
            raise ValueError("unexpected Virtual Water flow schema or inconsistent tonne-to-kg quantities")
        if key not in groups:
            groups[key] = ({k: row[k] for k in TRADE_COLUMNS[:-1]}, set())
        original, types = groups[key]
        if (row["Water_Type"] in types or any(number(original[k]) != number(row[k])
                for k in ("value", "Extraction_Rate", "value_primary"))):
            raise ValueError("ambiguous repeated Virtual Water shipment; refusing to sum it")
        types.add(row["Water_Type"])
    return [dict(row, source_water_rows=len(types)) for row, types in groups.values()]

def report(mode, input_path, output_path, mass_column=None, scenario=None):
    factors = json.loads(FACTORS.read_text())
    if mode == "fsc":
        column = mass_column or "production_loss_mt"
        if column not in FSC_FIELDS or scenario is not None:
            raise ValueError("FSC needs a supported metric-ton loss field and no paddy scenario")
        required = {"crop", column}
    elif mode == "watershed":
        if mass_column is not None or scenario not in factors["paddy_scenarios"]:
            raise ValueError("WatershedFood needs an explicit paddy scenario and uses production value")
        column = "value"
        required = {"basin", "intersection_id", "crop", "variable", "technology", "value", "iso3_clean", "is_residual"}
    elif mode == "agrichter":
        if mass_column is not None or scenario is not None:
            raise ValueError("AgRichter uses the archived national production field and no paddy scenario")
        column = "production_t"
        required = {"event_id", "area_code", "item_code", "crop", "year", column, "production_unit", "presence", "role"}
    elif mode == "virtualwater":
        if mass_column is not None or scenario is not None:
            raise ValueError("Virtual Water uses the original shipment quantity and no paddy scenario")
        column = "value"
        required = set(TRADE_COLUMNS[:-1]) | {"Water_Type"}
    else:
        raise ValueError(f"unknown adapter: {mode}")
    if input_path.resolve() == output_path.resolve() or output_path.exists():
        raise ValueError("write to a new report path; source files are never overwritten")
    with input_path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        if len(set(fields)) != len(fields) or not required.issubset(fields) or set(fields).intersection(REPORT_FIELDS):
            raise ValueError(f"unexpected or already annotated CSV schema; expected {sorted(required)}")
        rows = []
        for raw in reader:
            if None in raw or any(value is None for value in raw.values()):
                raise ValueError("malformed CSV row")
            rows.append(raw)
    if mode == "virtualwater":
        rows = unique_shipments(rows)
        fields = list(TRADE_COLUMNS)
    rows = [annotate(row, mode, factors, column, scenario) for row in rows]
    if not rows:
        raise ValueError("input CSV is empty")
    with output_path.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, [*fields, *REPORT_FIELDS])
        writer.writeheader()
        writer.writerows(rows)
    return rows

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["fsc", "watershed", "agrichter", "virtualwater"])
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--mass-column", choices=FSC_FIELDS)
    parser.add_argument("--paddy-scenario")
    args = parser.parse_args()
    try:
        rows = report(args.mode, args.input, args.output, args.mass_column, args.paddy_scenario)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    n = sum(str(row["energy_status"]).startswith("illustrative_") for row in rows)
    print(f"Wrote {len(rows)} rows; {n} converted, {len(rows) - n} left unconverted with a reason.")

if __name__ == "__main__":
    main()
