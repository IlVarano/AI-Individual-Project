# LEGO US launch prices, 2006-2025: analysis summary

All prices are US list prices (`US_retailPrice`) converted to **2025 US dollars** with annual-average CPI-U: real price = nominal x CPI2025 / CPIyear (CPI2025 = 321.943). Every number below is taken from a file in `results/tables/`; the file and producing script are given in brackets. The data are observational: results are trends and associations, not causal effects.

## Sample

| Step | Rows | Source |
|---|---:|---|
| Raw Brickset records, 1970-2025 | 21,546 | `sample_selection_01_clean.csv` (01_clean.py) |
| Released 2006-2025 (CPI merge: all matched) | 15,131 | same |
| Positive US price ("plan-literal" price sample) | 8,578 | same |
| ...of which pieces > 0 ("plan-literal" PPP sample) | 6,540 | same |
| **Primary sample: category `Normal`, positive US price** (all have pieces > 0) | **6,351** | same |

The primary sample excludes 2,227 priced records that are not standard building sets (1,973 Gear: key chains, clothing, video games; plus books, collections/bundles, extended parts packs, random bags and "Other"; `priced_records_by_category_year.csv`). Per-year primary n ranges from 92 (2006) to 445 (2025) (`annual_summary_primary.csv`). Only 36% of standard 2006 sets carry a US price, versus 64-81% in later years (`coverage_by_year.csv`).

## RQ1 - Did inflation-adjusted launch prices increase?

**Modestly and fragilely, yes; but not at constant size.**

- Median real price: $38.80 (2006-08, n = 465) -> $46.17 (2023-25, n = 1,266), **+19.0%** (bootstrap 95% CI +0.3% to +56.6%). Nominal median +80.0%. (`period_comparison.csv`, 02_describe.py)
- Geometric-mean (log-regression) change: +18.7% (95% CI -3.5% to +45.9%, theme-clustered SE); linear trend +2.45% per year (CI +0.46% to +4.48%). (`model_period_contrast_primary.csv`, `model_linear_trend_primary.csv`, 03_models.py)
- The path is not monotonic: the median fell to $21.45 in 2011 and climbed to $49.99 in 2025 (`annual_summary_primary.csv`; fig01).
- **The increase is not robust** (`sensitivity_period_change.csv`, `add_excluding_adult_sets.csv`): single years 2006 vs 2025 +4.4%; 2011 vs 2025 +133.0%; sets with >= 10 pieces only +3.0%; excluding 18+ sets +3.1%; excluding sets with minimum age 12+ +4.3%. With all priced records (plan-literal sample, n = 8,578) the median rose +33.8%.
- **After accounting for set size and theme composition, real prices fell.** Holding log piece count constant: -33.6% (CI -46.5% to -17.7%); holding piece count and theme constant: **-25.8%** (CI -38.8% to -10.1%). Theme mix alone: +10.6% (CI -5.0% to +28.8%). The size-and-theme-adjusted change is negative in all 18 sensitivity rows (-45.6% to -18.0%). (`model_period_contrast_primary.csv`, `sensitivity_period_change.csv`; fig04)
- Within the five themes with >= 15 priced sets in both 2006-10 and 2021-25 (City, Star Wars, Technic, Creator, Duplo; 974 sets), median real price per set fell 5-19% (`add_within_theme_change.csv`; fig09).

Interpretation: the typical set became more expensive in real terms because the mix shifted toward larger and adult-targeted sets, not because a like-for-like set became dearer. Whether that counts as "prices increased" depends on whether the question is about the typical purchase (yes, weakly) or about comparable products (no).

## RQ2 - Did inflation-adjusted price per piece increase?

**No. It fell substantially, and this is robust.**

- Median real price per piece: $0.168 (2006-08) -> $0.109 (2023-25), **-35.3%** (CI -38.6% to -32.6%) (`period_comparison.csv`; fig02). Plan-literal PPP sample (n = 6,540): -35.8%.
- Geometric mean: -59.2% (CI -74.8% to -33.9%); within themes: -43.7%; at equal size and theme: -25.8% (CI -38.8% to -10.1%) (`model_period_contrast_primary.csv`).
- Negative in all 9 PPP sensitivity scenarios (median changes -33.9% to -50.1%; adjusted -18.0% to -45.6%) (`sensitivity_period_change.csv`).
- Mechanism (descriptive): price rises less than proportionally with pieces (elasticity about 0.55-0.59, `model_period_contrast_primary.csv`), and median pieces per set roughly doubled (188 -> 388.5, +106.6%; `period_comparison.csv`), so price per piece falls as sets grow. Part of the decline remains after controlling for size.
- This contradicts the plan's expectation that real price per piece would rise less than set price but still rise.
- Note: once log pieces is controlled, the price and price-per-piece year effects are identical by construction (log PPP = log price - log pieces).

## RQ3 - Other trends

- **Set size**: median pieces 148.5 (2006) -> 407 (2025); sets with 1,000+ pieces 8.7% -> 18.0%; sets under 100 pieces 45.7% -> 10.1% (`add_size_and_price_tiers_by_year.csv`; fig05).
- **Price tiers**: share of sets under $20 (2025 $) fell from a 46.0% peak in 2011 to 19.8% in 2025; sets at $200+ rose from 4.3% (2006) to 6.5% (2025) (same file).
- **Adult-oriented sets**: share of sets with recorded minimum age 12+ rose from 3.7% (2009) to 21.5% (2025); the 18+ label appears only from 2020, replacing 16+, so the 18+ series partly reflects relabelling (`add_composition_by_year.csv`; fig07).
- **Licensed themes**: share rose from 15.2% (2006) to 46.7% (2025). There is no clear licensed price-per-piece premium at equal size and year: -5.9% (CI -23.5% to +15.8%, p = 0.56) (`add_licensed_premium.csv`). The rise in median real price is not explained by licensing: among unlicensed sets it was +56.6% (`sensitivity_period_change.csv`).
- **Themes and price per piece**: at equal piece count and year, Duplo is +171% vs City (large elements), Education +607% (electronics), while BrickHeadz (-50%), Seasonal (-52%), Dots (-59%) and Mixels (-62%) are far cheaper per piece (`add_theme_summary.csv`; fig06). Raw price-per-piece comparisons across themes therefore mostly reflect element size.
- **Minifigures** (sets with a recorded count, n = 4,503): mean minifigures per set 3.37-4.35 in 2006-07 and 3.67-3.79 in 2022-25, median 2-3 throughout; median pieces per minifigure rose from 74.5 (2006) to 143 (2025) (`add_minifigs_by_year.csv`; fig08). Because the source has no zero counts, these figures describe sets that contain minifigures.
- **Price points**: 99.1% of nominal prices end in .99; ten price points ($19.99, $9.99, $29.99, ...) cover 65.7% of sets (`add_price_point_summary.csv`, `add_top_nominal_price_points.csv`).

## Main limitations

- Prices are missing for 19-36% of standard sets per year (64% in 2006); missingness may be related to set type or year. Results describe sets with a recorded US price.
- The 2025 CPI value (321.943) averages the 11 published 2025 months; October 2025 was not published (verified against FRED; `verification_checks.csv`).
- CPI-U is general inflation, not a toy price index. List prices are not transaction prices or discounts.
- `pieces` counts elements of very different sizes and complexity; "holding size constant" is approximate.
- Brickset theme, category and age classifications may be applied inconsistently over time.
- No causal claims: year, theme and size effects are associations in observational data.

Full figures: `results/figures/fig01`-`fig09`. Presentation: `results/LEGO_analysis.pptx`.
