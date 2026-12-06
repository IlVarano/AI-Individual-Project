"""05 - Independent verification of the data pipeline.

Recomputes key quantities from the RAW files with the standard-library `csv`, `decimal`
and `statistics` modules (no pandas), then compares them with the derived data and the
result tables produced by scripts 01-04.

Outputs: results/tables/verification_checks.csv, verification_ppp_sample.csv
"""
import csv
import hashlib
import random
import statistics
from decimal import Decimal

import pandas as pd

from common import CPI_RAW, DERIVED, LEGO_RAW, SEED, TAB

checks: list[dict] = []


def check(name: str, ok: bool, evidence: str) -> None:
    checks.append(dict(check=name, result="PASS" if ok else "FAIL", evidence=evidence))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {evidence}")


# ------------------------------------------------------------ 1. raw files unchanged
START_HASHES = {  # recorded before any script ran (results/analysis_log.md, stage 0)
    "legosets_1970_2025_raw.csv": "df2a94a8364343f5f8fa51abbfdf4387b214ec1667ceafd93aee9750b0d7d418",
    "US_CPI_Index.csv": "c1f02da33640a6f908a8d26c208ffdc5652c007336c37a9da217acfc4550799c",
}
for p in (LEGO_RAW, CPI_RAW):
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    check(f"Raw file unchanged: {p.name}", h == START_HASHES[p.name], f"sha256 now {h[:12]}...")

# ------------------------------------------------------------ 2. read raw with csv module
with open(CPI_RAW, newline="", encoding="utf-8") as f:
    cpi = {int(r["observation_date"].split("/")[-1]): Decimal(r["CPIAUCNS"])
           for r in csv.DictReader(f)}
with open(LEGO_RAW, newline="", encoding="utf-8") as f:
    raw = list(csv.DictReader(f))
check("Raw LEGO row count", len(raw) == 21546, f"{len(raw):,} rows read with csv module")
check("CPI covers 2006-2025 exactly", sorted(cpi) == list(range(2006, 2026)),
      f"years {min(cpi)}-{max(cpi)}, {len(cpi)} rows")
check("CPI 2025 = 321.943", cpi[2025] == Decimal("321.943"), f"CPI_2025 = {cpi[2025]}")

# External cross-check (FRED CPIAUCNS annual averages fetched 2026-12-03, see sources.md).
FRED = {2006: "201.592", 2007: "207.342", 2008: "215.303", 2009: "214.537", 2010: "218.056",
        2011: "224.939", 2012: "229.594", 2013: "232.957", 2014: "236.736", 2015: "237.017",
        2016: "240.007", 2017: "245.120", 2018: "251.107", 2019: "255.657", 2020: "258.811",
        2021: "270.970", 2022: "292.655", 2023: "304.702", 2024: "313.689"}
mism = [y for y, v in FRED.items() if cpi[y] != Decimal(v)]
check("CPI 2006-2024 equal FRED annual averages", not mism, f"mismatching years: {mism or 'none'}")
m2025 = [317.671, 319.082, 319.799, 320.795, 321.465, 322.561, 323.048, 323.976, 324.800,
         324.122, 324.054]  # FRED monthly 2025, October not published
check("CPI 2025 equals mean of the 11 published 2025 months",
      round(sum(m2025) / len(m2025), 3) == 321.943,
      f"mean of 11 months = {sum(m2025) / len(m2025):.4f} (October 2025 not published)")


def num(s: str):
    return None if s.strip() == "" else Decimal(s)


scope = [r for r in raw if 2006 <= int(r["year"]) <= 2025]
priced = [r for r in scope if num(r["US_retailPrice"]) is not None and num(r["US_retailPrice"]) > 0]
priced_pp = [r for r in priced if num(r["pieces"]) is not None and num(r["pieces"]) > 0]
primary = [r for r in priced if r["category"] == "Normal"]
check("Row count 2006-2025", len(scope) == 15131, f"{len(scope):,}")
check("Row count valid positive US price", len(priced) == 8578, f"{len(priced):,}")
check("Row count price & pieces > 0", len(priced_pp) == 6540, f"{len(priced_pp):,}")
check("Row count primary (Normal, price > 0)", len(primary) == 6351, f"{len(primary):,}")
check("All primary sets have pieces > 0",
      all(num(r["pieces"]) is not None and num(r["pieces"]) > 0 for r in primary),
      "no missing/zero piece counts among primary sets")

# ------------------------------------------------------------ 3. derived files agree
der_all = pd.read_csv(DERIVED / "lego_2006_2025_cpi.csv")
der_p = pd.read_csv(DERIVED / "lego_primary_sample.csv").set_index("setID")
der_pp = pd.read_csv(DERIVED / "lego_plan_ppp_sample.csv")
check("Derived files have expected rows",
      (len(der_all), len(der_p), len(der_pp)) == (15131, 6351, 6540),
      f"all={len(der_all):,}, primary={len(der_p):,}, plan_ppp={len(der_pp):,}")
check("Primary setIDs identical to independent selection",
      set(der_p.index) == {int(r["setID"]) for r in primary}, "set equality of setID")
check("CPI merged correctly for every record",
      all(abs(row.cpi - float(cpi[int(row.year)])) < 1e-12 for row in der_all.itertuples()),
      "each record's cpi equals CPI of its release year")
n_missing_raw = sum(1 for r in scope if r["US_retailPrice"].strip() == "")
check("Missing prices stay missing (not zero)",
      der_all.real_price_2025.isna().sum() == n_missing_raw and (der_all.US_retailPrice != 0).all()
      and not (der_all.real_price_2025 == 0).any(),
      f"{n_missing_raw:,} missing prices in raw = {der_all.real_price_2025.isna().sum():,} NaN real prices; no zeros")
n_missing_pieces = der_all.pieces.isna().sum()
check("Missing pieces stay missing (not zero)",
      n_missing_pieces == sum(1 for r in scope if r["pieces"].strip() == ""),
      f"{n_missing_pieces:,} missing piece counts preserved")

# ------------------------------------------------------------ 4. inflation formula, all rows
maxdiff = Decimal(0)
for r in primary:
    real = num(r["US_retailPrice"]) * cpi[2025] / cpi[int(r["year"])]
    maxdiff = max(maxdiff, abs(real - Decimal(str(der_p.loc[int(r["setID"]), "real_price_2025"]))))
check("Real price = nominal x CPI2025/CPIyear (all 6,351 primary sets)", maxdiff < Decimal("1e-9"),
      f"max abs difference {maxdiff:.2e}")

# ------------------------------------------------------------ 5. PPP on a random sample
rng = random.Random(SEED)
sample = rng.sample(priced_pp, 12)
rows = []
for r in sample:
    price, pieces, y = num(r["US_retailPrice"]), num(r["pieces"]), int(r["year"])
    real = price * cpi[2025] / cpi[y]
    ppp = real / pieces
    pipe = der_pp.loc[der_pp.setID == int(r["setID"]), "real_ppp_2025"].iloc[0]
    rows.append(dict(setID=r["setID"], name=r["name"], year=y, US_retailPrice=str(price),
                     pieces=str(pieces), cpi_year=str(cpi[y]), real_price_manual=f"{real:.6f}",
                     real_ppp_manual=f"{ppp:.8f}", real_ppp_pipeline=f"{pipe:.8f}",
                     abs_diff=f"{abs(ppp - Decimal(str(pipe))):.2e}"))
vp = pd.DataFrame(rows)
vp.to_csv(TAB / "verification_ppp_sample.csv", index=False)
check("PPP recomputed for 12 random sets (seeded)",
      all(Decimal(x) < Decimal("1e-9") for x in vp.abs_diff), "max diff " + max(vp.abs_diff))

# ------------------------------------------------------------ 6. annual medians & period change
ann = pd.read_csv(TAB / "annual_summary_primary.csv").set_index("year")
bad = []
for y in range(2006, 2026):
    rp = [float(num(r["US_retailPrice"]) * cpi[2025] / cpi[y]) for r in primary if int(r["year"]) == y]
    pp = [float(num(r["US_retailPrice"]) * cpi[2025] / cpi[y] / num(r["pieces"]))
          for r in primary if int(r["year"]) == y]
    if (len(rp) != ann.loc[y, "n_sets"] or abs(statistics.median(rp) - ann.loc[y, "median_real_price_2025"]) > 1e-3
            or abs(statistics.median(pp) - ann.loc[y, "median_real_ppp_2025"]) > 1e-4):
        bad.append(y)
check("Annual n and medians (price, PPP) for all 20 years", not bad and len(ann) == 20,
      f"20 years compared; mismatches: {bad or 'none'}")

per = pd.read_csv(TAB / "period_comparison.csv")
def med(years, f):
    return statistics.median([f(r) for r in primary if int(r["year"]) in years])
rp_f = lambda r: float(num(r["US_retailPrice"]) * cpi[2025] / cpi[int(r["year"])])
ppp_f = lambda r: rp_f(r) / float(num(r["pieces"]))
E, L = range(2006, 2009), range(2023, 2026)
pc_price = (med(L, rp_f) / med(E, rp_f) - 1) * 100
pc_ppp = (med(L, ppp_f) / med(E, ppp_f) - 1) * 100
row = per.query("sample=='primary' and comparison=='2006-2008 vs 2023-2025'").set_index("variable")
check("Headline period changes (median real price, median PPP)",
      abs(pc_price - row.loc["real_price_2025", "pct_change_median"]) < 1e-3
      and abs(pc_ppp - row.loc["real_ppp_2025", "pct_change_median"]) < 1e-3,
      f"independent: price {pc_price:+.2f}%, PPP {pc_ppp:+.2f}%")

# ------------------------------------------------------------ 7. model identity & samples
mod = pd.read_csv(TAB / "model_period_contrast_primary.csv").set_index(["outcome", "model"])
check("Size-adjusted year effects identical for price and PPP",
      abs(mod.loc[("real_price", "D_size_theme"), "pct_change"]
          - mod.loc[("real_ppp", "D_size_theme"), "pct_change"]) < 1e-6
      and (mod.n == 6351).all(), "models B and D; all models n = 6,351")
yrs_ok = all(sorted(pd.read_csv(DERIVED / f).year.unique()) == list(range(2006, 2026))
             for f in ("lego_primary_sample.csv", "lego_plan_price_sample.csv",
                       "lego_plan_ppp_sample.csv"))
check("Every year 2006-2025 present in every sample", yrs_ok, "3 samples x 20 years")
sel = pd.concat([pd.read_csv(TAB / f) for f in ("sample_selection_01_clean.csv",
                 "sample_selection_03_models.csv", "sample_selection_04_additional.csv")])
check("Row-count log consistent", (sel.rows_before - sel.rows_after == sel.rows_removed).all()
      and (sel.rows_after <= sel.rows_before).all(), f"{len(sel)} logged filter/merge steps")

out = pd.DataFrame(checks)
out.to_csv(TAB / "verification_checks.csv", index=False)
print(f"{(out.result == 'PASS').sum()} of {len(out)} checks passed")
assert (out.result == "PASS").all(), "verification failed"
