"""Build the set-level analytical file and audit the raw inputs."""
from pathlib import Path
import hashlib
import pandas as pd
import numpy as np

R = Path("results")
R.mkdir(exist_ok=True)
derived = Path("data/derived")
derived.mkdir(exist_ok=True)
raw = Path("data/raw")
checksums = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in raw.glob("*.csv")}
pd.Series(checksums, name="sha256").rename_axis("file").to_csv(R/"raw_hashes.csv")
d = pd.read_csv(raw/"legosets_1970_2025_raw.csv", dtype={"number":str}, keep_default_na=False, na_values=[""])
c = pd.read_csv(raw/"US_CPI_Index.csv")
flow = []


def count(reason, before, after):
    flow.append(dict(reason=reason, before=before, after=after))
    print(f"{reason}: {before} -> {after}")


quality = {"raw_rows":len(d), "identical_rows_beyond_first":d.duplicated().sum(),
           "duplicate_setID_beyond_first":d.setID.duplicated().sum(),
           "missing_setID":d.setID.isna().sum(),
           "duplicate_number_variant_beyond_first":d.duplicated(["number","numberVariant"]).sum()}
assert d.setID.notna().all() and d.setID.is_unique
a = d.loc[d.year.between(2006, 2025)].copy()
count("Brickset release year in study period", len(d), len(a))
missing = pd.DataFrame({"n":len(a), "missing":a.isna().sum()})
missing.rename_axis("field").to_csv(R/"missingness.csv")
for k in ["US_retailPrice","pieces"]:
    x = pd.to_numeric(a[k], errors="coerce")
    quality[k+"_unparseable"] = (a[k].notna() & x.isna()).sum()
    quality[k+"_nonfinite_observed"] = (x.notna() & ~np.isfinite(x)).sum()
    quality[k+"_nonpositive"] = x.le(0).sum()
    a[k] = x.where(np.isfinite(x))
c["year"] = pd.to_datetime(c.observation_date, format="%m/%d/%Y").dt.year
assert sorted(c.year) == list(range(2006,2026)) and c.CPIAUCNS.gt(0).all()
base = c.set_index("year").at[2025,"CPIAUCNS"]
before_merge = len(a)
a = a.merge(c[["year","CPIAUCNS"]], how="left", on="year", validate="many_to_one")
count("Attach annual CPI to every in-scope record", before_merge, len(a))
assert a.CPIAUCNS.notna().all() and base == 321.943
a["real_price"] = a.US_retailPrice.where(a.US_retailPrice.gt(0)) * base / a.CPIAUCNS
a["real_ppp"] = a.real_price / a.pieces.where(a.pieces.gt(0))
count("Positive recorded US list price",len(a),a.real_price.count())
count("Also require positive recorded pieces",a.real_price.count(),a.real_ppp.count())
pd.DataFrame(flow).to_csv(R/"selection.csv", index=False)
pd.Series(quality,name="value").rename_axis("measure").to_csv(R/"quality.csv")
a.to_csv(derived/"sets_with_cpi.csv",index=False)
(R/"analysis_log.md").write_text("""# Analysis log

## Input inspection and cleaning

Read the plan and data dictionary and inspected both raw files before choosing the methods. The product categories include gear and books. Retained all categories for the primary analysis and reserved Normal sets for a sensitivity check. Missing price and piece information limit coverage.

Created the derived set file and the raw hashes, selection, quality and missingness tables with 01_clean.py. The script validates record identity, CPI coverage and merge cardinality. The selection table gives the count at each eligibility step. Remaining work at this stage was annual comparisons, adjusted analysis, presentation and independent verification.
""",encoding="utf8")

