# Final analysis log

## Project setup · 6 December 2026

Codex created the final analysis workspace, copied the approved plan and raw input files, and included the original data dictionary. Each raw SHA-256 matched the source copy and the independent constants in the first Claude message in Communication.md. The plan was also compared by hash. No analysis code was written during setup.

A fresh virtual environment was created using plain uv run with the final pyproject.toml. python-pptx 1.0.2 created a presentation containing a single blank slide, serialized it in memory and reopened it. The reopened slide contained zero shapes. uv lock --check passed. The pinned project dependencies and transitive lock are in pyproject.toml and uv.lock.

Claude owns the independent expectations and verification. Codex will begin implementation only after the freeze handoff. The hand-written decision history and communication log are outside the pipeline writers.

## Implementation after the freeze handoff

The handoff in Communication.md authorized implementation. Codex used the agreed definitions and the eight clarified defaults. No frozen expected files or verifier code were read. 01_clean.py produced the full in-scope derived CSV, CPI factors, coverage flags, raw hash inventory and data-quality tables. The release-year filter and validated many-to-one CPI join retain 15,131 records; 8,578 have positive US price and 6,540 also have positive pieces (sample_flow.csv). The raw hashes matched the independent constants.

02_describe.py produced the annual, headline, rolling-window, tie, ratio, coverage and restricted-sample tables. The pooled price changes are +33.8% for all priced products and +19.0% for Normal sets; the two single-year price intervals cross zero. The corresponding pooled per-piece changes are −35.8% and −35.3% (headline_comparisons.csv). Intervals quantify resampling of observed listings. Missing prices remain an important limitation.

03_models.py produced the four nested year-indicator contrasts and linear slopes for both populations, plus pooled-theme sensitivities. The adjusted all-category contrast is −20.5% in the late window, theme-clustered interval −27.1% to −13.3% (models.csv). This is a conditional association. Keep its uncertainty distinct from the year-clustered linear-slope interval.

04_composition.py produced size, continuing-theme, eligibility, price-point, age and licensing results. The fixed-theme-mix comparison excludes entering and departing themes and reports both counts. On priced Normal records, the fixed-mix late median is $42.25, against $49.99 at observed late shares (fixed_theme_mix.csv). The age and licensing analyses are exploratory. A deprecated pandas join argument was replaced without changing the estimator.

05_report.py generated the Markdown report, appendix, two charts, six-slide PowerPoint and slide text manifest from the result tables. The nominal endpoint comparison provides context for the inflation adjustment. Chart legends were repositioned during visual review. 06_checks.py independently checks raw-input calculations and model coefficients, all headline medians and the packaged PowerPoint. 07_reproduce.py tests whether the generated outputs can be rebuilt in a new environment given the raw CSVs, lockfile, scripts and explicitly authored records.

## Completion of open items by Claude (2026-12-06, after the Codex session ended)

The user asked Claude to finish the items left open in Communication.md (Codex 15:44 DISCREPANCY; Claude 15:49 suggestions). No definition, estimator, seed or sample changed.

- 04_composition.py: size_mix_reweighting.csv gains a `period` column and the 2006 vs 2025 rows (12 rows, was 6); set_size.csv gains geomean_early, geomean_late and geomean_change_pct. In 2006 vs 2025, reweighting the late sample to early piece-band shares gives −37.4% for the all-category median real price (observed +4.4%) and −26.9% for Normal sets (size_mix_reweighting.csv).
- 01_clean.py: released_flag_in_scope.csv gains n_with_positive_price (True 8,578; False 0). sample_flow.csv and the three filters_*.csv tables gain a `kind` column: filter, merge or inspection. The inspection rows list records for review and drop nothing.
- 05_report.py: the analysis summary and appendix state the theme-grouping range of the adjusted contrast (−20.5% vs −15.6% all; −19.0% vs −25.8% Normal; every interval excludes zero, models.csv); the appendix gives the Normal rolling-window range (+8.9% to +64.7%, rolling_windows.csv); slide 5 now gives the early continuing-theme median ($45.71) with $49.99 and $42.25 (fixed_theme_mix.csv).
- 06_checks.py: the filter-log check also requires a valid `kind`.
- Rerun of 01–06 with OPENBLAS_NUM_THREADS=1 (the setting 07_reproduce.py uses). A first run without it changed models.csv and licensed_models.csv by at most 2e-12 relative (multithreaded BLAS rounding); the single-threaded rerun restored them byte for byte. Every output other than the edited ones and the run logs is byte-identical to the pre-edit outputs.
- 07_reproduce.py: clean-room rebuild of all 44 outputs passed (clean_build.csv).
- Verification: verification/compare.py now also compares the new fields: 1,928 pass, 2 fail (the known modal-bootstrap-median artefact). Slide 5 rendered in PowerPoint without clipping.
