# FoodNutritionDB

<p align="center">
  <a href="https://mjpuma.github.io/FoodNutritionDB/"><img src="FoodNutritionDB%20Badge%20Logo.png" alt="FoodNutritionDB logo" width="640"></a>
</p>

**[Explore FoodNutritionDB](https://mjpuma.github.io/FoodNutritionDB/)**

A reproducible research framework for food composition, agricultural commodity conversion and emergency nutrition.

## Scientific premise
Connect agricultural production to potential edible nutrient supply and population-level dietary requirements, while preserving food form, measurement basis, processing losses, source provenance and uncertainty.

## Status
Development repository, not a validated dataset release or operational feeding guide. No model-ready commodity conversion factors have yet been approved.

## Components
- USDA FoodData Central: Foundation Foods and SR Legacy, with source identifiers and derivation metadata.
- FAO nutrient conversion: local acquisition and analysis only, pending redistribution review.
- Commodity crosswalks: MapSPAM and FAOSTAT, with explicit harvested versus edible mass basis.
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


## Reporting across models

The [versioned energy reporter](docs/model-energy-reporting.md) adds illustrative kcal equivalents to FSC, WatershedFood, AgRichterScale and Virtual Water Trade reports without changing their inputs or model logic.

See [Research Model Connections](https://mjpuma.github.io/model-connections.html) for the cross-project map.
