"""Validate raw inputs, preserve missingness and attach a unique annual CPI."""
from hashlib import sha256
import numpy as np
import pandas as pd
from common import RAW, DERIVED, YEARS, BANDS, FLOW, count, select, save

hashes = {"legosets_1970_2025_raw.csv":"df2a94a8364343f5f8fa51abbfdf4387b214ec1667ceafd93aee9750b0d7d418",
          "US_CPI_Index.csv":"c1f02da33640a6f908a8d26c208ffdc5652c007336c37a9da217acfc4550799c"}
for name, fingerprint in hashes.items():
    assert sha256((RAW/name).read_bytes()).hexdigest() == fingerprint
save("raw_hashes",[dict(file=k,sha256=v) for k,v in hashes.items()])
d = pd.read_csv(RAW/"legosets_1970_2025_raw.csv", dtype={"number":str},keep_default_na=False,na_values=[""])
c = pd.read_csv(RAW/"US_CPI_Index.csv")
c["year"] = pd.to_datetime(c.observation_date,format="%m/%d/%Y").dt.year
assert sorted(c.year)==YEARS and c.CPIAUCNS.gt(0).all()
base=c.set_index("year").at[2025,"CPIAUCNS"]
assert base==321.943
save("cpi",c.assign(factor=base/c.CPIAUCNS))
assert d.setID.notna().all() and d.setID.is_unique
quality=[dict(check="raw records",value=len(d)),dict(check="exact duplicate rows",value=d.duplicated().sum()),
         dict(check="duplicate IDs",value=d.setID.duplicated().sum()),
         dict(check="duplicate number/variant beyond first",value=d.duplicated(["number","numberVariant"]).sum())]
a=select(d,d.year.between(2006,2025),"Catalogue release year in study scope")
save("missingness",a.isna().sum().rename("missing").rename_axis("field").reset_index().assign(records=len(a)))
for col in ["US_retailPrice","pieces","minifigs","agerange_min"]:
    x=pd.to_numeric(a[col],errors="coerce")
    quality.extend([dict(check=col+" unparseable",value=(a[col].notna() & x.isna()).sum()),
                    dict(check=col+" nonfinite observed",value=(x.notna() & ~np.isfinite(x)).sum()),
                    dict(check=col+" nonpositive",value=x.le(0).sum())])
    a[col]=x.where(np.isfinite(x))
before=len(a)
a=a.merge(c[["year","CPIAUCNS"]],on="year",how="left",validate="many_to_one")
count("Join CPI by release year",before,len(a),"merge")
assert before==len(a) and a.CPIAUCNS.notna().all()
a["real_price"]=a.US_retailPrice.where(a.US_retailPrice.gt(0))*base/a.CPIAUCNS
a["real_ppp"]=a.real_price/a.pieces.where(a.pieces.gt(0))
save("released_flag_in_scope",a.groupby("released").agg(n=("setID","size"),n_with_positive_price=("real_price","count")).reset_index())
a["band"]=pd.cut(a.pieces,[0,50,200,500,1000,np.inf],labels=BANDS,right=False).astype("string").where(a.pieces.gt(0),"unknown_or_zero")
a["licensed"]=a.themeGroup.eq("Licensed")
for pop,mask in [("all",a.setID.notna()),("normal",a.category.eq("Normal")),("excl_gear",a.category.ne("Gear"))]:
    group=select(a,mask,pop+" catalogue")
    price=select(group,group.real_price.notna(),pop+" positive US price")
    select(price,price.real_ppp.notna(),pop+" also positive pieces")
quality.append(dict(check="near duplicates among priced beyond first",value=a.loc[a.real_price.notna()].duplicated(["year","name","theme","pieces","US_retailPrice"]).sum()))
count("Inspect near-duplicate keys among priced",len(a),a.real_price.count(),"inspection")
save("quality",quality)
ext=[]
for col in ["real_price","real_ppp","pieces"]:
    for side,sub in [("low",a.nsmallest(5,col)),("high",a.nlargest(5,col))]:
        count(f"Inspect {side} {col} values",len(a),len(sub),"inspection")
        ext.append(sub.assign(measure=col,tail=side))
save("extremes",pd.concat(ext)[["measure","tail","setID","year","name","category","pieces","US_retailPrice","real_price","real_ppp"]])
save("sample_flow",FLOW)
a.to_csv(DERIVED/"sets.csv",index=False)
