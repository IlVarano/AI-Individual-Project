# US LEGO list prices and price per recorded piece

Comparing 2006–08 with 2023–25, the median real US list price was 34% higher across priced catalogue listings and 19% higher among Brickset’s Normal sets. Comparing 2006 with 2025 alone, the increases were 25% and 4%, respectively, and both bootstrap intervals included zero. Median real price per recorded piece fell in all four comparisons. [Headline comparisons](headline_comparisons.csv), produced by 02_describe.py.

| Population | Early / late | Price n | Median price (2025 USD) | Change (95% interval) | Per-piece n | Median cents/piece | Change (95% interval) |
|---|---|---:|---:|---:|---:|---:|---:|
| All eligible | 2006–08 / 2023–25 | 716 / 1,671 | $29.89 → $39.99 | +33.8% (+20.1% to +57.4%) | 481 / 1,299 | 16.83 → 10.80 | -35.8% (-39.6% to -33.3%) |
| Normal | 2006–08 / 2023–25 | 465 / 1,266 | $38.80 → $46.17 | +19.0% (+0.3% to +56.6%) | 465 / 1,266 | 16.80 → 10.86 | -35.3% (-38.6% to -32.6%) |
| All eligible | 2006 / 2025 | 139 / 631 | $31.92 → $39.99 | +25.3% (-16.5% to +40.9%) | 97 / 466 | 18.90 → 10.60 | -43.9% (-70.2% to -32.5%) |
| Normal | 2006 / 2025 | 92 / 445 | $47.89 → $49.99 | +4.4% (-29.6% to +30.5%) | 92 / 445 | 19.90 → 10.74 | -46.0% (-70.0% to -32.9%) |

The medians weight each listing equally within its window. For price per piece, divide each listing’s real list price by its recorded number of elements before taking the median. The intervals resample observed listings. Heaping at retail price points can make the intervals coarse. Coverage and selection remain separate uncertainties. [Headline comparisons](headline_comparisons.csv), produced by 02_describe.py. [Median ties](median_ties.csv), produced by 02_describe.py.

In nominal dollars, the all-category median rose from $19.99 to $39.99 between the single years. The real endpoint change is smaller. [Annual results](annual.csv), produced by 02_describe.py.

## The catalogue and its coverage

Among 15,131 records assigned to the study years, 8,578 carry a positive US list price and 6,540 also have a positive piece count. All categories enter the plan sample. Normal is Brickset’s narrower building-set category. Count coverage across releases rose from 29.6% to 58.5%. A missing US price can reflect incomplete documentation or the lack of a US launch. There are no sales weights. I am not sure whether the typical price paid by buyers followed these medians. [Release flags](released_flag_in_scope.csv), produced by 01_clean.py, and [annual results](annual.csv), produced by 02_describe.py.

Real price equals the recorded US retail price multiplied by the supplied base-year CPI and divided by release-year CPI. The supplied final-year index uses the published months; October is missing. CPI-U measures general consumer inflation. [CPI table](cpi.csv), produced by 01_clean.py, and [source record](sources.md).

## Comparing products with recorded size and theme

At a fixed recorded piece count and within theme, the estimated real price in the late window was 20.5% lower (theme-clustered 95% interval -27.1% to -13.3%, n = 6,540). The size of this contrast depends on how themes are grouped. Pooling themes with fewer than 30 listings gives -15.6% instead of -20.5%; for Normal sets the two groupings give -19.0% and -25.8%. Every version is negative and its theme-clustered interval excludes zero. The window contrast gives each endpoint year equal weight. The descriptive medians pool listings in each window. The linear model summarizes the full period at -1.60% per year. Both model families use complete price-and-piece records and individual theme indicators in the main adjusted specification. Piece types and complexity vary. These estimates describe catalogue associations. [Model estimates](models.csv), produced by 03_models.py.

## What changed in the catalogue?

- **Size.** Median pieces rose from 167 to 394 on the full price-and-pieces sample (481 and 1,299 listings). On these same records, the unweighted median real price changed by +22.5%. Reweighting the late sample to the early piece-band shares gives -20.7%. [Set size](set_size.csv) and [size-mix comparison](size_mix_reweighting.csv), produced by 04_composition.py.
- **Continuing themes.** Among Normal sets in themes present in both windows, the early median was $45.71, the late median $49.99, and the late median at early theme shares $42.25. The common-theme comparison retained 210 and 433 listings and excluded 255 and 833. This describes reweighting within continuing themes. It does not identify a causal contribution from theme mix. [Fixed-theme-mix medians](fixed_theme_mix.csv), produced by 04_composition.py.
- **Price points.** Among 6,351 priced Normal listings, 99.1% of nominal prices ended in .99 and the ten most frequent prices covered 65.7%. Inflation adjustment changes the price points across years. [Price points](price_points.csv), produced by 04_composition.py.

See the [appendix](appendix.md) for missingness, alternative summaries, sensitivity checks and exploratory results.
