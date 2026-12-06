"""Independent raw arithmetic and numerical/file checks for the delivered pipeline."""
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
import json
from math import isclose, expm1
import re
from statistics import median
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import numpy as np
import pandas as pd
from PIL import Image
from pptx import Presentation
from common import RAW, R, DERIVED, YEARS, save

checks=[]
def verify(test,condition,details):
    if not condition: raise AssertionError(f"{test}: {details}")
    checks.append(dict(check=test,result="PASS",evidence=details))

def records(p):
    with p.open(encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))

raw=records(RAW/"legosets_1970_2025_raw.csv")
c={int(v["observation_date"].split("/")[-1]):Decimal(v["CPIAUCNS"]) for v in records(RAW/"US_CPI_Index.csv")}
verify("CPI years",sorted(c)==YEARS and c[2025]==Decimal("321.943"),"Parsed raw year labels independently; 20 years and supplied final-year index.")
derived=records(DERIVED/"sets.csv")
index={r["setID"]:r for r in derived}
scope=[r for r in raw if 2006<=int(r["year"])<=2025]
print(f"Independent scope: {len(raw)} -> {len(scope)} from release years")
verify("Primary keys",len(index)==len(derived)==len(scope) and set(index)=={r["setID"] for r in scope},"One joined row per in-scope raw ID.")
groups=defaultdict(list); totals=defaultdict(int); examples={}
for r in scope:
    y=int(r["year"]); d=index[r["setID"]]
    assert int(d["year"])==y and Decimal(d["CPIAUCNS"])==c[y]
    nominal=Decimal(r["US_retailPrice"] or "0"); pcs=Decimal(r["pieces"] or "0")
    pp=None;pr=None
    if r["US_retailPrice"] and nominal>0: pr=nominal/c[y]*c[2025]
    if pr is not None and r["pieces"] and pcs>0: pp=nominal/pcs/c[y]*c[2025]
    for key,val in [("real_price",pr),("real_ppp",pp)]:
        if val is None: assert d[key]==""
        else: assert isclose(float(d[key]),float(val),rel_tol=1e-12)
    if pp is not None and y in [2006,2015,2025] and y not in examples:
        examples[y]=dict(year=y,setID=r["setID"],name=r["name"],nominal=nominal,pieces=pcs,cpi=c[y],base=c[2025],real_price=pr,real_ppp=pp)
    for pop,keep in [("all",True),("normal",r["category"]=="Normal"),("excl_gear",r["category"]!="Gear")]:
        if keep:
            totals[pop,y]+=1
            if pr is not None:groups[pop,y,"real_price"].append(float(pr))
            if pp is not None:groups[pop,y,"real_ppp"].append(float(pp))
save("independent_examples",list(examples.values()))
verify("CPI merge and arithmetic",True,f"Every CPI match, eligible price and ratio and every ineligible missing outcome checked against raw Decimal arithmetic for {len(scope):,} records.")
for r in records(R/"annual.csv"):
    pop,y=r["population"],int(r["year"])
    assert int(r["records"])==totals[pop,y]
    for outcome,count in [("real_price","n_price"),("real_ppp","n_ppp")]:
        values=groups[pop,y,outcome]
        assert int(r[count])==len(values) and isclose(float(r[outcome+"_median"]),median(values))
verify("Annual tables",True,"Each year and all three populations reconciled for coverage counts, eligible counts and both medians.")
for r in records(R/"headline_comparisons.csv"):
    side_values=[]
    for side in ["early","late"]:
        yr=([2006,2007,2008] if side=="early" else [2023,2024,2025]) if r["period"]=="pooled" else ([2006] if side=="early" else [2025])
        vals=[v for y in yr for v in groups[r["population"],y,r["outcome"]]]
        med=median(vals);assert isclose(med,float(r["median_"+side])) and len(vals)==int(r["n_"+side])
        side_values.append(med)
    assert isclose(100*(side_values[1]/side_values[0]-1),float(r["change_pct"]),rel_tol=1e-10)
verify("Endpoint medians",True,"Independent pooled-window and single-year medians, sample counts and point changes match every headline row.")
# Within-theme demeaning supplies an alternative to the individual-theme dummy design.
df=pd.DataFrame(derived)
for pop,mask in [("all",df.real_ppp.ne("")),("normal",df.real_ppp.ne("")&df.category.eq("Normal"))]:
    f=df.loc[mask]; print(f"Verify {pop} adjusted models: {len(df)} -> {len(f)}")
    x=pd.DataFrame({"size":np.log(f.pieces.astype(float)),"out":np.log(f.real_price.astype(float))},index=f.index)
    m=pd.read_csv(R/"models.csv").set_index(["population","spec","period"])
    for period in ["linear","window"]:
        t=f.year.astype(int)
        cols=(t-2006).rename("trend").to_frame() if period=="linear" else pd.get_dummies(t,drop_first=True,dtype=float)
        reg=pd.concat([x,cols],axis=1);reg=reg-reg.groupby(f.theme).transform("mean")
        b=pd.Series(np.linalg.lstsq(reg[["size",*cols.columns]].to_numpy(),reg.out.to_numpy(),rcond=None)[0],
                    index=["size",*cols.columns])
        effect=b.trend if period=="linear" else (b[2023]+b[2024]+b[2025]-b[2007]-b[2008])/3
        assert isclose(100*expm1(effect),m.loc[(pop,"D_size_theme",period),"effect_pct"],abs_tol=1e-9)
verify("Adjusted model point estimates",True,"Within-theme least squares independently recovers both main year contrasts and both linear slopes.")
for name in ["sample_flow","filters_describe","filters_models","filters_composition"]:
    v=pd.read_csv(R/(name+".csv"))
    assert (v.after<=v.before).all() and (v.after>=0).all() and v.reason.notna().all() and v.kind.isin(["filter","merge","inspection"]).all()
verify("Filter logs",True,"Four row-accounting tables reconcile allowable counts, provide reasons and mark each row as filter, merge or inspection.")
content=json.loads((R/"slide_content.json").read_text(encoding="utf8"))
deck=Presentation(R/"LEGO_analysis.pptx")
assert len(deck.slides)==len(content)==6
with ZipFile(R/"LEGO_analysis.pptx") as z:
    assert z.testzip() is None
    for p in z.namelist():
        if p.endswith((".xml",".rels")): ET.fromstring(z.read(p))
    media=[z.read(p) for p in z.namelist() if p.startswith("ppt/media/")]
for slide,(title,blocks,source,chart) in zip(deck.slides,content):
    strings=[sh.text for sh in slide.shapes if sh.has_text_frame]
    assert all(t in strings for t in [title,*blocks,source])
    if chart: assert (R/(chart+".png")).read_bytes() in media
verify("PowerPoint",True,"All six slides reopen; text matches the table-driven manifest and both chart images match the PNG results.")
for p in R.glob("*.csv"):
    assert records(p)
for p in R.glob("*.png"):
    with Image.open(p) as im: im.verify()
for name in ["analysis_summary.md","appendix.md","decision_log.md","sources.md","run_metadata.md","analysis_log.md"]:
    assert (R/name).read_text(encoding="utf8").strip()
    if name in ["analysis_summary.md","appendix.md"]:
        for href in re.findall(r"\]\(([^)]+)\)",(R/name).read_text(encoding="utf8")):
            assert (R/href).is_file()
verify("Results inventory",True,"All current CSV and chart files open, report links resolve, required authored records exist.")
save("verification_checks",checks)
(R/"verification.md").write_text("# Pipeline verification\n\n06_checks.py raises an error on a failed check. Raw digests are also asserted in 01_clean.py against the two independent pre-analysis constants. [Evidence table](verification_checks.csv) and [manual arithmetic examples](independent_examples.csv).\n\n"+"\n\n".join(f"**{v['result']} — {v['check']}.** {v['evidence']}" for v in checks)+"\n\nIndependent verification by Claude is recorded separately in the verification directory and Communication.md. Visual export and clean-build observations are in analysis_log.md.\n",encoding="utf8")
