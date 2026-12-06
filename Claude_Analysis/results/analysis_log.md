# Analysis log

Chronological record of the LEGO US price analysis (run on 2026-12-03). Each stage lists work, files, decisions, findings, checks, limitations and remaining work.

---

## Stage 0 - Project inspection and environment (2026-12-03)

**Work completed**
- Read `CLAUDE.md`, `plan.md`, `data/README.md`, `mistakes.md` (empty).
- Inspected both raw files with throw-away scratch scripts (outside the project, not part of the pipeline): shape, types, missingness, categories, yearly coverage, extreme prices and prices per piece, near-duplicates, release-year vs first-availability date.
- Raw file fingerprints at the start of the run: LEGO 7,049,711 bytes, SHA-256 `df2a94a8…d418`; CPI 385 bytes, SHA-256 `c1f02da3…799c` (modified 2026-11-24, before this run).

**Files changed**
- `pyproject.toml`: added `[tool.uv] package = false` (the file referenced a missing `README.md`, so `uv run` could not build the project; creating a root README was not allowed) and the dependency `python-pptx` (via `uv add`). `uv.lock` updated accordingly.

**Important findings from inspection**
- 15,131 records in 2006-2025; 8,578 have a positive US price (no zero or negative prices exist; 6,553 are missing).
- 1,973 priced records are `Gear` (key chains, video games, clothing), plus Book (35), Collection (36), Extended (146), Random (27), Other (10).
- All 6,351 priced `Normal` records have a positive piece count. 10 records in scope have `pieces = 0` (all non-Normal, e.g. boxes of random minifigure bags).
- Coverage of US prices is low in 2006 (36% of Normal records priced vs 64-81% in other years).
- Extreme price per piece: 1-2 "piece" electronic components (Mindstorms bricks, Powered Up hubs, batteries) reach $50-$225 per piece; mosaic / Dots / Art sets made of small tiles reach about $0.02 per piece.
- `year` is within one year of the first US availability date for 98% of priced records.

**Remaining work**: cleaning script, descriptive analysis, models, additional analyses, charts, presentation, verification.

---

## Stage 1 - Cleaning, CPI merge and sample construction (`src/01_clean.py`)

**Work completed**
- Year filter, CPI merge (many-to-one, validated), real price, real price per piece, flags, theme grouping and three analysis samples; data-quality tables.

**Files created**
- `data/derived/lego_2006_2025_cpi.csv` (15,131 rows, all in-scope records with CPI and flags), `lego_primary_sample.csv` (6,351), `lego_plan_price_sample.csv` (8,578), `lego_plan_ppp_sample.csv` (6,540).
- `results/tables/`: `sample_selection_01_clean.csv`, `coverage_by_year.csv`, `missing_values_2006_2025.csv`, `priced_records_by_category_year.csv`, `extreme_observations.csv`, `near_duplicates.csv`, `number_variant_collisions_full_file.csv`, `theme_grouping.csv`, `cpi_table.csv`, `raw_file_hashes.csv`.

**Row counts**: 21,546 raw -> 0 exact duplicates -> 15,131 in 2006-2025 -> CPI merge 15,131 (all matched) -> 8,578 with positive US price (plan-literal price sample) -> 6,540 with positive pieces (plan-literal PPP sample); primary: 8,578 -> 6,351 Normal -> 6,351 with positive pieces.

**Important decisions** (see `decision_log.md`)
- Primary sample = priced `Normal` records; plan-literal "all priced records" sample kept as a sensitivity analysis.
- First version dropped 3 rows as "duplicate number-variant"; inspection showed these are six distinct 1970s-80s products that share a number. The drop was removed; `setID` is the record key. No number-variant duplicates exist in 2006-2025 (asserted).
- 2 near-duplicates in the primary sample (same name, year, theme, pieces and price under two set numbers) are kept and removed in a sensitivity check.
- Themes with fewer than 30 priced Normal sets (73 themes, 741 sets) pooled into "Other (small themes)"; 41 themes kept separately.

**Checks**: raw shape asserted; CPI has 20 consecutive years, no missing values, 2025 = 321.943 asserted; every LEGO year matched a CPI year (merge indicator); all 20 years present in each sample.

**Limitations**: 2006 has only 92 priced Normal sets (36% coverage), so 2006 is noisy; prices are missing for about 25-30% of Normal sets in most years, and missingness may not be random.

**Remaining work**: descriptive annual analysis onward.

---

## Stage 2 - Annual descriptive results (`src/02_describe.py`)

**Work completed**: annual n, mean, median, quartiles, geometric mean, min/max and percentile-bootstrap 95% CIs of the median (2,000 resamples, seed 20251203) for nominal price, real price, real price per piece (PPP) and pieces; same for the plan-literal samples; pooled-window comparisons (2006-2008 vs 2023-2025) and single-year 2006 vs 2025 with bootstrap CIs.

**Files created**: `results/tables/annual_summary_primary.csv`, `annual_real_price_primary.csv`, `annual_nominal_price_primary.csv`, `annual_real_ppp_primary.csv`, `annual_pieces_primary.csv`, `annual_real_price_plan_all_priced.csv`, `annual_real_ppp_plan_all_priced.csv`, `period_comparison.csv`; figures `fig01_price_nominal_vs_real.png`, `fig02_real_price_per_piece.png`, `fig03_sample_size_by_year.png`.

**Decisions**: medians as the headline summary (prices and especially PPP are strongly right-skewed: mean real PPP in 2006 is $8.26 because of 1-piece electronics, median $0.20); pooled three-year windows as endpoints because 2006 has only 92 sets.

**Findings (primary, n = 6,351)**: median real price $38.80 (2006-08) -> $46.17 (2023-25), +19.0% (bootstrap 95% CI +0.3% to +56.6%); median nominal price +80.0%; median real PPP $0.168 -> $0.109, -35.3% (CI -38.6% to -32.6%); median pieces 188 -> 388.5 (+106.6%). Path is non-monotonic: median real price fell to $21.45 in 2011 and rose to $49.99 by 2025. Plan-literal sample (all priced records, n = 8,578): real median +33.8%.

**Checks**: every year 2006-2025 present in each annual table (asserted); per-year n sum equals sample size.

**Limitations**: medians sit on retail price points ($24.99, $29.99, ...), so some year medians and bootstrap CIs are degenerate (e.g. 2019 CI collapses to one value); geometric means/regressions are used as a complement.

---

## Stage 3 - Regression models and sensitivity grid (`src/03_models.py`)

**Work completed**: OLS of log real price and log real PPP on year dummies, with (A) no controls, (B) log pieces, (C) theme fixed effects (42 theme groups), (D) both; theme-clustered SEs (114 Brickset themes). Period contrast = exp(mean year effect 2023-25 - mean 2006-08) - 1 with Wald CI; linear-trend versions; year-effect indices; sensitivity grid (plan-literal samples, pieces >= 10, near-duplicates dropped, 1% trimming, 2007-09 start, 2006 vs 2025, 2011 vs 2025, unlicensed only).

**Files created**: `results/tables/model_period_contrast_primary.csv`, `model_linear_trend_primary.csv`, `model_year_index_primary.csv`, `sensitivity_period_change.csv`, `sample_selection_03_models.csv`; `results/models/*.txt` (8 full regression summaries); `fig04_adjusted_year_indices.png`.

**Findings**
- Real price per set (geometric mean, model A): +18.7% (95% CI -3.5% to +45.9%); linear trend +2.45%/year (CI +0.47 to +4.48).
- Holding pieces constant (B): -33.6% (CI -46.5 to -17.7); holding pieces and theme constant (D): -25.8% (CI -38.8 to -10.1). Theme mix alone (C): +10.6% (CI -5.0 to +28.8).
- Real PPP: -59.2% unadjusted geometric mean (A), -43.7% within themes (C), -25.8% size- and theme-adjusted (D).
- Elasticity of price with respect to pieces about 0.55-0.59: larger sets cost more but less per piece, so the rise in set size mechanically lowers PPP.
- Sensitivity: the size-and-theme-adjusted change is negative in every scenario (-18.0% to -45.6%); unadjusted real-price change is positive in all scenarios but its CI includes zero in several, and it is very sensitive to the start year (2006 vs 2025: +4.4% median; 2011 vs 2025: +133%).

**Checks**: identity check asserted (with log pieces as a control, year effects for log price and log PPP are identical). Summary-table F-test rank warnings (theme FE + theme clusters) suppressed with a comment; they do not affect coefficients or contrasts.

**Limitations**: regressions describe associations; "holding size constant" compares sets with the same piece count, but pieces differ in size and complexity (Duplo vs Technic), so piece count is an imperfect size measure. Year effects for 2006 rest on 92 sets.

---

## Stage 4 - Additional trends (`src/04_additional.py`)

**Work completed**: set size and real price bands by year; theme-level price per piece (raw medians and size/year-adjusted differences vs City); licensed-theme premium; composition (licensed share, minimum-age 12+ and 18+ shares); minifigures; within-theme early (2006-10) vs late (2021-25) comparison; nominal price-point clustering.

**Files created**: `results/tables/add_size_and_price_tiers_by_year.csv`, `add_theme_summary.csv`, `add_licensed_premium.csv`, `add_composition_by_year.csv`, `add_excluding_adult_sets.csv`, `add_minifigs_by_year.csv`, `add_within_theme_change.csv`, `add_top_nominal_price_points.csv`, `add_price_point_summary.csv`, `sample_selection_04_additional.csv`; figures `fig05`-`fig09`.

**Decisions**
- Age analysis uses only recorded `agerange_min` (5,642 of 6,351); the chart starts in 2009 because age coverage is 26-51% in 2006-08.
- 16+ labels disappear and 18+ labels appear in 2020, so the "18+" series partly reflects relabelling; a consistent "minimum age 12+" series is charted alongside.
- Minifigure analysis uses recorded counts only (4,503 sets). The source has no zero minifigure counts, so "recorded" effectively means "sets with at least one minifigure".
- Within-theme comparison restricted to themes with >= 15 priced sets in both windows (5 themes, 974 sets).

**Findings**
- Median pieces 148.5 (2006) -> 407 (2025); share of sets with 1,000+ pieces 8.7% -> 18.0%; share under 100 pieces 45.7% -> 10.1%.
- Within City, Creator, Star Wars, Technic and Duplo the median real price per set fell 5-19% and median real PPP fell 21-35% between 2006-10 and 2021-25: the aggregate rise in real price is a composition effect.
- Excluding sets labelled 18+, the median real price change 2006-08 -> 2023-25 drops from +19.0% to +3.1%; excluding min-age 12+ sets, +4.3%.
- Licensed share of priced sets rose from 15.2% (2006) to 46.7% (2025). Size-and-year-adjusted licensed PPP premium: -5.9% (95% CI -23.5% to +15.8%), i.e. no clear evidence of a licensed premium per piece.
- Size-adjusted PPP is far higher for Duplo (+171% vs City) and Education, and lower for BrickHeadz, Seasonal, Creator, Dots and Mixels.
- 99.1% of nominal prices end in .99; the ten most common price points cover 65.7% of sets.

**Checks**: theme table n sums to 6,351 (asserted); every exclusion logged with row counts.

**Limitations**: theme labels are Brickset classifications; age labels changed in 2020; minifigure field cannot distinguish "none" from "not recorded".

---

## Stage 5 - Verification (`src/05_verify.py`) and external CPI check

**Work completed**: independent recomputation from the raw files with the standard library only; CPI cross-checked against FRED (web-fetch helper agent).
**Files created**: `results/tables/verification_checks.csv`, `verification_ppp_sample.csv`; `results/verification.md`, `results/sources.md`.
**Findings**: 24/24 checks pass. FRED annual averages equal the supplied CPI for 2006-2024. FRED has no 2025 annual value because October 2025 was never published; the supplied 321.943 equals the mean of the 11 published months.
**Limitations**: 2025 CPI is an 11-month average (documented in summary, deck and verification).

---

## Stage 6 - Presentation and final checks (`src/06_presentation.py`, `src/07_final_checks.py`)

**Work completed**: 7-slide deck (research questions and data; method and sample; real price; real price per piece; additional trends; themes; conclusion/verification/limitations) with native line charts and stat cards; every number fetched from a table and logged in `results/presentation_numbers.csv`; final checks re-derive each number, compare chart series, scan slides for untraced numbers and open every deliverable.
**Visual QA**: deck rendered through PowerPoint 16 to PNG and inspected; fixed card text overlapping, a picture covering cards, an automatic chart title, a word broken across lines, and gridlines over bars in figures. Figures for slides are saved without footnotes in `results/figures/slide_versions/` (sample sizes are in the slide footers).
**Corrections**: untraced literals removed from the deck (including "$225 per piece", which was a nominal value); conclusion no longer says licensed sets drive the price rise (the unlicensed-only median rose +56.6%).
**Reproducibility**: all generated outputs deleted and scripts 01-07 rerun from raw: identical headline results; 24/24 verification and 9/9 final checks pass.
**Documents written**: `analysis_summary.md`, `decision_log.md`, `verification.md`, `sources.md`, `run_metadata.md`.

**Unresolved concerns**: Q1's unadjusted increase is sensitive to start year, sub-10-piece items and adult sets; price coverage is incomplete and possibly non-random; piece count is an imperfect size measure; Brickset classifications may drift over time.

**Remaining work**: none.

---

## Stage 7 - Cross-review with Codex (2026-12-06)

**Work completed**
- I reviewed Codex's analysis of the same project and appended my review to `../Codex_Analysis/mistakes.md`.
  - Codex's scripts 01–03 and 05 reproduced byte for byte in a temporary folder.
  - No numerical errors were found.
  - Four presentation and documentation errors were recorded. The most serious: Codex states its single-year price increase with no uncertainty interval, and that interval spans zero.
- Codex reviewed my analysis in `mistakes.md`: 8 confirmed errors (E1–E8) plus further remarks in its "Concerns" section.
- I read Codex's review in full and checked every factual claim against my code, tables and the raw data.

**Files created or changed**
- `results/decision_log.md`: added a section with a point-by-point response, the common ground, the choices I keep with their justification, and revisions to the earlier decisions.
- `results/analysis_log.md`: this stage.
- Nothing else in this project was changed. Scripts, tables, figures, `analysis_summary.md` and the deck are unchanged until the corrections are approved.

**Checks performed** (independently, with my own code reading the raw file and my derived files)
- E2 (age denominators): median real price change, 2006–08 vs 2023–25, Normal sets:
  - excluding known 18+: +3.06% (465 / 1,083 sets);
  - known age <18 only: −13.12% (168 / 966);
  - age missing: 297 / 117 sets, median −31.95%.
- E3 (reproducibility): no numbered script writes the six Markdown reports. `07_final_checks.py` ends with `print` and has no failing exit status.
- E4 (released flag): of the 15,131 records in scope, 15,078 have `released == True` and 53 `False`. None of the 53 has a positive US price.
- E5 (sensitivity rows): `sensitivity_period_change.csv` has 17 of 18 non-missing `D_size_theme_pct` values. The missing row is "Plan-literal: all records with price > 0" (real price).
- E6 (age labels): priced Normal sets with minimum age 16 number 8 in 2020 and 2 in 2022. Age 18 first appears in 2020.
- E7 (Figure 4 baseline): `year_index` in `03_models.py` uses `exp(b - mean(b[2006-08]))`, which is a geometric-mean baseline.
- E8 (theme filter logging): the ≥15-per-window filter at `04_additional.py:222` has no row-count log entry.
- Wording: slide 3 title "Real set prices rose modestly, because sets got bigger"; `analysis_summary.md` line 28 ("because the mix shifted toward larger and adult-targeted sets").

**Findings**
- All of Codex's factual claims about my analysis are correct, and none of them changes a computed number.
- Accepted in full: E2–E8, the unlogged helper-agent call, the "all sets" wording on slide 7, the "theme group" wording, and the limited scope of my Decimal check.
- Partly accepted:
  - E1: Normal stays the primary population for "a typical set", but the plan population will be shown with equal prominence.
  - Two-way clustering: added as a sensitivity rather than replacing theme clustering.
- Choices I keep, each defended in `decision_log.md` (K1–K5):
  - Normal as the population for a typical set;
  - pooled three-year windows as the headline endpoints;
  - theme pooling;
  - theme-clustered standard errors;
  - year indicators rather than one linear trend.
- Common ground with Codex:
  - The decline in real price per piece is the most durable result.
  - The rise in typical real price depends on the population and the endpoints.
  - Prices conditional on size and theme fell.
  - No causal or buyer-level claims can be made.

**Corrections to earlier stages of this log**
- **Stage 4:** "16+ labels disappear ... in 2020" is wrong. 16+ continues to 2022 (E6).
- **Stage 4:** "every exclusion logged with row counts" is wrong. The ≥15-per-window theme filter was not logged (E8).
- **Stage 6:** "all generated outputs deleted and scripts 01-07 rerun" covered script outputs only. The six Markdown reports are written by hand, and 07 does not fail on a failed check (E3).
- **Stage 6:** "Remaining work: none" is superseded by the list below.

**Limitations and unresolved concerns**
- Whether Gear counts as a "LEGO set" is a judgement that both readings of `plan.md` can support. I keep my reading (K1), but the user should decide which population answers Q1.
- I am not sure how much two-way clustering will widen my intervals.
- The web-fetch helper's original prompt and response may not be recoverable verbatim.

**Remaining work** (planned, not started; waiting for the user's approval)
1. Reword the causal statements:
   - slide 3;
   - `analysis_summary.md` line 28;
   - the licensing and adult-set interpretations.
2. Show the plan-literal results next to the Normal results in the headline table and on slides 3–4.
3. Report both age denominators.
4. Fix the labels:
   - "17 estimable rows";
   - "catalogue records assigned to 2006–2025";
   - Figure 4 baseline as a geometric mean;
   - "Normal sets" on slide 7;
   - "theme group".
5. Add sensitivities: two-way (theme × year) clustered standard errors and an individual-theme model.
6. Log the ≥15-per-window theme filter in `04_additional.py`.
7. Make `07_final_checks.py` exit with an error when any check fails. List the hand-written reports in `verification.md` and `run_metadata.md`.
8. Record the web-fetch helper call (prompt, output, model) in `run_metadata.md`.
9. Extend the exact Decimal check to the plan-literal samples.
10. Rerun scripts 01–07 and update `verification.md`.
