"""Build public USDA-only explorer data from two official release archives."""
import csv, hashlib, io, json, math, sys, zipfile
from collections import Counter
from pathlib import Path

# USDA reused these IDs with differing labels across the two pinned releases.
# Do not equate their definitions without a reviewed crosswalk.
RELEASE_SCOPED_NUTRIENT_IDS = {"1063", "1406", "1408", "2000", "2061", "2062"}

def build(paths, out):
    out.mkdir(parents=True, exist_ok=True)
    foods=[]; nutrients={}; methods={}; observations=[]; counts=Counter(); sources=[]
    seen=set(); observation_ids=set(); quarantine=[]
    for path,kind,release in zip(paths,["foundation_food","sr_legacy_food"],["2026-10 (CSV v2)","2018-04"]):
        sources.append(dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),type=kind,release=release))
        with zipfile.ZipFile(path) as z:
            if z.testzip(): raise ValueError(f"{kind}: corrupt ZIP {path.name}")
            def read(name):
                matches=[p for p in z.namelist() if p.rsplit("/",1)[-1]==name+".csv"]
                if len(matches)!=1: raise ValueError(f"{kind}: expected one {name}.csv in {path.name}, got {matches!r}; members={z.namelist()!r}")
                return list(csv.DictReader(io.TextIOWrapper(z.open(matches[0]),encoding="utf-8-sig")))
            def index(name,key):
                rows=read(name); d={r[key]:r for r in rows}
                if len(d)!=len(rows) or "" in d: raise ValueError("Duplicate or blank "+name)
                return d
            f=index("food","fdc_id"); n=index("nutrient","id"); meta=index(kind,"fdc_id")
            # Fallback is restricted to the five explicitly reviewed derivations
            # from the October 2026 full USDA extract supplied by the maintainer.
            fallback=Path(__file__).resolve().parents[1]/"reference_metadata/usda_derivation_reviewed.csv"
            if any(p.rsplit("/",1)[-1]=="food_nutrient_derivation.csv" for p in z.namelist()):
                m=index("food_nutrient_derivation","id")
                sources[-1]["derivation_metadata"]="embedded archive"
            elif kind=="foundation_food":
                with fallback.open(encoding="utf-8",newline="") as handle:
                    m={r["id"]:r for r in csv.DictReader(handle)}
                sources[-1]["derivation_metadata"]={"file":str(fallback.name),"sha256":hashlib.sha256(fallback.read_bytes()).hexdigest(),"origin":"USDA full October 2026 extract; reviewed subset of 5 codes","original_table_sha256":"5b6d38163f2dcf1e808181405e1e96dc20a1deaaa74ce915737745f1ccce6673"}
            else:
                raise ValueError("Legacy derivation metadata absent; cannot assume identifier stability across releases")
            cats=index("food_category","id")
            accepted=set()
            for r in read("food_nutrient"):
                counts["archive_rows"]+=1
                missing_food=r["fdc_id"] not in f
                missing_nutrient=r["nutrient_id"] not in n
                if missing_food or missing_nutrient:
                    reason="orphan_both" if missing_food and missing_nutrient else ("orphan_food" if missing_food else "orphan_nutrient")
                    counts[reason]+=1
                    quarantine.append([kind,r["id"],r["fdc_id"],r["nutrient_id"],reason])
                    continue
                food=f[r["fdc_id"]]
                if food["data_type"]!=kind:
                    counts["other_data_type"]+=1
                    continue
                counts["input"]+=1
                key=(r["fdc_id"],r["nutrient_id"])
                if key in seen or r["id"] in observation_ids: raise ValueError("Duplicate observation")
                seen.add(key); observation_ids.add(r["id"])
                nu=n[r["nutrient_id"]]; mid=(r.get("derivation_id") or "").strip(); method=m.get(mid,{}); unit=nu["unit_name"]
                try: amount=float(r["amount"])
                except (ValueError,TypeError): amount=float("nan")
                limits={"G":100,"MG":100000,"UG":100000000,"KCAL":900,"kJ":3766}
                if r["fdc_id"] not in meta: reason="missing_metadata"
                elif unit not in limits: reason="unit_outside_scope"
                elif not math.isfinite(amount) or amount<=0: reason="nonpositive_or_invalid"
                elif amount>limits[unit]: reason="physical_bound"
                elif (r.get("loq") or "").strip(): reason="loq_review"
                elif mid and method.get("code") not in {"A","NC","NP","AS","NR"}: reason="derivation_review"
                else: reason=None
                if reason: counts[reason]+=1; continue
                source_nid=r["nutrient_id"]
                nid=f"{kind}:{source_nid}" if source_nid in RELEASE_SCOPED_NUTRIENT_IDS else source_nid
                nv=[nu["name"],unit]
                mv=[method["code"],method["description"]] if mid else ["", "USDA-reported; derivation not documented"]
                if nid in nutrients and nutrients[nid]!=nv: raise ValueError("Conflicting nutrient definition")
                if mid in methods and methods[mid]!=mv: raise ValueError("Conflicting method definition")
                nutrients[nid]=nv; methods[mid]=mv
                observations.append([r["fdc_id"],nid,amount,mid,r["id"],r.get("data_points",""),r.get("min",""),r.get("max",""),r.get("footnote",""),source_nid])
                accepted.add(r["fdc_id"]); counts["accepted"]+=1
                if not mid: counts["accepted_without_derivation"]+=1
            if not accepted: raise ValueError("No accepted food profiles")
            for fid in sorted(accepted):
                r=f[fid]
                foods.append([fid,r["description"],kind,cats.get(r.get("food_category_id"),{}).get("description","Unclassified"),r.get("publication_date",""),meta[fid].get("footnote","")])
    if len({f[0] for f in foods})!=len(foods): raise ValueError("Duplicate food identity")
    if counts["archive_rows"] != counts["input"]+counts["other_data_type"]+len(quarantine):
        raise ValueError("Archive row accounting mismatch")
    if counts["input"] != sum(counts[k] for k in ("accepted","missing_metadata","unit_outside_scope","nonpositive_or_invalid","physical_bound","loq_review","derivation_review")):
        raise ValueError("Screening row accounting mismatch")
    (out/"quarantine.json").write_text(json.dumps({"fields":["dataset","source_record_id","fdc_id","nutrient_id","reason"],"rows":quarantine},separators=(",",":")))
    print("Orphan audit:",json.dumps({"counts":{k:v for k,v in counts.items() if k.startswith("orphan_")},"distinct_food_ids":len({r[2] for r in quarantine if r[4]!="orphan_nutrient"}),"distinct_nutrient_ids":len({r[3] for r in quarantine if r[4]!="orphan_food"})}))
    manifest=dict(source="USDA FoodData Central",license="CC0-1.0",sources=sources,counts=dict(counts),foods=len(foods),nutrients=len(nutrients),status="source-screened, not model-approved",basis="per 100 g edible food as described; special moisture bases may apply",food_fields=["fdc_id","description","data_type","category","publication_date","footnote"],observation_fields=["fdc_id","nutrient_id","amount","derivation_id","source_record_id","data_points","min","max","footnote","source_nutrient_id"])
    for name,obj in [("manifest",manifest),("foods",foods),("nutrients",nutrients),("methods",methods),("observations",observations)]:
        (out/(name+".json")).write_text(json.dumps(obj,ensure_ascii=False,separators=(",",":"),allow_nan=False))
    print(json.dumps(manifest,indent=2))

if __name__=="__main__":
    if len(sys.argv)!=4: raise SystemExit("usage: build_explorer.py FOUNDATION.zip SR_LEGACY.zip OUTPUT")
    build([Path(sys.argv[1]),Path(sys.argv[2])],Path(sys.argv[3]))
