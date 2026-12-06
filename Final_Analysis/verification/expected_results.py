"""Independent expected results for the final LEGO analysis (Claude, verifier).

Reads ONLY the two raw CSVs and the definitions in Final_Decisions.md -> "Agreed decisions"
plus the implementation defaults posted in Communication.md (2026-12-06 15:41).
Writes frozen expectations to verification/expected/. Does not read any pipeline file.

Usage:  python expected_results.py <raw_dir> <out_dir>
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

RAW = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
SEED = 20251203
B = 10_000
EXPECTED_HASH = {
    "legosets_1970_2025_raw.csv": "df2a94a8364343f5f8fa51abbfdf4387b214ec1667ceafd93aee9750b0d7d418",
    "US_CPI_Index.csv": "c1f02da33640a6f908a8d26c208ffdc5652c007336c37a9da217acfc4550799c",
}
EARLY, LATE = (2006, 2008), (2023, 2025)
BANDS = [(1, 49, "1-49"), (50, 199, "50-199"), (200, 499, "200-499"), (500, 999, "500-999"),
         (1000, np.inf, "1000+")]

flow = []


def log(step, before, after, reason):
    flow.append(dict(step=step, rows_before=before, rows_after=after, removed=before - after, reason=reason))
    print(f"{step}: {before} -> {after} ({reason})")


# ---------------------------------------------------------------- inputs
for name, h in EXPECTED_HASH.items():
    got = hashlib.sha256((RAW / name).read_bytes()).hexdigest()
    assert got == h, f"hash mismatch {name}"
lego = pd.read_csv(RAW / "legosets_1970_2025_raw.csv", keep_default_na=False, na_values=[""], low_memory=False)
cpi = pd.read_csv(RAW / "US_CPI_Index.csv")
cpi["year"] = pd.to_datetime(cpi["observation_date"], format="%m/%d/%Y").dt.year
cpi = cpi.rename(columns={"CPIAUCNS": "cpi"})[["year", "cpi"]]
assert cpi.year.is_unique and sorted(cpi.year) == list(range(2006, 2026))
BASE = float(cpi.loc[cpi.year == 2025, "cpi"].item())
assert BASE == 321.943
cpi.to_csv(OUT / "cpi.csv", index=False)

n0 = len(lego)
log("raw rows", n0, n0, "read")
assert lego.setID.is_unique
d = lego[(lego.year >= 2006) & (lego.year <= 2025)].copy()
log("release year 2006-2025", n0, len(d), "plan period")
n1 = len(d)
d = d.merge(cpi, on="year", how="left", validate="many_to_one", indicator=True)
assert (d["_merge"] == "both").all() and len(d) == n1
log("CPI merge by release year", n1, len(d), "many-to-one, all matched")
released = d.released.astype(str).value_counts().to_dict()
d["price_ok"] = d.US_retailPrice > 0
d["pieces_ok"] = d.pieces > 0
d["real_price"] = np.where(d.price_ok, d.US_retailPrice * BASE / d.cpi, np.nan)
d["real_ppp"] = np.where(d.price_ok & d.pieces_ok, d.real_price / d.pieces, np.nan)


def band(p):
    if not (p > 0):
        return "unknown/zero"
    for lo, hi, lab in BANDS:
        if lo <= p <= hi:
            return lab


d["band"] = d.pieces.map(band)

P = d[d.price_ok].copy()          # plan price sample
log("positive US price (plan price sample)", len(d), len(P), "plan: valid positive US price")
Q = P[P.pieces_ok].copy()         # plan price-and-pieces sample
log("and positive pieces (plan PPP sample)", len(P), len(Q), "plan: price per piece needs pieces > 0")
N = P[P.category == "Normal"].copy()
log("Normal category, price sample", len(P), len(N), "standard sets (agreed side-by-side population)")
NQ = N[N.pieces_ok].copy()
log("Normal, price and pieces", len(N), len(NQ), "price per piece")
G = P[P.category != "Gear"].copy()
log("excluding Gear, price sample", len(P), len(G), "sensitivity: Gear excluded alone")
GQ = G[G.pieces_ok].copy()
log("excluding Gear, price and pieces", len(G), len(GQ), "sensitivity")
pd.DataFrame(flow).to_csv(OUT / "sample_flow.csv", index=False)
pd.DataFrame([dict(flag=k, n=v, n_with_positive_price=int((d.released.astype(str) == k)[d.price_ok].sum()))
              for k, v in released.items()]).to_csv(OUT / "released_flag_in_scope.csv", index=False)

POPS = {  # name: (price sample, ppp sample)
    "all": (P, Q),
    "normal": (N, NQ),
    "excl_gear": (G, GQ),
}


def win(df, rng_):
    return df[(df.year >= rng_[0]) & (df.year <= rng_[1])]


def wmedian(x, w):
    o = np.argsort(x, kind="mergesort")
    x, w = np.asarray(x)[o], np.asarray(w, float)[o]
    c = np.cumsum(w) / w.sum()
    return x[np.searchsorted(c, 0.5)]  # smallest x with cum share >= 0.5


def boot(a, b, seed=SEED):
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a), np.asarray(b)
    out = np.empty(B)
    for i in range(B):
        ma = np.median(a[rng.integers(0, len(a), len(a))])
        mb = np.median(b[rng.integers(0, len(b), len(b))])
        out[i] = 100 * (mb / ma - 1)
    return out


def tie_diag(x, seed=SEED):
    x = np.asarray(x)
    m = np.median(x)
    rng = np.random.default_rng(seed)
    bm = np.array([np.median(x[rng.integers(0, len(x), len(x))]) for _ in range(B)])
    vals, cnt = np.unique(np.round(bm, 8), return_counts=True)
    return dict(n_tied_at_median=int(np.isclose(x, m, rtol=0, atol=1e-9).sum()),
                modal_bootstrap_median=float(vals[cnt.argmax()]),
                modal_share=float(cnt.max() / B))


# ---------------------------------------------------------------- headline comparisons
COMPS = {"windows 2006-08 vs 2023-25": (EARLY, LATE), "single 2006 vs 2025": ((2006, 2006), (2025, 2025))}
rows, ties = [], []
for pop, (ps, qs) in POPS.items():
    for comp, (e, l) in COMPS.items():
        for var, df in (("real_price", ps), ("real_ppp", qs), ("pieces", qs)):
            a, b = win(df, e)[var].to_numpy(), win(df, l)[var].to_numpy()
            r = dict(population=pop, comparison=comp, variable=var, n_early=len(a), n_late=len(b),
                     median_early=np.median(a), median_late=np.median(b),
                     pct_change_median=100 * (np.median(b) / np.median(a) - 1),
                     geomean_early=np.exp(np.log(a).mean()), geomean_late=np.exp(np.log(b).mean()))
            r["pct_change_geomean"] = 100 * (r["geomean_late"] / r["geomean_early"] - 1)
            if var != "pieces":
                bs = boot(a, b)
                r["ci_low"], r["ci_high"] = np.percentile(bs, [2.5, 97.5])
                for side, x in (("early", a), ("late", b)):
                    ties.append(dict(population=pop, comparison=comp, variable=var, side=side, n=len(x),
                                     median=np.median(x), **tie_diag(x)))
            rows.append(r)
head = pd.DataFrame(rows)
head.to_csv(OUT / "headline_comparisons.csv", index=False)
pd.DataFrame(ties).to_csv(OUT / "median_ties.csv", index=False)

# aggregate ratio sensitivity (sum real price / sum pieces)
agg = []
for pop, (ps, qs) in POPS.items():
    for comp, (e, l) in COMPS.items():
        ea, la = win(qs, e), win(qs, l)
        re_, rl = ea.real_price.sum() / ea.pieces.sum(), la.real_price.sum() / la.pieces.sum()
        agg.append(dict(population=pop, comparison=comp, ratio_early=re_, ratio_late=rl,
                        pct_change=100 * (rl / re_ - 1)))
pd.DataFrame(agg).to_csv(OUT / "aggregate_ratio_ppp.csv", index=False)

# ---------------------------------------------------------------- annual series
ann = []
for pop, (ps, qs) in POPS.items():
    allpop = d if pop == "all" else (d[d.category == "Normal"] if pop == "normal" else d[d.category != "Gear"])
    for y in range(2006, 2026):
        a, q = ps[ps.year == y], qs[qs.year == y]
        ann.append(dict(population=pop, year=y, records_in_scope=int((allpop.year == y).sum()), n_price=len(a),
                        price_coverage_pct=100 * len(a) / (allpop.year == y).sum(), n_ppp=len(q),
                        median_real_price=a.real_price.median(), median_real_ppp=q.real_ppp.median(),
                        median_pieces=q.pieces.median(), cpi=a.cpi.iloc[0]))
annual = pd.DataFrame(ann)
assert annual.groupby("population").year.nunique().eq(20).all()
annual.to_csv(OUT / "annual.csv", index=False)

# ---------------------------------------------------------------- coverage
cov_yc = d.groupby(["year", "category"]).agg(records=("setID", "size"), priced=("price_ok", "sum")).reset_index()
cov_yc["coverage_pct"] = 100 * cov_yc.priced / cov_yc.records
cov_yc.to_csv(OUT / "coverage_year_category.csv", index=False)
cov_yb = d.groupby(["year", "band"]).agg(records=("setID", "size"), priced=("price_ok", "sum")).reset_index()
cov_yb["coverage_pct"] = 100 * cov_yb.priced / cov_yb.records
cov_yb.to_csv(OUT / "coverage_year_band.csv", index=False)
cw = []
for pop, sub in (("all", d), ("normal", d[d.category == "Normal"])):
    for wname, w in (("2006-08", EARLY), ("2023-25", LATE)):
        s = win(sub, w)
        for bnd, g in s.groupby("band"):
            cw.append(dict(population=pop, window=wname, band=bnd, records=len(g), priced=int(g.price_ok.sum()),
                           coverage_pct=100 * g.price_ok.mean()))
pd.DataFrame(cw).to_csv(OUT / "coverage_window_band.csv", index=False)

# ---------------------------------------------------------------- minimum size and size-mix reweighting
ms = []
for pop, (ps, qs) in POPS.items():
    for thr in (50, 10):
        sub = qs[qs.pieces >= thr]
        for comp, (e, l) in COMPS.items():
            for var in ("real_price", "real_ppp"):
                a, b = win(sub, e)[var], win(sub, l)[var]
                ms.append(dict(population=pop, min_pieces=thr, comparison=comp, variable=var, n_early=len(a),
                               n_late=len(b), median_early=a.median(), median_late=b.median(),
                               pct_change=100 * (b.median() / a.median() - 1)))
pd.DataFrame(ms).to_csv(OUT / "minimum_size.csv", index=False)

rw = []
for pop, (ps, qs) in POPS.items():
    for comp, (e, l) in COMPS.items():
        ea, la = win(qs, e), win(qs, l)
        es = ea.band.value_counts(normalize=True)
        ls = la.band.value_counts(normalize=True)
        w = la.band.map(es / ls).fillna(0.0)  # bands absent early get weight 0
        for var in ("real_price", "real_ppp"):
            me = ea[var].median()
            rw.append(dict(population=pop, comparison=comp, variable=var, n_early=len(ea), n_late=len(la),
                           n_price_sample_early=len(win(ps, e)), n_price_sample_late=len(win(ps, l)),
                           excluded_no_pieces_early=len(win(ps, e)) - len(ea),
                           excluded_no_pieces_late=len(win(ps, l)) - len(la),
                           median_early=me, median_late_unweighted=la[var].median(),
                           median_late_weighted=wmedian(la[var].to_numpy(), w.to_numpy()),
                           pct_change_unweighted=100 * (la[var].median() / me - 1),
                           pct_change_weighted=100 * (wmedian(la[var].to_numpy(), w.to_numpy()) / me - 1)))
pd.DataFrame(rw).to_csv(OUT / "size_mix_reweighting.csv", index=False)

# ---------------------------------------------------------------- fixed theme mix (windows, price sample)
fx = []
for pop, (ps, qs) in POPS.items():
    ea, la = win(ps, EARLY), win(ps, LATE)
    cont = sorted(set(ea.theme) & set(la.theme))
    ec, lc = ea[ea.theme.isin(cont)], la[la.theme.isin(cont)]
    es, ls = ec.theme.value_counts(normalize=True), lc.theme.value_counts(normalize=True)
    w = lc.theme.map(es / ls)
    fx.append(dict(population=pop, n_continuing_themes=len(cont), n_early_all=len(ea), n_late_all=len(la),
                   n_early_continuing=len(ec), n_late_continuing=len(lc),
                   pct_early_lost=100 * (1 - len(ec) / len(ea)), pct_late_lost=100 * (1 - len(lc) / len(la)),
                   median_early_all=ea.real_price.median(), median_late_all=la.real_price.median(),
                   median_early_continuing=ec.real_price.median(), median_late_continuing=lc.real_price.median(),
                   median_late_reweighted=wmedian(lc.real_price.to_numpy(), w.to_numpy())))
fxd = pd.DataFrame(fx)
fxd["pct_change_continuing"] = 100 * (fxd.median_late_continuing / fxd.median_early_continuing - 1)
fxd["pct_change_reweighted"] = 100 * (fxd.median_late_reweighted / fxd.median_early_continuing - 1)
fxd.to_csv(OUT / "fixed_theme_mix.csv", index=False)

# ---------------------------------------------------------------- rolling windows
rl = []
for pop, (ps, qs) in POPS.items():
    if pop == "excl_gear":
        continue
    for s in range(2006, 2011):
        for e in range(2023, 2026):
            ew, lw = (s, s + 2), (e - 2, e)
            for var, df in (("real_price", ps), ("real_ppp", qs)):
                a, b = win(df, ew)[var], win(df, lw)[var]
                rl.append(dict(population=pop, early=f"{s}-{s + 2}", late=f"{e - 2}-{e}", variable=var,
                               n_early=len(a), n_late=len(b), median_early=a.median(), median_late=b.median(),
                               pct_change=100 * (b.median() / a.median() - 1)))
pd.DataFrame(rl).to_csv(OUT / "rolling_windows.csv", index=False)

# ---------------------------------------------------------------- models
def pct(x):
    return 100 * np.expm1(x)


mrows = []
for pop, qs in (("all", Q), ("normal", NQ)):
    m = qs.copy()
    m["lp"] = np.log(m.real_price)
    m["lpc"] = np.log(m.pieces)
    m["t"] = m.year - 2006
    m["theme_id"] = pd.factorize(m.theme)[0]
    small = m.theme.map(m.theme.value_counts()) < 30
    m["theme_pooled"] = np.where(small, "Other (small)", m.theme)
    nthemes = m.theme.nunique()
    specs = {"year only": "lp ~ C(year)", "year + size": "lp ~ C(year) + lpc",
             "year + size + theme": "lp ~ C(year) + lpc + C(theme)",
             "year + size + pooled theme (sensitivity)": "lp ~ C(year) + lpc + C(theme_pooled)"}
    for name, f in specs.items():
        res = smf.ols(f, m).fit(cov_type="cluster", cov_kwds={"groups": m.theme_id}, use_t=True)
        L = np.zeros(len(res.params))
        names = list(res.params.index)
        for y in range(2023, 2026):
            L[names.index(f"C(year)[T.{y}]")] += 1 / 3
        for y in (2007, 2008):
            L[names.index(f"C(year)[T.{y}]")] -= 1 / 3
        tt = res.t_test(L)
        ci = np.asarray(tt.conf_int()).ravel()
        mrows.append(dict(population=pop, model=name, estimate="window contrast 2023-25 vs 2006-08 (years equal weight)",
                          se="theme-clustered", n=int(res.nobs), clusters=nthemes,
                          n_pooled_groups=m.theme_pooled.nunique() if "pooled" in name else np.nan,
                          coef=float(np.ravel(tt.effect)[0]), pct=pct(float(np.ravel(tt.effect)[0])),
                          ci_low=pct(ci[0]), ci_high=pct(ci[1]), r2=res.rsquared))
    # linear slope with size + theme
    f = "lp ~ t + lpc + C(theme)"
    for se, kw in (("year-clustered", dict(groups=m.year.to_numpy())),
                   ("theme-clustered", dict(groups=m.theme_id.to_numpy())),
                   ("two-way theme x year", dict(groups=np.column_stack([m.theme_id, m.year])))):
        res = smf.ols(f, m).fit(cov_type="cluster", cov_kwds=kw, use_t=True)
        lo, hi = res.conf_int().loc["t"]
        mrows.append(dict(population=pop, model="linear slope: t + size + theme", estimate="annual slope", se=se,
                          n=int(res.nobs), clusters=np.nan, coef=res.params.t, pct=pct(res.params.t),
                          ci_low=pct(lo), ci_high=pct(hi), r2=res.rsquared))
    # wild cluster bootstrap-t by year (FWL, Rademacher, unrestricted, symmetric)
    X = pd.get_dummies(m[["lpc", "theme"]], columns=["theme"], drop_first=False, dtype=float).to_numpy()
    def resid(v):
        beta, *_ = np.linalg.lstsq(X, v, rcond=None)
        return v - X @ beta
    yt, xt = resid(m.lp.to_numpy()), resid(m.t.to_numpy().astype(float))
    b = (xt @ yt) / (xt @ xt)
    u = yt - b * xt
    yrs = m.year.to_numpy()
    uy = np.unique(yrs)
    idx = np.searchsorted(uy, yrs)
    Gc = len(uy)
    nobs, k = len(m), X.shape[1] + 1
    corr = Gc / (Gc - 1) * (nobs - 1) / (nobs - k)

    def cse(beta_, uu):
        s = np.bincount(idx, weights=xt * uu, minlength=Gc)
        return np.sqrt(corr * (s ** 2).sum()) / (xt @ xt)
    se0 = cse(b, u)
    rng = np.random.default_rng(SEED)
    tstars = np.empty(9999)
    for i in range(9999):
        v = rng.choice([-1.0, 1.0], Gc)[idx]
        ys = b * xt + u * v
        bs = (xt @ ys) / (xt @ xt)
        tstars[i] = (bs - b) / cse(bs, ys - bs * xt)
    q = np.percentile(np.abs(tstars), 95)
    mrows.append(dict(population=pop, model="linear slope: t + size + theme", estimate="annual slope",
                      se="wild cluster bootstrap-t by year (Rademacher, 9,999, symmetric)", n=nobs, clusters=Gc,
                      coef=b, pct=pct(b), ci_low=pct(b - q * se0), ci_high=pct(b + q * se0), r2=np.nan))
pd.DataFrame(mrows).to_csv(OUT / "models.csv", index=False)

# ---------------------------------------------------------------- additional findings
nom = N.US_retailPrice
cents = np.round((nom * 100) % 100).astype(int)
top = nom.round(2).value_counts().head(10)
pd.DataFrame([dict(population="normal priced (nominal US price)", n=len(nom),
                   pct_ending_99=100 * (cents == 99).mean(), top10_share_pct=100 * top.sum() / len(nom),
                   top10_prices=";".join(f"{p:.2f}" for p in top.index))]).to_csv(OUT / "price_points.csv", index=False)

age = []
for lab, mask in (("excluding known 18+", lambda x: ~(x.agerange_min >= 18)),
                  ("known age < 18 only", lambda x: x.agerange_min < 18),
                  ("age missing", lambda x: x.agerange_min.isna())):
    a, b = win(N, EARLY), win(N, LATE)
    a, b = a[mask(a)].real_price, b[mask(b)].real_price
    age.append(dict(population="normal", restriction=lab, n_early=len(a), n_late=len(b), median_early=a.median(),
                    median_late=b.median(), pct_change=100 * (b.median() / a.median() - 1)))
pd.DataFrame(age).to_csv(OUT / "age_exploratory.csv", index=False)
lic = []
for wname, w in (("2006-08", EARLY), ("2023-25", LATE)):
    s = win(N, w)
    lic.append(dict(population="normal", window=wname, n=len(s), licensed=int((s.themeGroup == "Licensed").sum()),
                    licensed_pct=100 * (s.themeGroup == "Licensed").mean()))
pd.DataFrame(lic).to_csv(OUT / "licensing_exploratory.csv", index=False)
print("done")
