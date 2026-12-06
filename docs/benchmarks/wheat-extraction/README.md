# Wheat extraction and calorie-input pilot

**Scope:** A sourced, reproducible test for three commodity forms. This does not approve factors for production, replace FSC's current trade preprocessing, or turn FSC into a processed-food supply model.

## Two different quantities

For a loss of 100 metric tonnes of bread, the composition question is "how much food energy was in the bread?" The crop-equivalence question is "how much wheat would be needed to produce that bread under a stated process?" They use different inputs and answer different questions.

- **Product energy:** product tonnes × 10,000 × that product's kcal per 100 g. The [pinned FoodNutritionDB snapshot](https://github.com/mjpuma/FoodNutritionDB/tree/b59dea4b28dcf8c23aae79f33b7919d62662f114/docs/reference) provides the three illustrative USDA SR Legacy observations. Record IDs, derivation IDs and units are in [pilot-energy-records.csv](pilot-energy-records.csv). These foods are representative examples, not linked samples of one mill or bakery.
- **Gross wheat equivalent:** flour tonnes ÷ flour yield, or bread tonnes ÷ (flour yield × bread yield). The [FAO wheat commodity tree](https://www.fao.org/fileadmin/templates/ess/documents/methodology/tcf.pdf#page=722) lists 0.79 tonnes of flour per tonne of wheat as its historical world reference (range 0.70–0.90) and 1.00–1.30 tonnes of bread per tonne of flour. Bread yield can exceed one because it is product mass per flour mass, not extraction from the grain alone. The midpoint, 1.15, is an illustrative scenario, not an estimated average. These figures are not today's country-specific or product-specific factors.

| 100 tonnes of | Energy of the product | Gross wheat equivalent |
|---|---:|---:|
| Hard red winter wheat grain | 327 million kcal | 100.0 t |
| White unenriched flour | 364 million kcal | 126.6 t at 79% extraction |
| Commercial white bread | 266 million kcal | 110.1 t at 79% extraction and 1.15 bread yield |

Holding extraction at 79%, the published bread-yield range gives **97.4–126.6 t wheat equivalent** for 100 t bread. Allowing both historical FAO ranges to vary gives corner cases of **85.5–142.9 t**; those are not a confidence interval. The [FSC lookup](https://github.com/mjpuma/FoodShockCascadeModel/blob/bdef7d679062b842f616aecb3c3cd51d6f8b42bf/ancillary/mass_equivalent_factors.csv) assigns **90.0 t** for the same bread mass. That is lower than the fixed-extraction scenarios but within the broader corners. Treat the existing 0.90 factor as approximate, not as disproven or newly validated. Detailed [scenario results](extraction-scenarios.csv) retain product energy and gross crop mass as separate columns.

## Groundwater trade needs an additional step

[Dalin et al. (2017), Methods](https://discovery.ucl.ac.uk/id/eprint/1546903/1/Dalin_Groundwater_depletion_embedded.pdf#page=17), combines an inverse extraction rate with co-product weights, then traces re-exports back to the production origin before applying groundwater-depletion intensity. A gross requirement for one product is not that allocation. In a synthetic shared 100 t milling batch, separately inverting flour, bran and germ yields assigns 100 t to each line (300 t total); rescaling by their branch shares returns 100 t total. The [co-product check](co-product-check.csv) verifies this identity only, not the historical trade results or re-export attribution.

## What the FSC unit check establishes

Using the [pinned FSC code and actual 2020 wheat trade network](https://github.com/mjpuma/FoodShockCascadeModel/tree/bdef7d679062b842f616aecb3c3cd51d6f8b42bf), the pilot ran stock-then-split in tonnes and kcal for two U.S. wheat production shocks (100 t and 5%), with reserves closed and open. It converted production, reserves, trade, domestic use and the shock on the same hard red winter wheat basis, and scaled the 1-tonne tolerance to 3.27 million kcal. All four paired runs converged in the same number of iterations with matching positive trade links. After converting back, the largest difference across the checked state arrays was **3.83 × 10⁻⁸ t**. See the [run results](fsc-unit-check.csv).

This confirms the input conversion can preserve one crop's numerical behavior. It does not mean that bread, flour and wheat are interchangeable, nor does it simulate a disruption at a mill or bakery. To model a bread-supply shock directly, define the affected processing stage and how it connects to demand for flour and wheat. Preserve product rows before any crop aggregation. Do not convert already-caloric values again.

## Follow-up audit

The [bread factor audit](bread-factor-audit.md) traces the current coefficient, checks independent milling and baking evidence, and verifies how it changes a synthetic wheat-network edge.

## Reproduce

In a scratch copy of this benchmark directory, download the public pinned FoodNutritionDB snapshots and the existing FSC factor table (only the small findings are committed here):

```sh
nutrition=https://raw.githubusercontent.com/mjpuma/FoodNutritionDB/b59dea4b28dcf8c23aae79f33b7919d62662f114
fsc=https://raw.githubusercontent.com/mjpuma/FoodShockCascadeModel/bdef7d679062b842f616aecb3c3cd51d6f8b42bf
for f in foods observations manifest; do
  curl -fsSLo "$f.json" "$nutrition/docs/reference/$f.json"
done
curl -fsSLo energy-profile.json "$nutrition/reference_metadata/model_energy_factors_v1.json"
curl -fsSLo fsc-factors.csv "$fsc/ancillary/mass_equivalent_factors.csv"
python3 extraction_pilot.py
```

From the root of the pinned FSC checkout with R/dplyr installed, set `PILOT_OUTPUT` to the absolute scratch directory used above and run `Rscript "$PILOT_OUTPUT/fsc_unit_check.R"`.
