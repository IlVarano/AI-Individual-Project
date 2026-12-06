"""Shared constants and helpers for the numbered LEGO analysis scripts.

This module is imported by the numbered scripts; it is not a run step itself.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DERIVED = ROOT / "data" / "derived"
RESULTS = ROOT / "results"
FIG = RESULTS / "figures"
TAB = RESULTS / "tables"
for p in (DERIVED, RESULTS, FIG, TAB):
    p.mkdir(parents=True, exist_ok=True)

LEGO_RAW = RAW / "legosets_1970_2025_raw.csv"
CPI_RAW = RAW / "US_CPI_Index.csv"

YEAR_MIN, YEAR_MAX = 2006, 2025
BASE_YEAR = 2025
CPI_2025_EXPECTED = 321.943
SEED = 20251203  # fixed seed for every random procedure (bootstrap)
MIN_THEME_N = 30  # themes with fewer priced sets are pooled into "Other (small themes)"

# Validated categorical palette (dataviz skill reference palette, fixed order).
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = (
    "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647")
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 200, "font.size": 11,
    "axes.titlesize": 13, "axes.titleweight": "bold", "axes.labelsize": 11,
    "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "lines.linewidth": 2, "legend.frameon": False, "figure.facecolor": "white",
})


def read_lego() -> pd.DataFrame:
    """Read the raw LEGO file. `number` is an identifier, so it is read as text."""
    return pd.read_csv(LEGO_RAW, dtype={"number": "string"})


def read_cpi() -> pd.DataFrame:
    """Read CPI and extract the calendar year from the `1/1/YYYY` label."""
    cpi = pd.read_csv(CPI_RAW)
    cpi["year"] = pd.to_datetime(cpi["observation_date"], format="%m/%d/%Y").dt.year
    return cpi.rename(columns={"CPIAUCNS": "cpi"})[["year", "cpi"]]


class RowLog:
    """Records row counts before/after every filter, merge or drop, and prints them."""

    def __init__(self, script: str):
        self.script = script
        self.rows: list[dict] = []

    def log(self, step: str, before: int, after: int, reason: str, sample: str = "") -> None:
        rec = dict(script=self.script, sample=sample, step=step, rows_before=before,
                   rows_after=after, rows_removed=before - after, reason=reason)
        self.rows.append(rec)
        print(f"[{self.script}] {step}: {before:,} -> {after:,} rows "
              f"({before - after:,} removed). Reason: {reason}")

    def save(self, path: Path) -> None:
        pd.DataFrame(self.rows).to_csv(path, index=False)


def savefig(fig, name: str, n_note: str | None = None, note_y: float = -0.035) -> Path:
    """Save a figure to results/figures with an optional sample-size footnote."""
    (FIG / "slide_versions").mkdir(exist_ok=True)  # same chart without footnote, for slides
    fig.savefig(FIG / "slide_versions" / name, bbox_inches="tight", facecolor="white")
    if n_note:
        fig.text(0.01, note_y, n_note, fontsize=8.5, color=INK2, ha="left", va="top", wrap=True)
    path = FIG / name
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"saved {path.relative_to(ROOT)}")
    return path
