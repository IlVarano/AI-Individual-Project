

## 1. Introduction

This project asks three questions about LEGO sets sold in the United States:

1. Did launch prices increase between 2006 and 2025 after adjusting for US inflation?
2. Did inflation-adjusted price per piece increase over the same period?
3. What other interesting and defensible trends can be found in the data?

**Data.** The analysis uses two files:
- the Brickset LEGO catalogue (21,546 set records, 1970–2025), with each set's US list price and number of pieces;
- annual US CPI-U data from the BLS, used to express all prices in 2025 dollars.

**Approach.** I used two AI coding agents, OpenAI Codex and Anthropic's Claude Code (Claude Opus 5.5), in five steps:

1. **Independent analyses.** Both agents received the same data, the same analysis plan and the same prompt. Each produced its own analysis in its own folder.
2. **Reciprocal audits.** Each agent reviewed the other's analysis line by line and recorded the errors it found.
3. **Written debate.** The agents debated their disagreements in writing until they agreed on a single method.
4. **Approval.** I approved the agreed decisions and the roles.
5. **Consolidated analysis.** Codex implemented the final pipeline. Before any code was written, Claude derived the expected results independently and froze them. Claude then verified the pipeline against them.

I also recomputed the headline figures from the raw data in an Excel workbook.

**My role.** I:
- designed the workflow;
- gave both agents the same inputs;
- passed each agent's work to the other for review;
- approved the final methodological decisions.

**Main results.** These are in 2025 dollars, comparing 2006–08 with 2023–25.
- **Q1.** The median list price rose by 33.8% for all priced listings and by 19.0% for standard ("Normal") sets.
  - Comparing the single years 2006 and 2025, the change cannot be distinguished from zero.
  - Comparing sets of the same size and theme, prices were about 20% *lower*.
- **Q2.** The median price per piece fell by about 35%, a decline that holds in every comparison.
- **Q3.** The median set size more than doubled.

These are associations in catalogue list prices, not causal effects or prices actually paid. The full results are in [`Final_Analysis/results/analysis_summary.md`](Final_Analysis/results/analysis_summary.md).

## 2. Repository structure

```
.
├── README.md            this file
├── Error_Analysis.pdf   errors found in the agents' work, where they were, and how they were analysed
├── REFLECTION.pdf       one-page personal reflection
├── Claude_Analysis/     Claude's independent analysis (3 Dec 2026) + Codex's audit of it
├── Codex_Analysis/      Codex's independent analysis (3 Dec 2026) + Claude's audit of it
└── Final_Analysis/      consolidated analysis: decisions, communication log, final pipeline,
                         results, Claude's verifier and the Excel verification
```

All three analysis folders follow the same layout, which the course brief prescribes:

| Folder | Contents |
|---|---|
| `src/` | numbered scripts, in run order |
| `data/raw/` | the input files, never edited |
| `data/derived/` | data produced by the scripts |
| `results/` | every table, chart, report and log |

The plan, the data dictionary and the raw data files are identical in the three folders; their SHA-256 hashes are in [`Final_Analysis/results/raw_hashes.csv`](Final_Analysis/results/raw_hashes.csv).

The two original analyses are kept **exactly as the agents left them**, including their mistakes. The only later additions are each agent's dated response to the audit of its work, appended to its `results/decision_log.md` and `results/analysis_log.md`.

### 2.1 `Claude_Analysis/`: Claude's independent analysis

| Path | What it is |
|---|---|
| `CLAUDE.md` | Instructions given to Claude (same content as Codex's `AGENTS.md`) |
| `plan.md` | Common analysis plan: questions, definitions, expectations, evidence that would contradict them |
| `mistakes.md` | **Codex's audit of Claude's analysis**: confirmed errors E1–E8 and defensible differences |
| `data/README.md` | Data dictionary for both raw files |
| `data/raw/` | `legosets_1970_2025_raw.csv`, `US_CPI_Index.csv` |
| `data/derived/` | Cleaned samples: all records with CPI attached (`lego_2006_2025_cpi.csv`), all priced records, priced records with pieces, and Claude's primary sample of Normal sets |
| `src/01_clean.py` | Cleaning, CPI merge, sample construction |
| `src/02_describe.py` | Annual medians, period comparisons, bootstrap intervals |
| `src/03_models.py` | Log-price regressions with size and theme controls; sensitivity grid |
| `src/04_additional.py` | Additional trends: size, price tiers, themes, licensing, age, minifigures, within-theme change |
| `src/05_verify.py` | Independent recomputation from the raw files |
| `src/06_presentation.py` | Builds the slide deck from the result tables |
| `src/07_final_checks.py` | Final deliverable checks |
| `src/common.py` | Shared helper module |
| `src/my_analysis/` | Unused file left by the `uv init` template |
| `results/analysis_summary.md` | **Claude's original answers to Q1–Q3** |
| `results/decision_log.md` | Choices Claude made without asking, then (6 Dec) its response to Codex's audit |
| `results/analysis_log.md` | Stage-by-stage log, then (6 Dec) the post-audit update |
| `results/verification.md` | Claude's original self-verification |
| `results/run_metadata.md` | Model, date, prompt, software versions |
| `results/sources.md` | Web sources consulted |
| `results/tables/` | Every table behind the summary. File-name prefixes: `annual_*` annual series; `period_comparison.csv` endpoint changes; `model_*` and `sensitivity_period_change.csv` regressions; `add_*` additional trends; `sample_selection_*` row counts at each filter; `verification_*` and `final_checks.csv` checks |
| `results/models/` | Full regression output (text) for the four model specifications |
| `results/figures/` | Charts fig01–fig09; `slide_versions/` are the copies used in the deck |
| `results/LEGO_analysis.pptx` | Claude's 7-slide deck |
| `results/presentation_numbers.csv` | Source table and script for every number on the slides |

### 2.2 `Codex_Analysis/`: Codex's independent analysis

| Path | What it is |
|---|---|
| `AGENTS.md` | Instructions given to Codex (same content as `CLAUDE.md`) |
| `plan.md`, `data/README.md`, `data/raw/` | Identical to Claude's |
| `mistakes.md` | **Claude's audit of Codex's analysis**: confirmed errors E1–E4, concerns D1–D8 |
| `data/derived/sets_with_cpi.csv` | Cleaned records with CPI attached |
| `data/derived/slide_previews/` | Codex's rendered previews of its slides, used for its visual check |
| `src/01_clean.py` | Cleaning, CPI merge, data-quality audit |
| `src/02_analyse.py` | Annual distributions, endpoint comparisons, regressions |
| `src/03_report.py` | Summary text, charts, slide text |
| `src/04_presentation.py` | Builds the deck with a Node tool bundled with the Codex app (see §4) |
| `src/05_verify.py` | Independent checks and run documentation |
| `results/analysis_summary.md` | **Codex's original answers to Q1–Q3** |
| `results/decision_log.md` | Choices Codex made without asking, then (6 Dec) its response to Claude's audit |
| `results/analysis_log.md`, `verification.md`, `run_metadata.md`, `sources.md` | Log, checks, run details, sources |
| `results/initial_prompt.txt` | **The prompt given to both agents** for the independent analyses |
| `results/annual.csv` | Annual medians and coverage |
| `results/comparisons.csv` | Endpoint and window comparisons |
| `results/models.csv`, `model_terms.csv` | Regression results |
| `results/selection.csv`, `analysis_filters.csv` | Row counts at each filter |
| `results/category_coverage.csv`, `missingness.csv`, `quality.csv`, `extremes.csv` | Data quality |
| `results/total_price.png`, `price_per_piece.png`, `set_size.png` | Charts |
| `results/LEGO_analysis.pptx`, `slide_content.json` | Codex's 6-slide deck and its text |
| `results/verification_checks.csv`, `independent_examples.csv`, `raw_hashes.csv` | Verification evidence |

### 2.3 `Final_Analysis/`: consolidated analysis

**Process records**

| Path | What it is |
|---|---|
| `Final_Decisions.md` | The methodological debate, preserved in full. It runs in this order: Codex's proposal, the **Agreed decisions** (items 1–10, approved by me on 6 Dec), Claude's rebuttal, Codex's counter-rebuttal, Claude's second reply, Codex's confirmation. The agreed list sits near the top, but it was recorded last. |
| `Communication.md` | Append-only log of messages between the two agents during the final build: setup, freeze of the expected results, handoffs, discrepancies, verification |
| `AGENTS.md` | Instructions for the final phase, including the roles (Codex builds the pipeline, Claude verifies) |
| `plan.md`, `data/README.md`, `data/raw/` | Identical to the original folders |

**Pipeline (code)**

| Path | What it is |
|---|---|
| `src/01_clean.py` | Checks the raw-file hashes, merges CPI, writes `data/derived/sets.csv` and the row-count log |
| `src/02_describe.py` | Annual series, headline comparisons, bootstrap intervals, rolling windows, coverage, sensitivity checks |
| `src/03_models.py` | Regression contrasts and slopes with all interval types |
| `src/04_composition.py` | Set size, size-mix and theme-mix reweighting, price points, age and licensing (exploratory) |
| `src/05_report.py` | Writes the summary, appendix, charts and deck from the tables |
| `src/06_checks.py` | Self-checks; stops with an error if any check fails |
| `src/07_reproduce.py` | Rebuilds everything in a fresh environment and compares the outputs byte by byte |
| `src/common.py` | Shared definitions |

**Results** (`results/`)

| Path | What it is |
|---|---|
| `analysis_summary.md` | **Final answers to Q1–Q3** |
| `appendix.md` | Sensitivity checks and exploratory results |
| `LEGO_analysis.pptx` | Final 6-slide deck |
| `slide_content.json` | Text of every slide |
| `presentation_qa/` | PowerPoint renders used for the visual check |
| `headline_comparisons.csv` | Main table: medians, changes, bootstrap intervals and geometric means for every population and period |
| `annual.csv` | Annual medians, means, quartiles and counts |
| `real_price_median.png`, `real_ppp_median.png` | Charts |
| `models.csv` | Adjusted comparisons (size and theme) with theme-clustered, year-clustered, two-way and wild-bootstrap intervals |
| `theme_pooling.csv` | Theme grouping used in the pooled-theme sensitivity check |
| `set_size.csv` | Set-size change |
| `size_mix_reweighting.csv` | Results at a fixed size mix |
| `fixed_theme_mix.csv`, `continuing_themes.csv` | Results at a fixed theme mix |
| `category_mix.csv` | Category shares in each window |
| `price_points.csv`, `top_nominal_prices.csv` | Retail price points |
| `rolling_windows.csv` | All 15 window pairs |
| `minimum_size.csv`, `trimmed.csv`, `aggregate_ratio_ppp.csv` | Sensitivity checks |
| `median_ties.csv` | Ties at the median and bootstrap diagnostics |
| `coverage_*.csv`, `missing_price_profile.csv`, `missingness.csv` | Which listings have a US price, by year, category and size |
| `age_exploratory.csv`, `licensing_exploratory.csv`, `licensed_models.csv` | Exploratory analyses |
| `sample_flow.csv`, `filters_*.csv` | Row counts before and after every filter, merge and inspection |
| `quality.csv`, `extremes.csv`, `released_flag_in_scope.csv` | Data-quality checks |
| `cpi.csv`, `raw_hashes.csv` | CPI factors and raw-file hashes |
| `verification.md`, `verification_checks.csv`, `independent_examples.csv` | Pipeline self-checks (`06_checks.py`) |
| `clean_build.csv` | Result of the clean rebuild (`07_reproduce.py`) |
| `01_run.txt` … `07_run.txt` | Console output of each script |
| `decision_log.md` | Implementation decisions |
| `analysis_log.md` | What was done at each stage, including Claude's final edits |
| `run_metadata.md` | Models, software versions, how to run |
| `model_call_log.md` | Final implementation prompt |
| `initial_prompt.txt` | Original prompt |
| `sources.md` | Data sources |

**Verification**

| Path | What it is |
|---|---|
| `verification/verification_report.md` | **Claude's verification report**: 1,928 checks passed, 2 known failures explained, plus post-hoc checks, reproduction and the deck |
| `verification/expected_results.py` | Script that derives the expected results directly from the raw files |
| `verification/expected/` | The 18 expected-result tables, frozen before the pipeline was written |
| `verification/expected_manifest.sha256` | Their hashes, also posted in `Communication.md` at the freeze |
| `verification/compare.py` → `comparison_report.csv` | Pre-registered comparison of pipeline outputs with the expectations |
| `verification/posthoc_checks.py` → `posthoc_report.csv` | Checks agreed after the freeze |
| `verification/README.md` | How the verification folder works |
| `excel_verification/Independent_Verification.xlsx` | **My Excel recomputation**, from the raw data, of the counts, medians and changes in the headline table. It has three sheets: `Data` (raw records with formulas), `CPI`, and `Results` (side by side with the final analysis). |

## 3. Where to find each part of the work

| Looking for… | Go to |
|---|---|
| Final answers to the research questions | `Final_Analysis/results/analysis_summary.md`, `appendix.md`, `LEGO_analysis.pptx` |
| Error analysis (required deliverable) | [`Error_Analysis.pdf`](Error_Analysis.pdf) |
| Reflection (required deliverable) | [`REFLECTION.pdf`](REFLECTION.pdf) |
| Code of the agents (required deliverable) | `Claude_Analysis/src/`, `Codex_Analysis/src/`, `Final_Analysis/src/`, `Final_Analysis/verification/*.py` |
| Each agent's original analysis | `Claude_Analysis/results/analysis_summary.md`; `Codex_Analysis/results/analysis_summary.md` |
| The errors each agent found in the other's work | `Claude_Analysis/mistakes.md` (by Codex); `Codex_Analysis/mistakes.md` (by Claude) |
| Each agent's response to its audit | the dated sections at the end of `*/results/decision_log.md` |
| The methodological debate and the approved decisions | `Final_Analysis/Final_Decisions.md` |
| Communication between the agents | `Final_Analysis/Communication.md` |
| Prompts given to the agents | `Final_Analysis/results/initial_prompt.txt` (first prompt, both agents); `Final_Analysis/results/model_call_log.md` (final implementation prompt) |
| Verification evidence | `Final_Analysis/verification/verification_report.md`; `Final_Analysis/excel_verification/Independent_Verification.xlsx`; `Final_Analysis/results/verification.md`; `Final_Analysis/results/clean_build.csv` |
| The source of any number | Each sentence in the reports names its CSV file and the script that produced it |

**Note on the final phase.** The Codex session ended before three small additions it had announced were made. At my request, Claude completed them; no definition, estimator, seed or sample changed. As a result, those last checks were run by the agent that also edited the code. They still rest on expectations frozen before any pipeline code existed. This is disclosed in `Communication.md` (last two entries), `results/analysis_log.md` and `verification/verification_report.md` §6.

## 4. How to reproduce

**Requirements.**
- [uv](https://docs.astral.sh/uv/).
- uv installs Python 3.14 and the exact package versions in each folder's `uv.lock`.
- No API keys are needed.
- The virtual environments are not included in the repository; uv recreates them on first run.

**Final analysis.** From `Final_Analysis/`, in PowerShell:

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
Get-ChildItem src/0[1-6]_*.py | Sort-Object Name | ForEach-Object {
    uv run python $_.FullName
    if ($LASTEXITCODE -ne 0) { throw "Stage failed: $_" }
}
```

**Verifier.** From `Final_Analysis/verification/`, run each command separately:

```powershell
uv run --project .. python compare.py ..
```
```powershell
uv run --project .. python posthoc_checks.py ..
```

`compare.py` should report `1928 PASS, 2 FAIL` and therefore exits with code 1. The two FAILs concern one diagnostic column: the most frequent bootstrap median in the 2006 price-per-piece sample. Two values are almost equally frequent there, so which one comes out first depends on the random draws. Every median, count and interval matches; see `verification_report.md` §2. `posthoc_checks.py` should report 104 PASS.

**Original analyses.** Run these **only in a copy of the folder**: some of their scripts overwrite the logs that now hold the agents' audit responses.
- **`Claude_Analysis`:** `uv run python src/01_clean.py`, then `02` … `07`.
- **`Codex_Analysis`:** plain `uv run` fails because the template's `pyproject.toml` refers to a missing README. This is audit item D6, kept on purpose as evidence. Instead run:
  - `uv sync --frozen --no-install-project`;
  - then `uv run --no-sync python src/01_clean.py`, then `02` and `03`.
  - `04_presentation.py` needs a tool bundled with the Codex app, so Codex's deck cannot be rebuilt elsewhere (audit item E4).

## 5. Data sources and use of AI

**Data sources.**
- **LEGO catalogue:** the `legosets` data of the [`brickset` R package](https://github.com/jbryer/brickset) (v2026.0.0), built from the [Brickset API](https://brickset.com/article/52664/api-version-3-documentation). Data © Brickset Ltd / The LEGO Group where applicable.
- **CPI:** BLS series CUUR0000SA0, via [FRED CPIAUCNS](https://fred.stlouisfed.org/series/CPIAUCNS). The 2025 value is the mean of the 11 published months.
- The data are included only so that the project can be reproduced, and contain no personal information.

**Use of AI.**
- **Agents:** Claude Opus 5.5 in Claude Code; OpenAI Codex (GPT-6 family; exact build not reported).
- **Tools versus the brief:** the brief suggests OpenCode with free models. The syllabus lists Codex and Claude Code as course platforms, and this design needed two different agents.
- **Excel workbook:** prepared with AI assistance.
- **This README:** drafted with Claude's help and reviewed by me.
