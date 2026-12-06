# Why the FSC bread factor needs a source

Follow-up to the [wheat extraction pilot](README.md). This checks the provenance, tests separate milling and baking evidence, and exercises the actual FSC preprocessor on synthetic item-level trade. It does not replace the current factor.

## What the current lookup means

The [commit that introduced the factor table](https://github.com/mjpuma/FoodShockCascadeModel/commit/fdbd2c9903b00def17b774e427d83fb5b1d1277f) labels FAOSTAT item 20 (Bread) as 0.90 tonnes of wheat equivalent per tonne of bread. The entry and commit do not cite a derivation. The separate flour row assumes 0.78 tonnes of flour per tonne of wheat. Taken together and interpreted as a gross two-stage process, these imply 1/(0.90 × 0.78) = **1.425 tonnes of bread per tonne of flour**. This is an implication of those numbers, not proof of how the factor was originally chosen.

## Recovered extraction workbook and kcal inputs

The older [FoodTradeNetwork workbook](https://github.com/mjpuma/FoodTradeNetwork/blob/e4622694e04f4d32adf6fb15492e2d987d902930/ancillary/FoodCommodity_ForCarole_v5.xlsx) lists item 20 (bread) at **0.9085 t bread per t primary wheat** (`withData!D7`, repeated in `all!D7`), and item 16 (flour) at **0.79 t flour per t wheat**. The bread entry is stored as a number, not a formula. It equals 0.79 × 1.15, consistent with the flour entry and the midpoint of the FAO bread-yield range; this arithmetic does not prove the workbook author's derivation. The workbook was already [tracked in 2025](https://github.com/mjpuma/FoodTradeNetwork/commit/26014521c7ac9e68e4d5f2d49348c0a1c5597c0b).

The [virtual-water code](https://github.com/mjpuma/FoodTradeNetwork/blob/e4622694e04f4d32adf6fb15492e2d987d902930/water_footprint_analysis_v1.R#L578-L607) **divides** the product mass by the extraction rate to obtain primary crop mass. Applied to bread, 100 / 0.9085 = **110.07 t gross wheat equivalent**. FSC instead **multiplies** bread mass by its current 0.90 entry and obtains **90 t**. The close numbers on the two input tables make a rounded factor used in the wrong direction a plausible explanation. No source link or copied formula in the FSC introducing commit proves that lineage, and a gross extraction conversion remains distinct from co-product allocation.

The [legacy FSC calorie table](https://github.com/mjpuma/FoodShockCascadeModel/blob/a86222527d500071bbb54e5f3e73a450dbb6ab2b/ancillary/Wheat_Avg20152017cropcommodity_tradelist.csv) is separate: it lists **2.49 million kcal/t bread** and **3.34 million kcal/t wheat**. Their ratio is **0.746**. In the [FoodNutritionDB pilot records](pilot-energy-records.csv), the corresponding illustrative values are 2.66 and 3.27 million kcal/t, a ratio of **0.813**. Neither calorie ratio reproduces 0.90. An energy-equivalent ratio is not a measure of the grain physically required upstream.

## A second benchmark

- **Milling:** [USDA NASS, North American Flour Milling Products 2020 Summary, p. 4](https://esmis.nal.usda.gov/sites/default/release-files/n87100088/fx71bs63x/tq57pw69h/cairus21.pdf#page=4). U.S. production of 425.797 million hundredweight divided by 917.978 million bushels ground, using 100 lb per hundredweight and [60 lb per wheat bushel](https://www.ers.usda.gov/media/7780/ah-697.pdf?v=94694#page=45), yields **77.31%**. Excluding durum yields **77.19%**. These are aggregate realized ratios, not flour-specific recipe yields.
- **Baking:** [Belcar et al. (2022), Table 3](https://journal.pan.olsztyn.pl/pdf-147796-82194?filename=82194.pdf#page=7). Plain wheat control loaves in the Polish lab study produced 1.338, 1.348 and 1.380 tonnes of cooled bread per tonne of flour (published on a 15% flour-moisture basis). These are measurements for particular loaves, not a survey of traded bread.

Combining the U.S. aggregate milling ratio and those lab baking yields gives **93.7–96.7 tonnes of gross wheat equivalent per 100 tonnes of bread**, versus 90 t under FSC. The same U.S. milling ratio paired with the 1.30 upper yield in the [FAO wheat tree](https://www.fao.org/fileadmin/templates/ess/documents/methodology/tcf.pdf#page=722) gives 99.5 t. Conversely, 0.90 would require 1.437 t of cooled bread per tonne of flour at that milling ratio. This combination of independent evidence is a sensitivity, not a joint estimate or a calibration for U.S. or global trade. Bakers' recipes, ingredient shares, processing and moisture can change the factor; co-product allocation is a separate choice.

## What changing it would affect

The [FSC exporter](https://github.com/mjpuma/FoodShockCascadeModel/blob/a86222527d500071bbb54e5f3e73a450dbb6ab2b/main/export_inputs.py) multiplies item-level export quantities by commodity factors and then sums them to crop-level bilateral edges **before** its re-export treatment. This audit exercised that exact step. On a synthetic edge with 10,000 t of wheat grain and 5,000 t of bread, the three lab-based scenarios increase reported wheat-equivalent mass from 14,500 t to 14,687–14,834 t (+1.3% to +2.3%, before netting). See [the output CSV](bread-factor-audit.csv).

The existing wheat network no longer identifies the bread component on each edge. To measure historical impact, rerun from the same item-level FAOSTAT bilateral snapshot (including item 20), apply the same country crosswalk, and recalculate both the reported and netted edges. Only then compare country-level stock and shortage outcomes. Do not change 0.90 in production based on this audit.

### Reproduce the synthetic check

In a scratch directory containing [bread_factor_audit.py](bread_factor_audit.py), with Python, pandas and numpy:

```sh
fsc=https://raw.githubusercontent.com/mjpuma/FoodShockCascadeModel/a86222527d500071bbb54e5f3e73a450dbb6ab2b
curl -fsSLo exporter.py "$fsc/main/export_inputs.py"
curl -fsSLo fsc-factors.csv "$fsc/ancillary/mass_equivalent_factors.csv"
python3 bread_factor_audit.py
```
