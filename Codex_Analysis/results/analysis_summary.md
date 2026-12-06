# US LEGO launch prices, 2006–2025

**The median listed product became more expensive in real terms. The median price per recorded piece fell.** These answers describe the products with the required data in each year. [Annual results](annual.csv) and [endpoint comparisons](comparisons.csv), produced by 02_analyse.py.

## Total price

The median rose from $31.92 to $39.99 in 2025 dollars, a 25.3% increase. The nominal median moved from $19.99 to $39.99. The endpoint samples contain 139 and 631 records. The path was uneven: the real median reached $21.45 in 2011. The mean moved from $56.17 to $66.34, reflecting a right tail of expensive products. [Annual results](annual.csv), 02_analyse.py.

For Brickset's Normal category, the endpoint increase was only 4.4%. Pooling records released in 2006–2008 and 2023–2025 gives a 33.8% increase across categories (716 and 1,671 records). Removing the pooled upper and lower price tails leaves the single-year median comparison unchanged. The direction survives these checks, but the magnitude depends on which products count. [Sensitivity comparisons and sample sizes](comparisons.csv), 02_analyse.py.

## Price per piece and set size

The median fell from 18.90¢ to 10.60¢ per piece, a 43.9% decline. The median piece count rose from 118 to 428.5 among records with both measures. Endpoint samples contain 97 and 466 records. The per-piece decline persists for Normal sets, in the pooled windows and after removing extreme ratios. A one-piece programmable hub and a bag of decorative pieces illustrate why a recorded element is a heterogeneous unit. Price per piece alone cannot establish consumer value. [Annual results](annual.csv), [sensitivity comparisons](comparisons.csv) and [extreme records](extremes.csv), 02_analyse.py.

## Comparing similarly sized sets within themes

On the same 6,540 price-and-piece records, the estimated annual change in log-linear real prices was +2.61% before adjustment and -1.71% with piece count held fixed. At a fixed piece count and within the same theme, the fitted annual price change was -1.60% (95% interval -2.12% to -1.07%). The reversal is consistent with the growing size of catalogued sets. The single fitted slope summarizes substantial year-to-year variation and does not establish a causal effect. Estimates describe conditional geometric prices, a different summary from the annual median. [Model specifications, intervals and sample sizes](models.csv), 02_analyse.py.

## Coverage and interpretation

15,131 catalogue records fall within the release years. 8,578 have a positive US price. Of those, 6,540 also have a positive piece count. US price coverage rose from 29.6% of records in 2006 to 58.5% in 2025. Prices are listed retail prices, and a Brickset release year is a proxy for timing. The catalogue includes nonstandard products. Missing US prices could indicate either missing documentation or products without a US launch. There are no sales weights. I am not sure whether the typical price actually paid by US buyers followed the same path. [Sample selection](selection.csv), 01_clean.py, and [annual](annual.csv) and [category coverage](category_coverage.csv), 02_analyse.py.
