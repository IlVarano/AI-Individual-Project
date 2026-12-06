# Final run metadata

Date: 6 December 2026, Europe/Rome. Implementation: OpenAI Codex (GPT-6 family; more specific build ID unavailable). Independent verification: Claude Opus 5.5, as identified in the decision record. The original task prompt is preserved verbatim in [initial_prompt.txt](initial_prompt.txt). The final implementation instruction is recorded in [model_call_log.md](model_call_log.md). The approved specification and all coordination messages remain in the project root.

Environment: Windows, CPython 3.14.7, uv 0.13.7, pandas 3.1.1, NumPy 2.5.4, SciPy 1.18.1, statsmodels 0.15.0, matplotlib 3.11.2, Pillow 13.0.0, python-pptx 1.0.2. The exact transitive dependencies are in uv.lock. PowerPoint desktop was used separately for visual inspection.

## Reproduction from the project root

Use the supplied copies of the raw CSVs and retain the authored records under results/. Create the data/derived/ and results/ directories if starting from a fresh checkout. The first plain uv run creates the project environment. In PowerShell:

~~~powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:MPLCONFIGDIR = Join-Path $PWD '.mpl-cache'
Get-ChildItem src/[0-9][0-9]_*.py | Sort-Object Name | ForEach-Object {
    uv run python $_.FullName
    if ($LASTEXITCODE -ne 0) { throw "Stage failed: $_" }
}
~~~

Stages clean and merge, describe, fit models, characterize composition, render the written report and deck, and check the pipeline. The final clean-build test creates a fresh virtual environment in a disposable copy and reruns the first six scripts. common.py contains shared definitions only. The numeric stages print selection counts and reasons. The delivered run also captured stdout in stage-specific results/*_run.txt files.

Authored inputs include the plan, data dictionary, agent instructions, communication and decision records, initial prompt, sources, metadata and historical logs. The scripts rebuild the cleaned CSV, analysis tables, charts, summary, appendix, deck and pipeline checks. Desktop-rendered presentation previews and Claude's independently owned verification artifacts are separate. No rerun edits authored history. Rounding is for display; the final quantitative tables retain floating-point precision.
