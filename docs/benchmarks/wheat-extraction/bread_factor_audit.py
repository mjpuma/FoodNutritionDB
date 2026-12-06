"""Evaluate the FSC bread coefficient against independent milling/baking evidence.
Requires the pinned FSC exporter.py and fsc-factors.csv beside this script.
Outputs a CSV; all example trade rows are synthetic.
"""
from pathlib import Path
import csv
import math
from tempfile import TemporaryDirectory
import exporter as fsc

here = Path(__file__).resolve().parent
# NASS North American Flour Milling Products 2020 summary, p. 4, U.S. rows.
usa_all = 425797 * 100 / (917978 * 60)
usa_non_durum = 391995 * 100 / (846417 * 60)
factors, crops = fsc.load_trade_factors(here / "fsc-factors.csv")
assert factors[20] == .90 and crops[20] == "wheat"
legacy = factors[20]
assert math.isclose(1 / (legacy * usa_all), 1.437270185871045)
# Belcar et al. 2022 table 3: control loaves, no malt added.
scenarios = [
    ("FSC legacy", None, None),
    ("FAO historical high bread yield", usa_all, 1.30),
    ("Belcar 2022 control Reform", usa_all, 1.338),
    ("Belcar 2022 control Kilimanjaro", usa_all, 1.348),
    ("Belcar 2022 control Findus", usa_all, 1.380),
]
rows = []
with TemporaryDirectory() as tmp:
    fixture = Path(tmp) / "synthetic_trade.csv"
    fixture.write_text(
        "Reporter Country Code,Partner Country Code,Item Code,Element,Year,Unit,Value\n"
        "231,138,15,Export Quantity,2020,t,10000\n"
        "231,138,20,Export Quantity,2020,t,5000\n"
    )
    for name, mill, bake in scenarios:
        w = legacy if mill is None else 1 / (mill * bake)
        alt = {**factors, 20: w}
        edges, _ = fsc.read_trade(fixture, alt, crops, 2020, 2020, [])
        expected = 10000 + 5000 * w
        assert len(edges) == 1 and "Item Code" not in edges
        got = float(edges.iloc[0]["mt"])
        assert math.isclose(got, expected)
        rows.append(dict(scenario=name,flour_t_per_wheat_t=mill,bread_t_per_flour_t=bake,
            wheat_t_per_bread_t=w,gross_wheat_t_per_100t_bread=100*w,
            synthetic_edge_wheat_t_before_netting=got,edge_change_vs_legacy_t=got-14500))
with (here / "bread-factor-audit.csv").open("w",newline="") as fp:
    out=csv.DictWriter(fp,fieldnames=list(rows[0]));out.writeheader();out.writerows(rows)
print(f"PASS: {len(rows)} official exporter cases; milling all {usa_all:.5f}, non-durum {usa_non_durum:.5f}")
