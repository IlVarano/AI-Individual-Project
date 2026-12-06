"""Shared paths, sample accounting and summaries for the final analysis."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
DERIVED = ROOT / "data/derived"
R = ROOT / "results"
SEED = 20251203
YEARS = list(range(2006, 2026))
FLOW = []
BANDS = ["1-49", "50-199", "200-499", "500-999", "1000+"]


def count(reason, before, after, kind="filter"):
    """kind: filter (rows kept), merge (rows after a join) or inspection (rows listed for review, nothing dropped)."""
    print(f"{reason} [{kind}]: {before:,} -> {after:,}")
    FLOW.append(dict(reason=reason, before=before, after=after, kind=kind))


def select(d, mask, reason):
    f = d.loc[mask].copy()
    count(reason, len(d), len(f))
    return f


def save(name, table):
    pd.DataFrame(table).to_csv(R / f"{name}.csv", index=False)


def data():
    return pd.read_csv(DERIVED/"sets.csv", dtype={"number":str}, keep_default_na=False, na_values=[""])


def populations(d):
    return {"all":d, "normal":select(d,d.category.eq("Normal"),"Normal population"),
            "excl_gear":select(d,d.category.ne("Gear"),"Exclude Gear only")}


def ends(d, first=2008, last=2023):
    return (select(d,d.year.between(2006,first),f"Early 2006-{first}"),
            select(d,d.year.between(last,2025),f"Late {last}-2025"))


def change(a,b):
    return 100*(b/a-1)


def geo(x):
    return float(np.exp(np.log(x).mean()))
