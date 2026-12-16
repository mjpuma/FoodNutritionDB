# FoodNutritionDB

<p align="center">
  <a href="https://mjpuma.github.io/FoodNutritionDB/"><img src="FoodNutritionDB%20Badge%20Logo.png" alt="FoodNutritionDB logo" width="640"></a>
</p>

**[Explore food composition](https://mjpuma.github.io/FoodNutritionDB/explorer.html)** · **[Browse grain equivalents](https://mjpuma.github.io/FoodNutritionDB/grain-equivalents.html)**

A reproducible research framework for food composition, agricultural commodity conversion and emergency nutrition.

## Scientific premise
Connect agricultural production to potential edible nutrient supply and population-level dietary requirements, while preserving food form, measurement basis, processing losses, source provenance and uncertainty.

## Status
Development repository, not a validated dataset release or operational feeding guide. The only approved model-ready conversion factors are the FAO-based energy factors for AgRichter Scale (`reference_metadata/model_energy_factors_fao_v1.json`); no other commodity conversion factors have yet been approved.

## Components
- USDA FoodData Central: Foundation Foods and SR Legacy, with source identifiers and derivation metadata.
- FAO nutrient conversion: the 2024 SUA workbook stays local, pending redistribution review. The primary cereal energy, protein and fat factors of the FAO Food Balance Sheets Handbook (2001), Annex I, are stored with citation (`reference_metadata/fao_fbs_handbook_2001_annex1_cereals.json`).
- Approved model input: `reference_metadata/model_energy_factors_fao_v1.json` (AgRichter Scale; MapSPAM crops and USDA PSD commodities, each traced to an Annex I row or a documented derivation).
- Commodity crosswalks: MapSPAM and FAOSTAT, with explicit harvested versus edible mass basis.
- [Grain-equivalent reference](docs/grain-equivalent-methods.md): sourced mass factors, extraction direction, scientific review, and matching FSC input tables.
- Emergency diet optimization: population-specific requirements, nutrient intervals, logistical constraints and transparent infeasibility diagnostics.

## Data governance
Scientific acceptance and redistribution permission are separate gates. Missing values are never zero. Censored measurements retain their limits. Historical unverified values are excluded. No private or restricted source files belong in Git history, CI artifacts or releases.

See [rights policy](docs/rights.md), [methods](docs/methods.md) and [roadmap](docs/roadmap.md).

## Sources
- USDA FoodData Central: https://fdc.nal.usda.gov/download-datasets/
- USDA data policy: https://fdc.nal.usda.gov/data-documentation/
- FAO/INFOODS: https://www.fao.org/infoods/

## Citation
See CITATION.cff. A versioned DOI is planned after scientific and legal release review. No DOI has yet been assigned.


## Commodity conversion and reporting

Use **metric tons** for mass and **MMT** for million metric tons. The grain-equivalent reference and the calorie composition reference answer different questions.

The [versioned energy reporter](docs/model-energy-reporting.md) adds illustrative kcal equivalents to FSC, WatershedFood, AgRichterScale and Virtual Water Trade reports without changing their inputs or model logic.

The [wheat, flour, and bread extraction pilot](docs/benchmarks/wheat-extraction/README.md) tests product energy, primary-crop equivalents, co-product accounting, and a FoodNutritionDB-based FSC unit check. It does not activate these factors in production modeling.

See [Research Model Connections](https://mjpuma.github.io/model-connections.html) for the cross-project map.
