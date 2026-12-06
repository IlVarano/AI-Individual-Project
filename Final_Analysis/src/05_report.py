"""Create the principal report, appendix, two annual charts and PowerPoint."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from common import R


def table(name): return pd.read_csv(R/(name+".csv"))
def lookup(name,*cols): return table(name).set_index(list(cols))
def pct(x): return f"{x:+.1f}%"
def interval(row): return f"{pct(row.change_pct)} ({pct(row.low_pct)} to {pct(row.high_pct)})"
def write(name,text): (R/name).write_text(text.strip()+"\n",encoding="utf8")

h=lookup("headline_comparisons","population","period","outcome")
annual=lookup("annual","population","year")
m=lookup("models","population","spec","period")
sizes=lookup("set_size","population","period")
themes=lookup("fixed_theme_mix","population","outcome")
mix=lookup("size_mix_reweighting","population","period","outcome")
points=table("price_points").iloc[0]
p,n=[h.loc[pop,"pooled","real_price"] for pop in ["all","normal"]]
sp,sn=[h.loc[pop,"single","real_price"] for pop in ["all","normal"]]
pp,pn=[h.loc[pop,"pooled","real_ppp"] for pop in ["all","normal"]]
adj=m.loc["all","D_size_theme","window"]
slope=m.loc["all","D_size_theme","linear"]
sz=sizes.loc["all","pooled"]
ft=themes.loc["normal","real_price"]
smix=mix.loc["all","pooled","real_price"]
scope=table("released_flag_in_scope").n.sum()
aa=annual.loc["all"]
np_,nq=int(aa.n_price.sum()),int(aa.n_ppp.sum())
unit="2025 US dollars"
main=(f"Comparing 2006–08 with 2023–25, the median real US list price was {p.change_pct:.0f}% higher across priced catalogue listings "
      f"and {n.change_pct:.0f}% higher among Brickset’s Normal sets. Comparing 2006 with 2025 alone, the increases were "
      f"{sp.change_pct:.0f}% and {sn.change_pct:.0f}%, respectively, and both bootstrap intervals included zero. "
      "Median real price per recorded piece fell in all four comparisons.")
grp={pop:[m.loc[pop,spec,"window"].effect_pct for spec in ["D_size_theme","D_pooled_small"]] for pop in ["all","normal"]}
grouping=(f"The size of this contrast depends on how themes are grouped. Pooling themes with fewer than 30 listings gives "
          f"{pct(grp['all'][1])} instead of {pct(grp['all'][0])}; for Normal sets the two groupings give {pct(grp['normal'][0])} and {pct(grp['normal'][1])}. "
          "Every version is negative and its theme-clustered interval excludes zero.")
adjusted=(f"At a fixed recorded piece count and within theme, the estimated real price in the late window was "
          f"{abs(adj.effect_pct):.1f}% lower (theme-clustered 95% interval {pct(adj.theme_low_pct)} to {pct(adj.theme_high_pct)}, "
          f"n = {int(adj.n):,}).")
price_source="[Headline comparisons](headline_comparisons.csv), produced by 02_describe.py."
model_source="[Model estimates](models.csv), produced by 03_models.py."
rows=[]
for period,years in [("pooled","2006–08 / 2023–25"),("single","2006 / 2025")]:
    for pop,title in [("all","All eligible"),("normal","Normal")]:
        x=h.loc[pop,period,"real_price"];y=h.loc[pop,period,"real_ppp"]
        rows.append(f"| {title} | {years} | {int(x.n_early):,} / {int(x.n_late):,} | "
            f"\u0024{x.median_early:.2f} → \u0024{x.median_late:.2f} | {interval(x)} | "
            f"{int(y.n_early):,} / {int(y.n_late):,} | {100*y.median_early:.2f} → {100*y.median_late:.2f} | {interval(y)} |")
header="| Population | Early / late | Price n | Median price (2025 USD) | Change (95% interval) | Per-piece n | Median cents/piece | Change (95% interval) |\n|---|---|---:|---:|---:|---:|---:|---:|\n"
write("analysis_summary.md",f"""# US LEGO list prices and price per recorded piece

{main} {price_source}

{header}{chr(10).join(rows)}

The medians weight each listing equally within its window. For price per piece, divide each listing’s real list price by its recorded number of elements before taking the median. The intervals resample observed listings. Heaping at retail price points can make the intervals coarse. Coverage and selection remain separate uncertainties. {price_source} [Median ties](median_ties.csv), produced by 02_describe.py.

In nominal dollars, the all-category median rose from ${aa.iloc[0].nominal_median:.2f} to ${aa.iloc[-1].nominal_median:.2f} between the single years. The real endpoint change is smaller. [Annual results](annual.csv), produced by 02_describe.py.

## The catalogue and its coverage

Among {int(scope):,} records assigned to the study years, {np_:,} carry a positive US list price and {nq:,} also have a positive piece count. All categories enter the plan sample. Normal is Brickset’s narrower building-set category. Count coverage across releases rose from {aa.iloc[0].price_coverage_pct:.1f}% to {aa.iloc[-1].price_coverage_pct:.1f}%. A missing US price can reflect incomplete documentation or the lack of a US launch. There are no sales weights. I am not sure whether the typical price paid by buyers followed these medians. [Release flags](released_flag_in_scope.csv), produced by 01_clean.py, and [annual results](annual.csv), produced by 02_describe.py.

Real price equals the recorded US retail price multiplied by the supplied base-year CPI and divided by release-year CPI. The supplied final-year index uses the published months; October is missing. CPI-U measures general consumer inflation. [CPI table](cpi.csv), produced by 01_clean.py, and [source record](sources.md).

## Comparing products with recorded size and theme

{adjusted} {grouping} The window contrast gives each endpoint year equal weight. The descriptive medians pool listings in each window. The linear model summarizes the full period at {slope.effect_pct:.2f}% per year. Both model families use complete price-and-piece records and individual theme indicators in the main adjusted specification. Piece types and complexity vary. These estimates describe catalogue associations. {model_source}

## What changed in the catalogue?

- **Size.** Median pieces rose from {sz.median_early:g} to {sz.median_late:g} on the full price-and-pieces sample ({int(sz.n_early):,} and {int(sz.n_late):,} listings). On these same records, the unweighted median real price changed by {pct(smix.observed_change_pct)}. Reweighting the late sample to the early piece-band shares gives {pct(smix.weighted_change_pct)}. [Set size](set_size.csv) and [size-mix comparison](size_mix_reweighting.csv), produced by 04_composition.py.
- **Continuing themes.** Among Normal sets in themes present in both windows, the early median was \u0024{ft.median_early:.2f}, the late median \u0024{ft.median_late:.2f}, and the late median at early theme shares \u0024{ft.median_late_weighted:.2f}. The common-theme comparison retained {int(ft.n_early)} and {int(ft.n_late)} listings and excluded {int(ft.lost_early)} and {int(ft.lost_late)}. This describes reweighting within continuing themes. It does not identify a causal contribution from theme mix. [Fixed-theme-mix medians](fixed_theme_mix.csv), produced by 04_composition.py.
- **Price points.** Among {int(points.n):,} priced Normal listings, {points.ending99_pct:.1f}% of nominal prices ended in .99 and the ten most frequent prices covered {points.top10_pct:.1f}%. Inflation adjustment changes the price points across years. [Price points](price_points.csv), produced by 04_composition.py.

See the [appendix](appendix.md) for missingness, alternative summaries, sensitivity checks and exploratory results.
""")

def chart(key,title,ylabel,countcol,factor):
    fig,ax=plt.subplots(figsize=(7.6,4.35),layout="constrained")
    labels=[]
    for pop,lab,col in [("all","All eligible","#006b66"),("normal","Normal sets","#b85f24")]:
        g=annual.loc[pop]
        ax.plot(g.index,g[key]*factor,label=lab,marker="o",ms=3.5,lw=2.3,color=col)
        labels.append(f"{lab} n = {g[countcol].sum():,}")
    fig.suptitle(title,fontsize=15);ax.set(xlabel="Release year",ylabel=ylabel,ylim=(0,None),xticks=[2006,2010,2015,2020,2025])
    ax.legend(loc="lower left",bbox_to_anchor=(0,1),ncol=2,frameon=False,fontsize=9)
    ax.grid(axis="y",color="#dddddd");ax.spines[["top","right"]].set_visible(False)
    fig.supxlabel("   |   ".join(labels)+"   ·   Annual counts in annual.csv",fontsize=9)
    fig.savefig(R/(key+".png"),dpi=170);plt.close(fig)

chart("real_price_median","Median US list price","2025 US dollars per listing","n_price",1)
chart("real_ppp_median","Median price per recorded piece","2025 US cents per piece","n_ppp",100)

age=lookup("age_exploratory","population","threshold","definition")
lk=table("licensed_models").set_index("population").loc["normal"]
tier=lookup("minimum_size","population","period","outcome","threshold")
roll=table("rolling_windows").groupby(["population","outcome"]).change_pct.agg(["min","max"])
ge=h.loc["excl_gear","pooled","real_price"]
r=lookup("aggregate_ratio_ppp","population","period","outcome").loc["all","pooled","real_ppp"]
a18=age.loc["normal",18,"retain_missing"];k18=age.loc["normal",18,"known_only"]
rr=roll.loc["all","real_price"];rn=roll.loc["normal","real_price"]
write("appendix.md",f"""# Appendix to the US LEGO analysis

**Sample and price summaries.** [Category coverage](coverage_year_category.csv), [year and piece band](coverage_year_band.csv), [joint breakdown](coverage_year_category_band.csv), [window and band](coverage_window_band.csv), [annual distributions](annual.csv), [endpoint comparisons including geometric means](headline_comparisons.csv) and [median ties](median_ties.csv) were produced by 02_describe.py. Unknown or zero pieces form a separate coverage band. [Missing-price profile](missing_price_profile.csv), produced by 04_composition.py, gives recorded-piece denominators separately for priced and unpriced listings. Missing prices remain unknown.

**Alternative definitions.** Excluding Gear alone gives {pct(ge.change_pct)} for pooled-window real price ({int(ge.n_early)} and {int(ge.n_late)} records). For Normal sets with at least 50 pieces the change is {pct(tier.loc['normal','pooled','real_price',50].change_pct)}. The overlap in the prespecified rolling windows means their estimates share observations. The real-price changes across these windows range from {pct(rr['min'])} to {pct(rr['max'])} for all categories and from {pct(rn['min'])} to {pct(rn['max'])} for Normal sets; every pair is positive in both. The pooled ratio of total real price to total pieces changes by {pct(r.change_pct)}; this weights large sets more heavily. [Gear and geometric means](headline_comparisons.csv), [minimum size](minimum_size.csv), [rolling windows](rolling_windows.csv), [ratio of totals](aggregate_ratio_ppp.csv) and [within-year trimming](trimmed.csv), produced by 02_describe.py. Every comparison row gives its eligible counts.

**Adjusted models.** [Nested specifications and intervals](models.csv) and [theme grouping](theme_pooling.csv), produced by 03_models.py. The main window contrast averages year effects on the log scale and exponentiates their difference. Theme clustering allows dependence within an original theme. Linear slope results include year, theme, two-way and wild-by-year intervals. With few calendar-year clusters, uncertainty remains approximate. A negative two-way variance, if encountered, is shown with an unavailable interval. Grouped-theme sensitivity uses the original themes for clustering. {grouping}

**Exploratory age and licensing results.** Removing known 18+ Normal sets while retaining unknown ages gives {pct(a18.change_pct)} for pooled median price ({int(a18.n_early)} / {int(a18.n_late)}). Requiring a recorded age below 18 gives {pct(k18.change_pct)} ({int(k18.n_early)} / {int(k18.n_late)}). Unknown ages occur in {int(a18.missing_age_early)} and {int(a18.missing_age_late)} listings. The analogous 12+ results are in the same table. Among Normal sets, the adjusted association of the Licensed theme-group flag with per-piece price is {pct(lk.effect_pct)} (95% interval {pct(lk.low_pct)} to {pct(lk.high_pct)}, n={int(lk.n):,}). The model controls for year and log pieces. Theme indicators would absorb this theme-level proxy. These comparisons cannot attribute price changes to targeting or licensing. [Age](age_exploratory.csv), [licensed shares](licensing_exploratory.csv) and [licensed models](licensed_models.csv), produced by 04_composition.py.

**Composition and quality.** [Category shares](category_mix.csv), [continuing themes](continuing_themes.csv), [size-mix standardization](size_mix_reweighting.csv) and [fixed-theme-mix medians](fixed_theme_mix.csv) were produced by 04_composition.py. [Sample flow](sample_flow.csv) (its kind column separates filters, merges and inspections), [duplicate and numerical checks](quality.csv), [missingness](missingness.csv) and [observed extremes](extremes.csv) were produced by 01_clean.py.
""")

pages=[
("Did US LEGO launch prices rise?",["2006–2025  /  Listed US retail prices in 2025 dollars",
 f"{np_:,} listings have a US price. Among them, {nq:,} have positive piece counts.",
 "Compare all eligible catalogue listings with Brickset’s Normal building sets. Each listed product receives equal weight."],
 "annual.csv · 02_describe.py",None),
("How the comparison works",["Convert each positive US list price to final-year dollars using the ratio of annual CPI-U indices.",
 "For price per piece, divide each eligible listing’s adjusted price by its recorded pieces. Then take the median across listings.",
 "Compare 2006–08 with 2023–25. Single years test endpoint sensitivity. Resampling intervals describe uncertainty among documented listings."],
 "cpi.csv · 01_clean.py   |   headline_comparisons.csv · 02_describe.py",None),
("The median listing cost more in the later window",[
 f"2006–08 to 2023–25: all priced listings {pct(p.change_pct)}; Normal sets {pct(n.change_pct)}.",
 f"2006 to 2025 alone: {pct(sp.change_pct)} and {pct(sn.change_pct)}. Both single-year intervals include zero.",
 f"Pooled n, early / late: all {int(p.n_early):,} / {int(p.n_late):,}; Normal {int(n.n_early):,} / {int(n.n_late):,}."],
 "annual.csv and headline_comparisons.csv · 02_describe.py","real_price_median"),
("Median cost per recorded piece fell",[
 f"All eligible: {100*pp.median_early:.2f}¢ to {100*pp.median_late:.2f}¢ ({pct(pp.change_pct)}) across pooled windows.",
 f"Normal sets: {100*pn.median_early:.2f}¢ to {100*pn.median_late:.2f}¢ ({pct(pn.change_pct)}). Both single-year comparisons also declined.",
 f"Pooled n, early / late: all {int(pp.n_early):,} / {int(pp.n_late):,}; Normal {int(pn.n_early):,} / {int(pn.n_late):,}."],
 "annual.csv and headline_comparisons.csv · 02_describe.py","real_ppp_median"),
("Larger sets change the price comparison",[
 f"Median pieces rose from {sz.median_early:g} to {sz.median_late:g} among priced listings with pieces ({int(sz.n_early):,} early / {int(sz.n_late):,} late).",
 adjusted,
 f"Among continuing Normal themes, the median was \u0024{ft.median_early:.2f} early and \u0024{ft.median_late:.2f} late. At early theme shares the late median was \u0024{ft.median_late_weighted:.2f} ({int(ft.n_early)} early / {int(ft.n_late)} late)."],
 "set_size.csv and fixed_theme_mix.csv · 04_composition.py   |   models.csv · 03_models.py",None),
("What the catalogue can tell us",[
 f"Price coverage rose from {aa.iloc[0].price_coverage_pct:.1f}% to {aa.iloc[-1].price_coverage_pct:.1f}%. Some products lack documented US prices, particularly small sets.",
 "Later priced listings had a higher pooled median price and a lower median cost per recorded piece. Neither sales volumes nor prices actually paid are observed.",
 "Checks reconcile raw fingerprints, release-year CPI matches, eligibility, price arithmetic and displayed results. The product comparisons are observational."],
 "annual.csv · 02_describe.py   |   missing_price_profile.csv · 04_composition.py   |   verification.md · 06_checks.py",None)]
deck=Presentation()
deck.slide_width=Inches(13.333);deck.slide_height=Inches(7.5)
def box(slide,value,x,y,w,height,pt,color,bold=False):
    sh=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(height))
    tf=sh.text_frame;tf.word_wrap=True
    tf.margin_left=Inches(.04);tf.margin_right=Inches(.04)
    p=tf.paragraphs[0];p.text=value;p.font.name="Aptos";p.font.size=Pt(pt)
    p.font.bold=bold;p.font.color.rgb=RGBColor.from_string(color)
for i,(title,blocks,source,chartkey) in enumerate(pages):
    slide=deck.slides.add_slide(deck.slide_layouts[6])
    dark=i==0
    fill=slide.background.fill;fill.solid();fill.fore_color.rgb=RGBColor.from_string("163F42" if dark else "FFFFFF")
    ink="FFFFFF" if dark else "183E40"
    accent="A8E8DC" if dark else "006C65"
    box(slide,title,.53,.42,12.25,.84,36,ink,True)
    if chartkey:
        slide.shapes.add_picture(str(R/(chartkey+".png")),Inches(.4),Inches(1.76),width=Inches(7.4))
        for j,t in enumerate(blocks):box(slide,t,8.05,1.64+j*1.52,4.76,1.49,20 if j==0 else 17,accent if j==0 else ink,j==0)
    else:
        for j,t in enumerate(blocks):box(slide,t,.62,1.72+j*1.55,11.93,1.48,25 if j==0 else 21,accent if j==0 else ink,j==0)
    box(slide,source,.55,6.99,12.4,.4,11,"BFDCD6" if dark else "526967")
deck.save(R/"LEGO_analysis.pptx")
write("slide_content.json",json.dumps(pages,ensure_ascii=False,indent=2))
