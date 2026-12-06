# Run metadata

## Agent and date

- **Model**: Claude Opus 5.5 (model ID `claude-opus-5-5`), running in Claude Code (Claude desktop app, Code tab), via the Claude Agent SDK.
- **Date of run**: 2026-12-03.
- **Helper agent**: one `web-fetch` sub-agent (same session) fetched the FRED/BLS CPI pages for verification (see `sources.md`).
- **LLM calls inside the analysis code**: none. No script calls a model, so no prompts/outputs needed logging under the CLAUDE.md rule.
- **Random seeds**: `SEED = 20251203` (`src/common.py`), used for all bootstrap resampling (`02_describe.py`) and for the verification sample (`05_verify.py`).

## Software environment

| Component | Version |
|---|---|
| OS | Windows 11 Pro (10.0.26300) |
| Python | 3.14.7 (`.python-version`: 3.14) |
| uv | 0.13.7 |
| pandas | 3.1.1 |
| numpy | 2.5.4 |
| statsmodels | 0.15.0 |
| scipy | 1.18.1 |
| matplotlib | 3.11.2 |
| python-pptx | 1.0.2 |
| Microsoft PowerPoint | 16.0 (used only to render slides for visual QA and to confirm the deck opens) |

Exact package versions are locked in `uv.lock`.

## Execution instructions

From the project root (PowerShell):

```powershell
uv sync
```

```powershell
foreach ($s in Get-ChildItem src\0*.py | Sort-Object Name) { uv run python $s.FullName; if ($LASTEXITCODE -ne 0) { break } }
```

Run order and role:

| Script | Role |
|---|---|
| `src/01_clean.py` | Filters, CPI merge, real prices, samples, data-quality tables -> `data/derived/` |
| `src/02_describe.py` | Annual tables, period comparisons, fig01-03 |
| `src/03_models.py` | Log regressions, adjusted indices, sensitivity grid, fig04 |
| `src/04_additional.py` | Additional trends, fig05-09 |
| `src/05_verify.py` | Independent verification (stdlib only); stops with an error if any check fails |
| `src/06_presentation.py` | `results/LEGO_analysis.pptx` + `presentation_numbers.csv` |
| `src/07_final_checks.py` | Deck numbers vs tables; deliverables exist and open |

`src/common.py` holds shared paths, constants and plotting style; it is imported, not run. The full pipeline runs in about one minute.

## Initial prompt (verbatim)

> Complete the LEGO price analysis contained in this project folder.
> First, read and follow the project-root instruction file (`AGENTS.md` or `CLAUDE.md`, whichever is present), `plan.md`, and `data/README.md`. Inspect the raw files before deciding on the detailed analytical approach.
> Use only the current conversation, files inside this project folder and internet sources accessed during this run. Do not use information from previous conversations. Work only inside this project folder.
>
> Research objective
> Investigate the following questions:
> 1. Did the launch prices of LEGO sets in the United States increase between 2006 and 2025 after adjusting for US inflation?
> 2. Did inflation-adjusted price per piece increase over the same period?
> 3. What other interesting and defensible trends can be discovered in the supplied data?
>
> For price per piece, use the number of LEGO pieces recorded in `pieces`, not a count of traditional bricks.
> Independently select additional analyses that you believe are interesting and supported by the data. Possible areas include changes in set size, theme composition, minifigure counts and differences in prices or price per piece across themes and years. These are examples, not mandatory analyses. Do not limit the exploration to them.
>
> Analytical expectations
> * Follow the definitions, scope and inflation adjustment established in `plan.md`.
> * Use `US_retailPrice` and the supplied annual US CPI data.
> * Express inflation-adjusted prices in 2025 US dollars.
> * Analyse total price using valid positive US prices.
> * Calculate price per piece only when both price and piece count are valid and strictly positive.
> * Inspect missing values, duplicates, yearly coverage and extreme observations before drawing conclusions.
> * Explain and justify every important choice, including filters, missing-data treatment, outlier treatment, summary statistics, transformations, theme grouping and statistical methods.
> * Distinguish descriptive trends from results that remain after accounting for set size or theme composition.
> * Report the sample size for every principal table, figure and model.
> * Do not treat missing values as zero.
> * Do not make causal claims that the data cannot support.
> * Examine evidence that contradicts the expectations in `plan.md`, not only evidence that supports them.
> * Complete verification checks rather than assuming that code is correct because it runs successfully.
>
> You may use the internet for documentation, methodological guidance and verification under the rules in the instruction file. Record every source used and explain its purpose.
>
> Independence and workflow
> Work independently from beginning to end. Do not ask for routine methodological choices. Ask only if an essential input is missing or the project cannot safely continue.
> Before running the full analysis, inspect the project and decide on an approach. Then complete the analysis autonomously.
> After every major stage, update `results/analysis_log.md` with: work completed; files created; important decisions; important findings; checks performed; limitations or unresolved concerns; remaining work.
>
> Do not modify: anything in `data/raw/`; `plan.md`; the root instruction file; the root `README.md`; `mistakes.md`; any personal reflection document.
>
> Required outputs — Code and data: numbered, executable Python scripts in `src/`, in the order in which they should run; cleaned and merged data in `data/derived/`; code that can reproduce the final outputs from the raw files using `uv run`.
> Results: save all final outputs in `results/`, including data-quality and sample-selection tables; annual price and price-per-piece results; final tables supporting every reported number; clearly labelled charts; results from additional analyses; `analysis_summary.md`; `analysis_log.md`; `decision_log.md`; `verification.md`; `sources.md`; `run_metadata.md`.
> `decision_log.md` must list the material choices you made without asking the user. `verification.md` must describe the checks performed, the evidence examined and whether each check passed. `run_metadata.md` must record the model name and version if available, date, initial prompt, software environment and execution instructions.
>
> PowerPoint presentation: create `results/LEGO_analysis.pptx`, approximately 5–7 slides, covering: 1. Research questions and data; 2. Methodology and sample construction; 3. Inflation-adjusted total-price findings; 4. Inflation-adjusted price-per-piece findings; 5. Additional trends; 6. Limitations, verification and conclusion. Use clear charts and concise explanations. Ensure that text, charts and labels are readable and not clipped. Every number in the presentation must be traceable to a result file and the script that created it.
>
> Final checks — before finishing: 1. Run the complete analysis from the numbered scripts. 2. Confirm that raw files were not changed. 3. Confirm that every expected year from 2006 through 2025 is handled correctly. 4. Verify the CPI merge and inflation formula independently. 5. Verify price-per-piece calculations on a small sample manually or with a separate calculation. 6. Check row counts after every filter and merge. 7. Confirm that presentation numbers match the saved result tables. 8. Check that all required deliverables exist and open correctly. 9. Report any uncertainty or unresolved limitation honestly.
>
> When finished, provide a concise final message listing the deliverables, principal findings, most important analytical decisions and verification outcomes.

(Bullet lists in the "Required outputs" and "Final checks" sections are condensed onto lines; wording unchanged.)
