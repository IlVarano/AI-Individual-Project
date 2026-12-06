"""Build narrative, figures and source-linked slide copy from saved tables."""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = Path("results")
a = pd.read_csv(R/"annual.csv").set_index("year")
c = pd.read_csv(R/"comparisons.csv").set_index(["outcome","sample","period"])
m = pd.read_csv(R/"models.csv").set_index("model")
s,e = a.iloc[0],a.iloc[-1]
nprice,npiece = int(a.n_price.sum()),int(a.n_ppp.sum())
normal = c.loc["real_price","Normal","single year"]
price = c.loc["real_price","all","single year"]
piece = c.loc["real_ppp","all","single year"]
window = c.loc["real_price","all","three-year windows"]
window_ppp = c.loc["real_ppp","all","three-year windows"]
adj = m.loc["size and theme"]

def chart(key, ylabel, series, sample):
    fig,ax = plt.subplots(figsize=(7.8,4.35),layout="constrained")
    for col,label,factor,color in series:
        ax.plot(a.index,a[col]*factor,color=color,marker="o",ms=4,lw=2.6,label=label)
    ax.set(xlabel="Release year",ylabel=ylabel,ylim=(0,None),xticks=[2006,2010,2015,2020,2025])
    ax.grid(axis="y",color="#d8e0de")
    ax.spines[["top","right"]].set_visible(False)
    ax.legend(loc="upper left",bbox_to_anchor=(0,1.14),frameon=False,ncol=len(series))
    fig.supxlabel(f"Eligible records across years: {sample:,}   |   Annual counts in annual.csv",fontsize=9,color="#405755")
    fig.savefig(R/f"{key}.png",dpi=160)
    plt.close(fig)

chart("total_price","US dollars per record",[("real_median","Median in 2025 dollars",1,"#006e67"),
    ("nominal_median","Median in release-year dollars",1,"#ba6225")],nprice)
chart("price_per_piece","2025 US cents per piece",[("ppp_median","Median across eligible records",100,"#006e67")],npiece)
chart("set_size","Recorded pieces per set",[("pieces_median","Median across eligible records",1,"#006e67")],npiece)
allprice = f"The median rose from \u0024{s.real_median:.2f} to \u0024{e.real_median:.2f} in 2025 dollars, a {price.change_pct:.1f}% increase."
allppp = f"The median fell from {100*s.ppp_median:.2f}¢ to {100*e.ppp_median:.2f}¢ per piece, a {abs(piece.change_pct):.1f}% decline."
sizes = f"The median piece count rose from {s.pieces_median:g} to {e.pieces_median:g} among records with both measures."
coverage = f"US price coverage rose from {s.price_coverage_pct:.1f}% of records in 2006 to {e.price_coverage_pct:.1f}% in 2025."
sample = f"{int(a.records.sum()):,} catalogue records fall within the release years. {nprice:,} have a positive US price. Of those, {npiece:,} also have a positive piece count."
model = f"At a fixed piece count and within the same theme, the fitted annual price change was {adj.annual_pct:.2f}% (95% interval {adj.low_pct:.2f}% to {adj.high_pct:.2f}%)."
normal_text = f"For Brickset's Normal category, the endpoint increase was only {normal.change_pct:.1f}%."
slides = []
def slide(title,blocks,source,chart=None):
    slides.append(dict(title=title,blocks=blocks,source=source,chart=chart))
slide("How did US LEGO launch prices change?",[
    "2006–2025  /  US list prices in 2025 dollars",
    "Did the typical listed product become more expensive? Did its price per recorded piece rise as well?",
    "Brickset catalogue records and annual US CPI-U. Each priced record receives equal weight."],
    "annual.csv · 02_analyse.py")
slide("Which products enter the comparison?",[sample,
    "Multiply the listed US price by the 2025 CPI divided by the release-year CPI. For price per piece, divide each product's adjusted price by its recorded pieces.",
    "Take the median across eligible records in each year. Keep gear, books and promotional items in the main analysis. Check standard sets separately."],
    "selection.csv · 01_clean.py   |   annual.csv and comparisons.csv · 02_analyse.py")
slide("The typical listed product cost more", [allprice,normal_text,
    f"Priced records: {int(s.n_price):,} in 2006 and {int(e.n_price):,} in 2025."],
    "annual.csv and comparisons.csv · 02_analyse.py   |   Chart · 03_report.py","total_price")
slide("The typical price per piece fell",[allppp,
    f"Pooling the first and last three years also gives a decline ({abs(window_ppp.change_pct):.1f}%).",
    f"Eligible records: {int(s.n_ppp)} in 2006 and {int(e.n_ppp)} in 2025."],
    "annual.csv and comparisons.csv · 02_analyse.py   |   Chart · 03_report.py","price_per_piece")
slide("Later sets contained more pieces",[sizes,
    f"Across {npiece:,} eligible records, the unadjusted log-price model estimated annual growth of {m.loc['year only','annual_pct']:.2f}%.",
    model],"annual.csv and models.csv · 02_analyse.py   |   Chart · 03_report.py","set_size")
slide("What the catalogue can tell us",[
    "A typical priced listing cost more by the end of the period. Among listings with piece counts, sets grew larger and the median cost per piece fell.",
    coverage+" Missing prices, shifts in product mix and the absence of sales weights limit what these results say about buyers.",
    "Checks cover record identity, annual CPI matches, independent price calculations and sensitivity to extreme observations. Adjusted trends describe associations."],
    "annual.csv, models.csv and comparisons.csv · 02_analyse.py   |   verification.md · 05_verify.py")
(R/"slide_content.json").write_text(json.dumps(slides,ensure_ascii=False,indent=2),encoding="utf8")

(R/"analysis_summary.md").write_text(f"""# US LEGO launch prices, 2006–2025

**The median listed product became more expensive in real terms. The median price per recorded piece fell.** These answers describe the products with the required data in each year. [Annual results](annual.csv) and [endpoint comparisons](comparisons.csv), produced by 02_analyse.py.

## Total price

{allprice} The nominal median moved from \u0024{s.nominal_median:.2f} to \u0024{e.nominal_median:.2f}. The endpoint samples contain {int(s.n_price)} and {int(e.n_price)} records. The path was uneven: the real median reached \u0024{a.real_median.min():.2f} in {a.real_median.idxmin()}. The mean moved from \u0024{s.real_mean:.2f} to \u0024{e.real_mean:.2f}, reflecting a right tail of expensive products. [Annual results](annual.csv), 02_analyse.py.

{normal_text} Pooling records released in 2006–2008 and 2023–2025 gives a {window.change_pct:.1f}% increase across categories ({int(window.n_start)} and {int(window.n_end):,} records). Removing the pooled upper and lower price tails leaves the single-year median comparison unchanged. The direction survives these checks, but the magnitude depends on which products count. [Sensitivity comparisons and sample sizes](comparisons.csv), 02_analyse.py.

## Price per piece and set size

{allppp} {sizes} Endpoint samples contain {int(s.n_ppp)} and {int(e.n_ppp)} records. The per-piece decline persists for Normal sets, in the pooled windows and after removing extreme ratios. A one-piece programmable hub and a bag of decorative pieces illustrate why a recorded element is a heterogeneous unit. Price per piece alone cannot establish consumer value. [Annual results](annual.csv), [sensitivity comparisons](comparisons.csv) and [extreme records](extremes.csv), 02_analyse.py.

## Comparing similarly sized sets within themes

On the same {npiece:,} price-and-piece records, the estimated annual change in log-linear real prices was {m.loc['year only','annual_pct']:+.2f}% before adjustment and {m.loc['size','annual_pct']:+.2f}% with piece count held fixed. {model} The reversal is consistent with the growing size of catalogued sets. The single fitted slope summarizes substantial year-to-year variation and does not establish a causal effect. Estimates describe conditional geometric prices, a different summary from the annual median. [Model specifications, intervals and sample sizes](models.csv), 02_analyse.py.

## Coverage and interpretation

{sample} {coverage} Prices are listed retail prices, and a Brickset release year is a proxy for timing. The catalogue includes nonstandard products. Missing US prices could indicate either missing documentation or products without a US launch. There are no sales weights. I am not sure whether the typical price actually paid by US buyers followed the same path. [Sample selection](selection.csv), 01_clean.py, and [annual](annual.csv) and [category coverage](category_coverage.csv), 02_analyse.py.
""",encoding="utf8")
with (R/"analysis_log.md").open("a",encoding="utf8") as f:
    f.write("\n## Interpretation and figures\n\n03_report.py created the summary, slide copy and three annual charts from the saved tables. The typical listed price rose, the median cost per piece fell, and adjusting for size reversed the fitted year slope. Category scope materially changes the endpoint estimate. Remaining work was presentation export and independent checks.\n")

