"""03 - Regression models: do real price / price-per-piece trends survive controls for set
size and theme composition? Plus a sensitivity grid for the headline estimates.

Model family (OLS, standard errors clustered by Brickset theme):
  log(y) ~ C(year) [+ log(pieces)] [+ C(theme_grp)]
with y = real price (2025 $) or real price per piece. Year effects are summarised as the
percentage change between the 2006-2008 and 2023-2025 averages of the year effects:
  exp(mean(b_2023..2025) - mean(b_2006..2008)) - 1, CI from the clustered covariance.
Linear-trend versions (year as a number) are also reported.

Inputs : data/derived/lego_primary_sample.csv, lego_plan_price_sample.csv, lego_plan_ppp_sample.csv
Outputs: results/tables/model_*.csv, sensitivity_*.csv, results/models/*.txt, figures fig04
"""
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from common import (AQUA, BLUE, DERIVED, INK2, ORANGE, RESULTS, TAB, VIOLET, RowLog,
                    savefig)

# Summary-table joint F-tests are rank deficient with theme-clustered SEs and theme FE;
# this does not affect coefficients, SEs or the contrasts used below.
warnings.filterwarnings("ignore", message="covariance of constraints does not have full rank")
MOD = RESULTS / "models"
MOD.mkdir(exist_ok=True)
log = RowLog("03_models.py")
EARLY, LATE = [2006, 2007, 2008], [2023, 2024, 2025]

prim = pd.read_csv(DERIVED / "lego_primary_sample.csv")
plan_price = pd.read_csv(DERIVED / "lego_plan_price_sample.csv")
plan_ppp = pd.read_csv(DERIVED / "lego_plan_ppp_sample.csv")


def prep(d: pd.DataFrame) -> pd.DataFrame:
    d = d.copy()
    d["lp"] = np.log(d.real_price_2025)
    d["lppp"] = np.log(d.real_ppp_2025)
    d["lpieces"] = np.log(d.pieces.where(d.pieces > 0))  # 0 or missing -> NaN, never -inf
    d["t"] = d.year - 2006
    return d


SPECS = {
    "A_unadjusted": "",
    "B_size": " + lpieces",
    "C_theme": " + C(theme_grp)",
    "D_size_theme": " + lpieces + C(theme_grp)",
}


def fit(d: pd.DataFrame, y: str, rhs: str, trend: bool = False):
    yr = "t" if trend else "C(year, Treatment(2006))"
    return smf.ols(f"{y} ~ {yr}{rhs}", data=d).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(d.theme)[0]})


def contrast(res, early=EARLY, late=LATE) -> dict:
    """% change between average year effects of the late and early windows."""
    names = res.params.index
    c = np.zeros(len(names))
    for y in late:
        if y != 2006:
            c[names.get_loc(f"C(year, Treatment(2006))[T.{y}]")] += 1 / len(late)
    for y in early:
        if y != 2006:
            c[names.get_loc(f"C(year, Treatment(2006))[T.{y}]")] -= 1 / len(early)
    tt = res.t_test(c)
    est, se = float(np.squeeze(tt.effect)), float(np.squeeze(tt.sd))
    lo, hi = est - 1.96 * se, est + 1.96 * se
    return dict(log_diff=est, se=se, pct_change=(np.exp(est) - 1) * 100,
                pct_ci_low=(np.exp(lo) - 1) * 100, pct_ci_high=(np.exp(hi) - 1) * 100,
                p_value=float(np.squeeze(tt.pvalue)))


def year_index(res, years) -> pd.Series:
    """Year effects as an index, average of 2006-2008 = 100."""
    b = pd.Series({y: 0.0 if y == 2006 else res.params[f"C(year, Treatment(2006))[T.{y}]"]
                   for y in years})
    return 100 * np.exp(b - b.loc[EARLY].mean())


p = prep(prim)
years = list(range(2006, 2026))
rows, trend_rows, idx = [], [], {}
for yname, y in (("real_price", "lp"), ("real_ppp", "lppp")):
    for sname, rhs in SPECS.items():
        res = fit(p, y, rhs)
        rows.append(dict(outcome=yname, model=sname, n=int(res.nobs), r2=res.rsquared,
                         n_theme_clusters=p.theme.nunique(),
                         coef_log_pieces=res.params.get("lpieces", np.nan),
                         **contrast(res)))
        idx[(yname, sname)] = year_index(res, years)
        with open(MOD / f"{yname}_{sname}.txt", "w") as f:
            f.write(res.summary().as_text())
        tr = fit(p, y, rhs, trend=True)
        b, se = tr.params["t"], tr.bse["t"]
        trend_rows.append(dict(outcome=yname, model=sname, n=int(tr.nobs), r2=tr.rsquared,
                               pct_per_year=(np.exp(b) - 1) * 100,
                               ci_low=(np.exp(b - 1.96 * se) - 1) * 100,
                               ci_high=(np.exp(b + 1.96 * se) - 1) * 100,
                               p_value=tr.pvalues["t"]))
mod = pd.DataFrame(rows)
mod.round(5).to_csv(TAB / "model_period_contrast_primary.csv", index=False)
pd.DataFrame(trend_rows).round(5).to_csv(TAB / "model_linear_trend_primary.csv", index=False)
ix = pd.DataFrame({f"{a}__{b}": s for (a, b), s in idx.items()})
ix.index.name = "year"
ix.round(3).to_csv(TAB / "model_year_index_primary.csv")
print(mod[["outcome", "model", "n", "r2", "coef_log_pieces", "pct_change", "pct_ci_low",
           "pct_ci_high"]].round(3).to_string())
print(pd.DataFrame(trend_rows).round(3).to_string())

# Identity check: with log(pieces) on the right-hand side the year effects for log price
# and log price-per-piece must be identical (log ppp = log price - log pieces).
for m in ("B_size", "D_size_theme"):
    a = mod.query("outcome=='real_price' and model==@m")["pct_change"].iloc[0]
    b = mod.query("outcome=='real_ppp' and model==@m")["pct_change"].iloc[0]
    assert np.isclose(a, b), "identity check failed"

# ------------------------------------------------ sensitivity grid
def trim_within_year(d: pd.DataFrame, var: str, q: float = 0.01) -> pd.DataFrame:
    lo = d.groupby("year")[var].transform(lambda s: s.quantile(q))
    hi = d.groupby("year")[var].transform(lambda s: s.quantile(1 - q))
    return d[(d[var] >= lo) & (d[var] <= hi)]


def summarise(d: pd.DataFrame, label: str, early=EARLY, late=LATE) -> list[dict]:
    d = prep(d)
    out = []
    for yname, y, var in (("real_price", "lp", "real_price_2025"),
                          ("real_ppp", "lppp", "real_ppp_2025")):
        dd = d.dropna(subset=[y])
        e, l_ = dd[dd.year.isin(early)][var], dd[dd.year.isin(late)][var]
        rec = dict(scenario=label, outcome=yname, n=len(dd), n_early=len(e), n_late=len(l_),
                   window=f"{early[0]}-{early[-1]} vs {late[0]}-{late[-1]}",
                   median_pct_change=(l_.median() / e.median() - 1) * 100)
        for sname in ("A_unadjusted", "D_size_theme"):
            if sname == "D_size_theme" and dd.lpieces.isna().any():
                rec["D_size_theme_pct"] = np.nan
                continue
            c = contrast(fit(dd, y, SPECS[sname]), early, late)
            rec[f"{sname}_pct"] = c["pct_change"]
            rec[f"{sname}_ci_low"] = c["pct_ci_low"]
            rec[f"{sname}_ci_high"] = c["pct_ci_high"]
        out.append(rec)
    return out


sens = []
sens += summarise(prim, "Primary (Normal sets, price > 0)")
pp_ = plan_price.copy()  # plan-literal: price outcome on all priced records
pr = prep(pp_)
for sname in ("A_unadjusted",):
    c = contrast(fit(pr, "lp", SPECS[sname]))
e, l_ = pr[pr.year.isin(EARLY)].real_price_2025, pr[pr.year.isin(LATE)].real_price_2025
sens.append(dict(scenario="Plan-literal: all records with price > 0", outcome="real_price",
                 n=len(pr), n_early=len(e), n_late=len(l_), window="2006-2008 vs 2023-2025",
                 median_pct_change=(l_.median() / e.median() - 1) * 100,
                 A_unadjusted_pct=c["pct_change"], A_unadjusted_ci_low=c["pct_ci_low"],
                 A_unadjusted_ci_high=c["pct_ci_high"]))
sens += [r for r in summarise(plan_ppp, "Plan-literal: all records with price > 0 and pieces > 0")
         if r["outcome"] == "real_ppp"]

d10 = prim[prim.pieces >= 10]
log.log("Sensitivity: keep sets with >= 10 pieces", len(prim), len(d10),
        "Removes electronic components / single-element products whose 'pieces' is 1-9.",
        "primary")
sens += summarise(d10, "Primary, pieces >= 10")
dnd = prim[~prim.near_duplicate]
log.log("Sensitivity: drop near-duplicates", len(prim), len(dnd),
        "Same name/year/theme/pieces/price under two set numbers.", "primary")
sens += summarise(dnd, "Primary, near-duplicates removed")
for var, lab in (("real_price_2025", "price"), ("real_ppp_2025", "price per piece")):
    dt = trim_within_year(prim, var)
    log.log(f"Sensitivity: trim 1%/99% of real {lab} within year", len(prim), len(dt),
            "Checks whether extreme observations drive the result.", "primary")
    sens += [r for r in summarise(dt, f"Primary, 1% tails of real {lab} trimmed within year")
             if r["outcome"] == ("real_price" if lab == "price" else "real_ppp")]
sens += summarise(prim, "Primary, start window 2007-2009 (avoids low-coverage 2006)",
                  early=[2007, 2008, 2009])
sens += summarise(prim, "Primary, single years 2006 vs 2025", early=[2006], late=[2025])
sens += summarise(prim, "Primary, 2011 (price trough) vs 2025", early=[2011], late=[2025])
dlic = prim[~prim.licensed]
log.log("Sensitivity: unlicensed themes only", len(prim), len(dlic),
        "Checks whether the shift toward licensed themes drives the result.", "primary")
sens += summarise(dlic, "Primary, unlicensed themes only")
sensdf = pd.DataFrame(sens)
sensdf.round(3).to_csv(TAB / "sensitivity_period_change.csv", index=False)
print(sensdf.round(1).to_string())
log.save(TAB / "sample_selection_03_models.csv")

# ------------------------------------------------ figure: adjusted indices
fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), sharey=False)
specs_plot = [("A_unadjusted", "Unadjusted (geometric mean)", BLUE, "-"),
              ("C_theme", "Theme mix held constant", ORANGE, "-"),
              ("B_size", "Set size (pieces) held constant", AQUA, "-"),
              ("D_size_theme", "Size and theme held constant", VIOLET, "--")]
for ax, (yname, ttl) in zip(axes, (("real_price", "Real price per set"),
                                   ("real_ppp", "Real price per piece"))):
    for s, lab, col, ls in specs_plot:
        ax.plot(ix.index, ix[f"{yname}__{s}"], color=col, ls=ls, marker="o", ms=3.5,
                label=lab)
    ax.axhline(100, color=INK2, lw=1)
    ax.set(title=ttl, xlabel="Release year", xticks=range(2006, 2026, 3),
           ylabel="Index, 2006-2008 average = 100")
fig.suptitle("Year effects from log-linear regressions, primary sample", fontweight="bold")
fig.tight_layout()
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=4, fontsize=10)
savefig(fig, "fig04_adjusted_year_indices.png",
        f"OLS of log real price / log real price per piece on year dummies (+ log pieces, + theme "
        f"fixed effects, {p.theme_grp.nunique()} theme groups); n = {len(p):,}. "
        "Size-adjusted price and price-per-piece indices are identical by construction. "
        "Source: 03_models.py", note_y=-0.08)
print("done 03_models.py")
