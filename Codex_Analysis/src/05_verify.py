"""Independent checks from CSV/Decimal, followed by reproducibility documentation."""
from pathlib import Path
from collections import defaultdict
from decimal import Decimal
from statistics import median
from math import isclose
import csv
import hashlib
import importlib.metadata
import json
import platform
import subprocess
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile
from PIL import Image
import numpy as np
import pandas as pd

R = Path("results")
raw = Path("data/raw")
checks = []


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def passed(name, evidence):
    checks.append(dict(check=name,status="PASS",evidence=evidence))


hashes = {"legosets_1970_2025_raw.csv":"df2a94a8364343f5f8fa51abbfdf4387b214ec1667ceafd93aee9750b0d7d418",
          "US_CPI_Index.csv":"c1f02da33640a6f908a8d26c208ffdc5652c007336c37a9da217acfc4550799c"}
for name,expected in hashes.items():
    assert hashlib.sha256((raw/name).read_bytes()).hexdigest()==expected
passed("Raw integrity","Both SHA-256 digests match the independent pre-analysis fingerprints in raw_hashes.csv.")
sets = read(raw/"legosets_1970_2025_raw.csv")
cpi = {int(r["observation_date"].split("/")[-1]):Decimal(r["CPIAUCNS"]) for r in read(raw/"US_CPI_Index.csv")}
years = list(range(2006,2026))
assert sorted(cpi)==years and cpi[2025]==Decimal("321.943")
data = read(Path("data/derived/sets_with_cpi.csv"))
lookup = {r["setID"]:r for r in data}
groups = defaultdict(lambda:dict(n=0,prices=[],ratios=[],pieces=[],nominal=[]))
scope = [r for r in sets if int(r["year"]) in years]
print(f"Independent scope: {len(sets)} -> {len(scope)} records in release years")
assert len({r["setID"] for r in sets})==len(sets)
assert len(scope)==len(lookup)==len(data) and {r["setID"] for r in scope}==set(lookup)
examples = {}
for r in scope:
    d = lookup[r["setID"]]
    year = int(r["year"])
    g = groups[year]
    g["n"] += 1
    assert int(d["year"])==year and Decimal(d["CPIAUCNS"])==cpi[year]
    price = Decimal(r["US_retailPrice"]) if r["US_retailPrice"] else None
    pieces = Decimal(r["pieces"]) if r["pieces"] else None
    if price is None or price<=0:
        assert d["real_price"]==d["real_ppp"]==""
        continue
    real = price / cpi[year] * cpi[2025]
    assert isclose(float(d["real_price"]),float(real),rel_tol=1e-12)
    g["prices"].append(real)
    g["nominal"].append(price)
    if pieces is None or pieces<=0:
        assert d["real_ppp"]==""
        continue
    ratio = price / pieces * cpi[2025] / cpi[year]
    assert isclose(float(d["real_ppp"]),float(ratio),rel_tol=1e-12)
    g["ratios"].append(ratio)
    g["pieces"].append(pieces)
    if year in (2006,2015,2025) and year not in examples:
        examples[year] = dict(year=year,setID=r["setID"],name=r["name"],price=price,pieces=pieces,
            release_cpi=cpi[year],base_cpi=cpi[2025],independent_real=real,independent_ppp=ratio,
            pipeline_ppp=d["real_ppp"])
pd.DataFrame(examples.values()).sort_values("year").to_csv(R/"independent_examples.csv",index=False)
passed("CPI merge, keys and arithmetic",f"Matched all {len(scope):,} in-scope IDs and release years. Decimal arithmetic from raw inputs reproduced every eligible price and ratio. Ineligible outcomes were empty. See independent_examples.csv.")
annual = pd.read_csv(R/"annual.csv").set_index("year")
assert list(annual.index)==years
for y,g in groups.items():
    row=annual.loc[y]
    assert (row.records,row.n_price,row.n_ppp)==(g["n"],len(g["prices"]),len(g["ratios"]))
    for col,key in [("real_median","prices"),("nominal_median","nominal"),("ppp_median","ratios"),("pieces_median","pieces")]:
        assert isclose(row[col],float(median(g[key])),rel_tol=1e-12)
selection=pd.read_csv(R/"selection.csv")
np_, nq = int(annual.n_price.sum()),int(annual.n_ppp.sum())
assert list(selection.before)==[len(sets),len(scope),len(scope),np_]
assert list(selection.after)==[len(scope),len(scope),np_,nq]
passed("Sample construction and annual medians",f"All {len(years)} annual denominators and four median series match independent raw-data groupings. All main selection counts reconcile.")
frames=pd.DataFrame(data)
for col in ["real_price","real_ppp","pieces","year"]:
    frames[col]=pd.to_numeric(frames[col])
for row in read(R/"comparisons.csv"):
    col=row["outcome"]
    z=frames.loc[frames["real_price" if col=="real_price" else "real_ppp"].notna()]
    print(f"Verify eligible {col}: {len(frames)} -> {len(z)}")
    before=len(z)
    if row["sample"]=="Normal":
        z=z.loc[z.category=="Normal"]
    elif row["sample"]!="all":
        bounds=np.percentile(z[col],[1,99])
        z=z.loc[z[col].between(*bounds)]
    print(f"Verify {row['sample']}: {before} -> {len(z)}")
    width=0 if row["period"]=="single year" else 2
    for side,mask in [("start",z.year<=2006+width),("end",z.year>=2025-width)]:
        vals=z.loc[mask,col]
        print(f"Verify {row['period']} {side}: {len(z)} -> {len(vals)}")
        assert len(vals)==int(row["n_"+side]) and isclose(median(vals),float(row["median_"+side]))
    assert isclose(float(row["change_pct"]),100*(float(row["median_end"])/float(row["median_start"])-1))
passed("Sensitivity selections","Rebuilt every endpoint sample, including Normal products, pooled percentile bounds and three-year windows. Counts, medians and percent changes match comparisons.csv.")
q=frames.loc[frames.real_ppp.notna()].copy()
print(f"Independent model sample with both measures: {len(frames)} -> {len(q)}")
work=pd.DataFrame({"t":q.year-2006,"size":np.log(q.pieces),"price":np.log(q.real_price)})
within=work-work.groupby(q.theme).transform("mean")
coef=np.linalg.lstsq(within[["t","size"]],within.price,rcond=None)[0][0]
models=pd.read_csv(R/"models.csv")
assert (models.n==len(q)).all() and isclose(coef,models.iloc[-1].year_coef,rel_tol=1e-9)
passed("Adjusted trend","Within-theme demeaning and NumPy least squares independently reproduce the adjusted year coefficient in models.csv.")
slides=json.loads((R/"slide_content.json").read_text(encoding="utf8"))
with ZipFile(R/"LEGO_analysis.pptx") as deck:
    assert deck.testzip() is None
    for path in deck.namelist():
        if path.endswith((".xml",".rels")):
            ET.fromstring(deck.read(path))
    media=[deck.read(n) for n in deck.namelist() if n.startswith("ppt/media/")]
    for i,slide in enumerate(slides,1):
        tree=ET.fromstring(deck.read(f"ppt/slides/slide{i}.xml"))
        content=[n.text for n in tree.iter("{http://schemas.openxmlformats.org/drawingml/2006/main}t")]
        assert all(t in content for t in [slide["title"],*slide["blocks"],slide["source"]])
        if slide["chart"]:
            assert (R/(slide["chart"]+".png")).read_bytes() in media
        with Image.open(f"data/derived/slide_previews/slide{i}.png") as im:
            assert im.size==(1280,720)
            im.verify()
passed("Presentation content and export","Parsed all PowerPoint XML, matched every slide title, statement and source to the table-driven manifest, and matched embedded chart bytes to the result PNGs. All six slide previews opened.")

(R/"decision_log.md").write_text("""# Material analysis decisions

- Use the supplied Brickset release year, listed US price and annual CPI-U. Select the plan period before joining. The annual index matches the available timing precision. Retain the supplied base-year value. Use full precision in calculations and round only for display.
- Treat each setID as one catalogue observation. Check duplicate rows, missing or repeated IDs and repeated number–variant pairs before analysis. Keep distinct IDs even if a number–variant pair repeats. Preserve set numbers as text.
- Include all product categories, availability classes and release flags in the primary population as required by the plan. A listed price supplies the launch-price proxy. Compare Brickset's Normal category separately as a narrower product definition.
- Map empty numeric values to missing. Inspect parsing, non-finite and nonpositive values. Require strictly positive finite price for the total, and positive finite pieces as well for a ratio. Preserve ineligible records with blank outcomes in the derived file. Size summaries use the same price-and-piece sample for comparability.
- Give each listing equal weight. Define typical as the annual median to limit influence from costly specialty products. Compute the median of individual per-piece ratios. Report annual means, quartiles and upper deciles for context. No sales volumes or price imputations are available.
- Inspect the five smallest and largest observations for each outcome. Keep valid extremes in the main analysis because, for example, programmable electronics can legitimately be counted as one piece. For sensitivity, restrict each outcome separately to its inclusive pooled first and ninety-ninth percentiles. Ties at bounds remain.
- Compare the first and last annual medians and pool listings within the first and last three years as an endpoint sensitivity. The latter weights listings equally across each window and reduces dependence on a single year's coverage. Treat the results as catalogue descriptions.
- Fit ordinary least squares to log real price on a linear release-year trend, then add log pieces, then additive indicators for each observed theme. Use identical eligible records in all specifications. The logs allow proportional interpretation and reduce leverage from extreme scales. Preserve the source themes to avoid discretionary pooling. The model assumes a common size elasticity and time slope; short-lived themes give little within-theme time evidence.
- Convert coefficients and interval bounds to annual percentage changes with the exponential transformation. Cluster standard errors by release year with small-sample correction and a t reference. Common annual shocks motivate clustering; only twenty year groups and possible cross-year dependence make the intervals approximate. They do not measure missing-data bias.
- Examine set size and category sensitivity as additional trends because the raw catalogue mixes products with very different piece content. Leave minifigure counts unused because absence is ambiguous. Use no external quantitative inputs. Analysis is deterministic; the statistical script also fixes its NumPy seed.
- Use locally rendered charts embedded in the PowerPoint so the deck, source tables and reproducible export stay inside the project. Display total eligible counts on charts and provide annual counts in annual.csv.
""",encoding="utf8")
(R/"sources.md").write_text("""# Sources

**LEGO listings.** The supplied data/raw/legosets_1970_2025_raw.csv provides the set IDs, release years, product classifications, listed US retail prices and piece counts. Provenance is documented in data/README.md: the brickset R package, derived from the Brickset API. [Package repository](https://github.com/jbryer/brickset) · [Brickset API](https://brickset.com/article/52664/api-version-3-documentation).

**Inflation.** The supplied data/raw/US_CPI_Index.csv provides annual-average US CPI-U levels. The data dictionary attributes the series to BLS via FRED and documents the supplied final-year annual average. [FRED series](https://fred.stlouisfed.org/series/CPIAUCNS) · [BLS series](https://data.bls.gov/timeseries/CUUR0000SA0).

The links are upstream provenance from the project documentation. No external data or web reference was retrieved for the analysis. AGENTS.md, plan.md, data/README.md and the current request determined scope and definitions.
""",encoding="utf8")
prompt="Complete the LEGO price analysis contained in this project folder.\n\nFirst, read and follow the project-root instruction file (`AGENTS.md` or `CLAUDE.md`, whichever is present), `plan.md`, and `data/README.md`. Inspect the raw files before deciding on the detailed analytical approach.\n\nUse only the current conversation, files inside this project folder and internet sources accessed during this run. Do not use information from previous conversations. Work only inside this project folder.\n\n## Research objective\n\nInvestigate the following questions:\n\n1. Did the launch prices of LEGO sets in the United States increase between 2006 and 2025 after adjusting for US inflation?\n2. Did inflation-adjusted price per piece increase over the same period?\n3. What other interesting and defensible trends can be discovered in the supplied data?\n\nFor price per piece, use the number of LEGO pieces recorded in `pieces`, not a count of traditional bricks.\n\nIndependently select additional analyses that you believe are interesting and supported by the data. Possible areas include changes in set size, theme composition, minifigure counts and differences in prices or price per piece across themes and years. These are examples, not mandatory analyses. Do not limit the exploration to them.\n\n## Analytical expectations\n\n- Follow the definitions, scope and inflation adjustment established in `plan.md`.\n- Use `US_retailPrice` and the supplied annual US CPI data.\n- Express inflation-adjusted prices in 2025 US dollars.\n- Analyse total price using valid positive US prices.\n- Calculate price per piece only when both price and piece count are valid and strictly positive.\n- Inspect missing values, duplicates, yearly coverage and extreme observations before drawing conclusions.\n- Explain and justify every important choice, including filters, missing-data treatment, outlier treatment, summary statistics, transformations, theme grouping and statistical methods.\n- Distinguish descriptive trends from results that remain after accounting for set size or theme composition.\n- Report the sample size for every principal table, figure and model.\n- Do not treat missing values as zero.\n- Do not make causal claims that the data cannot support.\n- Examine evidence that contradicts the expectations in `plan.md`, not only evidence that supports them.\n- Complete verification checks rather than assuming that code is correct because it runs successfully.\n\nYou may use the internet for documentation, methodological guidance and verification under the rules in the instruction file. Record every source used and explain its purpose.\n\n## Independence and workflow\n\nWork independently from beginning to end. Do not ask for routine methodological choices. Ask only if an essential input is missing or the project cannot safely continue.\n\nBefore running the full analysis, inspect the project and decide on an approach. Then complete the analysis autonomously.\n\nAfter every major stage, update `results/analysis_log.md` with:\n\n- work completed;\n- files created;\n- important decisions;\n- important findings;\n- checks performed;\n- limitations or unresolved concerns;\n- remaining work.\n\nDo not modify:\n\n- anything in `data/raw/`;\n- `plan.md`;\n- the root instruction file;\n- the root `README.md`;\n- `mistakes.md`;\n- any personal reflection document.\n\n## Required outputs\n\nProduce all of the following:\n\n### Code and data\n\n- Numbered, executable Python scripts in `src/`, in the order in which they should run.\n- Cleaned and merged data in `data/derived/`.\n- Code that can reproduce the final outputs from the raw files using `uv run`.\n\n### Results\n\nSave all final outputs in `results/`, including:\n\n- data-quality and sample-selection tables;\n- annual price and price-per-piece results;\n- final tables supporting every reported number;\n- clearly labelled charts;\n- results from additional analyses;\n- `analysis_summary.md`;\n- `analysis_log.md`;\n- `decision_log.md`;\n- `verification.md`;\n- `sources.md`;\n- `run_metadata.md`.\n\n`decision_log.md` must list the material choices you made without asking the user.\n\n`verification.md` must describe the checks performed, the evidence examined and whether each check passed.\n\n`run_metadata.md` must record the model name and version if available, date, initial prompt, software environment and execution instructions.\n\n### PowerPoint presentation\n\nCreate `results/LEGO_analysis.pptx`, approximately 5–7 slides, covering:\n\n1. Research questions and data\n2. Methodology and sample construction\n3. Inflation-adjusted total-price findings\n4. Inflation-adjusted price-per-piece findings\n5. Additional trends\n6. Limitations, verification and conclusion\n\nUse clear charts and concise explanations. Ensure that text, charts and labels are readable and not clipped. Every number in the presentation must be traceable to a result file and the script that created it.\n\n## Final checks\n\nBefore finishing:\n\n1. Run the complete analysis from the numbered scripts.\n2. Confirm that raw files were not changed.\n3. Confirm that every expected year from 2006 through 2025 is handled correctly.\n4. Verify the CPI merge and inflation formula independently.\n5. Verify price-per-piece calculations on a small sample manually or with a separate calculation.\n6. Check row counts after every filter and merge.\n7. Confirm that presentation numbers match the saved result tables.\n8. Check that all required deliverables exist and open correctly.\n9. Report any uncertainty or unresolved limitation honestly.\n\nWhen finished, provide a concise final message listing the deliverables, principal findings, most important analytical decisions and verification outcomes."
(R/"initial_prompt.txt").write_text(prompt+"\n",encoding="utf8")
versions=", ".join(f"{p} {importlib.metadata.version(p)}" for p in ["pandas","numpy","scipy","statsmodels","matplotlib","Pillow"])
uv=subprocess.check_output(["uv","--version"],text=True).strip()
(R/"run_metadata.md").write_text(f"""# Run metadata

Analysis date: 2026-12-03 (Europe/Rome). Assistant: OpenAI Codex, GPT-6 family. A more granular model build identifier is unavailable. Initial user prompt follows below. Project instructions are in AGENTS.md.

Environment: {platform.platform()}, Python {sys.version.split()[0]}, {uv}, {versions}. Presentation rendering uses the Codex bundled Node runtime and @oai/artifact-tool. Its path is configured in 04_presentation.py; LEGO_NODE_RUNTIME can point to an equivalent installation. The existing uv.lock pins the analytical environment.

From the project root in PowerShell:

~~~powershell
$env:UV_CACHE_DIR = "$PWD/.uv-cache"
$env:MPLCONFIGDIR = "$PWD/.mpl-cache"
uv sync --frozen --no-install-project
Get-ChildItem src/[0-9][0-9]_*.py | Sort-Object Name | ForEach-Object {{
    uv run --no-sync python $_.FullName
    if ($LASTEXITCODE -ne 0) {{ throw "Failed at $_" }}
}}
~~~

Model usage: Codex received the request below and produced the numbered scripts, findings in analysis_summary.md and presentation. No LLM/API calls were made by the analytical pipeline. For each statistical model, models.csv and model_terms.csv record the specification (formula), estimator results, sample size and coefficient output from 02_analyse.py. No simulation or random sampling was used.

## Initial prompt

{prompt}
""",encoding="utf8")
required=["annual.csv","analysis_filters.csv","models.csv","model_terms.csv","quality.csv","selection.csv","extremes.csv","comparisons.csv","category_coverage.csv","missingness.csv","raw_hashes.csv","independent_examples.csv","analysis_summary.md","analysis_log.md","decision_log.md","run_metadata.md","sources.md","initial_prompt.txt","slide_content.json","LEGO_analysis.pptx","total_price.png","price_per_piece.png","set_size.png"]
for name in required:
    p=R/name
    assert p.is_file() and p.stat().st_size>0
    if p.suffix==".csv":
        assert read(p)
    elif p.suffix in [".md",".txt"]:
        assert p.read_text(encoding="utf8").strip()
    elif p.suffix==".png":
        with Image.open(p) as im:
            im.verify()
passed("Deliverable inventory","Required result tables, text files, images, slide manifest, derived data and PowerPoint opened. Independent numerical checks are reported above.")
pd.DataFrame(checks).to_csv(R/"verification_checks.csv",index=False)
(R/"verification.md").write_text("# Verification\n\n05_verify.py produced [verification_checks.csv](verification_checks.csv) from the raw inputs and output files. Each check stops execution on failure.\n\n"+"\n\n".join(f"**{c['status']} — {c['check']}.** {c['evidence']}" for c in checks)+"\n\nVisual review used the rendered slide previews. This review covers the export layout; rendering can vary with the installed PowerPoint fonts. Changing price coverage and heterogeneous pieces remain interpretive limitations.\n",encoding="utf8")
with (R/"analysis_log.md").open("a",encoding="utf8") as f:
    f.write("\n## Independent verification and handoff\n\n05_verify.py reconciled raw fingerprints, release years, CPI matches, calculations, annual counts and medians, sensitivity samples, the adjusted slope and the PowerPoint contents. See verification.md for evidence. Wrote decision_log.md, sources.md, run_metadata.md and the verification tables. No analytical work remains. Coverage limits and uncertain representativeness are documented in the summary.\n")


