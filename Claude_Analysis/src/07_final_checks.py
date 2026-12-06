"""07 - Final checks: presentation numbers match the result tables, and every required
deliverable exists and opens.

Outputs: results/tables/final_checks.csv
"""
import re

import matplotlib.image as mpimg
import numpy as np
import pandas as pd
from pptx import Presentation

from common import DERIVED, FIG, RESULTS, ROOT, TAB

rows: list[dict] = []


def check(name, ok, evidence):
    rows.append(dict(check=name, result="PASS" if ok else "FAIL", evidence=evidence))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {evidence}")


deck = Presentation(RESULTS / "LEGO_analysis.pptx")
slide_text = {}
for i, s in enumerate(deck.slides, 1):
    slide_text[i] = "\n".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame)
alltext = "\n".join(slide_text.values())

# ---------------------------------------------------- 1. traced numbers re-derived
tr = pd.read_csv(RESULTS / "presentation_numbers.csv")
bad_value, bad_shown = [], []
for r in tr[~tr.key.str.startswith("chart_")].itertuples():
    d = pd.read_csv(ROOT / r.table)
    if r.selector != "(all rows)":
        d = d.query(r.selector)
    val = getattr(d[r.column], r.aggregation)() if isinstance(r.aggregation, str) and r.aggregation \
        else d[r.column].iloc[0]
    if r.format.format(val) != str(r.displayed):
        bad_value.append(r.key)
    shown = str(r.displayed)
    variants = {shown, shown.replace("-", "−"), shown.lstrip("-")}
    if not any(v in slide_text[int(r.slide)] for v in variants):
        bad_shown.append(r.key)
n_tr = (~tr.key.str.startswith("chart_")).sum()
check("Traced numbers re-derived from result tables", not bad_value,
      f"{n_tr} values re-read; mismatches: {bad_value or 'none'}")
check("Traced numbers appear on their slide", not bad_shown,
      f"missing: {bad_shown or 'none'}")

# ---------------------------------------------------- 2. native chart data
ann = pd.read_csv(TAB / "annual_summary_primary.csv")
charts = [sh.chart for s in deck.slides for sh in s.shapes if sh.has_chart]
ok = len(charts) == 2
exp = [[ann.median_real_price_2025, ann.median_nominal_price], [ann.median_real_ppp_2025]]
for ch, e in zip(charts, exp):
    cats = [int(c) for c in ch.plots[0].categories]
    ok &= cats == ann.year.tolist()
    for ser, col in zip(ch.plots[0].series, e):
        ok &= np.allclose(list(ser.values), col.to_numpy())
check("Chart series equal annual_summary_primary.csv", ok,
      f"{len(charts)} native charts, 20 categories each (2006-2025)")

# ---------------------------------------------------- 3. untraced numbers on slides
traced = set()
for v in tr.displayed.astype(str):
    traced |= {v, v.replace("-", "−"), v.lstrip("-")}
traced_tokens = set()
for v in traced:
    traced_tokens |= set(re.findall(r"\d[\d,.]*", v))
clean = re.sub(r"[\w*]+\.(csv|py|md|pptx)", " ", alltext)           # file names
clean = re.sub(r"\b(19[7-9]\d|20[0-2]\d)\b", " ", clean)              # calendar years
clean = re.sub(r"(?<=-)\d{2}\b", " ", clean)                          # 2006-08 style
clean = re.sub(r"\b(12|16|18)\+", " ", clean)                         # age labels
clean = re.sub(r"CPI-U|CPI2025|Q[123]|SHA-256|> 0|>= 10|1-piece|16 largest|95% CI|"
               r"never set to 0|fig\d\d", " ", clean)                  # labels, not results
untraced = [t for t in re.findall(r"\d[\d,.]*", clean) if t.rstrip(".,") not in traced_tokens
            and t.rstrip(".,") not in {"1", "2", "3", "11"}]
check("No untraced numbers on slides", not untraced,
      f"unexplained numeric tokens: {untraced or 'none'} (excluded: years, file and figure names, "
      "age labels, question numbers 1-3, '95% CI', '> 0', '>= 10 pieces')")

# ---------------------------------------------------- 4. deliverables exist and open
check("Presentation opens and has 5-7 slides", 5 <= len(deck.slides) <= 7,
      f"{len(deck.slides)} slides read with python-pptx")
req_md = ["analysis_summary.md", "analysis_log.md", "decision_log.md", "verification.md",
          "sources.md", "run_metadata.md"]
miss = [f for f in req_md if not (RESULTS / f).exists() or (RESULTS / f).stat().st_size < 200]
check("Required markdown reports exist and are non-trivial", not miss, f"missing: {miss or 'none'}")
pngs = sorted(FIG.glob("fig*.png"))
okimg = all(mpimg.imread(p).shape[0] > 100 for p in pngs)
check("All figures open", okimg and len(pngs) >= 9, f"{len(pngs)} PNG figures read")
csvs = sorted(TAB.glob("*.csv")) + sorted(DERIVED.glob("*.csv"))
okcsv = all(len(pd.read_csv(p)) > 0 for p in csvs)
check("All result and derived CSVs open and are non-empty", okcsv, f"{len(csvs)} CSV files read")
scripts = sorted((ROOT / "src").glob("0*.py"))
check("Numbered scripts present in run order",
      [p.name[:2] for p in scripts] == [f"{i:02d}" for i in range(1, len(scripts) + 1)],
      ", ".join(p.name for p in scripts))

out = pd.DataFrame(rows)
out.to_csv(TAB / "final_checks.csv", index=False)
print(f"{(out.result == 'PASS').sum()} of {len(out)} final checks passed")
