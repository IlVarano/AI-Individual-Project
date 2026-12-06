"""02 - Annual descriptive results for real price and real price per piece (RQ1, RQ2).

Inputs : data/derived/lego_primary_sample.csv, lego_plan_price_sample.csv, lego_plan_ppp_sample.csv
Outputs: results/tables/annual_*.csv, period_comparison.csv, results/figures/fig01-03
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import (AQUA, BLUE, DERIVED, INK2, ORANGE, SEED, TAB, YEAR_MAX, YEAR_MIN,
                    savefig)

rng = np.random.default_rng(SEED)
B = 2000  # bootstrap replications

prim = pd.read_csv(DERIVED / "lego_primary_sample.csv")
plan_price = pd.read_csv(DERIVED / "lego_plan_price_sample.csv")
plan_ppp = pd.read_csv(DERIVED / "lego_plan_ppp_sample.csv")
print(f"primary n={len(prim):,}; plan price n={len(plan_price):,}; plan ppp n={len(plan_ppp):,}")


def boot_median_ci(x: np.ndarray) -> tuple[float, float]:
    """Percentile bootstrap 95% CI of the median (resampling sets within a year)."""
    idx = rng.integers(0, len(x), size=(B, len(x)))
    meds = np.median(x[idx], axis=1)
    return tuple(np.percentile(meds, [2.5, 97.5]))


def annual(d: pd.DataFrame, var: str, ci: bool = True) -> pd.DataFrame:
    rows = []
    for y, g in d.groupby("year"):
        x = g[var].dropna().to_numpy()
        r = dict(year=y, n=len(x), mean=x.mean(), median=np.median(x),
                 p25=np.percentile(x, 25), p75=np.percentile(x, 75),
                 geo_mean=np.exp(np.log(x).mean()), min=x.min(), max=x.max())
        if ci:
            r["median_ci_low"], r["median_ci_high"] = boot_median_ci(x)
        rows.append(r)
    out = pd.DataFrame(rows)
    assert out.year.tolist() == list(range(YEAR_MIN, YEAR_MAX + 1))
    return out


tabs = {
    "annual_real_price_primary": annual(prim, "real_price_2025"),
    "annual_nominal_price_primary": annual(prim, "US_retailPrice", ci=False),
    "annual_real_ppp_primary": annual(prim, "real_ppp_2025"),
    "annual_pieces_primary": annual(prim, "pieces"),
    "annual_real_price_plan_all_priced": annual(plan_price, "real_price_2025"),
    "annual_real_ppp_plan_all_priced": annual(plan_ppp, "real_ppp_2025"),
}
for k, t in tabs.items():
    t.round(4).to_csv(TAB / f"{k}.csv", index=False)
    print(f"{k}: n per year {t.n.min()}-{t.n.max()}, total {t.n.sum():,}")

# ------------------------------------------------ headline annual table (one row per year)
rp, npr, pp, pc = (tabs[k] for k in ("annual_real_price_primary", "annual_nominal_price_primary",
                                    "annual_real_ppp_primary", "annual_pieces_primary"))
head = pd.DataFrame({
    "year": rp.year, "n_sets": rp.n,
    "median_nominal_price": npr["median"], "median_real_price_2025": rp["median"],
    "real_price_ci_low": rp.median_ci_low, "real_price_ci_high": rp.median_ci_high,
    "mean_real_price_2025": rp["mean"],
    "median_real_ppp_2025": pp["median"], "real_ppp_ci_low": pp.median_ci_low,
    "real_ppp_ci_high": pp.median_ci_high, "median_pieces": pc["median"],
    "n_plan_all_priced": tabs["annual_real_price_plan_all_priced"].n,
    "median_real_price_plan_all_priced": tabs["annual_real_price_plan_all_priced"]["median"],
    "n_plan_ppp": tabs["annual_real_ppp_plan_all_priced"].n,
    "median_real_ppp_plan_all_priced": tabs["annual_real_ppp_plan_all_priced"]["median"],
})
head.round(4).to_csv(TAB / "annual_summary_primary.csv", index=False)

# ------------------------------------------------ period comparison
# Single years are noisy (2006 has only 92 priced sets), so the headline compares pooled
# three-year windows 2006-2008 and 2023-2025; single-year 2006 vs 2025 also reported.
windows = {"2006-2008 vs 2023-2025": ((2006, 2008), (2023, 2025)),
           "2006 vs 2025": ((2006, 2006), (2025, 2025))}
rows = []
for sname, d in (("primary", prim), ("plan_all_priced", plan_price), ("plan_ppp", plan_ppp)):
    vars_ = ["real_price_2025", "US_retailPrice"] if sname != "plan_ppp" else []
    vars_ += ["real_ppp_2025", "pieces"] if sname != "plan_all_priced" else []
    for wname, (a, b) in windows.items():
        for var in vars_:
            x0 = d.loc[d.year.between(*a), var].dropna().to_numpy()
            x1 = d.loc[d.year.between(*b), var].dropna().to_numpy()
            m0, m1 = np.median(x0), np.median(x1)
            i0 = rng.integers(0, len(x0), size=(B, len(x0)))
            i1 = rng.integers(0, len(x1), size=(B, len(x1)))
            pct = (np.median(x1[i1], axis=1) / np.median(x0[i0], axis=1) - 1) * 100
            lo, hi = np.percentile(pct, [2.5, 97.5])
            rows.append(dict(sample=sname, comparison=wname, variable=var, n_start=len(x0),
                             n_end=len(x1), median_start=m0, median_end=m1,
                             pct_change_median=(m1 / m0 - 1) * 100, pct_ci_low=lo,
                             pct_ci_high=hi, mean_start=x0.mean(), mean_end=x1.mean(),
                             pct_change_mean=(x1.mean() / x0.mean() - 1) * 100))
per = pd.DataFrame(rows)
per.round(4).to_csv(TAB / "period_comparison.csv", index=False)
print(per[["sample", "comparison", "variable", "n_start", "n_end", "median_start",
           "median_end", "pct_change_median", "pct_ci_low", "pct_ci_high"]].round(3).to_string())

# ------------------------------------------------ figures
yrs = head.year
N = len(prim)

fig, ax = plt.subplots(figsize=(10, 5.4))
ax.fill_between(yrs, rp.p25, rp.p75, color=BLUE, alpha=0.12, lw=0,
                label="Real price, interquartile range")
ax.fill_between(yrs, rp.median_ci_low, rp.median_ci_high, color=BLUE, alpha=0.25, lw=0,
                label="Real median, 95% bootstrap CI")
ax.plot(yrs, rp["median"], color=BLUE, marker="o", ms=5, label="Median real price (2025 $)")
ax.plot(yrs, npr["median"], color=ORANGE, marker="s", ms=5, label="Median nominal price")
ax.plot(yrs, head.median_real_price_plan_all_priced, color=INK2, ls="--", lw=1.5,
        label="Median real price, all priced records (plan-literal)")
ax.set(title="US launch price of a typical LEGO set, 2006-2025",
       ylabel="US launch price (USD)", xlabel="Release year", xticks=range(2006, 2026, 2))
ax.set_ylim(0, 125)
ax.legend(loc="upper center", fontsize=9, ncol=2)
savefig(fig, "fig01_price_nominal_vs_real.png",
        f"Primary sample: standard ('Normal') sets with a positive US price, n = {N:,} "
        f"(per year {rp.n.min()}-{rp.n.max()}). Plan-literal: all priced records, "
        f"n = {len(plan_price):,}. Real = nominal x CPI2025/CPIyear. Source: 02_describe.py")

fig, ax = plt.subplots(figsize=(10, 5.4))
ax.fill_between(yrs, pp.p25, pp.p75, color=AQUA, alpha=0.15, lw=0,
                label="Interquartile range")
ax.fill_between(yrs, pp.median_ci_low, pp.median_ci_high, color=AQUA, alpha=0.35, lw=0,
                label="Median, 95% bootstrap CI")
ax.plot(yrs, pp["median"], color="#007a63", marker="o", ms=5,
        label="Median real price per piece (2025 $)")
ax.plot(yrs, head.median_real_ppp_plan_all_priced, color=INK2, ls="--", lw=1.5,
        label="Median, all priced records with pieces > 0 (plan-literal)")
ax.set(title="Inflation-adjusted price per piece, 2006-2025",
       ylabel="Real price per piece (2025 USD)", xlabel="Release year",
       xticks=range(2006, 2026, 2))
ax.set_ylim(0, None)
ax.legend(loc="upper right", fontsize=9)
savefig(fig, "fig02_real_price_per_piece.png",
        f"Primary sample n = {N:,} sets with positive price and pieces (per year "
        f"{pp.n.min()}-{pp.n.max()}); plan-literal n = {len(plan_ppp):,}. Source: 02_describe.py")

fig, ax = plt.subplots(figsize=(10, 4.2))
w = 0.4
ax.bar(yrs - w / 2, head.n_plan_all_priced, width=w, color=INK2, alpha=0.5,
       label="All priced records (plan-literal)")
ax.bar(yrs + w / 2, head.n_sets, width=w, color=BLUE, label="Primary sample (Normal sets)")
ax.set(title="Sets with a valid US price, by release year", ylabel="Number of records",
       xlabel="Release year", xticks=range(2006, 2026, 2))
ax.legend(loc="upper left", fontsize=9)
savefig(fig, "fig03_sample_size_by_year.png",
        f"Totals: primary n = {N:,}; all priced n = {len(plan_price):,}. Source: 02_describe.py")
print("done 02_describe.py")
