"""Annual distributions, endpoint robustness and within-theme size adjustment."""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

np.random.seed(42)
R = Path("results")
a = pd.read_csv("data/derived/sets_with_cpi.csv", dtype={"number":str})
filters = []


def select(frame, mask, reason):
    out = frame.loc[mask].copy()
    filters.append(dict(reason=reason, before=len(frame), after=len(out)))
    print(f"{reason}: {len(frame)} -> {len(out)}")
    return out


p = select(a,a.real_price.notna(),"all eligible prices")
q = select(p,p.real_ppp.notna(),"eligible price and pieces")
annual = a.groupby("year").agg(records=("setID","size"),n_price=("real_price","count"),
                               n_ppp=("real_ppp","count"),cpi=("CPIAUCNS","first"))
annual["price_coverage_pct"] = 100*annual.n_price/annual.records
for frame, col, prefix in [(p,"real_price","real"),(p,"US_retailPrice","nominal"),
                           (q,"real_ppp","ppp"),(q,"pieces","pieces")]:
    groups = frame.groupby("year")[col]
    for name in ["median","mean"]:
        annual[prefix+"_"+name] = getattr(groups,name)()
    for prob, name in [(0.25,"q25"),(0.75,"q75"),(0.90,"p90")]:
        annual[prefix+"_"+name] = groups.quantile(prob)
annual.to_csv(R/"annual.csv")
a.groupby(["year","category"]).agg(records=("setID","size"),n_price=("real_price","count"),
    n_ppp=("real_ppp","count"),median_real=("real_price","median")).to_csv(R/"category_coverage.csv")
extremes = []
comparisons = []
for frame,col in [(p,"real_price"),(q,"real_ppp"),(q,"pieces")]:
    for direction, sub in [("low",frame.nsmallest(5,col)),("high",frame.nlargest(5,col))]:
        print(f"Inspect {direction} {col} extremes: {len(frame)} -> {len(sub)}")
        extremes.append(sub.assign(measure=col,tail=direction))
    lo, hi = frame[col].quantile([.01,.99])
    for subset, sub in [("all",frame),("Normal",select(frame,frame.category.eq("Normal"),f"Normal category for {col}")),
                       ("pooled central 98%",select(frame,frame[col].between(lo,hi),f"Pooled tail sensitivity for {col}"))]:
        for label,y0,y1 in [("single year",2006,2025),("three-year windows",2008,2023)]:
            first = select(sub,sub.year.le(y0),f"{col} {subset} start through {y0}")
            last = select(sub,sub.year.ge(y1),f"{col} {subset} end from {y1}")
            v0,v1 = first[col].median(),last[col].median()
            comparisons.append(dict(outcome=col,sample=subset,period=label,n_start=len(first),n_end=len(last),
                                    median_start=v0,median_end=v1,change_pct=100*(v1/v0-1)))
pd.concat(extremes)[["measure","tail","setID","name","year","category","theme","US_retailPrice","pieces","real_price","real_ppp"]].to_csv(R/"extremes.csv",index=False)
pd.DataFrame(comparisons).to_csv(R/"comparisons.csv",index=False)

# Identical sample for trend models. Theme demeaning implicitly controls even tiny themes.
q["t"] = q.year - 2006
q["log_price"] = np.log(q.real_price)
q["log_pieces"] = np.log(q.pieces)
assert q.theme.notna().all()
models = []
terms = []
for label,formula in [("year only","log_price ~ t"),("size","log_price ~ t + log_pieces"),
                      ("size and theme","log_price ~ t + log_pieces + C(theme)")]:
    fit = smf.ols(formula,q,missing="raise").fit(cov_type="cluster",cov_kwds={"groups":q.year},use_t=True)
    lo,hi = fit.conf_int().loc["t"]
    for term, estimate in fit.params.items():
        terms.append(dict(model=label, specification=formula, term=term, coefficient=estimate,
                          standard_error=fit.bse[term], n=int(fit.nobs)))
    models.append(dict(model=label,formula=formula,n=int(fit.nobs),themes=q.theme.nunique(),
        years=q.year.nunique(),year_coef=fit.params["t"],annual_pct=100*np.expm1(fit.params["t"]),
        confidence_level=0.95,low_pct=100*np.expm1(lo),high_pct=100*np.expm1(hi),r_squared=fit.rsquared))
pd.DataFrame(models).to_csv(R/"models.csv",index=False)
pd.DataFrame(terms).to_csv(R/"model_terms.csv",index=False)
pd.DataFrame(filters).to_csv(R/"analysis_filters.csv",index=False)
with (R/"analysis_log.md").open("a",encoding="utf8") as f:
    f.write("\n## Description and modelling\n\n02_analyse.py created annual distributions, category coverage, extreme observations, endpoint and window comparisons, selection counts and log-price models. Samples for the nested models match. Annual coverage varies, limiting population inference. Tail and category restrictions are sensitivity analyses only. Remaining work was to interpret the estimates, produce charts and verify the outputs.\n")

