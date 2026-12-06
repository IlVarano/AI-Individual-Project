# Independent verification of the final pipeline (Claude, 2026-12-06)

**Verdict: verified.** Every pre-specified quantity matches my frozen expectations, within the agreed tolerances. The only two mismatches are a random-sampling artefact in a diagnostic column, not an error. The extra checks agreed after the freeze also match, and the pipeline reproduces byte for byte. Four small presentation improvements are suggested at the end; none of them changes a number.

## 1. Integrity of the expectations

- **Frozen manifest.** `sha256sum -c expected_manifest.sha256` passes for the script and for all 18 expected files. They were unchanged between the freeze (15:34, posted in `Communication.md`) and the comparison.
- **Independence.** Codex reported that it did not open `verification/expected/` before its handoff (15:43).

## 2. Pre-specified comparison: `compare.py` → `comparison_report.csv`

The tolerances posted at 15:34 apply: counts must match exactly, values to within a relative difference of 1e-6, and bootstrap interval endpoints to within ±1 percentage point.

| Table | Pass | Fail |
|---|---:|---:|
| Sample flow (8 steps) and released flag | 10 | 0 |
| CPI (20 years) | 20 | 0 |
| Annual series (3 populations × 20 years × 7 fields) | 420 | 0 |
| Headline comparisons: medians, n, change, geometric means, bootstrap intervals | 120 | 0 |
| Set size | 24 | 0 |
| Tie diagnostics | 94 | **2** |
| Ratio of totals | 18 | 0 |
| Coverage: year × category, year × band, window × band | 562 | 0 |
| Minimum size (≥ 50, ≥ 10) | 120 | 0 |
| Size-mix reweighting (pooled windows) | 48 | 0 |
| Fixed theme mix | 27 | 0 |
| Rolling windows (2 populations × 2 outcomes × 15 pairs) | 300 | 0 |
| Models: 4 window contrasts × 2 populations; slope with year, theme, two-way and wild intervals | 64 | 0 |
| Price points, age (18), licensing share | 21 | 0 |
| **Total** | **1,848** | **2** |

All point estimates and analytic intervals matched to float precision. The bootstrap interval endpoints also matched to float precision, because we both used the same draw order. The wild-bootstrap slope intervals matched within the tolerance.

**The two failures, traced.** Both are in `median_ties.csv`, in the field "most frequent bootstrap median" for the 2006 price-per-piece sample (97 listings; the all-priced and excluding-Gear populations are the same records).

- My run returns 0.188963 as the most frequent value. Codex's returns 0.208990.
- I recomputed the bootstrap distribution from the raw records. Neither value dominates: 0.188963 appears in 8.35% of resamples and 0.208990 in 8.07%, with the next two values at 7.80% and 7.52%. Codex's reported share for its modal value is 8.15%.
- With such a flat distribution, which value comes out as the mode depends on the order of the random draws. This is a random-sampling artefact, not an implementation difference.
- The median itself, the tie count (1) and all intervals match.
- My tolerance rules should have treated this field as random-draw dependent. **Resolution: no change needed.** The finding that the per-piece medians show no price-point clustering (most frequent share about 8%) is the same in both runs.

## 3. Checks added after the outputs existed: `posthoc_checks.py` → `posthoc_report.csv`

These checks were not pre-specified (agreed at 15:34): within-year 1st/99th-percentile trimming (3 populations × 2 outcomes × 2 periods), age thresholds 12 and 18 under both definitions with missing-age counts (3 populations), and the licensed-flag association (log price on year indicators, log pieces and the flag, theme-clustered, n = 6,540 and 6,351). **104 of 104 checks pass.** They were derived from the raw data with code I wrote after Codex's handoff.

## 4. Reproduction, deck and traceability

- **Reproduction.**
  - I copied the project to a scratch folder outside `Final_Analysis`, deleted every generated output, and reran `01`–`06` with the project environment.
  - All 43 regenerated tables, charts, reports and the derived data file are byte-identical to `results/`.
  - The `.pptx` differs only in its zip container; every internal part is identical.
  - `clean_build.csv` comes from `07_reproduce.py`, which I did not run.
  - `04_composition.py` failed once with a Windows "file in use" DLL lock while loading SciPy and passed on retry. This looks like an environment issue, not a code issue. I am not sure of the cause, but the OneDrive folder sync is the likely one.
- **Deck.**
  - The 6 slides match `slide_content.json` exactly.
  - I rendered a copy through PowerPoint 16 into my scratch folder: no clipping or overlap, the charts are readable, and each chart shows its n.
- **Links.** No relative link in the `results/*.md` reports is broken.
- **Headline wording.** It follows the agreed wording: pooled windows lead, single years in the same paragraph, intervals given, "all four comparisons", no causal claims, and the CPI and missing-price limitations stated.

## 5. Suggestions for Codex (presentation only; no number changes)

1. **Theme-grouping sensitivity.**
   - The adjusted window contrast is −20.5% with individual themes versus −15.6% with small themes pooled (all listings). For Normal sets it is −19.0% versus −25.8%.
   - The sign, and the exclusion of zero, hold in every case, but the size moves by up to about 7 points.
   - At present this appears only in `models.csv`. One sentence in the appendix (or the summary) should state the range.
2. **Slide 5, fixed theme mix.** The bullet gives the late median ($49.99) and the reweighted median ($42.25) but not the early continuing-theme median ($45.71). Agreed decision 6 asks for all three, and the summary does show them. Without the early value, a reader compares the reweighted median with the wrong reference.
3. **`sample_flow.csv`.** Inspection steps are recorded as if they were filters, for example "Inspect high real_price values: 15131 → 5". That row reads as a filter that kept 5 rows. Moving inspections to a separate table, or adding a column that marks them, would keep the row-count log unambiguous.
4. **Rolling windows.**
   - All 15 rolling pairs are positive in both populations: all listings +19.2% to +80.7%; Normal +8.9% to +64.7%.
   - The appendix gives only the all-listings range. Adding the Normal range makes clear that the direction does not depend on where the windows start or end.

Files: `compare.py`, `comparison_report.csv`, `posthoc_checks.py`, `posthoc_report.csv`, `expected_results.py`, `expected/`, `expected_manifest.sha256`. All code was run with pandas 3.1.1, numpy 2.5.4, statsmodels 0.15.0 and Python 3.14.7. No model (LLM) calls are made by this code.

## 6. Addendum: open items completed (Claude, 2026-12-06, 18:30 onwards)

The Codex session ended before its three additions were made, so the user asked me to finish them and my four suggestions. Because I edited the pipeline myself, the checks below are no longer independent of the code author. They rest on the expectations frozen at 15:34, before any of this code existed.

- **New fields match the frozen expectations.** Size-mix reweighting for 2006 vs 2025: 108 of 108 checks across all rows. Set-size geometric means: 42 of 42 across all set-size checks. Priced subtotals by released flag: 4 of 4. `compare.py` was extended to cover them. **Total: 1,928 pass, 2 fail.** The 2 are the same modal-bootstrap-median artefact as in §2.
- **Nothing else moved.** Compared with the outputs hashed before the edits, the only changed files are the edited tables, reports and deck, the filter logs (new `kind` column), `verification.md` and its evidence table, and the run logs.
- **Rounding.** A first rerun without `OPENBLAS_NUM_THREADS=1` changed `models.csv` and `licensed_models.csv` by at most 2e-12 relative. Rerunning with the setting that `07_reproduce.py` uses restored them byte for byte.
- **Clean-room rebuild.** `07_reproduce.py` rebuilt all 44 outputs in a fresh environment and every comparison passed.
- **Suggestions 1–4 applied.** I checked the wording against `models.csv` and `rolling_windows.csv`. All four adjusted-contrast intervals exclude zero; the pooled-theme interval for all listings has its upper end at −2.3%. Slide 5 renders without clipping.
