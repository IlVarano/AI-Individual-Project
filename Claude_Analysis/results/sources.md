# Sources

## Project files (primary inputs)

| File | Purpose |
|---|---|
| `data/raw/legosets_1970_2025_raw.csv` | Brickset set records (via `brickset` R package 2026.0.0); all LEGO variables. Read only. |
| `data/raw/US_CPI_Index.csv` | Annual-average CPI-U (FRED `CPIAUCNS`), 2006-2025; inflation adjustment. Read only. |
| `data/README.md` | Variable definitions, limitations, inflation formula. |
| `plan.md`, `CLAUDE.md` | Scope, definitions and working rules. |

## Internet sources accessed during this run (2026-12-03)

| Source | URL | Purpose | Used how |
|---|---|---|---|
| FRED, CPIAUCNS annual average | https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCNS&fq=Annual&fam=avg&cosd=2006-01-01&coed=2025-12-31 | Independent check of the supplied CPI values | 2006-2024 values hard-coded in `05_verify.py` and compared: all 19 match exactly. 2025 is blank on FRED. |
| FRED, CPIAUCNS monthly | https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCNS | Check how the 2025 value was formed | The 11 published 2025 months (October missing) average 321.943, the supplied value. |
| BLS CPI supplemental files page | https://www.bls.gov/cpi/tables/supplemental-files/home.htm | Check for an official 2025 annual average | States that October 2025 tables are not available because of the 2025 lapse in appropriations. No official 12-month 2025 average found. |
| BLS CPI home and tables index | https://www.bls.gov/cpi/ , https://www.bls.gov/cpi/tables/ | Same | No 2025 annual average found. |
| BLS historical CPI-U file (xlsx) | https://www.bls.gov/cpi/tables/supplemental-files/historical-cpi-u-202512.xlsx | Same | Fetched but not readable (binary); not used. A PDF variant returned HTTP 404. |

No external quantitative data were added to the analysis; the internet was used only to verify the supplied CPI series. The fetch was done by a web-fetch helper agent; its report is summarised here.

## Methodological and software guidance

| Source | Purpose |
|---|---|
| statsmodels documentation (OLS with `cov_type="cluster"`, `t_test` for linear contrasts) | Clustered standard errors and the period contrast; used from prior knowledge of the documented API, no page fetched. |
| python-pptx documentation | Building native charts and slides; prior knowledge, no page fetched. |
| Claude Code `dataviz` and `pptx` skills (bundled with the app) | Chart palette, mark and labelling conventions; slide design and visual QA procedure. |
