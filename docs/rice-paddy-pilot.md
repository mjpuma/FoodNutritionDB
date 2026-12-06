# Rice pilot: harvested paddy to raw milled composition

**Status: worked sensitivity example, not an approved WatershedFood factor.**

## Which mass is being measured?

The [CGIAR catalog for MapSPAM2020 v2r2](https://cgiar-climate-data-hub.github.io/catalog/spam2020/) calls the crop `rice` and defines production in tonnes, without specifying paddy in the crop label. [IFPRI describes the release's crop statistics](https://www.ifpri.org/blog/webinar-launching-spam2020-latest-innovation-global-crop-mapping/) as circa-2020, using 2019–2021 averages and sources including FAOSTAT. The [WRI MAPSPAM FAOSTAT commodity table](https://github.com/wri/MAPSPAM/blob/master/FAO/FAOSTAT_crops_items.csv) defines item 27 as paddy rice. This table supports the interpretation but does not establish the crop basis for every input in v2r2.

The [WatershedFood national reconciliation table](https://github.com/mjpuma/WatershedFood/blob/main/watershed_report/tables/national_faostat_agreement.csv) provides a numerical check. National MapSPAM divided by 2019–2021 FAOSTAT paddy production was 0.973 in Bangladesh, 0.996 in Pakistan, 0.982 in Cambodia, 0.980 in Vietnam and 1.001 in the United States. Those ratios support a paddy-mass interpretation rather than already-milled mass. This is source reconciliation, not independent validation: FAOSTAT can inform the MapSPAM estimates. For a production join, retain the explicit paddy-basis evidence requirement and flag country exceptions.

## Worked case: one tonne of paddy

Use the [USDA SR Legacy raw, unenriched, long-grain white rice record (FDC 169756)](https://fdc.nal.usda.gov/food-details/169756/nutrients): 365 kcal and 7.13 g protein per 100 g raw milled rice (records 1467262 and 1467237). The protein source row has blank derivation metadata; the explorer flags it. The [FAO balance-sheet example](https://www.fao.org/4/X9892E/X9892E03.htm) uses 67%; the [FAO rice milling discussion](https://www.fao.org/4/ac344e/ac344e.htm) supplies examples supporting nearby 65% and 70% total white-rice/broken-rice scenarios. These are illustrative sensitivities, not universal recoveries. The high case assumes edible broken kernels are counted with milled rice; head rice alone is a different output.

| Milling recovery scenario | kg raw milled rice | Million kcal | kg protein, flagged USDA input |
|---:|---:|---:|---:|
| 65% | 650 | 2.3725 | 46.34 |
| 67% | 670 | 2.4455 | 47.77 |
| 70% | 700 | 2.5550 | 49.91 |

Multiply harvested tonnes by the compatible milling recovery and by the concentration of the resulting raw milled food. Retain input and output moisture bases; apply the conversion only once. As a separate composition check at 67% recovery, the [Foundation record 2512381](https://fdc.nal.usda.gov/food-details/2512381/nutrients) gives 2.403 million kcal using general Atwater factors and 2.477 million using specific factors; its retained protein value gives 47.16 kg. Neither energy definition is substituted into, or averaged with, the SR Legacy case.

This example measures **potential edible output at the mill**, before accounting for allocation, trade, stock changes, or subsequent loss. It does not measure food available or consumed in the basin. The next empirical gate is to obtain an applicable milling yield and moisture convention for one basin–country case, such as the Cambodian Mekong, before running any basin-level scenario.
