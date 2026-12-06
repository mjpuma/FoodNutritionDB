# Grain equivalents in FoodNutritionDB

[Browse the grain-equivalent reference](grain-equivalents.html) or read its [versioned JSON](reference/grain_equivalents.json). This is a physical-mass reference, separate from the USDA food composition tables. Version 1.0.0 inventories the 22 commodity codes used in the current FSC factor table and provides 15 sourced candidates for 13 items. Other entries remain visible without an inferred factor.

## Basis and direction

Every candidate identifies the source product, target commodity basis, operation, source rate, evidence, and scope. Its **factor** always means:

> metric tons of target basis per metric ton of input product

Multiply input mass by that factor. Derive it from the source rate before use:

- **Direct processing output:** multiply by an output-per-input yield. At 0.67 metric tons of milled rice per metric ton of paddy, 100 metric tons of paddy become 67 metric tons of milled rice under that historical reference.
- **Back to primary grain:** divide by the product-per-primary yield. A bread yield of 0.9085 metric tons of bread per metric ton of wheat becomes a factor of about 1.1007 metric tons of wheat equivalent per metric ton of bread.
- **Same product basis:** use identity (1); do not mill already-milled rice a second time.

Gross primary-crop equivalents are not co-product allocations. For instance, the gross input estimated for germ and flour cannot simply be added for products from the same batch. These candidates are not recipes, calories, or evidence of substitution among crops. Calorie conversion instead uses an explicitly selected food composition observation; see the [calorie-reporting method](model-energy-reporting.md).

**Unit labels:** Write “metric tons” for the base mass unit and use **MMT** only for **million metric tons** (1 MMT = 1,000,000 metric tons). Existing machine keys such as `tonne_factor` in the FSC compatibility table and columns ending in `_mt` are retained; they do not mean MMT. Candidate coefficients themselves are mass ratios, not MMT.

## Review and FSC use

A reference candidate is not a production-approved coefficient. Each item has a separate review state:

| State | Interpretation |
|---|---|
| Blocked | No approved candidate. A number may be shown with its source and limitations for review; it cannot enter a reviewed FSC build. |
| Vetted | A dated, attributed scientific review selects a specific candidate for the stated basis and scope. |
| Excluded | A dated, attributed review says why an item is outside the model basis. This does not assert zero observed mass. |

The published 1.0.0 release has **no production approvals**. The old numeric lookup is retained as separately labeled compatibility information, not as a second source of scientific truth. The [original extraction pilot](benchmarks/wheat-extraction/README.md) and [bread audit](benchmarks/wheat-extraction/bread-factor-audit.md) show why those distinctions matter.

Export FSC's factor table and review registry together, from the same database version:

```sh
# Check the database without writing files.
python3 -m foodnutrition.grain_equivalents

# The initial registry can only be exported for review.
python3 -m foodnutrition.grain_equivalents --allow-review-draft --output /work/fsc/grain-review-v1

# After scientific review: omit --allow-review-draft, and pin the exact reviewed registry.
python3 -m foodnutrition.grain_equivalents --catalog /data/reviewed/grain_equivalents.json \
  --output /work/fsc/grain-reviewed-v1
```

Use the generated files as **a pair**: pass `mass_equivalent_factors.csv` to the [FSC exporter's](https://github.com/mjpuma/FoodShockCascadeModel/blob/6475970e944dad6a0db8b32a0114ddcf8705d5c4/docs/annual-inputs-and-provenance.md) `--factors` and `conversion_review.csv` to `--conversion-review`. Preserve `grain_registry_receipt.json` (registry and output hashes) and the exact registry file with the study archive. Never pass only the factor table from a review draft. A positive source row needing a blocked factor stops a reviewed build. Some model pathways use fixed coefficients, including the current rice implementation; FSC rejects a proposed profile if it does not match the actual effective conversion. Change the implementation and review the resulting basis explicitly in that case.

The JSON includes a small set of cited numerical facts and original arithmetic. It does not redistribute the FAO SUA nutrient workbook or imply approval to redistribute historical files. See [rights and release policy](rights.md).
