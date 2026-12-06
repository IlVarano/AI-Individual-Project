# Analysis plan

## Objective

Analyse how the launch prices of LEGO sets in the United States changed between 2006 and 2025 after accounting for inflation.

## Primary research questions

1. Did the inflation-adjusted US launch price of a typical LEGO set increase between 2006 and 2025?
2. Did the inflation-adjusted price per piece increase over the same period?
3. What other interesting changes or trends are present in the data?

Additional exploration may include changes in set size, theme composition, minifigure counts and differences in prices or price per piece across themes. These are examples rather than required analyses. The analyst should independently identify trends supported by the data.

## Data and scope

- The unit of observation is a LEGO set.
- The analysis period is 2006–2025.
- Use `US_retailPrice` as the nominal US launch price.
- Use `pieces` as the total number of LEGO pieces in a set.
- Use the annual US CPI-U index supplied in `data/raw/`.
- Express inflation-adjusted prices in 2025 US dollars.
- Use all sets with a valid positive US price for the total-price analysis.
- Calculate price per piece only for sets with both a valid positive US price and a valid positive piece count.
- Do not describe `pieces` as a count of traditional bricks because it can include different types of LEGO elements.

The inflation adjustment is:

\[
\text{Real price in 2025 dollars}
=
\text{Nominal US price}
\times
\frac{\text{2025 CPI}}{\text{CPI in the release year}}
\]

Inflation-adjusted price per piece is:

\[
\text{Real price per piece}
=
\frac{\text{Real price in 2025 dollars}}{\text{Number of pieces}}
\]

## Theory and expectations

Nominal LEGO prices are expected to have increased substantially. After adjusting for inflation, the increase should be smaller.

The inflation-adjusted price of a typical set may still have increased because LEGO sets may have become larger or because the composition of themes may have shifted towards more expensive products.

The change in inflation-adjusted price per piece is expected to be smaller than the change in total set price because larger sets contain more pieces. Some themes may nevertheless have higher prices per piece than others.

## Planned analysis

The analysis should:

1. Inspect data quality, missing values, duplicates and yearly coverage.
2. Merge the LEGO data with the CPI data by year.
3. Calculate inflation-adjusted prices and inflation-adjusted price per piece.
4. Examine yearly changes in prices, price per piece and relevant sample sizes.
5. Distinguish changes in the price of a typical set from changes caused by set size or theme composition.
6. Investigate additional trends independently.
7. Explain and justify all filters, summary measures, transformations and statistical methods.
8. Report uncertainty, data limitations and alternative interpretations.

The analyst may choose the specific charts, statistical models and additional questions, but every choice must be documented.

## Evidence against the expectations

The expectations would not be supported if:

- inflation-adjusted prices show no meaningful positive trend or decrease;
- inflation-adjusted price per piece remains unchanged or decreases;
- apparent price growth disappears after accounting for set size or theme composition; or
- the result depends entirely on a small number of extreme observations or data-quality choices.

## Interpretation

The dataset is observational. The analysis may identify associations and trends but should not claim that time, themes or other variables caused price changes.
