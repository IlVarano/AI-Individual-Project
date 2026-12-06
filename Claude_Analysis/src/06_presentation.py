"""06 - Build results/LEGO_analysis.pptx from the saved result tables and figures.

Every number shown on a slide is read from a CSV in results/tables through `V()`, which
records the value, its displayed text, source file, selector and producing script in
results/presentation_numbers.csv (checked again by 07_final_checks.py).
"""
import pandas as pd
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_MARKER_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from common import FIG, RESULTS, TAB

PRODUCER = {  # table -> script that writes it
    "sample_selection_01_clean.csv": "01_clean.py", "coverage_by_year.csv": "01_clean.py",
    "priced_records_by_category_year.csv": "01_clean.py", "cpi_table.csv": "01_clean.py",
    "theme_grouping.csv": "01_clean.py",
    "annual_summary_primary.csv": "02_describe.py", "period_comparison.csv": "02_describe.py",
    "model_period_contrast_primary.csv": "03_models.py",
    "sensitivity_period_change.csv": "03_models.py",
    "add_within_theme_change.csv": "04_additional.py",
    "add_excluding_adult_sets.csv": "04_additional.py",
    "add_composition_by_year.csv": "04_additional.py", "add_theme_summary.csv": "04_additional.py",
    "add_licensed_premium.csv": "04_additional.py", "add_size_and_price_tiers_by_year.csv":
        "04_additional.py", "verification_checks.csv": "05_verify.py",
}
_cache: dict[str, pd.DataFrame] = {}
trace: list[dict] = []


def T(name: str) -> pd.DataFrame:
    if name not in _cache:
        _cache[name] = pd.read_csv(TAB / name)
    return _cache[name]


def V(key: str, table: str, query: str, col: str, fmt: str, agg: str | None = None,
      slide: int = 0) -> str:
    """Fetch one value from a result table, format it and log the provenance."""
    d = T(table).query(query) if query else T(table)
    if agg:
        val = getattr(d[col], agg)()
    else:
        assert len(d) == 1, f"{key}: selector matched {len(d)} rows"
        val = d[col].iloc[0]
    txt = fmt.format(val)
    trace.append(dict(key=key, slide=slide, displayed=txt, value=val, table=f"results/tables/{table}",
                      selector=query or "(all rows)", column=col, aggregation=agg or "",
                      format=fmt, script=f"src/{PRODUCER[table]}"))
    return txt


# ------------------------------------------------------------------ styling
DARK = RGBColor(0x1B, 0x26, 0x33)
INK = RGBColor(0x19, 0x19, 0x19)
INK2 = RGBColor(0x55, 0x5E, 0x68)
TINT = RGBColor(0xEE, 0xF2, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLUE = RGBColor(0x25, 0x7D, 0xE0)
ORANGE = RGBColor(0xF4, 0x72, 0x30)
TEAL = RGBColor(0x00, 0x7A, 0x63)
GOLD = RGBColor(0xF2, 0xA6, 0x00)
FONT = "Calibri"
HEAD = "Cambria"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def bg(slide, color):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = color


def text(slide, x, y, w, h, runs, size=16, color=INK, bold=False, align=PP_ALIGN.LEFT,
         font=FONT, anchor=MSO_ANCHOR.TOP, name=None, space_after=6, bullets=False):
    """runs: str, or list of paragraphs; a paragraph is str or list of (text, opts) tuples."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, Inches(0.04))
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        parts = para if isinstance(para, list) else [(para, {})]
        if bullets:
            parts = [("•  ", {"color": INK2})] + list(parts)
        for t, o in parts:
            r = p.add_run()
            r.text = t
            r.font.name = o.get("font", font)
            r.font.size = Pt(o.get("size", size))
            r.font.bold = o.get("bold", bold)
            r.font.italic = o.get("italic", False)
            r.font.color.rgb = o.get("color", color)
    return tb


def title(slide, t, sub=None, dark=False):
    text(slide, 0.6, 0.35, 12.1, 0.8, t, size=32, bold=True, font=HEAD,
         color=WHITE if dark else INK, name="Title")
    if sub:
        text(slide, 0.6, 1.1, 12.1, 0.45, sub, size=15, color=RGBColor(0xC9, 0xD3, 0xDE)
             if dark else INK2, name="Subtitle")


def card(slide, x, y, w, h, big, label, color=BLUE, fill=TINT, big_size=34, label_size=13):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w),
                               Inches(h))
    s.adjustments[0] = 0.08
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    s.line.fill.background()
    s.shadow.inherit = False
    text(slide, x + 0.2, y + 0.1, w - 0.4, 0.75, big, size=big_size, bold=True, color=color,
         font=HEAD)
    text(slide, x + 0.2, y + 0.85, w - 0.4, h - 0.95, label, size=label_size, color=INK)


def footer(slide, s, dark=False):
    text(slide, 0.6, 7.0, 12.1, 0.35, s, size=10, color=RGBColor(0xA9, 0xB4, 0xC0) if dark else INK2)


def line_chart(slide, x, y, w, h, cats, series, colors, number_format, axis_title,
               legend=True, ymin=0):
    cd = CategoryChartData()
    cd.categories = [str(c) for c in cats]
    for name, vals in series:
        cd.add_series(name, [float(v) for v in vals])
    gf = slide.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(x), Inches(y), Inches(w),
                                Inches(h), cd)
    ch = gf.chart
    ch.font.size = Pt(12)
    ch.font.name = FONT
    ch.font.color.rgb = INK2
    ch.has_title = False
    ch.has_legend = legend
    if legend:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(12)
    va = ch.value_axis
    va.minimum_scale = ymin
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RGBColor(0xE3, 0xE6, 0xEA)
    va.format.line.fill.background()
    va.tick_labels.number_format = number_format
    va.tick_labels.number_format_is_linked = False
    va.has_title = True
    va.axis_title.text_frame.text = axis_title
    va.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
    va.axis_title.text_frame.paragraphs[0].runs[0].font.bold = False
    ca = ch.category_axis
    ca.tick_labels.font.size = Pt(11)
    ca.format.line.color.rgb = RGBColor(0xB0, 0xB6, 0xBD)
    for s, c in zip(ch.plots[0].series, colors):
        s.format.line.color.rgb = c
        s.format.line.width = Pt(2.25)
        s.smooth = False
        s.marker.style = XL_MARKER_STYLE.CIRCLE
        s.marker.size = 6
        s.marker.format.fill.solid()
        s.marker.format.fill.fore_color.rgb = c
        s.marker.format.line.color.rgb = WHITE
    return ch


ann = T("annual_summary_primary.csv")
PER = "sample=='primary' and comparison=='2006-2008 vs 2023-2025'"
n_verif_pass = V("n_verif_pass", "verification_checks.csv", "result=='PASS'", "check", "{}",
                 agg="count", slide=7)

# ================================================================== slide 1
s = prs.slides.add_slide(BLANK)
bg(s, DARK)
text(s, 0.6, 0.55, 12.1, 0.9, "Are LEGO sets getting more expensive?", size=40, bold=True,
     font=HEAD, color=WHITE, name="Title")
text(s, 0.6, 1.4, 12.1, 0.5, "US launch prices adjusted for inflation, 2006-2025 (in 2025 US dollars)",
     size=18, color=RGBColor(0xC9, 0xD3, 0xDE))
qs = [("1", "Did inflation-adjusted US launch prices of LEGO sets increase between 2006 and 2025?"),
      ("2", "Did inflation-adjusted price per piece increase over the same period?"),
      ("3", "What other defensible trends appear: set size, themes, licensing, age targeting?")]
for i, (n, q) in enumerate(qs):
    y = 2.35 + i * 0.95
    c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.6), Inches(y), Inches(0.6), Inches(0.6))
    c.fill.solid()
    c.fill.fore_color.rgb = GOLD
    c.line.fill.background()
    text(s, 0.6, y + 0.06, 0.6, 0.5, n, size=20, bold=True, color=DARK, align=PP_ALIGN.CENTER)
    text(s, 1.4, y + 0.02, 6.2, 0.85, q, size=17, color=WHITE)
text(s, 8.2, 2.3, 4.5, 0.4, "DATA", size=13, bold=True, color=GOLD)
n_raw = V("n_raw", "sample_selection_01_clean.csv", "step=='Drop exact duplicate rows'",
          "rows_before", "{:,}", slide=1)
n_scope = V("n_scope", "sample_selection_01_clean.csv", "step=='Keep years 2006-2025'",
            "rows_after", "{:,}", slide=1)
n_prim = V("n_primary", "sample_selection_01_clean.csv", "step=='Primary: category == Normal'",
           "rows_after", "{:,}", slide=1)
text(s, 8.2, 2.7, 4.5, 2.6, [
    [("Brickset set records (", {}), (n_raw, {"bold": True}), (" rows, 1970-2025); ", {}),
     (n_scope, {"bold": True}), (" released 2006-2025", {})],
    [("Price: ", {"bold": True}), ("US_retailPrice (nominal list price)", {})],
    [("Size: ", {"bold": True}), ("pieces = recorded LEGO elements, not bricks", {})],
    [("Inflation: ", {"bold": True}), ("annual-average CPI-U (BLS via FRED), 2025 = ", {}),
     (V("cpi2025", "cpi_table.csv", "year==2025", "cpi", "{:.3f}", slide=1), {"bold": True})],
    [("Primary sample: ", {"bold": True}), (n_prim, {"bold": True}),
     (" standard sets with a US price", {})],
], size=15, color=WHITE, space_after=9)
footer(s, "Observational data: results describe associations and trends, not causes.", dark=True)
s.notes_slide.notes_text_frame.text = (
    "Sources: results/tables/sample_selection_01_clean.csv and cpi_table.csv (src/01_clean.py). "
    "All numbers traced in results/presentation_numbers.csv.")

# ================================================================== slide 2
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
title(s, "Method and sample construction",
      "Each filter is logged with row counts (results/tables/sample_selection_*.csv)")
n_priced = V("n_priced", "sample_selection_01_clean.csv",
             "step=='Plan-literal price sample: valid positive US price'", "rows_after", "{:,}", slide=2)
cat = T("priced_records_by_category_year.csv").set_index("year").loc["All"]
gear = V("n_gear", "priced_records_by_category_year.csv", "year=='All'", "Gear", "{:,}", slide=2)
excl = V("n_excluded_nonnormal", "sample_selection_01_clean.csv",
         "step=='Primary: category == Normal'", "rows_removed", "{:,}", slide=2)
funnel = [
    (V("n_raw2", "sample_selection_01_clean.csv", "step=='Drop exact duplicate rows'",
       "rows_before", "{:,}", slide=2), "Brickset records, 1970-2025 ("
     + V("n_exact_dups", "sample_selection_01_clean.csv", "step=='Drop exact duplicate rows'",
         "rows_removed", "{:,}", slide=2) + " exact duplicates)", 5.6),
    (V("n_scope2", "sample_selection_01_clean.csv", "step=='Keep years 2006-2025'",
       "rows_after", "{:,}", slide=2), "released 2006-2025; CPI merged by year, all matched", 5.1),
    (n_priced, "with a positive US price (missing prices excluded, never set to 0)", 4.6),
    (V("n_primary2", "sample_selection_01_clean.csv", "step=='Primary: category == Normal'",
       "rows_after", "{:,}", slide=2), "standard 'Normal' building sets: primary sample", 4.1),
]
for i, (n, lab, w) in enumerate(funnel):
    y = 1.85 + i * 1.0
    r = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(y), Inches(w),
                           Inches(0.82))
    r.adjustments[0] = 0.12
    r.fill.solid()
    r.fill.fore_color.rgb = BLUE if i == 3 else TINT
    r.line.fill.background()
    r.shadow.inherit = False
    col = WHITE if i == 3 else INK
    text(s, 0.75, y + 0.1, 1.5, 0.62, n, size=24, bold=True, color=col, font=HEAD,
         anchor=MSO_ANCHOR.MIDDLE)
    text(s, 2.25, y + 0.08, w - 1.75, 0.66, lab, size=13, color=col, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.6, 5.95, 5.6, 0.95, [
    [("Excluded ", {}), (excl, {"bold": True}), (" non-set records (", {}), (gear, {"bold": True}),
     (" Gear: key chains, clothing, video games; plus books, bundles, parts packs). "
      "The plan-literal sample with all priced records is reported as a sensitivity check.", {})]],
    size=12, color=INK2)
text(s, 6.9, 1.85, 5.8, 0.4, "HOW PRICES ARE MEASURED", size=13, bold=True, color=BLUE)
text(s, 6.9, 2.25, 5.85, 4.6, [
    [("Real price", {"bold": True}), (" = nominal US price x CPI", {}),
     ("2025", {"size": 11}), (" / CPI", {}), ("release year", {"size": 11})],
    [("Real price per piece", {"bold": True}), (" = real price / pieces (pieces > 0 only)", {})],
    [("Medians", {"bold": True}), (" as the typical set: prices are right-skewed and a few "
                                    "single-element electronic parts have extreme prices per piece", {})],
    [("Pooled windows", {"bold": True}), (" 2006-08 vs 2023-25; 2006 has only ", {}),
     (V("n2006", "annual_summary_primary.csv", "year==2006", "n_sets", "{:,}", slide=2),
      {"bold": True}), (" priced sets", {})],
    [("Log regressions", {"bold": True}), (" with year effects, log pieces and theme fixed "
                                            "effects; SEs clustered by theme", {})],
    [("Sensitivity checks", {"bold": True}), (": >= 10 pieces, trimming, near-duplicates, "
                                               "start year, unlicensed only", {})],
], size=15, bullets=True, space_after=10)
footer(s, "Sources: sample_selection_01_clean.csv, priced_records_by_category_year.csv "
          "(01_clean.py); annual_summary_primary.csv (02_describe.py)")

# ================================================================== slide 3
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
title(s, "Real set prices rose modestly, because sets got bigger",
      "Median US launch price per set, primary sample")
line_chart(s, 0.5, 1.6, 7.9, 5.3, ann.year,
           [("Median real price (2025 $)", ann.median_real_price_2025),
            ("Median nominal price", ann.median_nominal_price)],
           [BLUE, ORANGE], '"$"#,##0', "US dollars")
trace.append(dict(key="chart_slide3", slide=3, displayed="line chart (20 years)",
                  value="median_real_price_2025; median_nominal_price",
                  table="results/tables/annual_summary_primary.csv", selector="(all rows)",
                  column="median_real_price_2025, median_nominal_price", aggregation="",
                  format="", script="src/02_describe.py"))
p_med = V("price_median_pct", "period_comparison.csv", PER + " and variable=='real_price_2025'",
          "pct_change_median", "{:+.0f}%", slide=3)
p_lo = V("price_median_ci_lo", "period_comparison.csv", PER + " and variable=='real_price_2025'",
         "pct_ci_low", "{:+.1f}%", slide=3)
p_hi = V("price_median_ci_hi", "period_comparison.csv", PER + " and variable=='real_price_2025'",
         "pct_ci_high", "{:+.0f}%", slide=3)
m0 = V("price_median_start", "period_comparison.csv", PER + " and variable=='real_price_2025'",
       "median_start", "${:.2f}", slide=3)
m1 = V("price_median_end", "period_comparison.csv", PER + " and variable=='real_price_2025'",
       "median_end", "${:.2f}", slide=3)
card(s, 8.75, 1.65, 4.0, 1.6, p_med,
     f"median real price, 2006-08 to 2023-25 ({m0} to {m1}); 95% CI {p_lo} to {p_hi}")
D = "outcome=='real_price' and model=='D_size_theme'"
d_pct = V("price_adj_D", "model_period_contrast_primary.csv", D, "pct_change", "{:.0f}%", slide=3)
d_lo = V("price_adj_D_lo", "model_period_contrast_primary.csv", D, "pct_ci_low", "{:.0f}%", slide=3)
d_hi = V("price_adj_D_hi", "model_period_contrast_primary.csv", D, "pct_ci_high", "{:.0f}%", slide=3)
card(s, 8.75, 3.4, 4.0, 1.6, d_pct.replace("-", "−"),
     f"same piece count and theme (regression); 95% CI {d_lo} to {d_hi}".replace("-", "−")
     .replace("2006−08", "2006-08"), color=TEAL)
w_lo = V("within_price_min", "add_within_theme_change.csv", "", "price_pct_change", "{:.0f}%",
         agg="min", slide=3)
w_hi = V("within_price_max", "add_within_theme_change.csv", "", "price_pct_change", "{:.0f}%",
         agg="max", slide=3)
card(s, 8.75, 5.15, 4.0, 1.6, f"{w_lo} to {w_hi}".replace("-", "−"),
     "median real price within City, Star Wars, Technic, Creator, Duplo (2006-10 vs 2021-25)",
     color=TEAL, big_size=30)
n3 = V("n_primary3", "annual_summary_primary.csv", "", "n_sets", "{:,}", agg="sum", slide=3)
nmin = V("n_year_min", "annual_summary_primary.csv", "", "n_sets", "{:,}", agg="min", slide=3)
nmax = V("n_year_max", "annual_summary_primary.csv", "", "n_sets", "{:,}", agg="max", slide=3)
footer(s, f"n = {n3} sets ({nmin}-{nmax} per year). Sources: annual_summary_primary.csv, period_comparison.csv "
          "(02_describe.py); model_period_contrast_primary.csv (03_models.py); add_within_theme_change.csv (04_additional.py)")
s.notes_slide.notes_text_frame.text = (
    "The unadjusted rise is fragile: it depends strongly on the start year (see the single-year rows of "
    "results/tables/sensitivity_period_change.csv) and almost disappears when 18+ sets are excluded "
    "(results/tables/add_excluding_adult_sets.csv).")

# ================================================================== slide 4
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
title(s, "Real price per piece fell by about a third",
      "Median inflation-adjusted price per piece, primary sample")
line_chart(s, 0.5, 1.6, 7.9, 5.3, ann.year,
           [("Median real price per piece (2025 $)", ann.median_real_ppp_2025)],
           [TEAL], '"$"0.00', "2025 US dollars per piece", legend=False)
trace.append(dict(key="chart_slide4", slide=4, displayed="line chart (20 years)",
                  value="median_real_ppp_2025", table="results/tables/annual_summary_primary.csv",
                  selector="(all rows)", column="median_real_ppp_2025", aggregation="", format="",
                  script="src/02_describe.py"))
q = PER + " and variable=='real_ppp_2025'"
card(s, 8.75, 1.65, 4.0, 1.6,
     V("ppp_median_pct", "period_comparison.csv", q, "pct_change_median", "{:.0f}%", slide=4)
     .replace("-", "−"),
     f"median real price per piece, "
     f"{V('ppp_start', 'period_comparison.csv', q, 'median_start', '${:.3f}', slide=4)} to "
     f"{V('ppp_end', 'period_comparison.csv', q, 'median_end', '${:.3f}', slide=4)} "
     f"(2006-08 to 2023-25)", color=TEAL)
qp = PER + " and variable=='pieces'"
card(s, 8.75, 3.4, 4.0, 1.6,
     V("pieces_pct", "period_comparison.csv", qp, "pct_change_median", "{:+.0f}%", slide=4),
     f"median pieces per set ({V('pieces_start', 'period_comparison.csv', qp, 'median_start', '{:.0f}', slide=4)}"
     f" to {V('pieces_end', 'period_comparison.csv', qp, 'median_end', '{:.1f}', slide=4)}): "
     "bigger sets cost less per piece", color=BLUE)
sp = "outcome=='real_ppp'"
smin = V("sens_ppp_min", "sensitivity_period_change.csv", sp, "D_size_theme_pct", "{:.0f}%",
         agg="max", slide=4)
smax = V("sens_ppp_max", "sensitivity_period_change.csv", sp, "D_size_theme_pct", "{:.0f}%",
         agg="min", slide=4)
nsc = V("sens_ppp_n", "sensitivity_period_change.csv", sp, "median_pct_change", "{}",
        agg="count", slide=4)
card(s, 8.75, 5.15, 4.0, 1.6, f"{smax} to {smin}".replace("-", "−"),
     f"still lower at equal size and theme, in all {nsc} sensitivity scenarios",
     color=TEAL, big_size=30)
footer(s, f"n = {n3} sets with price and pieces > 0. Sources: annual_summary_primary.csv, period_comparison.csv "
          "(02_describe.py); sensitivity_period_change.csv (03_models.py)")
s.notes_slide.notes_text_frame.text = (
    "With log pieces controlled, the year effects for price and price per piece are identical by "
    "construction, so the size-adjusted decline on slide 3 answers both questions.")

# ================================================================== slide 5
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
title(s, "Bigger sets, more licensed and more adult-oriented",
      "Additional trends in the primary sample")
s.shapes.add_picture(str(FIG / "slide_versions" / "fig05_set_size_and_price_bands.png"),
                     Inches(0.5), Inches(1.75), width=Inches(7.6))
comp = "add_composition_by_year.csv"
cw, ch_ = 2.15, 1.95
cards5 = [
    (V("lic06", comp, "year==2006", "licensed_share_pct", "{:.0f}%", slide=5) + " → "
     + V("lic25", comp, "year==2025", "licensed_share_pct", "{:.0f}%", slide=5),
     "share of sets from licensed themes, 2006 to 2025", BLUE),
    (V("age09", comp, "year==2009", "age12plus_share_pct", "{:.0f}%", slide=5) + " → "
     + V("age25", comp, "year==2025", "age12plus_share_pct", "{:.0f}%", slide=5),
     "sets with minimum age 12+, 2009 to 2025 (recorded ages)", ORANGE),
    (V("excl18", "add_excluding_adult_sets.csv", "sample=='Primary excluding 18+ sets'",
       "pct_change", "{:+.0f}%", slide=5),
     f"median real price change once 18+ sets are excluded (vs {p_med} overall)", TEAL),
    (V("lic_prem", "add_licensed_premium.csv", "", "licensed_premium_pct", "{:.0f}%", slide=5)
     .replace("-", "−"),
     "licensed price-per-piece premium at equal size and year (not significant)", INK2),
]
for i, (big, lab, col) in enumerate(cards5):
    y = 1.75 + i * 1.2
    r = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.45), Inches(y), Inches(4.35),
                           Inches(1.05))
    r.adjustments[0] = 0.1
    r.fill.solid()
    r.fill.fore_color.rgb = TINT
    r.line.fill.background()
    r.shadow.inherit = False
    text(s, 8.6, y + 0.1, 2.05, 0.85, big, size=22, bold=True, color=col, font=HEAD,
         anchor=MSO_ANCHOR.MIDDLE)
    text(s, 10.7, y + 0.08, 2.0, 0.9, lab, size=12, color=INK, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.6, 5.55, 7.4, 1.2,
     "Median set size more than doubled and the cheapest band (< $20) shrank. Adult-labelled sets "
     "account for most of the aggregate real price rise; the 18+ label only exists from 2020 "
     "(it replaced 16+), so part of that shift is relabelling.", size=14, color=INK2)
footer(s, f"n = {n3} sets; age shares use sets with a recorded minimum age. Sources: add_composition_by_year.csv, "
          "add_excluding_adult_sets.csv, add_licensed_premium.csv, fig05 (04_additional.py)")

# ================================================================== slide 6
s = prs.slides.add_slide(BLANK)
bg(s, WHITE)
title(s, "Price per piece depends heavily on the theme",
      "Median real price per piece and size-adjusted differences vs City")
s.shapes.add_picture(str(FIG / "slide_versions" / "fig06_theme_price_per_piece.png"),
                     Inches(0.5), Inches(1.75), width=Inches(8.55))
th = "add_theme_summary.csv"
card(s, 9.55, 1.65, 3.2, 1.65,
     V("duplo_adj", th, "theme_grp=='Duplo'", "adj_ppp_vs_city_pct", "{:+.0f}%", slide=6),
     "Duplo vs City at equal piece count: large pieces cost more per piece", color=ORANGE,
     label_size=12)
card(s, 9.55, 3.45, 3.2, 1.65,
     V("brickheadz_adj", th, "theme_grp=='BrickHeadz'", "adj_ppp_vs_city_pct", "{:.0f}%", slide=6)
     .replace("-", "−"),
     "BrickHeadz vs City: small-part display models are cheap per piece", color=TEAL,
     label_size=12)
text(s, 9.55, 5.25, 3.2, 1.6,
     "Raw price-per-piece comparisons mostly reflect part size. Piece count is an imperfect "
     "measure of how much LEGO a set contains.", size=12, color=INK2)
footer(s, f"n = {n3} sets; 16 largest themes shown. Source: add_theme_summary.csv, fig06 (04_additional.py)")

# ================================================================== slide 7
s = prs.slides.add_slide(BLANK)
bg(s, DARK)
title(s, "Conclusion, verification and limitations", dark=True)
cols = [
    ("CONCLUSION", GOLD, [
        [("Q1: ", {"bold": True}), (f"the typical real launch price rose {p_med} (2006-08 to 2023-25), "
                                     "a weak, start-year-sensitive increase", {})],
        [("Q2: ", {"bold": True}), ("no; median real price per piece fell by "
                                     + V("ppp_median_pct7", "period_comparison.csv", q,
                                         "pct_change_median", "{:.0f}%", slide=7).lstrip("-"), {})],
        [("At equal size and theme, real prices fell by ", {}), (d_pct.lstrip("-"), {"bold": True}),
         (": the rise reflects bigger and more adult-targeted sets", {})],
        [("The expected rise in real price per piece (plan.md) is not supported", {})],
    ]),
    ("VERIFICATION", RGBColor(0x7F, 0xB8, 0xF5), [
        [(f"{n_verif_pass}", {"bold": True}), (" independent checks passed (05_verify.py)", {})],
        [("Raw files unchanged (SHA-256)", {})],
        [("CPI 2006-2024 match FRED; formula re-derived for all sets", {})],
        [("Price per piece recomputed with exact Decimal arithmetic", {})],
        [("Every slide number traced to a result table (07_final_checks.py)", {})],
    ]),
    ("LIMITATIONS", RGBColor(0xF6, 0xA0, 0x7A), [
        [("Only " + V("coverage2006", "coverage_by_year.csv", "year==2006", "share_normal_priced",
                       "{:.0%}", slide=7) + " of standard sets priced in 2006 ("
          + V("cov_min", "coverage_by_year.csv", "year>2006", "share_normal_priced", "{:.0%}",
              agg="min", slide=7) + "-"
          + V("cov_max", "coverage_by_year.csv", "year>2006", "share_normal_priced", "{:.0%}",
              agg="max", slide=7) + " later); missingness may not be random", {})],
        [("2025 CPI averages the published months only (October 2025 missing)", {})],
        [("CPI-U is general inflation, not toy prices", {})],
        [("List prices, not transaction prices; observational, no causal claims", {})],
    ]),
]
for i, (hd, col, paras) in enumerate(cols):
    x = 0.6 + i * 4.15
    text(s, x, 1.45, 3.85, 0.45, hd, size=15, bold=True, color=col)
    text(s, x, 1.95, 3.85, 4.9, paras, size=15, color=WHITE, bullets=True, space_after=12)
footer(s, "Sources: period_comparison.csv, model_period_contrast_primary.csv, verification_checks.csv, "
          "coverage_by_year.csv; details in results/verification.md", dark=True)

out = RESULTS / "LEGO_analysis.pptx"
prs.save(out)
pd.DataFrame(trace).to_csv(RESULTS / "presentation_numbers.csv", index=False)
print(f"saved {out.name} with {len(prs.slides)} slides; {len(trace)} traced values")
