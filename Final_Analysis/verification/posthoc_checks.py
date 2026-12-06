"""Post-hoc independent checks (NOT pre-specified/frozen): trimming, age thresholds 12/18 for all populations,
licensed association. Written by Claude after Codex's handoff (2026-12-06), from raw data only.
Usage: python posthoc_checks.py <final_analysis_root>   -> verification/posthoc_report.csv
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd, statsmodels.formula.api as smf

ROOT = Path(sys.argv[1]); RAW = ROOT / "data" / "raw"; RES = ROOT / "results"
L = pd.read_csv(RAW / "legosets_1970_2025_raw.csv", keep_default_na=False, na_values=[""], low_memory=False)
c = pd.read_csv(RAW / "US_CPI_Index.csv"); c["year"] = pd.to_datetime(c.observation_date, format="%m/%d/%Y").dt.year
d = L[L.year.between(2006, 2025)].merge(c[["year", "CPIAUCNS"]], on="year", how="left", validate="many_to_one")
d = d[d.US_retailPrice > 0].copy()
d["real_price"] = d.US_retailPrice * 321.943 / d.CPIAUCNS
d["real_ppp"] = np.where(d.pieces > 0, d.real_price / d.pieces, np.nan)
POPS = {"all": d, "normal": d[d.category == "Normal"], "excl_gear": d[d.category != "Gear"]}
PER = {"pooled": ((2006, 2008), (2023, 2025)), "single": ((2006, 2006), (2025, 2025))}
rows = []
def add(t, k, f, exp, got, tol=1e-6):
    ok = (exp == got) if tol == 0 else abs(exp - got) <= tol * max(1, abs(exp))
    rows.append(dict(table=t, key=k, field=f, claude=exp, codex=got, result="PASS" if ok else "FAIL"))
def w(x, p): return x[x.year.between(*p)]

tr = pd.read_csv(RES / "trimmed.csv")
for pop, s in POPS.items():
    for out in ("real_price", "real_ppp"):
        z = s[s[out].notna()]
        q = z.groupby("year")[out].quantile([0.01, 0.99]).unstack()
        z = z[(z[out] >= z.year.map(q[0.01])) & (z[out] <= z.year.map(q[0.99]))]
        for per, (e, l) in PER.items():
            a, b = w(z, e)[out], w(z, l)[out]
            y = tr[(tr.population == pop) & (tr.outcome == out) & (tr.period == per)].iloc[0]
            k = f"{pop} {out} {per}"
            add("trimmed", k, "n", len(z), y.n, 0); add("trimmed", k, "n_early", len(a), y.n_early, 0)
            add("trimmed", k, "n_late", len(b), y.n_late, 0)
            add("trimmed", k, "change_pct", 100 * (b.median() / a.median() - 1), y.change_pct)

ag = pd.read_csv(RES / "age_exploratory.csv")
for pop, s in POPS.items():
    for k_ in (12, 18):
        for dfn, m in (("retain_missing", lambda x: ~(x.agerange_min >= k_)), ("known_only", lambda x: x.agerange_min < k_)):
            z = s[m(s)]
            a, b = w(z, (2006, 2008)).real_price, w(z, (2023, 2025)).real_price
            y = ag[(ag.population == pop) & (ag.threshold == k_) & (ag.definition == dfn)].iloc[0]
            kk = f"{pop} {k_} {dfn}"
            add("age", kk, "n_early", len(a), y.n_early, 0); add("age", kk, "n_late", len(b), y.n_late, 0)
            add("age", kk, "missing_early", int(w(s, (2006, 2008)).agerange_min.isna().sum()), y.missing_age_early, 0)
            add("age", kk, "change_pct", 100 * (b.median() / a.median() - 1), y.change_pct)

lm = pd.read_csv(RES / "licensed_models.csv")
for pop in ("all", "normal"):
    s = POPS[pop]; s = s[s.pieces > 0].copy()
    s["lp"], s["lpc"] = np.log(s.real_price), np.log(s.pieces)
    s["lic"] = (s.themeGroup == "Licensed").astype(int)
    res = smf.ols("lp ~ C(year) + lpc + lic", s).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(s.theme)[0]}, use_t=True)
    lo, hi = res.conf_int().loc["lic"]
    y = lm[lm.population == pop].iloc[0]
    k = f"{pop} year + log pieces + licensed, theme-clustered"
    add("licensed", k, "n", int(res.nobs), y.n, 0)
    add("licensed", k, "effect_pct", 100 * np.expm1(res.params.lic), y.effect_pct)
    add("licensed", k, "low_pct", 100 * np.expm1(lo), y.low_pct)
    add("licensed", k, "high_pct", 100 * np.expm1(hi), y.high_pct)
o = pd.DataFrame(rows); o.to_csv(ROOT / "verification" / "posthoc_report.csv", index=False)
print(o.result.value_counts().to_string()); print(o[o.result == "FAIL"].to_string())
