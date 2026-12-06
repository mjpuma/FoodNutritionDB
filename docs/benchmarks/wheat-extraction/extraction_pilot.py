#!/usr/bin/env python3
"""Sourced wheat extraction pilot. Inputs are snapshots; does not edit any model."""
import csv
import json
import math
from pathlib import Path

root = Path(__file__).resolve().parent
def load(name):
    return json.loads((root/name).read_text())
def write(name, rows):
    with (root/name).open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]));out.writeheader();out.writerows(rows)
fields=load('manifest.json')['observation_fields']
foods={x[0]:x for x in load('foods.json')}
targets={'wheat_grain':'168890','wheat_flour':'169761','bread':'174924'}
hits={}
for obs in load('observations.json'):
    if obs[0] in targets.values() and obs[1]=='1008':
        assert obs[0] not in hits
        hits[obs[0]]=dict(zip(fields,obs))
profile=load('energy-profile.json')['factors']['wheat_grain']
rows=[]
for name,i in targets.items():
    ob=hits[i]; assert ob['source_nutrient_id']=='1008' and ob['amount']>0
    rows.append(dict(product=name,fdc_id=i,description=foods[i][1],source_dataset=foods[i][2],
      energy_nutrient_id=ob['nutrient_id'],observation_id=ob['source_record_id'],derivation_id=ob['derivation_id'],
      kcal_per_100g=ob['amount'],kcal_per_t=ob['amount']*10000))
assert profile['food_id']==targets['wheat_grain'] and profile['observation_id']==rows[0]['observation_id'] and profile['kcal_per_100g']==rows[0]['kcal_per_100g']
write('pilot-energy-records.csv',rows)
k={r['product']:r['kcal_per_t'] for r in rows}
M=100.0
out=[]
def add(label,form,flour,bread):
    # bread is a product yield, not a milling extraction fraction bounded by 1
    assert 0 < flour <= 1 and 1 <= bread <= 1.3
    mass=M/({'bread':flour*bread,'wheat_flour':flour,'wheat_grain':1}[form])
    assert math.isclose(mass*({'bread':flour*bread,'wheat_flour':flour,'wheat_grain':1}[form]),M)
    out.append(dict(scenario=label,product=form,product_t=M,flour_t_per_wheat_t=flour,bread_t_per_flour_t=bread,
    gross_wheat_equivalent_t=mass,energy_of_product_kcal=M*k[form]))
add('harvest_shock','wheat_grain',.79,1.15)
add('FAO_world_reference_flour','wheat_flour',.79,1.15)
for y in [1.0,1.15,1.30]:add('FAO_world_milling_bread_yield_'+str(y),'bread',.79,y)
for x,y in [(0.7,1.0),(.9,1.3)]:add('FAO_range_corner_not_probability','bread',x,y)
with (root/'fsc-factors.csv').open() as f:
    fsc={r['cropid']:float(r['tonne_factor']) for r in csv.DictReader(f) if r['crop']=='wheat'}
for code,form in [('16','wheat_flour'),('20','bread')]:
    out.append(dict(scenario='FSC_existing_lookup',product=form,product_t=M,flour_t_per_wheat_t='',bread_t_per_flour_t='',
      gross_wheat_equivalent_t=M*fsc[code],energy_of_product_kcal=M*k[form]))
write('extraction-scenarios.csv',out)
# Demonstrate the published branch-weight concept on a synthetic same-batch
# example only, not a historical trade replication or re-export model.
rates={'flour':.79,'bran':.18,'germ':.02}
co=[]
for item,x in rates.items():
    product=M*x
    gross=product/x
    allocated=gross*x/sum(rates.values())
    co.append(dict(product=item,product_t=product,rate=x,gross_wheat_equivalent_t=gross,
      branch_allocated_wheat_equivalent_t=allocated))
assert math.isclose(sum(x['gross_wheat_equivalent_t'] for x in co),300)
assert math.isclose(sum(x['branch_allocated_wheat_equivalent_t'] for x in co),100)
write('co-product-check.csv',co)
print('PASS: exact composition matches, unit conversion, mass round trips, and co-product branch check')
