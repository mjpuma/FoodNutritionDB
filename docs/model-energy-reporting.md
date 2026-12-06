# Add kcal equivalents to model reports

This opt-in Python 3 command writes a **new CSV** next to a model's existing output. It does not change or run a solver, rewrite input files, or require a live database connection. These are illustrative food-composition equivalents. They are not dietary intake, an estimate of food available to households, approved model inputs, or a claim that mixed commodity flows are all edible.

Clone FoodNutritionDB alongside the other repositories. From the FoodNutritionDB checkout, run the corresponding command (adjust paths as needed).

## FoodShockCascadeModel (FSC)

```sh
python scripts/report_model_energy.py fsc \
  ../FoodShockCascadeModel/outputs/flood_benchmarks/allocation_comparison.csv \
  fsc_energy.csv --mass-column consumption_loss_mt
```

An annual-run summary can use `production_loss_mt` (the default) or `world_consumption_loss_mt` explicitly. These measure different things: lost production versus a modeled gross loss of domestic use, which is not dietary consumption. Country rows can be reported separately using `consumption_loss_mt`. Never sum alternative allocation rules, reserve settings, or policy variants. Known nonconverged rows are left blank. FSC rice outputs are already **milled tonnes**, so their conversion factor for mass is exactly 1. Wheat and maize are grain equivalents; the selected foods are illustrative representatives, not a nutrient-weighted mixture of trade products.

## WatershedFood

```sh
python scripts/report_model_energy.py watershed \
  ../WatershedFood/watershed_report/tables/integrated_grain_rows.csv \
  watershed_energy.csv --paddy-scenario watershed_rice_pilot
```

This converts the total MapSPAM rice production field for the U.S. and Cambodia under the named scenario (70% and 61% recovery respectively). All original basin–country rows remain in the CSV. Unassigned boundary residuals, unresolved identities, other countries without a recovery, and non-rice crops without a harvested-to-edible mapping receive a reason rather than a zero. The basin result describes where the crop was grown, not where it was milled or eaten. The report does not transform national denominators, trade weights, or irrigated subcomponents. See the [rice pilot](rice-paddy-pilot.md).

## AgRichterScale

```sh
python scripts/report_model_energy.py agrichter \
  ../AgRichterScale/ancillary/faostat_event_link_rows_v1.csv agrichter_energy.csv
```

This inspects raw, disclosed **national production** tonnes, only for FAOSTAT wheat (15) and maize (56). It does not convert already-caloric historical tables or infer an event loss from national production. It leaves paddy rice blank without a historical recovery assumption. It also excludes the aggregate cereal line to avoid double-counting constituent crops. The same national observation may appear under multiple event links, so avoid summing event-linked rows as distinct production.

## Virtual Water Trade (FoodTradeNetwork)

```sh
python scripts/report_model_energy.py virtualwater \
  ../FoodTradeNetwork/outputs/debug_single_flow_early.csv trade_energy.csv
```

Use a water-type flow export from the existing virtual-water pipeline, with original FAOSTAT export quantity `value` in tonnes, commodity code and year. The reporter checks its relation to the pipeline's `value_primary` in kg, then emits **one row per exporter, importer, commodity, year and element**. It rejects conflicting or ambiguous repeats. It converts original shipment tonnes for wheat (15), maize (56) and already-milled rice (31); it does not convert water volumes, trade tables already in kcal, or historical paddy. The tracked example has three water-type rows for one maize shipment and must count once.

## Provenance and verification

The [v1.0.0 lookup](../reference_metadata/model_energy_factors_v1.json) pins the USDA FoodData Central source archive checksum, observation identifiers, energy definition (1008), and named rice recoveries. Energy equivalents use tonnes on the composition basis × 10,000 × kcal per 100 g. Rows retain the conversion basis and its provenance. Unsupported cases are blank; a recorded zero in a supported row stays zero. Do not sum baseline and sensitivity runs together or convert an already-annotated output again. The tool refuses to overwrite input or existing outputs.

```sh
python -m unittest discover -s tests -p test_model_energy.py -v
```

Checks against the tracked inputs: FSC converted 780 of 864 benchmark rows and skipped 84 known nonconverged runs; WatershedFood annotated all 282 rows and converted three under the pilot profile (including a known zero); AgRichter converted 134 of 408 national-production context rows; Virtual Water counted its three water-type rows as one shipment.
