"""Listing-weighted distributions, median bootstrap and endpoint sensitivity."""
import numpy as np
from common import data, populations, select, count, ends, FLOW, change, geo, save, SEED

a=data()
pops=populations(a)
annual=[]; headlines=[]; ties=[]; ratios=[]; rolling=[]; minimum=[]; trimmed=[]
coverage={name:[] for name in ["year_category","year_band","year_category_band","window_band"]}
for pop,d in pops.items():
    for key,fields in [("year_category",["year","category"]),("year_band",["year","band"]),("year_category_band",["year","category","band"])]:
        for index,g in d.groupby(fields,sort=True):
            coverage[key].append(dict(population=pop,**dict(zip(fields,index)),records=len(g),
                n_price=g.real_price.count(),n_ppp=g.real_ppp.count(),price_coverage_pct=100*g.real_price.notna().mean()))
    for label,subset in zip(["early","late"],ends(d)):
        for band,g in subset.groupby("band"):
            coverage["window_band"].append(dict(population=pop,window=label,band=band,records=len(g),
                n_price=g.real_price.count(),n_ppp=g.real_ppp.count(),price_coverage_pct=100*g.real_price.notna().mean()))
    for year,g in d.groupby("year"):
        r=dict(population=pop,year=year,records=len(g),n_price=g.real_price.count(),n_ppp=g.real_ppp.count(),
               price_coverage_pct=100*g.real_price.notna().mean())
        eligible=select(g,g.real_ppp.notna(),f"{pop} {year} pieces for priced products")
        for key,x in [("real_price",g.real_price),("real_ppp",g.real_ppp),("pieces",eligible.pieces),("nominal",g.US_retailPrice)]:
            r.update({key+"_median":x.median(),key+"_mean":x.mean(),key+"_q25":x.quantile(.25),key+"_q75":x.quantile(.75)})
        annual.append(r)
    for col in ["real_price","real_ppp"]:
        f=select(d,d[col].notna(),f"{pop} valid {col}")
        for label,first,last in [("pooled",2008,2023),("single",2006,2025)]:
            early,late=ends(f,first,last)
            x,y=early[col].to_numpy(),late[col].to_numpy()
            rng=np.random.default_rng(SEED)
            boot=np.empty((10000,4))
            for i in range(len(boot)):
                u=rng.choice(x,size=len(x)); v=rng.choice(y,size=len(y))
                boot[i]=np.median(u),np.median(v),geo(u),geo(v)
            lo,hi=np.percentile(change(boot[:,0],boot[:,1]),[2.5,97.5])
            gl,gh=np.percentile(change(boot[:,2],boot[:,3]),[2.5,97.5])
            ids=dict(population=pop,period=label,outcome=col)
            headlines.append(dict(**ids,n_early=len(x),n_late=len(y),median_early=np.median(x),median_late=np.median(y),
                change_pct=change(np.median(x),np.median(y)),low_pct=lo,high_pct=hi,
                geo_early=geo(x),geo_late=geo(y),geo_change_pct=change(geo(x),geo(y)),geo_low_pct=gl,geo_high_pct=gh))
            for j,(side,values) in enumerate([("early",x),("late",y)]):
                med=np.median(values)
                vals,freq=np.unique(boot[:,j],return_counts=True)
                ties.append(dict(**ids,side=side,n=len(values),median=med,tie_n=np.isclose(values,med,atol=1e-12,rtol=0).sum(),
                    modal_boot_median=vals[freq.argmax()],modal_share=freq.max()/len(boot)))
            if col=="real_ppp":
                b0=early.real_price.sum()/early.pieces.sum();b1=late.real_price.sum()/late.pieces.sum()
                ratios.append(dict(**ids,n_early=len(x),n_late=len(y),ratio_early=b0,ratio_late=b1,change_pct=change(b0,b1)))
        for start in range(2006,2011):
            early=select(f,f.year.between(start,start+2),f"{pop} {col} early rolling {start}")
            for stop in range(2023,2026):
                late=select(f,f.year.between(stop-2,stop),f"{pop} {col} late rolling {stop}")
                rolling.append(dict(population=pop,outcome=col,early_start=start,late_end=stop,n_early=len(early),n_late=len(late),
                    median_early=early[col].median(),median_late=late[col].median(),change_pct=change(early[col].median(),late[col].median())))
        grp=f.groupby("year")[col]
        cut=select(f,f[col].between(grp.transform("quantile",q=.01),grp.transform("quantile",q=.99)),f"{pop} {col} central 98% within year")
        for label,first,last in [("pooled",2008,2023),("single",2006,2025)]:
            u,v=ends(cut,first,last)
            trimmed.append(dict(population=pop,outcome=col,period=label,n=len(cut),n_early=len(u),n_late=len(v),
                median_early=u[col].median(),median_late=v[col].median(),change_pct=change(u[col].median(),v[col].median())))
        for threshold in [50,10]:
            restricted=select(f,f.pieces.ge(threshold),f"{pop} {col} minimum {threshold} pieces")
            for label,first,last in [("pooled",2008,2023),("single",2006,2025)]:
                u,v=ends(restricted,first,last)
                minimum.append(dict(population=pop,outcome=col,period=label,threshold=threshold,n=len(restricted),n_early=len(u),n_late=len(v),
                    median_early=u[col].median(),median_late=v[col].median(),change_pct=change(u[col].median(),v[col].median())))
for k,rows in coverage.items(): save("coverage_"+k,rows)
for k,rows in [("annual",annual),("headline_comparisons",headlines),("median_ties",ties),("aggregate_ratio_ppp",ratios),
               ("rolling_windows",rolling),("minimum_size",minimum),("trimmed",trimmed),("filters_describe",FLOW)]: save(k,rows)
