# Mistakes

## Review by Claude (reviewer) of Codex (reviewed analyst)

Reviewer: Claude Opus 5.5 (`claude-opus-5-5`), Claude Code desktop app, 2026-12-06. I am the reviewer, and the reviewed analyst is OpenAI Codex. My own independent analysis of the same project is in `../Claude_Analysis`. I did not assume that it is correct, and Section 4 lists weaknesses that this comparison revealed in it. I changed only this file.

### 0. What I actually checked

**Checks performed:**

- **Inputs.** I read all Codex documents, scripts and result tables.
  - `plan.md` and `data/README.md` are identical to mine.
  - The raw SHA-256 digests are identical to mine (LEGO `df2a94a8…d418`, CPI `c1f02da3…799c`).
- **Reproduction in a temporary folder outside both projects.** I copied `src/` and `data/raw/` and ran `01_clean.py`, `02_analyse.py`, `03_report.py` and `05_verify.py` with Codex's existing `.venv` Python. I installed nothing and ran no `uv sync`.
  - Every output in `results/` was byte-identical to Codex's files, as was `data/derived/sets_with_cpi.csv`.
  - The one exception was `analysis_log.md`, which lacked the "Presentation" paragraph because I did not run step 04.
  - `05_verify.py` exited with code 0.
- **Independent from-raw calculation**, with my own script and pandas/statsmodels in the temporary folder. It recomputed:
  - row counts (15,131 / 8,578 / 6,540);
  - all endpoint and window comparisons for three populations: all priced records, non-Gear and Normal;
  - the three models;
  - coverage percentages.

  All of Codex's reported values were reproduced to the reported precision:
  - total price: +25.27%, +33.79%, +4.38% and +19.00%;
  - price per piece (PPP): −43.91%, −35.83%, −46.02% and −35.33%;
  - models: +2.61%, −1.60% (−2.12, −1.07);
  - coverage: 29.6% in 2006 and 58.5% in 2025.
- **Additional calculations that Codex did not report:**
  - bootstrap intervals for the endpoint medians;
  - aggregate-ratio PPP;
  - Gear share by year;
  - the trend on the full total-price sample;
  - alternative standard errors;
  - a year-dummy version of the theme model;
  - effects of NA parsing.
- **Visual checks.**
  - I inspected `results/total_price.png` and the slide contact sheet `data/derived/slide_previews/contact.png`.
  - I saw no clipping or overlap on any of the 6 slides.
  - The slide numbers match `slide_content.json`, which `05_verify.py` also checks.

**Checks not performed:**

- I did not run `04_presentation.py`. It executes a third-party Node runtime outside the project, and it would overwrite outputs.
- So I did not regenerate the deck. My slide check relies on Codex's own preview PNGs and on `05_verify.py`'s text check.
- I did not open the `.pptx` in PowerPoint.
- I did not run plain `uv sync` or `uv run`, because that would change the environment.
- I did not re-fetch the CPI from FRED or BLS during this review. My statements about 2025 CPI rely on the check recorded in `../Claude_Analysis/results/sources.md` (2026-12-03).

### 1. Confirmed errors

None of Codex's reported numbers is wrong. Every one that I recomputed matched, so none of the errors below changes a computed value. They concern how results are presented and documented, and whether the outputs can be reproduced.

**E1. Moderate. The Q1 conclusion is stated without the uncertainty the plan requires, and its robustness is overstated.**
- **Location:**
  - `results/analysis_summary.md`: the bold opening line ("The median listed product became more expensive in real terms") and the total-price section ("The direction survives these checks").
  - Slide 6 (`results/slide_content.json`, created by `src/03_report.py`): "A typical priced listing cost more by the end of the period."
- **Claim at issue:** the real price of the typical product rose (+25.3%), and the direction is robust.
- **Evidence:**
  - Item 8 of the "Planned analysis" section of `plan.md` requires "Report uncertainty".
  - Codex reports intervals only for the regression slopes. The descriptive endpoint changes that carry the Q1 headline have no interval.
  - The 2006 endpoint rests on 139 priced records, with US price coverage of 29.6%.
- **Independent check** (4,000 bootstrap resamples within each endpoint group; seed 20261206; percentile 95% intervals):

  | Comparison | Change in median real price | 95% interval |
  |---|---|---|
  | All priced, 2006 vs 2025 | +25.3% | −16.5% to +40.9% |
  | Normal, 2006 vs 2025 | +4.4% | −29.6% to +30.5% |
  | All priced, 2006–08 vs 2023–25 | +33.8% | +20.1% to +58.8% |

  For comparison, the PPP decline in the all-category 2006 vs 2025 comparison has an interval of −70.4% to −32.4%, which excludes zero.
- **Outcome:** both single-year intervals include zero. "Direction survives" is true of the point estimates only.
- **Effect on findings:** the direction of the Q1 answer is supported only for the pooled windows. The single-year 25.3% headline, and above all the Normal 4.4% figure, cannot be distinguished from no change.
  - Codex's own size- and theme-adjusted slope is negative (−1.60% a year).
  - Codex's chart shows the real median falling from $31.92 in 2006 to $21.45 in 2011.
  - Together these mean the answer to Q1 depends on the endpoint and on the population.
- **Recommended correction:**
  - Add intervals to the endpoint comparisons.
  - Lead with the pooled-window comparison, or present the single-year and window results together.
  - Qualify the conclusion on slide 6 and in the summary to: "higher at the median, but sensitive to endpoint and category; the single-year change is not distinguishable from zero".

**E2. Minor. `verification.md` misstates the source of the hash check.**
- **Location:** `results/verification.md`, line 5, written by `src/05_verify.py`, lines 34–38.
- **Claim:** "Both SHA-256 digests match the independent pre-analysis fingerprints in raw_hashes.csv."
- **Evidence:**
  - The script compares against two hard-coded constants (line 34) and never reads `raw_hashes.csv`.
  - `raw_hashes.csv` is written by `01_clean.py` from the files as they exist at run time. It is not a pre-analysis record.
- **Check:** I read the code and hashed both raw files. They match both the constants and `raw_hashes.csv`.
- **Effect on findings:** none. The raw files are unchanged and only the description is wrong. The hard-coded constants are actually the stronger check.
- **Recommended correction:** say "hard-coded SHA-256 constants in 05_verify.py".

**E3. Minor. `analysis_log.md` is generated by the scripts rather than kept as a record of each stage.**
- **Location:**
  - `src/01_clean.py:53` overwrites the log with `write_text`.
  - `02_analyse.py:73`, `03_report.py:96`, `04_presentation.py:45` and `05_verify.py:202` append fixed paragraphs.
- **Evidence:**
  - My reproduction regenerated the log word for word, minus the step-04 paragraph.
  - Every rerun therefore overwrites the record of how the work actually went.
  - The paragraphs contain no figures, no specific checks or their results, and no account of problems met. Examples: "Samples for the nested models match" and "Annual coverage varies".
  - The prompt required that after every major stage the log record work completed, files, decisions, findings, checks, limitations and remaining work.
- **Effect on findings:** none on the numbers. The audit trail is weaker than required.
- **Recommended correction:** keep a hand-maintained log with specific findings and checks per stage, and stop scripts from rewriting it.

**E4. Minor. The deck cannot be regenerated with `uv run` from the project alone.**
- **Location:** `src/04_presentation.py`, lines 6–7.
- **Evidence:**
  - The script runs a Node runtime at `C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime…\dependencies\node` and the package `@oai/artifact-tool`.
  - Neither is in the project or in `uv.lock`.
  - The prompt required "code that can reproduce the final outputs from the raw files using `uv run`".
  - Codex discloses this in `run_metadata.md` and offers `LEGO_NODE_RUNTIME` as an override.
- **Check:** code inspection only. I did not execute the script; see Section 0.
- **Effect on findings:** none on the numbers. On a machine without the Codex app, `LEGO_analysis.pptx` cannot be rebuilt.
- **Recommended correction:** build the deck with a Python library pinned in `uv.lock` (for example python-pptx), or document this as a known gap.

### 2. Concerns and defensible differences

**D1. The population includes Gear and other non-set products.**
- **Codex's choice:** Codex keeps all 8,578 priced records ("Keep gear, books and promotional items in the main analysis").
  - This follows `plan.md` line 23 literally ("all sets with a valid positive US price").
  - It is disclosed honestly: Codex says "listed product", not "set".
- **Why it is a concern:** `plan.md` line 17 makes "a LEGO set" the unit of observation.
- **Evidence from my check:**
  - Gear is 1,973 of 8,578 priced records (23.0%): 30.2% of the 2006 endpoint and 24.7% of the 2025 endpoint.
  - No Gear record has a positive piece count. Q1 (total price) and Q2 (PPP) are therefore answered on different populations.
  - Excluding Gear alone turns +25.3% into +4.4% for 2006 vs 2025, and +33.8% into +19.0% for the pooled windows.
  - The excluded records shift the endpoints because of their composition. Their magnitude is not a property of building sets.
- **What would resolve it:** a stated decision on whether Gear is a "set" for this question, with total price reported for both populations side by side.
  - Codex's `comparisons.csv` already contains the Normal figures, including the +19.0% Normal pooled result.
  - The summary contrasts "Normal single-year 4.4%" with "all-category windows 33.8%", which changes two dimensions at once. The Normal window figure (+19.0%) does not appear in the summary or on the slides.

**D2. The unadjusted model slope is estimated on the PPP sample.**
- The figure "+2.61% per year" is estimated on the 6,540 records with pieces, which contain no Gear. It is labelled the "unadjusted log-price model".
- Codex discloses the sample ("on the same 6,540 price-and-piece records"), so that the nested models are comparable.
- **My check:** on the full 8,578-record price sample, the trend is +2.44% (year-clustered 95% CI 1.31% to 3.58%).
- **Assessment:** immaterial, and a defensible choice.

**D3. Model specification and standard errors.**
- **Codex's specification:** a linear year trend, 117 raw themes (5 of them singletons), and standard errors clustered by year (20 clusters).
- **My check:** the same model gives the same point estimate of −1.598% under three error structures:

  | Standard errors | 95% interval for the yearly change |
  |---|---|
  | Clustered by year (Codex) | −2.12% to −1.07% |
  | Clustered by theme | −1.97% to −1.23% |
  | HC1 | −1.86% to −1.33% |

- **Year-dummy version:** replacing the trend with year dummies and keeping size and theme gives 2025 vs 2006 = −22.4%. My own pooled-theme Normal model gave a window contrast of −25.8%.
- **Assessment:** the conclusion "negative at fixed size and theme" is robust. Twenty clusters is a small number, but the alternative error structures give narrower intervals, not wider ones.
- **What would resolve it:** results that hold under alternative theme groupings and year-specific effects. My check covered the year effects but not the theme groupings.

**D4. The 2025 CPI is an 11-month average and this is not disclosed.**
- Codex asserts that CPI 2025 equals 321.943 (`01_clean.py`). Neither the summary nor `verification.md` says that October 2025 was never published.
- My Phase-1 check found that this value is the mean of the 11 published months.
- **Effect:** a common scale factor on all real prices, so percentage changes between years before 2025 are unaffected. The change into 2025 is probably affected by less than about 1%. I am not sure of the exact size.
- **What would resolve it:** compare the value with FRED `CPIAUCNS` monthly data and state the convention used.

**D5. Q3 exploration is narrow.**
- Codex examines only set size and the category sensitivity. It does not look at theme composition, licensed versus unlicensed products, age bands or the distribution of prices across themes.
- Codex gives a reason for not using minifigure counts: absence of a count is ambiguous.
- `plan.md` lists theme composition as an example rather than a requirement, so this is a judgement call.
- **What would resolve it:** a theme-composition decomposition, comparing within-theme change with the shift in theme mix.

**D6. Reproducibility setup.**
- `pyproject.toml` declares `[build-system]` and a `my-analysis` script but has no README and no package. A plain `uv sync` or `uv run` is therefore likely to fail to build the project.
- I had the same failure with the identical template in my own run. I did not test it in Codex's folder.
- Codex's documented `--no-install-project` / `--no-sync` commands avoid the problem.
- **What would resolve it:** run the documented command sequence on a clean clone.

**D7. Housekeeping.**
- The slide previews and `export_inspection.ndjson` sit in `data/derived/`, although `AGENTS.md` reserves that folder for cleaned or merged data.
- `02_analyse.py:7` sets `np.random.seed(42)`, which is unused. This does not conflict with "no random sampling was used", but it is noise.
- No web sources were used to verify the CPI (`sources.md`).

**D8. Mean versus median, and ratio aggregation.**
- Codex's `annual.csv` reports a 2006 mean PPP of $8.75 per piece. This is driven by records with very few pieces, and the mean-of-ratios change is −97.6%. Codex rightly does not interpret it.
- My aggregate-ratio check (sum of real price divided by sum of pieces):

  | Comparison | All records | Normal |
  |---|---|---|
  | 2006 vs 2025 | −49.7% | −47.9% |
  | 2006–08 vs 2023–25 | −37.9% | −35.9% |

- This agrees in direction and size with the median results, so Q2 holds whichever way the ratios are aggregated.

### 3. Overall assessment

**Q1–Q2 and plan compliance.**
- Codex answers both questions with the definitions, scope and inflation formula set out in the plan. The real-price direction (nominal × CPI2025 / CPIyear) is correct.
- Its population is closer to the literal wording of the plan than mine.
- The plan's uncertainty requirement is only partly met (E1).

**Consistency with my analysis.**
- All headline numbers reconcile exactly with my tables:
  - my plan-literal +33.8% and −35.8%, and medians $31.92 → $39.99;
  - my Normal primary +19.0% and −35.3%, which match Codex's Normal-window rows.
- Every difference in headline magnitude traces to two choices: category scope (D1), and single-year versus pooled endpoints (E1).
- Both analyses find the following:
  - the median real price is higher at the end of the period;
  - the median real PPP is lower by roughly 35–45%;
  - the median piece count is higher;
  - at fixed size and theme, prices fall: Codex −1.6% a year; mine −1.38% a year, or −25.8% for the window contrast.

**Supported conclusions:**
- Median real price per recorded piece fell. This is robust to sample, endpoint, trimming, aggregation method and inference.
- Median piece count rose.
- Prices conditional on size and theme fell.
- Codex's statements that no causal claim is made, and its "I am not sure" about prices actually paid, are proportionate.

**Conclusions needing qualification:**
- "The typical listed product became more expensive in real terms" needs to say three things:
  - it holds for pooled windows;
  - the single-year change is not statistically distinguishable from zero;
  - most of its size comes from including Gear.
- "Later sets contained more pieces" describes non-Gear records with pieces, not every listing.

**Conclusions needing correction:** the hash-check wording (E2). There are no numerical corrections.

**Where Codex did better than me:**
- It stays closer to the literal plan population, and describes it accurately as "listed products".
- Its `read_csv(keep_default_na=False, na_values=[""])` is explicit.
- Its model is simpler and its exact-row FWL check of the theme slope is transparent.
- It reports coverage percentages clearly on the slides.
- Its deck is shorter and its slides are cleaner.
- Its pipeline is fully deterministic: 01–03 and 05 reproduced byte for byte.

**Traceability (Q10):**
- Every number on the slides and in the summary is drawn from a named CSV produced by a named script.
- `05_verify.py` checks the deck text against `slide_content.json`.
- The weak points are the generated log (E3) and the external deck toolchain (E4).

**Key checks the student should verify personally:**
1. Decide whether Gear counts as a "LEGO set" for Q1. This one choice moves the headline from about +4–19% to +25–34%.
2. Look at the bootstrap intervals in E1 and decide which endpoint definition is the primary one.
3. Confirm that the 2025 CPI is an 11-month average on FRED, and decide whether to disclose it.
4. Rerun Codex's documented `uv` commands on a clean copy, then try to rebuild the deck without the Codex app.
