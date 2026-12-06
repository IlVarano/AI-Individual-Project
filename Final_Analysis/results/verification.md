# Pipeline verification

06_checks.py raises an error on a failed check. Raw digests are also asserted in 01_clean.py against the two independent pre-analysis constants. [Evidence table](verification_checks.csv) and [manual arithmetic examples](independent_examples.csv).

**PASS — CPI years.** Parsed raw year labels independently; 20 years and supplied final-year index.

**PASS — Primary keys.** One joined row per in-scope raw ID.

**PASS — CPI merge and arithmetic.** Every CPI match, eligible price and ratio and every ineligible missing outcome checked against raw Decimal arithmetic for 15,131 records.

**PASS — Annual tables.** Each year and all three populations reconciled for coverage counts, eligible counts and both medians.

**PASS — Endpoint medians.** Independent pooled-window and single-year medians, sample counts and point changes match every headline row.

**PASS — Adjusted model point estimates.** Within-theme least squares independently recovers both main year contrasts and both linear slopes.

**PASS — Filter logs.** Four row-accounting tables reconcile allowable counts, provide reasons and mark each row as filter, merge or inspection.

**PASS — PowerPoint.** All six slides reopen; text matches the table-driven manifest and both chart images match the PNG results.

**PASS — Results inventory.** All current CSV and chart files open, report links resolve, required authored records exist.

Independent verification by Claude is recorded separately in the verification directory and Communication.md. Visual export and clean-build observations are in analysis_log.md.
