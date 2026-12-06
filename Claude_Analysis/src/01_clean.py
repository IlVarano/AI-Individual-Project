"""01 - Clean the raw LEGO data, merge annual CPI and build the analysis samples.

Inputs : data/raw/legosets_1970_2025_raw.csv, data/raw/US_CPI_Index.csv (read only)
Outputs: data/derived/*.csv, results/tables/{sample_selection, data-quality} tables
"""
import hashlib

import numpy as np
import pandas as pd

from common import (BASE_YEAR, CPI_2025_EXPECTED, CPI_RAW, DERIVED, LEGO_RAW, MIN_THEME_N,
                    TAB, YEAR_MAX, YEAR_MIN, RowLog, read_cpi, read_lego)

log = RowLog("01_clean.py")

# ---------------------------------------------------------------- raw file fingerprints
hashes = pd.DataFrame([
    {"file": p.name, "bytes": p.stat().st_size,
     "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in (LEGO_RAW, CPI_RAW)])
hashes.to_csv(TAB / "raw_file_hashes.csv", index=False)

# ---------------------------------------------------------------- read
raw = read_lego()
cpi = read_cpi()
print(f"raw LEGO file: {raw.shape[0]:,} rows x {raw.shape[1]} columns; CPI: {len(cpi)} rows")
assert raw.shape == (21546, 36), "raw LEGO file does not match the documented shape"
assert cpi["year"].tolist() == list(range(YEAR_MIN, YEAR_MAX + 1)), "CPI years incomplete"
assert cpi["cpi"].notna().all() and (cpi["cpi"] > 0).all(), "CPI has missing/non-positive values"
cpi_base = float(cpi.loc[cpi.year == BASE_YEAR, "cpi"].iloc[0])
assert np.isclose(cpi_base, CPI_2025_EXPECTED), "2025 CPI differs from documented 321.943"
cpi["cpi_factor_to_2025"] = cpi_base / cpi["cpi"]
cpi.to_csv(TAB / "cpi_table.csv", index=False)

# ---------------------------------------------------------------- duplicates
assert raw["setID"].is_unique
n = len(raw)
df = raw.drop_duplicates()
log.log("Drop exact duplicate rows", n, len(df), "Identical records would double count; none found.")
# Six pre-2006 records share a number-variant but have different names/years (distinct
# 1970s-80s products), so number-variant is NOT used to drop rows; setID is the key.
raw[raw.duplicated(["number", "numberVariant"], keep=False)][
    ["setID", "number", "numberVariant", "name", "year", "theme"]].to_csv(
    TAB / "number_variant_collisions_full_file.csv", index=False)

# ---------------------------------------------------------------- year scope
n = len(df)
df = df[df["year"].between(YEAR_MIN, YEAR_MAX)].copy()
log.log("Keep years 2006-2025", n, len(df), "Analysis period defined in plan.md.")
assert sorted(df.year.unique()) == list(range(YEAR_MIN, YEAR_MAX + 1))
assert not df.duplicated(["number", "numberVariant"]).any(), "number-variant dup in scope"

# ---------------------------------------------------------------- CPI merge
n = len(df)
df = df.merge(cpi[["year", "cpi"]], on="year", how="left", validate="many_to_one",
              indicator=True)
assert (df["_merge"] == "both").all(), "some LEGO years did not match a CPI year"
df = df.drop(columns="_merge")
log.log("Left-merge annual CPI by year", n, len(df),
        "Many-to-one merge on release year; every record matched (row count unchanged).")

# ---------------------------------------------------------------- derived variables
# Missing values stay missing (NaN); they are never set to zero.
df["valid_price"] = df["US_retailPrice"].gt(0)          # NaN -> False
df["valid_pieces"] = df["pieces"].gt(0)                 # NaN or 0 -> False
df["real_price_2025"] = np.where(df.valid_price,
                                 df.US_retailPrice * cpi_base / df.cpi, np.nan)
df["nominal_ppp"] = np.where(df.valid_price & df.valid_pieces,
                             df.US_retailPrice / df.pieces, np.nan)
df["real_ppp_2025"] = np.where(df.valid_price & df.valid_pieces,
                               df.real_price_2025 / df.pieces, np.nan)
df["is_normal"] = df["category"].eq("Normal")
df["licensed"] = df["themeGroup"].eq("Licensed")
df["adult_18plus"] = np.where(df.agerange_min.notna(), df.agerange_min.ge(18), np.nan)

# Near-duplicates: same name, year, theme, piece count and US price under different
# set numbers (re-numbered or regional variants). Kept in the primary sample, flagged,
# and removed in a sensitivity check.
key = ["name", "year", "theme", "pieces", "US_retailPrice"]
priced = df.valid_price
df["near_duplicate"] = False
df.loc[priced, "near_duplicate"] = df.loc[priced].duplicated(subset=key, keep="first")
df.loc[priced & df.duplicated(subset=key, keep=False)].sort_values(key)[
    ["setID", "number", "numberVariant"] + key + ["category"]].to_csv(
    TAB / "near_duplicates.csv", index=False)

df.to_csv(DERIVED / "lego_2006_2025_cpi.csv", index=False)

# ---------------------------------------------------------------- samples
# Plan-literal samples (plan.md wording): every record with a valid positive US price.
plan_price = df[df.valid_price].copy()
log.log("Plan-literal price sample: valid positive US price", len(df), len(plan_price),
        "plan.md: use all records with a valid positive US price; missing price is not zero.",
        "plan_price")
plan_ppp = plan_price[plan_price.valid_pieces].copy()
log.log("Plan-literal PPP sample: also pieces > 0", len(plan_price), len(plan_ppp),
        "Price per piece only defined when pieces is recorded and strictly positive.", "plan_ppp")

# Primary sample: standard building sets (category == Normal).
prim = df[df.valid_price].copy()
log.log("Primary: valid positive US price", len(df), len(prim),
        "Total-price analysis needs a recorded positive US price.", "primary")
n = len(prim)
prim = prim[prim.is_normal].copy()
log.log("Primary: category == Normal", n, len(prim),
        "Gear (merchandise, video games, clothing), Book, Collection (bundles of other sets), "
        "Extended (parts/accessories), Random and Other are not standard LEGO building sets.",
        "primary")
n = len(prim)
prim = prim[prim.valid_pieces].copy()
log.log("Primary PPP: pieces > 0", n, len(prim),
        "Price per piece requires a positive piece count (all Normal priced sets have one).",
        "primary")
assert prim.released.all()

# Theme grouping for fixed effects / comparisons, based on primary-sample frequency.
counts = prim["theme"].value_counts()
big = counts[counts >= MIN_THEME_N].index
for d in (df, prim, plan_price, plan_ppp):
    d["theme_grp"] = np.where(d["theme"].isin(big), d["theme"], "Other (small themes)")
pd.DataFrame({"theme": counts.index, "n_primary": counts.values,
              "theme_grp": np.where(counts.index.isin(big), counts.index,
                                    "Other (small themes)")}).to_csv(
    TAB / "theme_grouping.csv", index=False)
print(f"themes in primary: {len(counts)}; kept separately (n>={MIN_THEME_N}): {len(big)}; "
      f"pooled sets: {counts[counts < MIN_THEME_N].sum()}")

prim.to_csv(DERIVED / "lego_primary_sample.csv", index=False)
plan_price.to_csv(DERIVED / "lego_plan_price_sample.csv", index=False)
plan_ppp.to_csv(DERIVED / "lego_plan_ppp_sample.csv", index=False)
df.to_csv(DERIVED / "lego_2006_2025_cpi.csv", index=False)  # re-save with theme_grp

# ---------------------------------------------------------------- data-quality tables
miss = pd.DataFrame({
    "n_records_2006_2025": len(df),
    "n_missing": df.drop(columns=["cpi"]).isna().sum(),
    "share_missing": df.drop(columns=["cpi"]).isna().mean().round(4)})
miss = miss[~miss.index.isin(["valid_price", "valid_pieces", "is_normal", "licensed",
                              "near_duplicate", "theme_grp"])]
miss.index.name = "variable"
miss.to_csv(TAB / "missing_values_2006_2025.csv")

g = df.groupby("year")
cov = pd.DataFrame({
    "records": g.size(),
    "valid_price": g.valid_price.sum(),
    "valid_pieces": g.valid_pieces.sum(),
    "pieces_zero": g.pieces.apply(lambda s: (s == 0).sum()),
    "price_and_pieces": g.apply(lambda x: (x.valid_price & x.valid_pieces).sum()),
    "normal_records": g.is_normal.sum(),
    "primary_sample": prim.groupby("year").size(),
    "plan_price_sample": plan_price.groupby("year").size(),
    "plan_ppp_sample": plan_ppp.groupby("year").size(),
})
cov["share_normal_priced"] = (cov.primary_sample / cov.normal_records).round(3)
cov["primary_minifigs_recorded"] = prim.groupby("year").minifigs.count()
cov["primary_agerange_recorded"] = prim.groupby("year").agerange_min.count()
cov["cpi"] = cpi.set_index("year")["cpi"]
cov.to_csv(TAB / "coverage_by_year.csv")
assert len(cov) == 20 and cov.primary_sample.gt(0).all()

pd.crosstab(plan_price.year, plan_price.category, margins=True).to_csv(
    TAB / "priced_records_by_category_year.csv")

cols = ["setID", "number", "name", "year", "theme", "category", "pieces", "US_retailPrice",
        "real_price_2025", "real_ppp_2025"]
ext = []
for sname, s in (("primary", prim), ("plan_ppp", plan_ppp)):
    for var in ("real_price_2025", "real_ppp_2025"):
        for side, f in (("highest", s.nlargest), ("lowest", s.nsmallest)):
            e = f(10, var)[cols].copy()
            e.insert(0, "list", f"{sname}: {side} {var}")
            ext.append(e)
pd.concat(ext).to_csv(TAB / "extreme_observations.csv", index=False)

log.save(TAB / "sample_selection_01_clean.csv")
print("near-duplicates flagged in primary:", int(prim.near_duplicate.sum()))
print("done 01_clean.py")
