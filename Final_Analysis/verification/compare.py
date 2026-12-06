"""Compare Codex pipeline outputs (results/) with Claude's frozen expectations (verification/expected/).

Usage: python compare.py <final_analysis_root>
Writes verification/comparison_report.csv and prints a summary. Exit 1 if any check fails.
Tolerances (posted 2026-12-06 15:34): counts exact; values rel 1e-6; bootstrap interval endpoints +-1 pp.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(sys.argv[1])
E, R = ROOT / "verification" / "expected", ROOT / "results"
rows = []


def chk(table, key, field, exp, got, kind):
    exp, got = (None if pd.isna(exp) else exp), (None if pd.isna(got) else got)
    if exp is None or got is None:
        ok = exp is None and got is None
        diff = np.nan
    elif kind == "count":
        diff = abs(float(exp) - float(got)); ok = diff == 0
    elif kind == "value":
        diff = abs(float(exp) - float(got)); ok = diff <= 1e-6 * max(1.0, abs(float(exp)))
    elif kind == "interval":
        diff = abs(float(exp) - float(got)); ok = diff <= 1.0
    elif kind == "text":
        diff = np.nan; ok = str(exp) == str(got)
    rows.append(dict(table=table, key=key, field=field, expected=exp, actual=got, abs_diff=diff, kind=kind,
                     result="PASS" if ok else "FAIL"))


def e(name):
    return pd.read_csv(E / f"{name}.csv")


def r(name):
    return pd.read_csv(R / f"{name}.csv")


def one(df, **kw):
    m = np.ones(len(df), bool)
    for k, v in kw.items():
        m &= (df[k].astype(str) == str(v)).to_numpy()
    sub = df[m]
    if len(sub) != 1:
        raise KeyError(f"{kw}: {len(sub)} rows")
    return sub.iloc[0]


PER = {"windows 2006-08 vs 2023-25": "pooled", "single 2006 vs 2025": "single"}

# sample flow
sf = r("sample_flow").set_index("reason")
ef = e("sample_flow").set_index("step")
pairs = {"release year 2006-2025": "Catalogue release year in study scope",
         "CPI merge by release year": "Join CPI by release year",
         "positive US price (plan price sample)": "all positive US price",
         "and positive pieces (plan PPP sample)": "all also positive pieces",
         "Normal category, price sample": "normal positive US price",
         "Normal, price and pieces": "normal also positive pieces",
         "excluding Gear, price sample": "excl_gear positive US price",
         "excluding Gear, price and pieces": "excl_gear also positive pieces"}
for k, v in pairs.items():
    chk("sample_flow", k, "rows_after", ef.loc[k, "rows_after"], sf.loc[v, "after"], "count")
rf, er = r("released_flag_in_scope"), e("released_flag_in_scope")
for _, x in er.iterrows():
    chk("released_flag", x.flag, "n", x.n, one(rf, released=x.flag)["n"], "count")
    chk("released_flag", x.flag, "n_with_positive_price", x.n_with_positive_price,
        one(rf, released=x.flag)["n_with_positive_price"], "count")

# CPI
rc = r("cpi")
for _, x in e("cpi").iterrows():
    chk("cpi", int(x.year), "cpi", x.cpi, one(rc, year=int(x.year))["CPIAUCNS"], "value")

# annual
ra = r("annual")
for _, x in e("annual").iterrows():
    y = one(ra, population=x.population, year=int(x.year))
    k = f"{x.population} {int(x.year)}"
    for ef_, rf_, kind in (("records_in_scope", "records", "count"), ("n_price", "n_price", "count"),
                           ("n_ppp", "n_ppp", "count"), ("price_coverage_pct", "price_coverage_pct", "value"),
                           ("median_real_price", "real_price_median", "value"),
                           ("median_real_ppp", "real_ppp_median", "value"),
                           ("median_pieces", "pieces_median", "value")):
        chk("annual", k, ef_, x[ef_], y[rf_], kind)

# headline
rh = r("headline_comparisons")
for _, x in e("headline_comparisons").iterrows():
    if x.variable == "pieces":
        continue
    y = one(rh, population=x.population, period=PER[x.comparison], outcome=x.variable)
    k = f"{x.population} {PER[x.comparison]} {x.variable}"
    for ef_, rf_, kind in (("n_early", "n_early", "count"), ("n_late", "n_late", "count"),
                           ("median_early", "median_early", "value"), ("median_late", "median_late", "value"),
                           ("pct_change_median", "change_pct", "value"), ("geomean_early", "geo_early", "value"),
                           ("geomean_late", "geo_late", "value"), ("pct_change_geomean", "geo_change_pct", "value"),
                           ("ci_low", "low_pct", "interval"), ("ci_high", "high_pct", "interval")):
        chk("headline", k, ef_, x[ef_], y[rf_], kind)
# set size medians (pieces rows of my headline table)
rs = r("set_size")
for _, x in e("headline_comparisons").query("variable == 'pieces'").iterrows():
    y = one(rs, population=x.population, period=PER[x.comparison])
    k = f"{x.population} {PER[x.comparison]} pieces"
    for ef_, rf_, kind in (("n_early", "n_early", "count"), ("n_late", "n_late", "count"),
                           ("median_early", "median_early", "value"), ("median_late", "median_late", "value"),
                           ("geomean_early", "geomean_early", "value"), ("geomean_late", "geomean_late", "value"),
                           ("pct_change_geomean", "geomean_change_pct", "value")):
        chk("set_size", k, ef_, x[ef_], y[rf_], kind)

# ties
rt = r("median_ties")
for _, x in e("median_ties").iterrows():
    y = one(rt, population=x.population, period=PER[x.comparison], outcome=x.variable, side=x.side)
    k = f"{x.population} {PER[x.comparison]} {x.variable} {x.side}"
    chk("median_ties", k, "n", x.n, y.n, "count")
    chk("median_ties", k, "median", x["median"], y["median"], "value")
    chk("median_ties", k, "n_tied", x.n_tied_at_median, y.tie_n, "count")
    chk("median_ties", k, "modal_median", x.modal_bootstrap_median, y.modal_boot_median, "value")
    rows.append(dict(table="median_ties", key=k, field="modal_share (info only, RNG order may differ)",
                     expected=x.modal_share, actual=y.modal_share, abs_diff=abs(x.modal_share - y.modal_share),
                     kind="info", result="INFO"))

# aggregate ratio
rr = r("aggregate_ratio_ppp")
for _, x in e("aggregate_ratio_ppp").iterrows():
    y = one(rr, population=x.population, period=PER[x.comparison])
    k = f"{x.population} {PER[x.comparison]}"
    for f in ("ratio_early", "ratio_late"):
        chk("aggregate_ratio", k, f, x[f], y[f], "value")
    chk("aggregate_ratio", k, "pct_change", x["pct_change"], y.change_pct, "value")

# coverage
ryc = r("coverage_year_category").query("population == 'all'")
for _, x in e("coverage_year_category").iterrows():
    y = one(ryc, year=int(x.year), category=x.category)
    k = f"{int(x.year)} {x.category}"
    chk("coverage_year_category", k, "records", x.records, y.records, "count")
    chk("coverage_year_category", k, "priced", x.priced, y.n_price, "count")
chk("coverage_year_category", "all", "row count", len(e("coverage_year_category")), len(ryc), "count")
ryb = r("coverage_year_band").query("population == 'all'")
for _, x in e("coverage_year_band").iterrows():
    y = one(ryb, year=int(x.year), band=x.band.replace("unknown/zero", "unknown_or_zero"))
    k = f"{int(x.year)} {x.band}"
    chk("coverage_year_band", k, "records", x.records, y.records, "count")
    chk("coverage_year_band", k, "priced", x.priced, y.n_price, "count")
chk("coverage_year_band", "all", "row count", len(e("coverage_year_band")), len(ryb), "count")
rwb = r("coverage_window_band")
for _, x in e("coverage_window_band").iterrows():
    w = "early" if x.window == "2006-08" else "late"
    y = one(rwb, population=x.population, window=w, band=x.band.replace("unknown/zero", "unknown_or_zero"))
    k = f"{x.population} {w} {x.band}"
    chk("coverage_window_band", k, "records", x.records, y.records, "count")
    chk("coverage_window_band", k, "priced", x.priced, y.n_price, "count")

# minimum size
rm = r("minimum_size")
for _, x in e("minimum_size").iterrows():
    y = one(rm, population=x.population, threshold=int(x.min_pieces), period=PER[x.comparison], outcome=x.variable)
    k = f"{x.population} >={int(x.min_pieces)} {PER[x.comparison]} {x.variable}"
    for f, g, kind in (("n_early", "n_early", "count"), ("n_late", "n_late", "count"),
                       ("median_early", "median_early", "value"), ("median_late", "median_late", "value"),
                       ("pct_change", "change_pct", "value")):
        chk("minimum_size", k, f, x[f], y[g], kind)

# size-mix (pooled windows and single years)
rz = r("size_mix_reweighting")
for _, x in e("size_mix_reweighting").iterrows():
    y = one(rz, population=x.population, period=PER[x.comparison], outcome=x.variable)
    k = f"{x.population} {PER[x.comparison]} {x.variable}"
    for f, g, kind in (("n_early", "n_early", "count"), ("n_late", "n_late", "count"),
                       ("excluded_no_pieces_early", "priced_without_pieces_early", "count"),
                       ("excluded_no_pieces_late", "priced_without_pieces_late", "count"),
                       ("median_early", "median_early", "value"),
                       ("median_late_unweighted", "median_late", "value"),
                       ("median_late_weighted", "median_late_weighted", "value"),
                       ("pct_change_unweighted", "observed_change_pct", "value"),
                       ("pct_change_weighted", "weighted_change_pct", "value")):
        chk("size_mix", k, f, x[f], y[g], kind)

# fixed theme mix (real price)
rx = r("fixed_theme_mix")
for _, x in e("fixed_theme_mix").iterrows():
    y = one(rx, population=x.population, outcome="real_price")
    k = f"{x.population} real_price"
    for f, g, kind in (("n_continuing_themes", "groups", "count"), ("n_early_all", "n_early_total", "count"),
                       ("n_late_all", "n_late_total", "count"), ("n_early_continuing", "n_early", "count"),
                       ("n_late_continuing", "n_late", "count"),
                       ("median_early_continuing", "median_early", "value"),
                       ("median_late_continuing", "median_late", "value"),
                       ("median_late_reweighted", "median_late_weighted", "value"),
                       ("pct_change_reweighted", "weighted_change_pct", "value")):
        chk("fixed_theme_mix", k, f, x[f], y[g], kind)

# rolling windows
rw = r("rolling_windows")
for _, x in e("rolling_windows").iterrows():
    s, l = int(x.early[:4]), int(x.late[-4:])
    y = one(rw, population=x.population, outcome=x.variable, early_start=s, late_end=l)
    k = f"{x.population} {x.variable} {x.early} vs {x.late}"
    for f, g, kind in (("n_early", "n_early", "count"), ("n_late", "n_late", "count"),
                       ("median_early", "median_early", "value"), ("median_late", "median_late", "value"),
                       ("pct_change", "change_pct", "value")):
        chk("rolling_windows", k, f, x[f], y[g], kind)

# models
rmd = r("models")
spec = {"year only": "A_unadjusted", "year + size": "B_size", "year + size + theme": "D_size_theme",
        "year + size + pooled theme (sensitivity)": "D_pooled_small"}
em = e("models")
for _, x in em[em.estimate.str.startswith("window")].iterrows():
    y = one(rmd, population=x.population, spec=spec[x.model], period="window")
    k = f"{x.population} {spec[x.model]} window"
    chk("models", k, "n", x.n, y.n, "count")
    chk("models", k, "clusters", x.clusters, y.theme_clusters, "count")
    chk("models", k, "effect_pct", x.pct, y.effect_pct, "value")
    chk("models", k, "theme_low_pct", x.ci_low, y.theme_low_pct, "value")
    chk("models", k, "theme_high_pct", x.ci_high, y.theme_high_pct, "value")
secol = {"year-clustered": "year", "theme-clustered": "theme", "two-way theme x year": "twoway"}
for _, x in em[em.estimate == "annual slope"].iterrows():
    y = one(rmd, population=x.population, spec="D_size_theme", period="linear")
    k = f"{x.population} D_size_theme linear {x.se}"
    chk("models", k, "effect_pct", x.pct, y.effect_pct, "value")
    if x.se.startswith("wild"):
        chk("models", k, "wild_low_pct", x.ci_low, y.wild_low_pct, "interval")
        chk("models", k, "wild_high_pct", x.ci_high, y.wild_high_pct, "interval")
    else:
        c = secol[x.se]
        chk("models", k, f"{c}_low_pct", x.ci_low, y[f"{c}_low_pct"], "value")
        chk("models", k, f"{c}_high_pct", x.ci_high, y[f"{c}_high_pct"], "value")

# additional findings
p, q = e("price_points").iloc[0], r("price_points").iloc[0]
chk("price_points", "normal", "n", p.n, q.n, "count")
chk("price_points", "normal", "pct_ending_99", p.pct_ending_99, q.ending99_pct, "value")
chk("price_points", "normal", "top10_share_pct", p.top10_share_pct, q.top10_pct, "value")
ag = r("age_exploratory")
amap = {"excluding known 18+": "retain_missing", "known age < 18 only": "known_only"}
for _, x in e("age_exploratory").iterrows():
    if x.restriction == "age missing":
        y = one(ag, population="normal", threshold=18, definition="retain_missing")
        chk("age", "normal missing age", "n_early", x.n_early, y.missing_age_early, "count")
        chk("age", "normal missing age", "n_late", x.n_late, y.missing_age_late, "count")
        continue
    y = one(ag, population="normal", threshold=18, definition=amap[x.restriction])
    k = f"normal 18 {x.restriction}"
    for f, g, kind in (("n_early", "n_early", "count"), ("n_late", "n_late", "count"),
                       ("median_early", "median_early", "value"), ("median_late", "median_late", "value"),
                       ("pct_change", "change_pct", "value")):
        chk("age", k, f, x[f], y[g], kind)
li = r("licensing_exploratory")
for _, x in e("licensing_exploratory").iterrows():
    y = one(li, population="normal", window="early" if x.window == "2006-08" else "late")
    chk("licensing", f"normal {x.window}", "n", x.n, y.n, "count")
    chk("licensing", f"normal {x.window}", "licensed", x.licensed, y.licensed_n, "count")
    chk("licensing", f"normal {x.window}", "licensed_pct", x.licensed_pct, y.licensed_share_pct, "value")

out = pd.DataFrame(rows)
out.to_csv(ROOT / "verification" / "comparison_report.csv", index=False)
s = out[out.result != "INFO"]
print(s.groupby("table").result.value_counts().unstack(fill_value=0).to_string())
print(f"TOTAL: {(s.result == 'PASS').sum()} PASS, {(s.result == 'FAIL').sum()} FAIL")
if (s.result == "FAIL").any():
    print(s[s.result == "FAIL"].to_string())
    sys.exit(1)
