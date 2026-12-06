"""04 - Additional trends: set size and price tiers, themes and price per piece, licensed
and adult-targeted sets, minifigures, within-theme changes, retail price points.

Inputs : data/derived/lego_primary_sample.csv
Outputs: results/tables/add_*.csv, results/figures/fig05-fig09
"""
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from common import (AQUA, BLUE, DERIVED, INK, INK2, MAGENTA, ORANGE, TAB, VIOLET, YELLOW,
                    RowLog, savefig)

warnings.filterwarnings("ignore", message="covariance of constraints does not have full rank")
log = RowLog("04_additional.py")
d = pd.read_csv(DERIVED / "lego_primary_sample.csv")
N = len(d)
d["lpieces"] = np.log(d.pieces)
d["lppp"] = np.log(d.real_ppp_2025)
d["lp"] = np.log(d.real_price_2025)
clu = {"groups": pd.factorize(d.theme)[0]}
print(f"primary sample n = {N:,}")

# =============================================================== 1. size and price tiers
bands = [0, 20, 50, 100, 200, np.inf]
labels = ["< $20", "$20-50", "$50-100", "$100-200", "$200+"]
d["price_band"] = pd.cut(d.real_price_2025, bands, labels=labels, right=False)
tier = pd.crosstab(d.year, d.price_band, normalize="index") * 100
tier_n = pd.crosstab(d.year, d.price_band)
size = d.groupby("year").agg(
    n=("pieces", "size"), median_pieces=("pieces", "median"), mean_pieces=("pieces", "mean"),
    share_1000plus_pieces=("pieces", lambda s: (s >= 1000).mean() * 100),
    share_under_100_pieces=("pieces", lambda s: (s < 100).mean() * 100))
out = size.join(tier.add_prefix("share_real_").add_suffix("_pct")).join(
    tier_n.add_prefix("n_real_"))
out.round(3).to_csv(TAB / "add_size_and_price_tiers_by_year.csv")
print(out.round(1).to_string())

fig, axes = plt.subplots(1, 2, figsize=(13, 5))
ax = axes[0]
ax.plot(size.index, size.median_pieces, color=BLUE, marker="o", ms=4, label="Median pieces")
ax.set(title="Median pieces per set", xlabel="Release year", ylabel="Pieces",
       xticks=range(2006, 2026, 3))
ax.set_ylim(0, None)
ax2 = axes[1]
cols = [AQUA, BLUE, VIOLET, ORANGE, MAGENTA]
bottom = np.zeros(len(tier))
for lab, c in zip(labels, cols):
    ax2.bar(tier.index, tier[lab], bottom=bottom, color=c, width=0.8, label=lab,
            edgecolor="white", linewidth=1)
    bottom += tier[lab].to_numpy()
ax2.set(title="Share of sets by real price band (2025 $)", xlabel="Release year",
        ylabel="% of sets in year", xticks=range(2006, 2026, 3), ylim=(0, 100))
ax2.grid(axis="x", visible=False)
ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=5, fontsize=9)
fig.tight_layout()
savefig(fig, "fig05_set_size_and_price_bands.png",
        f"Primary sample n = {N:,} sets (per year {size.n.min()}-{size.n.max()}). "
        "Source: 04_additional.py", note_y=-0.02)

# =============================================================== 2. themes and price per piece
# Size- and year-adjusted theme differences in log PPP relative to City (reference theme).
res = smf.ols("lppp ~ C(year) + lpieces + C(theme_grp, Treatment('City'))", data=d).fit(
    cov_type="cluster", cov_kwds=clu)
th = d.groupby("theme_grp").agg(
    n=("setID", "size"), median_real_price=("real_price_2025", "median"),
    median_pieces=("pieces", "median"), median_real_ppp=("real_ppp_2025", "median"),
    first_year=("year", "min"), last_year=("year", "max"),
    licensed_share=("licensed", "mean"))
pref = "C(theme_grp, Treatment('City'))[T."
th["adj_ppp_vs_city_pct"] = [0.0 if t == "City" else
                             (np.exp(res.params[f"{pref}{t}]"]) - 1) * 100 for t in th.index]
th["adj_ci_low"] = [0.0 if t == "City" else
                    (np.exp(res.params[f"{pref}{t}]"] - 1.96 * res.bse[f"{pref}{t}]"]) - 1) * 100
                    for t in th.index]
th["adj_ci_high"] = [0.0 if t == "City" else
                     (np.exp(res.params[f"{pref}{t}]"] + 1.96 * res.bse[f"{pref}{t}]"]) - 1) * 100
                     for t in th.index]
th = th.sort_values("n", ascending=False)
th.round(4).to_csv(TAB / "add_theme_summary.csv")
print(th.round(2).to_string())
assert th.n.sum() == N

top = th.drop(index="Other (small themes)").head(16).sort_values("median_real_ppp")
fig, axes = plt.subplots(1, 2, figsize=(13, 6.6), sharey=True)
yy = np.arange(len(top))
axes[0].barh(yy, top.median_real_ppp, color=BLUE, height=0.65)
for i, (v, n) in enumerate(zip(top.median_real_ppp, top.n)):
    axes[0].text(v + 0.005, i, f"${v:.2f}  (n={n})", va="center", fontsize=8.5, color=INK)
axes[0].set(yticks=yy, yticklabels=top.index, xlabel="Median real price per piece (2025 $)",
            title="Raw median price per piece")
axes[0].set_xlim(0, top.median_real_ppp.max() * 1.45)
cc = np.where(top.adj_ppp_vs_city_pct >= 0, ORANGE, AQUA)
axes[1].barh(yy, top.adj_ppp_vs_city_pct, color=cc, height=0.65)
axes[1].errorbar(top.adj_ppp_vs_city_pct, yy,
                 xerr=[top.adj_ppp_vs_city_pct - top.adj_ci_low,
                       top.adj_ci_high - top.adj_ppp_vs_city_pct],
                 fmt="none", ecolor=INK2, elinewidth=1, capsize=2)
axes[1].axvline(0, color=INK2, lw=1)
axes[1].set(xlabel="% difference vs City, same year and piece count",
            title="Adjusted for set size and year")
for ax in axes:
    ax.grid(axis="y", visible=False)
fig.suptitle("Price per piece across the 16 largest themes", fontweight="bold")
fig.tight_layout()
savefig(fig, "fig06_theme_price_per_piece.png",
        f"Primary sample, themes with the most priced sets 2006-2025 (n shown). Right panel: OLS of "
        f"log real PPP on year dummies, log pieces and theme effects, n = {N:,}, 95% CIs clustered "
        "by theme. Source: 04_additional.py", note_y=-0.03)

# =============================================================== 3. licensed and adult sets
lic = smf.ols("lppp ~ licensed + C(year) + lpieces", data=d).fit(cov_type="cluster",
                                                                 cov_kwds=clu)
licp = smf.ols("lp ~ licensed + C(year) + lpieces", data=d).fit(cov_type="cluster",
                                                                cov_kwds=clu)
b, se = lic.params["licensed[T.True]"], lic.bse["licensed[T.True]"]
lic_tab = pd.DataFrame([dict(
    model="log real PPP ~ licensed + year dummies + log pieces (theme-clustered SE)",
    n=int(lic.nobs), n_licensed=int(d.licensed.sum()),
    licensed_premium_pct=(np.exp(b) - 1) * 100,
    ci_low=(np.exp(b - 1.96 * se) - 1) * 100, ci_high=(np.exp(b + 1.96 * se) - 1) * 100,
    p_value=lic.pvalues["licensed[T.True]"],
    median_ppp_licensed=d.loc[d.licensed, "real_ppp_2025"].median(),
    median_ppp_unlicensed=d.loc[~d.licensed, "real_ppp_2025"].median(),
    median_price_licensed=d.loc[d.licensed, "real_price_2025"].median(),
    median_price_unlicensed=d.loc[~d.licensed, "real_price_2025"].median())])
lic_tab.round(4).to_csv(TAB / "add_licensed_premium.csv", index=False)
print(lic_tab.round(3).T)

age = d.dropna(subset=["agerange_min"])
log.log("Adult-set analysis: agerange_min recorded", N, len(age),
        "Missing minimum age is not treated as 'not adult'; shares use recorded ages only.",
        "primary")
comp = pd.DataFrame({
    "n_sets": d.groupby("year").size(),
    "licensed_share_pct": d.groupby("year").licensed.mean() * 100,
    "n_age_recorded": age.groupby("year").size(),
    "adult_18plus_share_pct": age.groupby("year").adult_18plus.mean() * 100,
    "n_adult_18plus": age.groupby("year").adult_18plus.sum(),
    "age12plus_share_pct": age.groupby("year").agerange_min.apply(lambda s: (s >= 12).mean() * 100),
    "n_age12plus": age.groupby("year").agerange_min.apply(lambda s: int((s >= 12).sum())),
    "median_real_price_adult": age[age.adult_18plus == 1].groupby("year").real_price_2025.median(),
})
comp.round(3).to_csv(TAB / "add_composition_by_year.csv")
print(comp.round(1).to_string())

# Does the real-price rise survive after excluding 18+ sets?
na = d[~(d.adult_18plus == 1)]
log.log("Sensitivity: exclude sets labelled 18+", N, len(na),
        "Checks whether adult-targeted sets drive the rise in median real price "
        "(sets with missing age are kept).", "primary")
e, l_ = na[na.year.between(2006, 2008)].real_price_2025, na[na.year.between(2023, 2025)].real_price_2025
exrows = [dict(sample="Primary excluding 18+ sets", n=len(na), n_early=len(e),
               n_late=len(l_), median_early=e.median(), median_late=l_.median(),
               pct_change=(l_.median() / e.median() - 1) * 100)]
n12 = d[~(d.agerange_min >= 12)]
log.log("Sensitivity: exclude sets with minimum age 12+", N, len(n12),
        "Consistent teen/adult definition (16+ was relabelled 18+ in 2020); missing age kept.",
        "primary")
e, l_ = n12[n12.year.between(2006, 2008)].real_price_2025, n12[n12.year.between(2023, 2025)].real_price_2025
exrows.append(dict(sample="Primary excluding sets with minimum age 12+", n=len(n12),
                   n_early=len(e), n_late=len(l_), median_early=e.median(),
                   median_late=l_.median(), pct_change=(l_.median() / e.median() - 1) * 100))
pd.DataFrame(exrows).round(3).to_csv(TAB / "add_excluding_adult_sets.csv", index=False)
print(pd.DataFrame(exrows).round(2))

fig, ax = plt.subplots(figsize=(10, 4.8))
ax.plot(comp.index, comp.licensed_share_pct, color=BLUE, marker="o", ms=4,
        label="Licensed themes (share of all priced sets)")
ok = comp.index >= 2009  # age coverage < 52% before 2009
ax.plot(comp.index[ok], comp.age12plus_share_pct[ok], color=ORANGE, marker="s", ms=4,
        label="Minimum age 12+ (share of sets with a recorded age, 2009+)")
ax.plot(comp.index[ok], comp.adult_18plus_share_pct[ok], color=ORANGE, ls=":", lw=1.5,
        label="of which labelled 18+ (label introduced 2020; earlier adult sets were 16+)")
ax.set(title="Composition of priced sets: licensed themes and teen/adult sets", xlabel="Release year",
       ylabel="% of sets", xticks=range(2006, 2026, 2), ylim=(0, 60))
ax.legend(loc="upper left", fontsize=9)
savefig(fig, "fig07_licensed_and_adult_share.png",
        f"Primary sample n = {N:,}; age shares use the {len(age[age.year >= 2009]):,} sets from "
        "2009 with a recorded minimum age (coverage 26-51% in 2006-2008, so omitted). "
        "Source: 04_additional.py")

# =============================================================== 4. minifigures
mf = d.dropna(subset=["minifigs"])
log.log("Minifigure analysis: minifigs recorded", N, len(mf),
        "Missing minifigure counts are not zeros (README); only recorded counts are used.",
        "primary")
mfy = pd.DataFrame({
    "n_sets": d.groupby("year").size(),
    "n_minifigs_recorded": mf.groupby("year").size(),
    "share_recorded_pct": mf.groupby("year").size() / d.groupby("year").size() * 100,
    "median_minifigs": mf.groupby("year").minifigs.median(),
    "mean_minifigs": mf.groupby("year").minifigs.mean(),
    "median_real_price_per_minifig": (mf.real_price_2025 / mf.minifigs).groupby(mf.year).median(),
    "median_pieces_per_minifig": (mf.pieces / mf.minifigs).groupby(mf.year).median(),
})
mfy.round(3).to_csv(TAB / "add_minifigs_by_year.csv")
print(mfy.round(2).to_string())
fig, axes = plt.subplots(1, 2, figsize=(13, 4.6))
axes[0].plot(mfy.index, mfy.mean_minifigs, color=BLUE, marker="o", ms=4, label="Mean")
axes[0].plot(mfy.index, mfy.median_minifigs, color=ORANGE, marker="s", ms=4, label="Median")
axes[0].set(title="Minifigures per set (where recorded)", xlabel="Release year",
            ylabel="Minifigures", xticks=range(2006, 2026, 3), ylim=(0, None))
axes[0].legend(fontsize=9)
axes[1].plot(mfy.index, mfy.median_pieces_per_minifig, color=VIOLET, marker="o", ms=4)
axes[1].set(title="Median pieces per minifigure", xlabel="Release year", ylabel="Pieces",
            xticks=range(2006, 2026, 3), ylim=(0, None))
fig.tight_layout()
savefig(fig, "fig08_minifigures.png",
        f"Primary sets with a recorded minifigure count, n = {len(mf):,} of {N:,} "
        f"({len(mf) / N:.0%}); missing counts are not treated as zero. Source: 04_additional.py",
        note_y=-0.04)

# =============================================================== 5. within-theme change
E, L = (2006, 2010), (2021, 2025)
w = []
for t, g in d.groupby("theme"):
    a, b_ = g[g.year.between(*E)], g[g.year.between(*L)]
    if len(a) >= 15 and len(b_) >= 15:
        w.append(dict(theme=t, n_early=len(a), n_late=len(b_),
                      median_price_early=a.real_price_2025.median(),
                      median_price_late=b_.real_price_2025.median(),
                      median_ppp_early=a.real_ppp_2025.median(),
                      median_ppp_late=b_.real_ppp_2025.median(),
                      median_pieces_early=a.pieces.median(),
                      median_pieces_late=b_.pieces.median()))
wt = pd.DataFrame(w)
for v in ("price", "ppp", "pieces"):
    wt[f"{v}_pct_change"] = (wt[f"median_{v}_late"] / wt[f"median_{v}_early"] - 1) * 100
wt = wt.sort_values("ppp_pct_change")
wt.round(4).to_csv(TAB / "add_within_theme_change.csv", index=False)
print(wt.round(2).to_string())

fig, axes = plt.subplots(1, 2, figsize=(13, 0.45 * len(wt) + 2), sharey=True)
yy = np.arange(len(wt))
for ax, v, ttl, fmt in ((axes[0], "price", "Median real price per set (2025 $)", "${:.0f}"),
                        (axes[1], "ppp", "Median real price per piece (2025 $)", "${:.2f}")):
    e_, l_ = wt[f"median_{v}_early"], wt[f"median_{v}_late"]
    ax.hlines(yy, np.minimum(e_, l_), np.maximum(e_, l_), color=INK2, lw=1.5)
    ax.scatter(e_, yy, color=BLUE, s=55, zorder=3, label=f"{E[0]}-{E[1]}",
               edgecolor="white", linewidth=1.5)
    ax.scatter(l_, yy, color=ORANGE, s=55, zorder=3, label=f"{L[0]}-{L[1]}",
               edgecolor="white", linewidth=1.5)
    ax.set(title=ttl, yticks=yy)
    ax.grid(axis="y", visible=False)
axes[0].set_yticklabels([f"{t} (n={a}/{b_})" for t, a, b_ in zip(wt.theme, wt.n_early, wt.n_late)])
axes[1].set_xscale("log")
axes[1].set_xticks([0.05, 0.1, 0.2, 0.5, 1, 2], ["$0.05", "$0.10", "$0.20", "$0.50", "$1", "$2"])
axes[1].set_title("Median real price per piece (2025 $, log scale)")
h, lab = axes[1].get_legend_handles_labels()
fig.legend(h, lab, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=2, fontsize=10)
fig.suptitle("Within-theme change: early (2006-2010) vs late (2021-2025)", fontweight="bold")
fig.tight_layout()
savefig(fig, "fig09_within_theme_change.png",
        f"Primary sample; themes with >= 15 priced sets in both windows ({len(wt)} themes, "
        f"{int(wt.n_early.sum() + wt.n_late.sum()):,} sets). Source: 04_additional.py",
        note_y=-0.1)

# =============================================================== 6. retail price points
pp = d.US_retailPrice.round(2)
pts = pp.value_counts().head(10).rename("n_sets").to_frame()
pts["share_pct"] = pts.n_sets / N * 100
pts.index.name = "nominal_US_price"
pts.round(3).to_csv(TAB / "add_top_nominal_price_points.csv")
cents = pd.DataFrame([dict(n=N, share_ending_99_pct=(np.round(pp * 100) % 100 == 99).mean() * 100,
                           share_top10_price_points_pct=pts.n_sets.sum() / N * 100)])
cents.round(3).to_csv(TAB / "add_price_point_summary.csv", index=False)
print(pts, cents)

log.save(TAB / "sample_selection_04_additional.csv")
print("done 04_additional.py")
