"""Year contrasts and linear slopes on identical complete price/size samples."""
import numpy as np
import pandas as pd
from scipy.stats import t as student
import statsmodels.api as sm
from statsmodels.stats.sandwich_covariance import cov_cluster, cov_cluster_2groups
from common import data, select, save, FLOW, SEED

def interval(beta,se,df):
    width=student.ppf(.975,df)*se
    return 100*np.expm1([beta-width,beta+width])


def wild(x0,y0,periods):
    # FWL projects both variables on the identical nuisance design before resampling.
    years,group=np.unique(periods,return_inverse=True)
    xx=np.bincount(group,weights=x0*x0)
    beta=(x0@y0)/xx.sum()
    score=np.bincount(group,weights=x0*(y0-beta*x0))
    k=len(years)
    # The same correction in observed and bootstrap t statistics cancels in inversion.
    correction=k/(k-1)
    se=np.sqrt(correction*(score@score))/xx.sum()
    signs=np.random.default_rng(SEED).choice([-1.,1.],size=(9999,k))
    delta=(signs@score)/xx.sum()
    draws=signs*score-delta[:,None]*xx
    se_star=np.sqrt(correction*(draws*draws).sum(axis=1))/xx.sum()
    critical=np.quantile(abs(delta/se_star),.95)
    return 100*np.expm1([beta-critical*se,beta+critical*se])


d=data()
q=select(d,d.real_ppp.notna(),"Models require positive real price and pieces")
out=[];mappings=[]
for pop,f in [("all",q),("normal",select(q,q.category.eq("Normal"),"Normal models"))]:
    assert f.theme.notna().all()
    themes=pd.Categorical(f.theme).codes
    yr=f.year.to_numpy()
    time=(f.year-2006).rename("trend")
    year_dum=pd.get_dummies(f.year,drop_first=True,dtype=float)
    y=np.log(f.real_price)
    sizes=np.log(f.pieces).rename("log_pieces")
    freq=f.theme.value_counts()
    for theme,n in freq.items():
        mappings.append(dict(population=pop,theme=theme,n=n,group=theme if n>=30 else "Other (small themes)"))
    for spec,size,theme,pool in [("A_unadjusted",False,False,False),("B_size",True,False,False),
                                 ("C_theme",False,True,False),("D_size_theme",True,True,False),
                                 ("D_pooled_small",True,True,True)]:
        nuisance=pd.DataFrame({"intercept":np.ones(len(f))},index=f.index)
        if size:nuisance["log_pieces"]=sizes
        if theme:
            labels=f.theme.where(f.theme.map(freq)>=30,"Other (small themes)") if pool else f.theme
            nuisance=pd.concat([nuisance,pd.get_dummies(labels,drop_first=True,dtype=float)],axis=1)
        for period,term in [("window",year_dum),("linear",time)]:
            X=pd.concat([nuisance,term],axis=1)
            fit=sm.OLS(y.to_numpy(),X.to_numpy()).fit()
            c=np.zeros(X.shape[1])
            if period=="window":
                for year in [2007,2008,2023,2024,2025]:
                    c[X.columns.get_loc(year)]=(-1 if year<=2008 else 1)/3
            else:c[-1]=1.
            b=float(c@fit.params)
            record=dict(population=pop,spec=spec,period=period,n=len(f),theme_clusters=len(freq),
                        year_clusters=len(np.unique(yr)),log_effect=b,effect_pct=100*np.expm1(b),r2=fit.rsquared,
                        elasticity=fit.params[X.columns.get_loc("log_pieces")] if size else None)
            for label,groups in [("theme",themes),("year",yr)]:
                if label=="year" and period=="window":continue
                V=cov_cluster(fit,groups)
                se=float(np.sqrt(c@V@c))
                record[label+"_se"]=se
                record[label+"_low_pct"],record[label+"_high_pct"]=interval(b,se,len(np.unique(groups))-1)
            if period=="linear":
                V=cov_cluster_2groups(fit,themes,yr)[0]
                v=float(c@V@c)
                record["twoway_variance"]=v
                if v>=0:
                    record["twoway_low_pct"],record["twoway_high_pct"]=interval(b,np.sqrt(v),min(len(freq),len(np.unique(yr)))-1)
                nmat=nuisance.to_numpy()
                xy=np.column_stack([time,y])
                resid=xy-nmat@np.linalg.lstsq(nmat,xy,rcond=None)[0]
                assert np.isclose(b,(resid[:,0]@resid[:,1])/(resid[:,0]@resid[:,0]))
                record["wild_low_pct"],record["wild_high_pct"]=wild(resid[:,0],resid[:,1],yr)
            out.append(record)
save("models",out)
save("theme_pooling",mappings)
save("filters_models",FLOW)
