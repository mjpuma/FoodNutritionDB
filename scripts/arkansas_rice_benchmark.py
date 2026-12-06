"""Audit MapSPAM v2r2 Arkansas rough rice against NASS county disclosures."""
import argparse
import json
from pathlib import Path
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.windows import from_bounds, Window
from scipy.stats import spearmanr
import shapely
from pyproj import Transformer

p = argparse.ArgumentParser()
p.add_argument("production", type=Path)
p.add_argument("crop_codes", type=Path)
p.add_argument("county_shp", type=Path)
p.add_argument("nass", type=Path)
p.add_argument("out", type=Path)
args = p.parse_args()
args.out.mkdir(parents=True, exist_ok=True)
county = gpd.read_file(args.county_shp, where="STATEFP = '05'").to_crs(4326).sort_values("GEOID")
assert len(county) == 75 and county.GEOID.is_unique
geoms = shapely.make_valid(county.geometry.to_numpy())
state = shapely.union_all(geoms)
xmin, ymin, xmax, ymax = state.bounds
band = list(json.loads(args.crop_codes.read_text())).index("rice") + 1
with rasterio.open(args.production) as src:
    assert src.crs.to_epsg() == 4326 and src.count == 46
    window = from_bounds(xmin, ymin, xmax, ymax, src.transform)
    col, row = np.floor([window.col_off, window.row_off]).astype(int)
    end_c, end_r = np.ceil([window.col_off+window.width, window.row_off+window.height]).astype(int)
    window = Window(col, row, end_c-col, end_r-row)
    src_values = src.read(band, window=window, masked=True)
    tr = src.window_transform(window)
    assert tr.b == tr.d == 0 and tr.a > 0 and tr.e < 0
r, c = np.where((~np.ma.getmaskarray(src_values)) & (src_values.filled(0) > 0))
vals = src_values.data[r, c].astype(float)
xs, ys = tr.c + tr.a*c, tr.f + tr.e*r
cells = shapely.box(xs, ys+tr.e, xs+tr.a, ys)
choose = shapely.intersects(cells, state)
cells, vals = cells[choose], vals[choose]
proj = Transformer.from_crs(4326, 5070, always_xy=True)
def area(geometry):
    # Densify angular edges before projection; fractional mass assumes uniform
    # allocation inside each native 5-arcminute cell, not inside each county.
    return shapely.area(shapely.transform(shapely.segmentize(geometry, .01), proj.transform, interleaved=False))
denom = area(cells)
def fractions(geom, subset):
    return area(shapely.intersection(cells[subset], geom))/denom[subset]
state_fr = fractions(state, np.ones(len(cells), dtype=bool))
acc = np.zeros(len(cells))
tonnes = []
for geom in geoms:
    hit = shapely.intersects(cells, geom)
    fr = fractions(geom, hit)
    acc[hit] += fr
    tonnes.append(float(vals[hit] @ fr))
state_t = float(vals @ state_fr)
# Geometry projection of tiny pieces can cause sub-ppm rounding.
assert np.max(np.abs(acc-state_fr)) < 1e-5
assert abs(sum(tonnes)-state_t) < max(.05, 1e-6*state_t)
output = pd.DataFrame({"geoid":county.GEOID, "county":county.NAME, "mapspam_t":tonnes})
nass = pd.read_json(args.nass)
state_nass = nass.loc[nass.county=="State total"].iloc[0]
nass = nass[~nass.county.isin(["State total","Other counties"])]
nass["county"] = nass.county.replace({"Saint Francis":"St. Francis"})
assert set(nass.county).issubset(set(output.county))
output = output.merge(nass, how="left", on="county", validate="one_to_one")
cols = ["cwt2019","cwt2020","cwt2021"]
factor = .045359237
output["n_years_disclosed"] = output[cols].notna().sum(axis=1)
output["nass_mean_t"] = output[cols].mean(axis=1, skipna=False) * factor
output["residual_t"] = output.mapspam_t-output.nass_mean_t
output["ratio"] = output.mapspam_t/output.nass_mean_t.replace(0,np.nan)
use = output[output.n_years_disclosed==3]
assert len(use)>0 and (use.nass_mean_t>0).all()
state_ref = float(state_nass[cols].mean() * factor)
sum_ref = float(use.nass_mean_t.sum())
summary = dict(
  rice_band=band, state_nass_t=state_ref, state_mapspam_t=state_t,
  state_ratio=state_t/state_ref, cell_closure_max_fraction=float(np.max(np.abs(acc-state_fr))),
  tonne_closure=sum(tonnes)-state_t, complete_n=len(use),
  complete_share_of_nass=sum_ref/state_ref, complete_share_of_mapspam=float(use.mapspam_t.sum()/state_t),
  complete_mapspam_t=float(use.mapspam_t.sum()), complete_nass_t=sum_ref,
  complete_ratio=float(use.mapspam_t.sum()/sum_ref), remainder_mapspam_t=float(state_t-use.mapspam_t.sum()),
  remainder_nass_t=state_ref-sum_ref,
  same_set_2020_nass_t=float(use.cwt2020.sum()*factor),
  median_ratio=float(use.ratio.median()), median_absolute_pct_error=float(np.median(np.abs(use.ratio-1))*100),
  spearman=float(spearmanr(use.mapspam_t,use.nass_mean_t).statistic),
  count_within_20pct=int((np.abs(use.ratio-1)<=.2).sum()),
  compared=use[["county","mapspam_t","nass_mean_t","ratio"]].sort_values("nass_mean_t",ascending=False).to_dict("records"),
)
output.to_csv(args.out/"arkansas_rice_counties.csv", index=False)
(args.out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
print(json.dumps(summary,indent=2))
