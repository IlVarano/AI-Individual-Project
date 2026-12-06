"""Common-support reweighting, pieces, nominal price points and exploratory analyses."""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from common import data, populations, select, count, ends, FLOW, change, save, geo

def standardize(f,key,col,ids,first=2008,last=2023):
    early,late=ends(f,first,last)
    support=set(early[key]).intersection(late[key])
    u=select(early,early[key].isin(support),f"Early common {key} support")
    v=select(late,late[key].isin(support),f"Late common {key} support")
    shares=u[key].value_counts(normalize=True)/v[key].value_counts(normalize=True)
    order=v[col].sort_values(kind="stable").index
    w=v.loc[order,key].map(shares).to_numpy()
    pos=int(np.searchsorted(np.cumsum(w)/w.sum(),0.5-1e-14))
    weighted=float(v.loc[order[pos],col])
    m=u[col].median()
    return dict(**ids,groups=len(support),n_early_total=len(early),n_late_total=len(late),
        n_early=len(u),n_late=len(v),lost_early=len(early)-len(u),lost_late=len(late)-len(v),
        median_early=m,median_late=v[col].median(),median_late_weighted=weighted,
        observed_change_pct=change(m,v[col].median()),weighted_change_pct=change(m,weighted))

d=data()
size_mix=[]; theme_mix=[]; size=[]; age=[]; lic=[]; lic_models=[]; categories=[]; continu=[]; bands=[]; points=[]
for pop,p in populations(d).items():
    f=select(p,p.real_price.notna(),pop+" priced")
    q=select(f,f.real_ppp.notna(),pop+" priced with positive pieces")
    a,b=ends(f)
    for col in ["real_price","real_ppp"]:
        ids=dict(population=pop,outcome=col)
        for label,first,last in [("pooled",2008,2023),("single",2006,2025)]:
            fa,fb=ends(f,first,last); x,y=ends(q,first,last)
            result=standardize(q,"band",col,dict(population=pop,period=label,outcome=col),first,last)
            result.update(priced_without_pieces_early=len(fa)-len(x),priced_without_pieces_late=len(fb)-len(y))
            size_mix.append(result)
        theme_mix.append(standardize(f if col=="real_price" else q,"theme",col,ids))
    for label,first,last in [("pooled",2008,2023),("single",2006,2025)]:
        u,v=ends(q,first,last)
        size.append(dict(population=pop,period=label,n_early=len(u),n_late=len(v),median_early=u.pieces.median(),
            median_late=v.pieces.median(),change_pct=change(u.pieces.median(),v.pieces.median()),
            share_1000_early_pct=100*u.pieces.ge(1000).mean(),share_1000_late_pct=100*v.pieces.ge(1000).mean(),
            geomean_early=geo(u.pieces),geomean_late=geo(v.pieces),geomean_change_pct=change(geo(u.pieces),geo(v.pieces))))
    for window,sub in [("early",a),("late",b)]:
        lic.append(dict(population=pop,window=window,n=len(sub),licensed_n=int(sub.licensed.sum()),licensed_share_pct=100*sub.licensed.mean()))
        for cat,g in sub.groupby("category"):
            categories.append(dict(population=pop,window=window,category=cat,n=len(g),share_pct=100*len(g)/len(sub)))
    a_theme=a.groupby("theme").real_price.agg(["size","median"])
    b_theme=b.groupby("theme").real_price.agg(["size","median"])
    common=a_theme.add_suffix("_early").join(b_theme.add_suffix("_late"),how="inner")

    count("Join continuing theme summaries",len(a_theme),len(common),"merge")
    for theme,row in common.iterrows():
        continu.append(dict(population=pop,theme=theme,**row.to_dict(),change_pct=change(row.median_early,row.median_late)))
    for k in [12,18]:
        for label in ["retain_missing","known_only"]:
            flag=f.agerange_min.lt(k) | (f.agerange_min.isna() & (label=="retain_missing"))
            g=select(f,flag,f"{pop} minimum age below {k}, {label}")
            u,v=ends(g)
            age.append(dict(population=pop,threshold=k,definition=label,n=len(g),n_early=len(u),n_late=len(v),
                missing_age_early=a.agerange_min.isna().sum(),missing_age_late=b.agerange_min.isna().sum(),
                median_early=u.real_price.median(),median_late=v.real_price.median(),change_pct=change(u.real_price.median(),v.real_price.median())))
    model=smf.ols("np.log(real_ppp) ~ licensed + np.log(pieces) + C(year)",q).fit(
        cov_type="cluster",cov_kwds={"groups":q.theme},use_t=True)
    term="licensed[T.True]"
    lo,hi=model.conf_int().loc[term]
    lic_models.append(dict(population=pop,n=len(q),clusters=q.theme.nunique(),effect_pct=100*np.expm1(model.params[term]),
                           low_pct=100*np.expm1(lo),high_pct=100*np.expm1(hi)))
    for window,sub in zip(["early","late"],ends(p)):
        for status,g in sub.groupby(sub.real_price.notna()):
            pp=select(g,g.pieces.gt(0),f"{pop} {window} price recorded={status}, known positive size")
            bands.append(dict(population=pop,window=window,priced=status,n=len(g),n_known_pieces=len(pp),
                median_pieces=pp.pieces.median(),foreign_price_n=g[["UK_retailPrice","DE_retailPrice","CA_retailPrice"]].gt(0).any(axis=1).sum()))
    if pop=="normal":
        cents=np.rint(f.US_retailPrice*100).astype(int)
        top=cents.value_counts().nlargest(10)
        save("top_nominal_prices",[dict(price=k/100,n=v,share_pct=100*v/len(f)) for k,v in top.items()])
        points.append(dict(population=pop,n=len(f),ending99_n=(cents%100==99).sum(),ending99_pct=100*(cents%100==99).mean(),
                           top10_n=top.sum(),top10_pct=100*top.sum()/len(f)))
for k,v in [("size_mix_reweighting",size_mix),("fixed_theme_mix",theme_mix),("set_size",size),("age_exploratory",age),
            ("licensing_exploratory",lic),("licensed_models",lic_models),("category_mix",categories),("continuing_themes",continu),
            ("missing_price_profile",bands),("price_points",points),("filters_composition",FLOW)]:save(k,v)
