"""Build the three presentation memes from the project's own results.

Every number on a meme is read from docs/key_results.json or recomputed from the processed
CSVs, so the memes stay in sync with the notebook. Run after the notebook:

    python3 scripts/make_memes.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "memes"
OUT.mkdir(parents=True, exist_ok=True)
K = json.loads((ROOT / "docs" / "key_results.json").read_text())

IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"
if Path(IMPACT).exists():
    font_manager.fontManager.addfont(IMPACT)
    MEME_FONT = "Impact"
else:
    MEME_FONT = "DejaVu Sans"
OUTLINE = [pe.withStroke(linewidth=4, foreground="black")]
NAVY, RED, GREEN, GREY = "#1f2a6b", "#c53030", "#2f855a", "#4a5568"


def meme_text(ax, x, y, s, size, color="white", **kw):
    ax.text(x, y, s, fontsize=size, color=color, fontfamily=MEME_FONT, ha="center",
            va="center", path_effects=OUTLINE, transform=ax.transAxes, **kw)


def plain_text(ax, x, y, s, size, color="black", **kw):
    ax.text(x, y, s, fontsize=size, color=color, transform=ax.transAxes, **kw)


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


# 1. Q1: the riskiest "beach" is not on the lake.
top = K["top_beach"]
top_rate = K["top_beach_rate"]
city = K["dna_advisory_rate"]
fig, axes = plt.subplots(2, 1, figsize=(4.2, 3.2), facecolor="white")
for ax, bg, head, body in [
    (axes[0], GREY, "EXPECTATION",
     "The riskiest Chicago beach\nis somewhere on Lake Michigan"),
    (axes[1], NAVY, "REALITY",
     f"{top}: {top_rate:.1%} advisory days\nIt is an inland park site"),
]:
    ax.set_facecolor(bg)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    meme_text(ax, 0.5, 0.74, head, 20)
    meme_text(ax, 0.5, 0.32, body, 13, linespacing=1.15)
fig.text(0.99, 0.005, f"Citywide DNA rate: {city:.2%}", ha="right", va="bottom", fontsize=7,
         color="#4a5568")
fig.subplots_adjust(hspace=0.06, left=0.01, right=0.99, top=0.99, bottom=0.05)
save(fig, "meme_q1_expectation.png")

# 2. Q2: reject today's sky, approve yesterday's rain (two-row approve/reject format).
lag = K["rain_lag_or"]
fig, axes = plt.subplots(2, 2, figsize=(4.4, 3.0), facecolor="white",
                         gridspec_kw={"width_ratios": [1, 2.6]})
rows = [
    ("\u2717", RED, "Looking at today's\nsky before a swim", f"same-day OR {lag['0']:.2f}"),
    ("\u2713", GREEN, "Looking at yesterday's\nrain gauge", f"lag-1 OR {lag['1']:.2f} (strongest)"),
]
for (icon_ax, text_ax), (icon, col, line, stat) in zip(axes, rows):
    icon_ax.set_facecolor(col)
    icon_ax.text(0.5, 0.5, icon, fontsize=46, color="white", ha="center", va="center",
                 fontweight="bold", transform=icon_ax.transAxes, fontfamily="DejaVu Sans")
    text_ax.set_facecolor("#f7fafc")
    plain_text(text_ax, 0.06, 0.62, line, 12.5, fontweight="bold", va="center",
               linespacing=1.1)
    plain_text(text_ax, 0.06, 0.2, stat, 10.5, color=col, va="center", fontweight="bold")
    for ax in (icon_ax, text_ax):
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color("#cbd5e0")
fig.subplots_adjust(hspace=0.04, wspace=0.03, left=0.01, right=0.99, top=0.99, bottom=0.01)
save(fig, "meme_q2_lag.png")

# 3. Q4: same water, same days, very different verdicts.
dna = pd.read_csv(ROOT / "data" / "processed" / "dna_clean.csv",
                  usecols=["beach", "date", "advisory"])
cul = pd.read_csv(ROOT / "data" / "processed" / "culture_clean.csv",
                  usecols=["beach", "date", "advisory"])
both = dna.merge(cul, on=["beach", "date"], suffixes=("_dna", "_culture"))
assert len(both) == K["overlap_n"], "overlap count no longer matches key_results.json"
cul_rate = both.advisory_culture.mean()
dna_rate = both.advisory_dna.mean()

fig = plt.figure(figsize=(4.4, 3.0), facecolor="white")
gs = fig.add_gridspec(3, 2, height_ratios=[0.8, 2.2, 0.75], hspace=0.05, wspace=0.05)
top_ax = fig.add_subplot(gs[0, :])
left = fig.add_subplot(gs[1, 0])
right = fig.add_subplot(gs[1, 1])
bot = fig.add_subplot(gs[2, :])
for ax, bg in [(top_ax, "black"), (left, "#dd6b20"), (right, "#2b6cb0"), (bot, "black")]:
    ax.set_facecolor(bg)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
meme_text(top_ax, 0.5, 0.5, f"SAME WATER. SAME {len(both)} DAYS.", 17)
meme_text(left, 0.5, 0.68, "CULTURE", 18)
meme_text(left, 0.5, 0.32, f"{cul_rate:.1%}\nunsafe", 17, linespacing=1.0)
meme_text(right, 0.5, 0.68, "DNA", 18)
meme_text(right, 0.5, 0.32, f"{dna_rate:.1%}\nunsafe", 17, linespacing=1.0)
meme_text(bot, 0.5, 0.5, f"Agreement beyond chance: \u03ba = {K['kappa']:.2f}", 12.5)
fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
save(fig, "meme_q4_same_days.png")

print(f"Wrote 3 memes to {OUT}")
print(f"Q4 overlap: culture {cul_rate:.1%}, DNA {dna_rate:.1%}, n={len(both)}")
