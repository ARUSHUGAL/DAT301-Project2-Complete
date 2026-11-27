"""Build the presentation memes from the project's own results.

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
MAROON, GOLD, GREY = "#8C1D40", "#FFC627", "#5C6670"  # ASU maroon and gold


def meme_text(ax, x, y, s, size, color="white", **kw):
    ax.text(x, y, s, fontsize=size, color=color, fontfamily=MEME_FONT, ha="center",
            va="center", path_effects=OUTLINE, transform=ax.transAxes, **kw)


def plain_text(ax, x, y, s, size, color="black", **kw):
    ax.text(x, y, s, fontsize=size, color=color, transform=ax.transAxes, **kw)


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


# 2. Q2: yesterday's rain is still watching you (peeking-from-behind-a-tree format).
lag = K["rain_lag_or"]
photo = plt.imread(ROOT / "figures" / "memes" / "source" / "peeking.jpeg")
fig = plt.figure(figsize=(3.6, 4.5), facecolor="white")
head = fig.add_axes([0, 0.70, 1, 0.30])
pic = fig.add_axes([0.04, 0.02, 0.92, 0.68])
head.axis("off")
head.text(0.04, 0.80, "Me: it's sunny today,", fontsize=13, fontweight="bold",
          transform=head.transAxes, va="center")
head.text(0.04, 0.55, "the lake must be fine", fontsize=13, fontweight="bold",
          transform=head.transAxes, va="center")
head.text(0.04, 0.22, f"Yesterday's rain (odds ratio {lag['1']:.2f}):", fontsize=12,
          color=MAROON, fontweight="bold", transform=head.transAxes, va="center")
pic.imshow(photo, interpolation="lanczos")
pic.set_xticks([]); pic.set_yticks([])
for sp in pic.spines.values():
    sp.set_color("#d9d9d9")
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

SRC = ROOT / "figures" / "memes" / "source"
top = K["top_beach"]
top_rate = K["top_beach_rate"]


def caption_meme(image, caption, name, crop=None, width=3.6, size=12.5):
    """Twitter-style meme: bold caption on white above the picture."""
    img = plt.imread(SRC / image)
    if crop:  # (top, bottom, left, right) as fractions of the image to keep
        h, w = img.shape[:2]
        t, bt, l, r = crop
        img = img[int(t * h):int(bt * h), int(l * w):int(r * w)]
    h, w = img.shape[:2]
    lines = caption.count("\n") + 1
    cap_h = size / 72 * 1.3 * lines + 0.22
    pic_h = width * h / w
    fig = plt.figure(figsize=(width, pic_h + cap_h), facecolor="white")
    top = fig.add_axes([0, pic_h / (pic_h + cap_h), 1, cap_h / (pic_h + cap_h)])
    top.axis("off")
    top.text(0.04, 0.5, caption, fontsize=size, fontweight="bold", va="center", ha="left",
             transform=top.transAxes, linespacing=1.25)
    pic = fig.add_axes([0, 0, 1, pic_h / (pic_h + cap_h)])
    pic.imshow(img, interpolation="lanczos")
    pic.axis("off")
    save(fig, name)


# Slide 3: the raw data. Counts come from the notebook's cleaning section.
caption_meme("log_with_bat.jpg",
             "Me opening\n34,967 raw rows:",
             "meme_data_log.png", width=2.4, size=28)

# Slide 4: Q1.
caption_meme("polite_cat.jpeg",
             f"{top}: {top_rate:.1%}.\nNot even on the lake.",
             "meme_q1_polite_cat.png", width=3.0, size=25)

# Slide 7: Q3. Crop off the studio watermark in the bottom-right corner.
caption_meme("sleeping_dragon.png",
             f"Onshore wind alone (p = {K['wind_p']:.2f}):",
             "meme_q3_sleeping.png", crop=(0, 0.90, 0, 1), width=3.6, size=20)

# Slide 8: Q4.
caption_meme("sue.jpeg",
             f"DNA: {dna_rate:.1%} unsafe.\nCulture: {cul_rate:.1%}.",
             "meme_q4_sue.png", crop=(0.04, 0.96, 0.04, 0.96), width=3.0, size=25)

# Slide 10: the model.
caption_meme("tongue_cat.jpeg",
             f"Rain-only model\n(AUC {K['logit_auc']:.2f}):",
             "meme_model_tongue_cat.png", width=2.6, size=20)

# Slide 12: the swimmer advice, as an argument over two speech labels.
img = plt.imread(SRC / "football_argument.jpeg")
h, w = img.shape[:2]
fig = plt.figure(figsize=(4.6, 4.6 * h / w), facecolor="white")
ax = fig.add_axes([0, 0, 1, 1])
ax.imshow(img, interpolation="lanczos")
ax.axis("off")
ax.text(0.97, 0.95, "It's sunny today.\nThe lake is fine.", transform=ax.transAxes, ha="right",
        va="top", fontsize=14, color="white", fontfamily=MEME_FONT, path_effects=OUTLINE,
        linespacing=1.05)
ax.text(0.03, 0.95, "It rained\nyesterday.", transform=ax.transAxes, ha="left", va="top",
        fontsize=14, color="white", fontfamily=MEME_FONT, path_effects=OUTLINE, linespacing=1.05)
ax.text(0.03, 0.05, f"Odds ratio {lag['1']:.2f}.\nCheck the flag.", transform=ax.transAxes,
        ha="left", va="bottom", fontsize=14, color=GOLD, fontfamily=MEME_FONT,
        path_effects=OUTLINE, linespacing=1.05)
save(fig, "meme_swimmer_argument.png")

# Slide 9: Q5. Risk has not gone away over time.
img = plt.imread(SRC / "bonus.jpeg")
img = img[:, int(0.11 * img.shape[1]):int(0.89 * img.shape[1])]  # trim the black side bars
h, w = img.shape[:2]
fig = plt.figure(figsize=(4.6, 4.6 * h / w), facecolor="white")
ax = fig.add_axes([0, 0, 1, 1])
ax.imshow(img, interpolation="lanczos")
ax.axis("off")
ax.text(0.5, 0.97, "NEVER GONNA GIVE YOU UP", transform=ax.transAxes, ha="center", va="top",
        fontsize=19, color="white", fontfamily=MEME_FONT, path_effects=OUTLINE)
ax.text(0.5, 0.04, f"Chicago bacteria, 2015 to 2026\n(no significant decline, p = {K['year_trend_p']:.2f})",
        transform=ax.transAxes, ha="center", va="bottom", fontsize=13, color="white",
        fontfamily=MEME_FONT, path_effects=OUTLINE, linespacing=1.1)
save(fig, "meme_q5_never.png")

# Slide 14: questions.
caption_meme("propeller_cat.png", "Us, ready for\nyour questions:",
             "meme_questions_cat.png", width=2.6, size=20)

print(f"Wrote memes to {OUT}")
print(f"Q4 overlap: culture {cul_rate:.1%}, DNA {dna_rate:.1%}, n={len(both)}")
