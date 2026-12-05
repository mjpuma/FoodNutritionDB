"""Audit USDA reference ZIP locally; never infer zeros or approve nutrient factors."""
import argparse, hashlib, json, zipfile
from pathlib import Path
import pandas as pd

def audit(archive, out):
    archive, out = Path(archive), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:
            raise ValueError("Corrupt archive")
        def read(name):
            matches=[n for n in z.namelist() if n.rsplit("/",1)[-1]==name+".csv"]
            if len(matches)!=1: raise ValueError("Missing or ambiguous table: "+name)
            return pd.read_csv(z.open(matches[0]),low_memory=False)
        f=read("food")
        d=read("food_nutrient")
        n=read("nutrient")
        deriv=read("food_nutrient_derivation")
        meta=read("foundation_food")
    for frame,key in [(f,"fdc_id"),(d,"id"),(n,"id"),(deriv,"id"),(meta,"fdc_id")]:
        if frame[key].isna().any() or frame[key].duplicated().any():
            raise ValueError("Invalid identifier: "+key)
    if d.duplicated(["fdc_id","nutrient_id"]).any():
        raise ValueError("Duplicate food-nutrient pairs")
    if not d.fdc_id.isin(f.fdc_id).all() or not d.nutrient_id.isin(n.id).all():
        raise ValueError("Unresolved foreign key")
    if not d.derivation_id.dropna().isin(deriv.id).all():
        raise ValueError("Unknown derivation")
    f["foundation_metadata_missing"]=f.data_type.eq("foundation_food") & ~f.fdc_id.isin(meta.fdc_id)
    f["explicit_dry_basis"]=f.description.str.contains(r"0% moisture|zero moisture|dry matter|dry weight|dry basis|moisture free",case=False,regex=True,na=False)
    q=d.merge(deriv[["id","code"]].rename(columns={"id":"derivation_id"}),on="derivation_id",how="left",validate="many_to_one")
    zero=q[q.amount.eq(0)]
    summary={
        "source_sha256":hashlib.sha256(archive.read_bytes()).hexdigest(),
        "food_profiles":len(f),"observations":len(d),
        "duplicate_food_nutrient_pairs":0,
        "zero_by_derivation":{str(k):int(v) for k,v in zero.code.fillna("MISSING").value_counts().items()},
        "loq_present":int(d.loq.notna().sum()),
        "positive_loq":int(d.loq.gt(0).sum()),
        "foundation_metadata_missing":int(f.foundation_metadata_missing.sum()),
        "explicit_dry_basis":int(f.explicit_dry_basis.sum()),
        "approved_new_observations":0
    }
    f[f.foundation_metadata_missing|f.explicit_dry_basis].to_csv(out/"food_basis_review.csv",index=False)
    zero.groupby(["nutrient_id",zero.code.fillna("MISSING")]).size().rename("count").reset_index().to_csv(out/"zero_review_counts.csv",index=False)
    (out/"audit.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))
    return summary

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive");p.add_argument("--out",default="results/usda_audit")
    a=p.parse_args();audit(a.archive,a.out)
