# Decision log

Material analytical and practical choices made without asking the user, with the reason and where each is implemented. `plan.md`, `CLAUDE.md`, the raw data and `mistakes.md` were not modified.

| # | Decision | Reason | Alternative / sensitivity | Where |
|---|---|---|---|---|
| 1 | Added `[tool.uv] package = false` to `pyproject.toml` and the dependency `python-pptx` (`uv add`). | `pyproject.toml` named a `README.md` that does not exist, so `uv run` failed while building the package; creating a root README was not allowed. `python-pptx` builds the deck reproducibly with `uv run`. | none | `pyproject.toml`, `uv.lock` |
| 2 | **Primary sample = `category == "Normal"` with a positive US price (6,351 sets).** | The unit of analysis is a LEGO set; README warns that records include books, gear and promotional items. Gear (1,973 priced records: key chains, clothing, video games), Book, Collection (bundles of other sets, double counting), Extended (parts and accessories), Random and Other are not standard building sets. | plan.md wording ("all sets with a valid positive US price") kept as the **plan-literal sample** (8,578 for price; 6,540 for price per piece), reported in `annual_summary_primary.csv`, `period_comparison.csv`, `sensitivity_period_change.csv`, fig01-02. | `01_clean.py` |
| 3 | Missing price or pieces -> excluded from the relevant analysis, never set to zero; `pieces == 0` (10 records, all non-Normal) treated as invalid for price per piece. | README and task instructions. | none needed: no Normal priced set lacks pieces. | `01_clean.py`; checked in `05_verify.py` |
| 4 | Release `year` is the merge key and the year of analysis. | plan.md / README; first US availability date is within one year of `year` for 98% of priced records. | not varied | `01_clean.py` |
| 5 | `setID` is the record key; number-variant collisions are not dropped. | Six pre-2006 records share number-variants but are distinct products (first draft wrongly dropped 3; corrected). No collisions in 2006-2025 (asserted). | `number_variant_collisions_full_file.csv` | `01_clean.py` |
| 6 | Near-duplicates (same name, year, theme, pieces and price under two set numbers; 2 in primary) kept. | They are separate Brickset catalogue entries. | dropped in sensitivity: results unchanged to 0.1 pp. | `01_clean.py`, `03_models.py` |
| 7 | **Medians** are the headline summary; means and geometric means also reported. | Prices and especially prices per piece are strongly right-skewed (1-piece electronics; mean PPP in 2006 = $8.26 vs median $0.20). | means, geometric means, trimmed samples | `02_describe.py`, `03_models.py` |
| 8 | **Endpoints = pooled windows 2006-2008 vs 2023-2025.** | 2006 has only 92 priced Normal sets (36% coverage); single years are noisy and medians sit on price points. | 2006 vs 2025, 2007-09 start, 2011 vs 2025 | `02_describe.py`, `03_models.py` |
| 9 | Percentile bootstrap (2,000 resamples within year/window, seed 20251203) for CIs of medians and median changes. | No distributional assumption. Limitation: degenerate intervals where many sets share one price point. | regression CIs | `02_describe.py` |
| 10 | Log-linear OLS with year dummies; controls: log pieces, theme fixed effects; summary = % change between mean year effects of 2023-25 and 2006-08; linear trend version too. | Log scale suits multiplicative price changes and skew; year dummies avoid imposing a linear path on a non-monotonic series; distinguishes the "typical set" change from changes at constant size/theme as required by plan.md step 5. | 4 nested specifications | `03_models.py` |
| 11 | Standard errors clustered by Brickset theme (114 clusters). | Sets within a theme share pricing policy, so errors are correlated within theme. | not varied | `03_models.py`, `04_additional.py` |
| 12 | **Theme grouping**: themes with fewer than 30 priced primary sets pooled into "Other (small themes)" (73 themes, 741 sets); 41 themes kept. | Avoids imprecise fixed effects / medians for tiny themes. | threshold not varied (I am not sure how much it matters for theme FE; the main year contrasts barely change between models C and D). | `01_clean.py` |
| 13 | Sensitivity grid: plan-literal samples, pieces >= 10, near-duplicates removed, 1% trimming within year, 2007-09 start, single-year endpoints, 2011 trough, unlicensed only, excluding 18+ and 12+ sets. | plan.md: check whether results depend on extreme observations or data-quality choices. | n/a | `03_models.py`, `04_additional.py` |
| 14 | Outliers are not deleted in the main analysis. | Extreme values (electronics, mosaic tile sets, $999 Death Star) are genuine products; robustness is handled with medians, logs and trimming sensitivity. | trimming | `03_models.py` |
| 15 | "Licensed" = Brickset `themeGroup == "Licensed"`. | Uses the source classification rather than a hand-made list. | n/a | `04_additional.py` |
| 16 | Age analysis uses recorded `agerange_min` only; charts from 2009 (coverage 26-51% before); a "minimum age 12+" series used alongside 18+. | Missing age is not "not adult"; 16+ labels were replaced by 18+ in 2020. | excluding 12+ sets as well as 18+ | `04_additional.py` |
| 17 | Minifigure analysis uses recorded counts only. | Missing is not zero; the field contains no zeros, so results describe sets with minifigures. | n/a | `04_additional.py` |
| 18 | Within-theme comparison: 2006-10 vs 2021-25, themes with >= 15 priced sets in both windows. | Five-year windows give enough sets per theme. | not varied | `04_additional.py` |
| 19 | Charts: validated colour-blind-checked palette (dataviz skill reference palette), sample size in every footnote; footnote-free copies in `figures/slide_versions/` for the deck. | Readability. | n/a | `common.py` |
| 20 | Presentation built with python-pptx (7 slides); native charts for slides 3-4; every number fetched from a table and logged in `presentation_numbers.csv`. | Traceability requirement; 7 slides within the 5-7 range (theme slide added for the additional findings). | n/a | `06_presentation.py` |
| 21 | External data used only for **verification** (FRED CPI-U annual and monthly values), not integrated into the analysis. | CLAUDE.md allows internet verification; no external quantitative data added. | n/a | `05_verify.py`, `sources.md` |
| 22 | No model (LLM) calls are made by any script; seeds fixed (`SEED = 20251203`). | CLAUDE.md seed/logging rule; the only random procedures are the bootstrap and the verification sample. | n/a | `common.py` |

---

## Response to the peer review by Codex (2026-12-06)

Codex reviewed this analysis in `mistakes.md`, raising 8 confirmed errors (E1–E8) plus remarks in its "Concerns" section. I re-checked every factual claim against my code, tables and the raw data before responding (checks listed in `analysis_log.md`, Stage 7). **All of Codex's factual statements reproduced.** My disagreements concern interpretation and analytical choices, not facts. No script, table, figure, summary or slide has been changed yet; the "planned change" column records what I intend to do once the user approves.

### Point-by-point response

| Codex point | My independent check | Verdict | Reasoning / planned change |
|---|---|---|---|
| **E1** Headline uses Normal (6,351) instead of the plan population (8,578 / 6,540) | Confirmed: the headline in `analysis_summary.md` and slides 3–4 uses Normal; plan-literal is reported only as a sensitivity. | **Partly accept.** I keep Normal as the population for "a typical LEGO set", but accept that the plan population must be shown with equal prominence. | See "Choices I keep" (K1) for my defence. **Change (revises decision 2):** headline table and slides 3–4 show plan-literal and Normal side by side, with Gear's role stated. |
| **E2** Causal wording ("because sets got bigger"; rise attributed to larger and adult-targeted sets) | Confirmed. The wording is on slide 3 ("Real set prices rose modestly, because sets got bigger") and in `analysis_summary.md` line 28. Age denominators confirmed from the raw data (2006–08 vs 2023–25, median real price): <br>• excluding known 18+: **+3.06%** (465 / 1,083) <br>• known age <18 only: **−13.12%** (168 / 966) <br>• age missing: 297 / 117 listings, median **−31.95%**. <br>My earlier "excluding 18+" sensitivity (+3.1%) kept missing ages in the sample, and I did not disclose that. | **Accept** both the wording and the denominators. | "Because" breaks CLAUDE.md's rule against unsupported causal claims; the design is observational. The size-adjusted contrast is a statistical decomposition, not a mechanism. Missing age is concentrated early, so the adult-set result depends on how missing ages are treated. **Change:** reword to "the rise coincided with / is associated with larger sets"; report both age denominators; call adult targeting and licensing *possible* explanations only. |
| **E3** "Full reproducibility" overstated: no numbered script writes the six Markdown reports, and `07_final_checks.py` exits successfully even when a check fails | Confirmed. The six reports are written by hand. `07_final_checks.py` ends with `print(...)` and has no non-zero exit on failure, whereas `05_verify.py` does stop on failure. | **Accept.** | My stage-6 statement "all generated outputs deleted and rerun" was true for script outputs only, and I did not say so. **Change:** state in `verification.md` and `run_metadata.md` which files are hand-written; make 07 exit with an error if any check fails. |
| **E4** Sample step labelled "Released 2006–2025" | Confirmed: 15,078 have `released == True` and 53 `False`. None of the 53 has a positive US price, so no downstream number changes. | **Accept.** | **Change:** relabel the step "catalogue records assigned to 2006–2025". |
| **E5** "Negative in all 18 sensitivity rows" | Confirmed: 17 of 18 rows have a size-and-theme estimate. The plan-literal total-price row (8,578) has none, because Gear has no piece counts. All 17 are negative. | **Accept.** | **Change:** say "all 17 estimable rows" and name the missing one. |
| **E6** "16+ labels disappear in 2020" | Confirmed: priced Normal sets with minimum age 16 number 8 in 2020 and 2 in 2022. Age 18 first appears in 2020. | **Accept.** | Age-share figures are unaffected; the description of relabelling was too strong. **Change:** "18+ first appears in 2020, with 16+ overlapping to 2022". |
| **E7** Figure 4's baseline is a geometric mean, not the "2006–2008 average" | Confirmed: `year_index` in `03_models.py` divides by the exponential of the mean *log* effect. | **Accept.** | The contrasts are unaffected. **Change:** label it "geometric mean of 2006–2008 = 100". |
| **E8** The ≥15-per-window theme filter has no row-count log entry | Confirmed: `04_additional.py:222` applies it with no entry in `sample_selection_04_additional.csv`. | **Accept.** | It breaks CLAUDE.md's rule to print rows after every filter. **Change:** log the before/after counts. |
| Remark: helper-agent prompt and output were not logged | Confirmed: `run_metadata.md` and `sources.md` summarise the web-fetch helper's report but not its exact prompt and response. | **Accept.** | CLAUDE.md requires the prompt, output and model name of every model call. This also corrects decision 22, which considered only calls made inside scripts. **Change:** record the helper call (prompt, output summary, model) in `run_metadata.md`. I am not sure the full original response can still be recovered verbatim. |
| Remark: slide 7 says "all sets" | Confirmed. | **Accept.** | **Change:** name the population ("Normal sets"). |
| Remark: "same theme" means the *modelled* theme group (41 themes plus a pooled "Other" of 73 small themes) | Confirmed. Codex reports −1.379% a year with grouped themes versus −1.396% with individual themes on the same records. | **Accept the wording point; keep the pooling** (K3). | **Change:** say "same theme group" and report the individual-theme estimate as a sensitivity. |
| Remark: theme clustering and year clustering each miss one source of dependence | Not re-run on my model. In my review of Codex's model, the theme-clustered interval was narrower than the year-clustered one. | **Partly accept.** | See K4. **Change:** add a two-way (theme × year) clustered sensitivity, noting that 20 years is a small number of clusters. |
| Remark: the Decimal price check covered only the Normal sample, and the price-per-piece spot check only 12 records | Confirmed. | **Accept as a limitation.** | **Change:** extend the exact check to all 8,578 / 6,540 plan-literal records, as Codex's verifier does. |

### Common ground (both analysts agree)

1. Every principal number in both analyses reproduces from the raw files, and the two sets of tables reconcile exactly once population and endpoints are matched (Codex's comparison table: +25.3%, +4.4%, +33.8% and +19.0% for real price).
2. **The most durable finding is that median real price per piece fell** (about −35% to −46%). It holds across population, endpoints, trimming and aggregation method (median of ratios, mean of ratios, ratio of aggregates).
3. The rise in the typical real price is real in the point estimates, but sensitive to which products count and which years are the endpoints. The full-sample single-year interval spans zero (−16.5% to +40.9%).
4. After holding piece count and theme fixed, prices fell. Codex reproduced my −25.8% (CI −38.8% to −10.1%); the linear-trend versions are −1.38% and −1.60% a year.
5. Pooled three-year windows are a defensible response to low early coverage and to prices clustering at retail price points. Codex calls this choice defensible.
6. Medians are the right headline summary. Each listing gets equal weight. Genuine extremes are kept, and robustness is handled through medians, logs and trimming rather than deletion.
7. The data are observational listings with no sales weights. Neither analysis can say what buyers paid or what *caused* the change.
8. Codex judged my wider exploration and traceability (editable charts, confidence bands, a register of every number's source) stronger than its own. It reproduced my additional findings: sets with ≥1,000 pieces, licensed share, price points and the within-theme declines.

### Choices I keep, and why (where I disagree with Codex)

**K1. Normal remains the population for "a typical LEGO set". Codex's E1 is only partly correct.**

- **The plan is internally ambiguous.** Line 23 says "all sets with a valid positive US price", but line 17 makes "a LEGO set" the unit of observation. `data/README.md` line 70 warns that records include books, gear and promotional items, and says exclusions must be reported and justified. So excluding non-sets is allowed by the inputs, not a departure from them. I reported and justified the exclusion (decision 2) and published the plan-literal results.
- **Merchandise ("Gear") is not a set.** It is 23% of priced records (key chains, clothing, video games). In my review of Codex I showed that excluding Gear alone moves +25.3% to +4.4% (single years) and +33.8% to +19.0% (windows). Those differences come from the merchandise mix, not from building-set prices.
- **The plan-literal reading answers Q1 and Q2 on different populations.** No Gear record has a positive piece count. Under the plan-literal reading, Q1 (total price) includes Gear while Q2 (price per piece) cannot, so the two answers describe different products. With Normal, both questions use the same 6,351 sets, and every Normal priced set has a valid piece count.
- **What I accept.** Leading with Normal alone, and putting the plan population only in sensitivities, gave too little prominence to the population the plan names first. I will show both side by side. The labels will be "typical set (Normal)" and "typical priced listing (plan-literal)", rather than replacing my primary population.

**K2. Pooled windows remain the headline endpoints.**

- 2006 has 92 priced Normal sets (36% coverage), and medians sit on retail price points such as $19.99 and $39.99. A single-year median can therefore jump between price points on small changes in the sample.
- The bootstrap evidence supports this. The full-sample single-year interval (−16.5% to +40.9%) cannot exclude zero, while the window intervals are tighter.
- Codex itself calls pooling defensible. I will keep single-year results visible as a sensitivity, as they already are.

**K3. Pooling small themes (fewer than 30 priced sets) into one group is kept.**

- Codex's own numbers show the pooling barely matters for the yearly slope: −1.379% grouped versus −1.396% individual on the same records.
- Its point that "same theme" should read "same theme group" is a wording issue, not evidence against the method.
- Pooling avoids near-singleton fixed effects that are estimated almost entirely from one or two sets. The trade-off is acknowledged in decision 12, and the planned individual-theme sensitivity will make it visible.

**K4. Clustering by theme remains the primary standard error.**

- **Why theme.** Codex is right that neither one-way choice covers both kinds of dependence. Theme clustering gives 114 clusters, while year clustering gives only 20, below the roughly 30–50 clusters usually recommended for reliable cluster-robust inference. Pricing decisions are also plausibly made at the theme level. So theme clustering is the better *one-way* default.
- **What I add.** A two-way theme × year sensitivity will be added rather than switching the primary.
- **Uncertainty.** I am not sure how much two-way clustering will widen the intervals, given the small number of years.

**K5. Year indicators, rather than one linear trend, remain the main specification.**

- The real median path is not monotonic. It drops to a trough in 2010–2011 and then rises.
- Codex's review itself says my year indicators "convey the irregular path better than Codex's single slope". The linear-trend version stays as a secondary summary.

### Revisions to the decisions above

| Decision | Status after review |
|---|---|
| 2 (population) | Kept for "typical set", but **plan-literal results to be promoted to co-headline** (E1). |
| 9 (bootstrap) | Kept. Add a note that the intervals reflect resampling variability *conditional on the listed records*. They do not account for missing prices that may not be missing at random. |
| 11 (clustering) | Kept as primary; **two-way sensitivity to be added**. |
| 12 (theme pooling) | Kept; **individual-theme sensitivity to be added**; wording "theme group". |
| 13 (sensitivity grid) | Report "17 estimable rows". |
| 16 (age) | **Revised:** report the known-age denominators (known <18: −13.1%; excluding known 18+: +3.1%; 297 / 117 missing). Describe the age labels as overlapping, not as a clean relabelling. |
| 22 (model calls) | **Revised:** the web-fetch helper call counts as a model call and must be logged. |
| New | Remove causal wording from slide 3, the summary (line 28) and slide 7. |
| New | Make `07_final_checks.py` fail with a non-zero exit when any check fails. List hand-written reports separately from script outputs. |
| New | Relabel sample step 1, Figure 4's baseline and slide 7's population, and log the ≥15-per-window theme filter. |
