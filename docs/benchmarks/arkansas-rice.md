# Arkansas county benchmark: rough-rice production

**Result.** Statewide MapSPAM v2r2 estimates **4.269 million metric tonnes**, vs. **4.286 million** from the 2019–2021 mean of the published USDA NASS state totals (−0.40%). Comparison to 2020 alone would show about −12.9%. The three-year match is therefore important.

Fourteen counties had an individually disclosed estimate in all three annual columns. They represent **65.1%** of statewide NASS production on the matched-window basis. Within that set, MapSPAM was **0.74% lower in aggregate**; every county was within 20%, county median absolute percentage error was **7.63%**, and Spearman rank correlation was **0.921**. The largest relative discrepancies were Jackson County (−16.8%) and Woodruff County (+15.6%). The data and analysis describe Arkansas rough rice, not total U.S. rice or the accuracy of every individual raster cell.

## Inputs and accounting

- MapSPAM v2r2: [CGIAR release catalog](https://cgiar-climate-data-hub.github.io/catalog/spam2020/), [production COG](https://digital-atlas.s3.amazonaws.com/cdh/data/mapspam2020-v2r2/cog/spam2020-production-all.tif) and [crop keys](https://digital-atlas.s3.amazonaws.com/cdh/data/mapspam2020-v2r2/crop-codes.json). Rice is band 2, total production over all production systems, metric tonnes per native cell. Raster SHA-256: `4c23250fd780bab4d8193ecfea6f6b0f5fbc080fc41ee1e56166b5e1d133c8c2`; crop-key SHA-256: `fe40d4c8005dfa424a53b63f1136bfb0487f3bb18a524bf2756d69a028906d57`.
- Counties: [2021 Census TIGER/Line county polygons](https://catalog.data.gov/dataset/tiger-line-shapefile-2021-nation-u-s-counties-and-equivalent-entities), Arkansas state FIPS 05, 75 counties. ZIP SHA-256: `26890ff92275ff1392cd205c7021ba510b7f63f2ff985ca327b9f5fd5e9ecc90`. County keys are Census GEOIDs; the published NASS label “Saint Francis” is matched to Census “St. Francis.”
- NASS: [2018–2019 Arkansas rice county estimates, released March 2020](https://cdm16039.contentdm.oclc.org/digital/api/collection/p266101coll7/id/51979/download#page=1) and [2020–2021 estimates, released March 2022](https://www.nass.usda.gov/Statistics_by_State/Arkansas/Publications/County_Estimates/2020-2021/21_AR_rice.pdf#page=1). The [transcribed input](../../reference_metadata/arkansas_nass_rice_2019_2021.json) uses the production columns in U.S. hundredweight (1 cwt = 0.045359237 metric tonnes). In these tables a printed footnote marker `1` means included in an aggregate, not one hundredweight. Unavailable county-years are null, never zero. The 2019 statewide total is copied in directly; its pooled residual is not used as an individual county.
- Fractional allocation: intersect native raster cells with the original county polygons in geographic coordinates; densify intersections and parent cells before measuring area in EPSG:5070. Multiply each positive reported cell's production by its county area fraction. This assumes uniform allocation **inside a shared raster cell**, not uniform production within counties. Nodata and zero cells are not positive reported production. Compare the sum across all 75 counties with a separate state-union calculation. Difference was 0.000074 tonnes; maximum cell coverage difference was 2.93×10⁻⁷.
- No extrapolation: results for the 14 counties are conditional on three years of publication. The rest are retained in the statewide result, not individually validated. The remainder after removing the matched set is 1.498 million tonnes modeled versus 1.495 million tonnes NASS, but this aggregate does not validate its constituent counties.

## Interpretation and next spatial test

This supports **county-scale reconciliation** against published NASS totals across the disclosed Arkansas subset. It is not necessarily independent: MapSPAM uses agricultural statistics, and whether these specific NASS county values entered the Arkansas allocation has not been established. It also does not validate the Mississippi boundary overlay. For that, use the original watershed geometry, count fully contained counties separately, and treat split counties as partial observations; their NASS county totals cannot be assigned in proportion to area without new evidence. Crop-specific field masks can test location within split counties, not supply independent production tonnage by themselves.

[County output](arkansas_rice_counties.csv) · [Summary JSON](arkansas_rice_summary.json) · [Reproduction script](../../scripts/arkansas_rice_benchmark.py)

Run with Python 3.12 and rasterio, GeoPandas, Shapely 2.1+, pyproj, SciPy and pandas; unzip the Census archive before running:

```sh
python scripts/arkansas_rice_benchmark.py production.tif crop-codes.json tl_2021_us_county.shp reference_metadata/arkansas_nass_rice_2019_2021.json results
```
