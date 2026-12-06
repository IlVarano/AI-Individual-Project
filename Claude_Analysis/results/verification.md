# Verification

Machine-readable results: `results/tables/verification_checks.csv` (written by `src/05_verify.py`) and `results/tables/final_checks.csv` (written by `src/07_final_checks.py`). `05_verify.py` re-derives quantities from the **raw files** with the Python standard library only (`csv`, `decimal`, `statistics`, no pandas), so it is a separate calculation from the pipeline, and it stops with an error if any check fails.

**Overall: 24 of 24 data checks passed; 9 of 9 final checks passed** (final run on 2026-12-03, after deleting every generated output and rerunning all seven numbered scripts from the raw files).

## A. Data and calculation checks (`05_verify.py`)

| # | Check | Evidence examined | Result |
|---|---|---|---|
| 1 | Raw LEGO file unchanged | SHA-256 at the end equals the hash recorded before any script ran (`df2a94a8…d418`); file date 2026-11-24 | PASS |
| 2 | Raw CPI file unchanged | SHA-256 `c1f02da3…799c` unchanged | PASS |
| 3 | Raw LEGO row count | 21,546 rows read with `csv` | PASS |
| 4 | CPI covers 2006-2025 exactly | 20 consecutive years | PASS |
| 5 | CPI 2025 = 321.943 | value in raw file | PASS |
| 6 | CPI 2006-2024 equal official annual averages | all 19 values equal FRED `CPIAUCNS` annual averages fetched during the run (`sources.md`) | PASS |
| 7 | CPI 2025 consistent with source | mean of the 11 published 2025 months = 321.9430; October 2025 was never published (2025 appropriations lapse) | PASS (limitation noted) |
| 8-11 | Row counts after each filter, recomputed independently | 2006-2025: 15,131; positive price: 8,578; price and pieces > 0: 6,540; primary (Normal, price > 0): 6,351 | PASS |
| 12 | All primary sets have pieces > 0 | no missing/zero piece counts among 6,351 | PASS |
| 13 | Derived files have expected rows | 15,131 / 6,351 / 6,540 | PASS |
| 14 | Primary sample identical to independent selection | set equality of `setID` | PASS |
| 15 | CPI merge correct for every record | each of 15,131 records carries the CPI of its own release year; the merge itself used `validate="many_to_one"` and an indicator column (all `both`) | PASS |
| 16 | Missing prices not treated as zero | 6,553 missing prices in raw = 6,553 missing real prices; no zero prices | PASS |
| 17 | Missing pieces not treated as zero | 3,989 missing piece counts preserved | PASS |
| 18 | Inflation formula, all primary sets | real price recomputed with exact `Decimal` arithmetic for all 6,351 sets; max abs difference 2.05e-13 | PASS |
| 19 | Price per piece on a random sample | 12 sets drawn with seed 20251203 (`verification_ppp_sample.csv`); max abs difference 8.1e-18 | PASS |
| 20 | Annual n and medians for all 20 years | per-year n, median real price and median real PPP recomputed with `statistics.median` | PASS |
| 21 | Headline period changes | independent: median real price +19.00%, median real PPP -35.33% (2006-08 vs 2023-25) | PASS |
| 22 | Model identity | size-adjusted year effects identical for log price and log PPP; all models n = 6,351 | PASS |
| 23 | Every year 2006-2025 in every sample | 3 samples x 20 years; each annual table also asserts 20 rows | PASS |
| 24 | Row-count log internally consistent | 17 logged filter/merge steps (`sample_selection_*.csv`), before - after = removed | PASS |

**Manual example (price per piece).** Set 26653 "Red Racer" (2017): $4.99 x 321.943 / 245.12 = $6.5539 (2025 $); / 72 pieces = $0.09103 per piece. Pipeline value: 0.09102659. Match.

## B. Presentation and deliverable checks (`07_final_checks.py`)

| # | Check | Evidence | Result |
|---|---|---|---|
| 1 | Deck numbers re-derived | 47 values in `presentation_numbers.csv` re-read from their source tables with the logged selector, column, aggregation and format | PASS |
| 2 | Deck numbers appear on the stated slide | each displayed string found in that slide's text | PASS |
| 3 | Native chart data | both line charts' 20 categories and series equal `annual_summary_primary.csv` | PASS |
| 4 | No untraced numbers on slides | regex scan of all slide text; only years, file/figure names, age labels, question numbers, "95% CI", "> 0", ">= 10 pieces" are exempt | PASS |
| 5 | Deck opens, 5-7 slides | 7 slides read with python-pptx | PASS |
| 6 | Markdown reports exist | 6 required `.md` files present and non-trivial | PASS |
| 7 | Figures open | 9 PNG figures read | PASS |
| 8 | CSVs open | all result and derived CSVs read and non-empty | PASS |
| 9 | Scripts numbered in run order | 01-07 | PASS |

## C. Checks performed outside the scripts

| Check | Evidence | Result |
|---|---|---|
| Deck opens in PowerPoint and nothing is clipped | Opened with PowerPoint 16 via COM, exported all 7 slides to PNG and inspected each. The first render showed overlaps (slide 5 card text, slide 6 picture over cards), an automatic chart title and gridlines over bars in figures; all were fixed and re-rendered. | PASS after fixes |
| Figures readable | Each figure inspected visually; legend overlaps and footnote collisions fixed (fig01, fig04, fig09 log scale). | PASS after fixes |
| Full reproducibility | All generated outputs deleted, scripts 01-07 rerun from raw; headline numbers identical to the earlier run (seeded bootstrap). | PASS |
| Interpretation consistency | Wording checked against sensitivity results: the claim that licensed sets drive the price rise was removed because the unlicensed-only median rose more (+56.6%). | Corrected |

## D. Issues found and corrected during verification

1. A first cleaning draft dropped 3 rows as duplicate number-variants; inspection showed 6 distinct 1970s-80s products. The drop was removed (`number_variant_collisions_full_file.csv`).
2. `log(0)` warning for records with `pieces == 0` in the plan-literal price sample: log pieces now set to missing for non-positive values (it was not used in those models).
3. Several deck numbers were initially typed as literals (e.g. per-year n range, coverage shares, "$225 per piece", which was a nominal value presented as if real). All are now read from tables or removed; the untraced-number scan enforces this.

## E. Unresolved uncertainty

- The 2025 CPI covers 11 months; a 12-month official value does not exist. Using another convention would change all real values by a common factor and would not change the percentage comparisons between years before 2025, but it would shift 2025-based comparisons slightly. I am not sure of the size, but with monthly 2025 values between 317.7 and 324.8 it is unlikely to exceed about 1%.
- The unadjusted Q1 answer depends on the start year, the sample definition and the inclusion of small or adult sets; it should be read as weak evidence.
- Missing US prices (19-36% of standard sets per year after 2006, 64% in 2006) may not be random.
