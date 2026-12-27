"""Plot Business Intelligence book mentions vs. US job postings, 2012-2021 (2012 = 100).

Usage (from the repository root):
    python3 scripts/plot_phase3_bi.py
"""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "phase3_bi_mentions_vs_postings.png"

SURFACE, INK, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e1e0d9"
JOBS_COLOR, BOOKS_COLOR = "#2a78d6", "#eb6834"

df = pd.read_csv(ROOT / "data" / "aligned_ngram_oecd_2012_2021.csv", index_col="Year")
jobs = df["oecd_bi_architect_dev_fig45_vector_idx2012"]
books = df["ngram_business_intelligence_idx2012"]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12})
fig, ax = plt.subplots(figsize=(12, 6.75), facecolor=SURFACE)
fig.subplots_adjust(left=0.065, right=0.80, top=0.80, bottom=0.16)
ax.set_facecolor(SURFACE)

ax.axhline(100, color=MUTED, linewidth=1, linestyle=(0, (4, 4)), zorder=1)
ax.text(2021, 105, "2012 level", color=MUTED, fontsize=11, ha="right", va="bottom")
for series, color, name in [
    (jobs, JOBS_COLOR, "US job postings"),
    (books, BOOKS_COLOR, "Book mentions"),
]:
    ax.plot(series.index, series, color=color, linewidth=2.5, marker="o", markersize=8,
            markeredgecolor=SURFACE, markeredgewidth=2, solid_capstyle="round", zorder=3)
    end = series.loc[2021]
    ax.text(2021.2, end + 5, name, color=INK, fontsize=13, fontweight="bold", va="bottom")
    ax.text(2021.2, end + 1, f"{end:.0f} ({end - 100:+.0f}%)".replace("-", "\u2212"),
            color=MUTED, fontsize=12, va="top")

ax.set_xlim(2011.8, 2021.15)
ax.set_ylim(0, 300)
ax.set_xticks(range(2012, 2022))
ax.set_yticks(range(0, 301, 50))
ax.grid(axis="y", color=GRID, linewidth=1)
ax.set_axisbelow(True)
ax.tick_params(length=0, colors=MUTED, labelsize=12, pad=8)
for side in ax.spines.values():
    side.set_visible(False)

fig.text(0.03, 0.94, "Business Intelligence: fewer book mentions, more job postings",
         color=INK, fontsize=19, fontweight="bold", va="center")
fig.text(0.03, 0.875, "Growth index, 2012 = 100", color=MUTED, fontsize=13, va="center")
fig.text(0.03, 0.045,
         "Job postings are for BI architects / developers, traced from a published chart (approximate). "
         "They are raw counts: all US online postings\nalso grew about 3.2 times in this period. "
         "Sources: Google Books Ngram Viewer; OECD (2022), based on Lightcast data.",
         color=MUTED, fontsize=10.5, va="center", linespacing=1.5)

OUT.parent.mkdir(exist_ok=True)
fig.savefig(OUT, dpi=200, facecolor=SURFACE)
print(f"Saved {OUT.relative_to(ROOT)}")
