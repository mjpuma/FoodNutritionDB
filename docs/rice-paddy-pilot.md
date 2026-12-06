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

This example measures **potential edible output at the mill**, before accounting for allocation, trade, stock changes, or subsequent loss. It does not measure food available or consumed in the basin. 

## Cambodia-specific sensitivity

The [USDA FAS Cambodia report from 2018](https://apps.fas.usda.gov/newgainapi/api/report/downloadreportbyfilename?filename=Grain+and+Feed+Annual_Phnom+Penh_Cambodia_4-16-2018.pdf#page=2) revised its national milling rate from 64% to 61%. The [ASEAN agricultural outlook's 2026 milling-rate table](https://www.aptfsis.org/wp-content/uploads/2026/11/ACO-No.-36-Final.pdf#page=135) lists 64% for Cambodia. As national assumptions of different vintages, these support a Cambodia-specific sensitivity of 610–640 kg milled rice per tonne of paddy, or 2.2265–2.3360 million kcal and 43.49–45.63 kg protein using the same illustrative SR Legacy composition. They are not measurements for the Cambodian Mekong circa 2020. Confirm the geographic and period match, moisture convention, and treatment of edible broken rice before a formal basin run.


## Basin case: Cambodian Mekong

The [USDA FAS 2021 Cambodia report, Table 1](https://apps.fas.usda.gov/newgainapi/api/Report/DownloadReportByFileName?fileName=Grain+and+Feed+Annual_Phnom+Penh_Cambodia_04-01-2021.pdf#page=2) uses 61% for marketing years 2019/20 through 2021/22; its reported 2020/21 estimates of 5.783 million tonnes milled and 9.480 million tonnes rough also imply 61.0%. This is a contemporaneous national accounting assumption, not a measurement of Cambodian Mekong mills. Use 61% as the reference scenario and 64% as a sensitivity rather than assigning them equal evidentiary weight.

The archived WatershedFood national reconciliation table (linked above; Git blob `37851f1b7a8927d26d127e60237c5f422e41eef2`) has 9,419,707.86 tonnes of MapSPAM rice in the basin–Cambodia intersection and 11,140,432.72 tonnes nationally. It assigns 84.55% of national modeled paddy production to the basin, using the same MapSPAM product and country geometry for numerator and denominator. Calculations below assume a paddy basis, apply the named recovery once, and use the raw milled SR Legacy composition described above.

| Scenario | Recovery | Million tonnes potential raw milled output | Trillion kcal | Thousand tonnes protein, flagged USDA input |
|---|---:|---:|---:|---:|
| Circa-2020 national reference | 61% | 5.746 | 20.97 | 409.7 |
| Higher sensitivity | 64% | 6.029 | 22.00 | 429.8 |

Recovery is a multiplier on the **origin of production**, not a claim about where the crop is milled or consumed. When recovery and composition are common to the basin and the rest of Cambodia, the basin's share of potential milled output stays 84.55%: the factors cancel. Assigning the two recovery rates to the basin and the rest of Cambodia in opposite directions gives a scenario range of 83.92%–85.17%. That is a two-rate sensitivity, not a confidence interval. No allocation to exports, feed, stocks, or local diets is modeled.

Before treating the nutrient quantities as more than scenario estimates, verify moisture compatibility, edible broken rice recovery and the relevance of the selected rice composition to Cambodian varieties. This case does not alter WatershedFood inputs or results.


## U.S. benchmark: Mississippi basin

USDA's [October 2021 WASDE, U.S. Rice Supply and Use, p. 14](https://esmis.nal.usda.gov/sites/default/release-files/3t945q76s/cc08jf37b/vx022d918/wasde1021.pdf#page=14) reports 227.6 million U.S. hundredweight of rough rice for 2020/21, or 10.324 million metric tonnes (100 lb per hundredweight). That agrees with the archived 2020 FAOSTAT denominator of 10.320 million tonnes to about 0.04%. The circa-2020 MapSPAM U.S. total of 9.137 million tonnes is instead close to the 2019–2021 FAOSTAT average of 9.127 million tonnes (0.11% higher). This supports the paddy basis and shows why comparing unlike time windows can produce an apparent disagreement. It does not validate spatial allocation.

WASDE uses a **70% total milling yield**, which includes whole and broken kernels. The [University of Arkansas 2020 Rice Research Verification Program, report pp. 19–20](https://bpb-us-e1.wpmucdn.com/wordpressua.uark.edu/dist/3/599/files/2025/10/676_BR_Wells_Arkansas_Rice_Research_Studies_2020.pdf) reported **69% total milled rice and 60% head rice** on average across nine program fields. The Arkansas fields support the plausibility of the national accounting assumption, but are not a representative basin sample. Head-rice recovery is a different endpoint.

The [WatershedFood integrated grain table](https://github.com/mjpuma/WatershedFood/blob/main/watershed_report/tables/integrated_grain_rows.csv) (Git blob `0a88b164ae9c8fcdfe2809a964ce16abf362d9a7`) assigns 5,626,240.00 tonnes of modeled rough rice to the U.S. Mississippi basin. Applying the same composition record used in the Cambodia experiment isolates the recovery effect; it does not establish that the USDA composite represents each locally grown variety.

| Scenario | Milling recovery | Million tonnes potential raw milled rice | Trillion kcal, illustrative |
|---|---:|---:|---:|
| Arkansas nine-field mean | 69% | 3.882 | 14.17 |
| USDA U.S. accounting rate | 70% | 3.938 | 14.38 |

For a stronger spatial test, intersect the same watershed polygon with county boundaries and reconcile MapSPAM values against matching 2019–2021 NASS county reports, beginning with [Arkansas’s published 2020–2021 rice estimates](https://www.nass.usda.gov/Statistics_by_State/Arkansas/Publications/County_Estimates/2020-2021/21_AR_rice.pdf) and its 2019 estimates. Use full counties to anchor the comparison, flag split counties and withheld estimates, and avoid assuming uniform within-county production. Check whether the same county estimates informed MapSPAM before treating agreement as independent validation. Do not transfer the U.S. recovery to Cambodia.

The follow-up [Arkansas county benchmark](benchmarks/arkansas-rice.md) compares the raster with three-year USDA county estimates on whole county geometries.
