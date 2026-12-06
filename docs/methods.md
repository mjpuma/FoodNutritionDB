# Scientific methods

Use source nutrient identifiers, units, exact food descriptions, measurement basis, release and observation identifiers. Do not collapse distinct Atwater energy definitions, dry versus fresh mass, cooked versus raw foods or nutrient chemical forms.

## Zero and missing values

A missing observation is unknown. A zero associated with positive limit of quantification is a censored interval [0, LOQ], not exact zero. A reported zero without LOQ requires documented evidence before it may be treated as exact. The explorer retains positive USDA observations with a blank derivation identifier when all other screening checks pass. It displays them as derivation not documented, preserves the blank source identifier, and reports their count as a subset of accepted rows. Nonblank unsupported derivations remain excluded. Inclusion in the explorer does not approve the row for modeling; review the sources, measurement basis and intended use when constructing model inputs.

The interval utilities in this repository are not an approval engine: input evidence and its provenance must be reviewed externally. No inference from food names alone is permitted.

## Agricultural accounting

Potential nutrient quantity = harvested mass × documented edible output per harvested mass × nutrient concentration of the matching edible output. Apply each conversion once. Explicitly model processing coproducts and avoid double counting. Unmapped crops are unknown, not zero. Publish mass coverage and sensitivity to omitted crops.

## Emergency diet optimization

Use population-specific nutrient requirements, lower and upper constraints, food supply bounds and logistics constraints. Requirements must be explicitly sourced and appropriate for the population. For conservative adequacy, use lower composition bounds for minimum constraints and upper composition bounds for maximum constraints. Missing values must not be silently replaced by zero. Report infeasibility, achieved constraints and assumptions; never present the optimization as an individual feeding prescription.

## Acceptance gates

1. Source identity and rights.
2. Units, food form, measurement basis and derivation.
3. Quantitative diagnostics and evidence review.
4. Application-specific mapping approval.
5. Release checks and independent scientific review.

The software currently implements interval classification and a generic robust linear program; no real emergency diet or crop factor is approved.


### USDA release identities

The public build verifies the SHA-256 of each pinned USDA archive before processing it. The Foundation and SR Legacy dictionaries differ for nutrient identifiers 1063, 1406, 1408, 2000, 2061 and 2062. Their analytical keys are qualified by dataset so these observations are not treated as equivalent. The original USDA ID remains in `source_nutrient_id`. This is a source-screened reference, not a harmonized nutrient crosswalk.
