# Cereal composition pilot: wheat, maize and rice

**Explorer update:** This audit records the initial screening behavior. The explorer now shows eligible USDA rows with blank derivation metadata and flags them. Dashes below describe the original screened snapshot; the underlying source values and model-review gate are unchanged.

**Status: candidate comparison for scientific review.** These are USDA food-composition observations, not conversion factors per tonne of harvested crop. This pilot does not approve values for WatershedFood, infer missing nutrients, or estimate food available for consumption.

## Traceable observations

Energy is kcal per 100 g of the named food as reported; protein is g per 100 g. The value in parentheses is the USDA food-nutrient observation ID. A dash means the observation was not retained by the public screening rule; it does not mean zero. The energy identifiers below refer to distinct definitions.

| Crop | USDA food and FDC ID | Energy, nutrient ID: value (observation ID) | Protein, nutrient 1003 |
|---|---|---|---|
| Wheat | [Hard red spring wheat, 168889](https://fdc.nal.usda.gov/food-details/168889/nutrients) | 1008: 329 (1396650) | — |
| Wheat | [Hard red winter wheat, 168890](https://fdc.nal.usda.gov/food-details/168890/nutrients) | 1008: 327 (1396767) | — |
| Wheat | [All-purpose unenriched white wheat flour, 169761](https://fdc.nal.usda.gov/food-details/169761/nutrients) | 1008: 364 (1467652) | — |
| Maize | [Unenriched yellow degermed cornmeal, 168929](https://fdc.nal.usda.gov/food-details/168929/nutrients) | 1008: 370 (1399897) | 7.11 (1399957) |
| Rice | [Raw unenriched long-grain white rice, 169756](https://fdc.nal.usda.gov/food-details/169756/nutrients) | 1008: 365 (1467262) | — |
| Rice | [Cooked unenriched long-grain white rice, 169757](https://fdc.nal.usda.gov/food-details/169757/nutrients) | 1008: 130 (1467323) | — |
| Rice | [Raw unenriched long-grain white rice, Foundation, 2512381](https://fdc.nal.usda.gov/food-details/2512381/nutrients) | 2047: 358.705 (31222744); 2048: 369.637321 (31222745) | 7.03885 (31222742) |

The Foundation rice record provides both Atwater general-factor energy (2047) and specific-factor energy (2048). Neither is substituted for the SR Legacy energy field (1008) or averaged with it. The two SR Legacy rice entries illustrate why preparation matters: applying 130 instead of 365 kcal per 100 g to the same mass of raw milled rice would understate its implied energy by about 64%. The two records are not a paired cooking experiment, and their ratio is not a cooking yield.

## Audit finding: blank derivation in the Legacy archive

The checksum-verified original SR Legacy ZIP contains protein for 168889 (15.4; record 1396672), 168890 (12.61; 1396755), 169761 (10.33; 1467697), 169756 (7.13; 1467237), and 169757 (2.69; 1467347). Each of those protein rows has a blank `derivation_id`; the public build correctly withholds them under its current allowlist. No blanket exception is warranted. First determine what USDA's documentation establishes about these rows, and distinguish missing derivation metadata from a value missing in the source.

## Gate before agricultural use

1. Confirm the mass and moisture basis for the exact crop data release. In particular, confirm whether the rice production field for the intended MapSPAM release is paddy mass before applying a milling rate.
2. Match the edible product and its composition to the conversion process: wheat grain to a defined flour grade, maize grain to a specified meal, and paddy rice to a specified milled product. Record geography, period, extraction rates and coproduct handling. One global rate per crop is not assumed.
3. Compare energy definitions and nutrient coverage across candidate sources. Keep missing values visible, trace omitted observations, and report the share of harvested mass covered. Use explicitly sourced ranges where processing yields vary.

Potential nutrient output per harvested tonne equals 10,000 × edible mass yield (kg/kg harvested) × concentration per 100 g of the matching edible food. The resulting unit is kcal or g per harvested tonne, respectively. Do not apply the edible conversion again if the production source already reports the same edible product by mass.

Sources: [FoodData Central download releases](https://fdc.nal.usda.gov/download-datasets/), [FoodNutritionDB build manifest](https://mjpuma.github.io/FoodNutritionDB/reference/manifest.json), [IFPRI MapSPAM 2020 v2r2 catalog](https://cgiar-climate-data-hub.github.io/catalog/spam2020/), and [FAO Food Balance Sheets Handbook: extraction rates and food composition](https://www.fao.org/4/X9892E/X9892E02.htm). USDA values were read from the published screened observations; withheld protein examples were cross-checked against the original 2018-04 ZIP pinned in the manifest.
