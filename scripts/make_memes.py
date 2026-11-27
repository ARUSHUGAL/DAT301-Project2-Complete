"""Build the presentation memes.

Each meme uses the picture's usual meme meaning and makes one point from the slide it sits on.
Any number on a meme is read from docs/key_results.json or recomputed from the processed CSVs,
so the jokes stay in sync with the notebook. Run after the notebook:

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
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "figures" / "memes" / "source"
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
BORDER = "#d6d1cc"

CARD_WIDTH = 3.0      # inches; every card is drawn at the same width
CAPTION_SIZE = 17     # points; the largest caption size, shrunk only if a line is too long


def load(image, crop=None):
    """Read an image; crop is (top, bottom, left, right) as fractions to keep."""
    img = plt.imread(SRC / image)
    if crop:
        h, w = img.shape[:2]
        t, b, l, r = crop
        img = img[int(t * h):int(b * h), int(l * w):int(r * w)]
    return img


def finish(fig, name):
    fig.add_artist(Rectangle((0, 0), 1, 1, transform=fig.transFigure, fill=False,
                             edgecolor=BORDER, linewidth=2))
    fig.savefig(OUT / name, dpi=220, facecolor="white")
    plt.close(fig)


def fit_size(text, max_size, width_in, family=None, weight="bold"):
    """Largest font size (up to max_size) at which every line fits width_in inches."""
    fig = plt.figure(figsize=(width_in, 1))
    renderer = fig.canvas.get_renderer()
    widest = 0
    for line in text.split("\n"):
        t = fig.text(0, 0, line, fontsize=max_size, fontweight=weight, fontfamily=family)
        widest = max(widest, t.get_window_extent(renderer).width / fig.dpi)
    plt.close(fig)
    return min(max_size, max_size * width_in / widest)


def pad_to(img, aspect):
    """Pad with white left and right so width / height is at least `aspect`."""
    import numpy as np
    h, w = img.shape[:2]
    if w / h >= aspect:
        return img
    new_w = int(h * aspect)
    fill = 1.0 if img.dtype.kind == "f" else 255
    out = np.full((h, new_w) + img.shape[2:], fill, dtype=img.dtype)
    if out.ndim == 3 and out.shape[2] == 4:
        out[..., 3] = 1.0 if img.dtype.kind == "f" else 255
    x = (new_w - w) // 2
    out[:, x:x + w] = img
    return out


def card(image, caption, name, crop=None, overlay=None, min_aspect=None):
    """Caption-above-picture card, the format most current memes use."""
    img = load(image, crop)
    if min_aspect:
        img = pad_to(img, min_aspect)
    h, w = img.shape[:2]
    lines = caption.count("\n") + 1
    size = fit_size(caption, CAPTION_SIZE, CARD_WIDTH * 0.90)
    cap_h = size / 72 * 1.28 * lines + 0.24
    pic_h = CARD_WIDTH * h / w
    total = pic_h + cap_h
    fig = plt.figure(figsize=(CARD_WIDTH, total), facecolor="white")
    cap = fig.add_axes([0, pic_h / total, 1, cap_h / total])
    cap.axis("off")
    cap.text(0.05, 0.5, caption, fontsize=size, fontweight="bold", va="center",
             ha="left", transform=cap.transAxes, linespacing=1.18, color="#191919")
    pic = fig.add_axes([0, 0, 1, pic_h / total])
    pic.imshow(img, interpolation="lanczos")
    pic.axis("off")
    for x, y, text, ha, va, share in overlay or []:
        osize = fit_size(text, 26, CARD_WIDTH * share, family=MEME_FONT, weight="normal")
        pic.text(x, y, text, transform=pic.transAxes, ha=ha, va=va, fontsize=osize,
                 color="white", fontfamily=MEME_FONT, path_effects=OUTLINE, linespacing=1.0)
    finish(fig, name)


# Q4 numbers, recomputed from the cleaned tables.
dna = pd.read_csv(ROOT / "data" / "processed" / "dna_clean.csv",
                  usecols=["beach", "date", "advisory"])
cul = pd.read_csv(ROOT / "data" / "processed" / "culture_clean.csv",
                  usecols=["beach", "date", "advisory"])
both = dna.merge(cul, on=["beach", "date"], suffixes=("_dna", "_culture"))
assert len(both) == K["overlap_n"], "overlap count no longer matches key_results.json"
stricter = both.advisory_culture.sum() / both.advisory_dna.sum()

# Slide 3. The log shows up with a bat: cleaning data by force.
card("log_with_bat.jpg", "pandas, walking up to\n31 two-digit years:", "meme_data_log.png",
     min_aspect=0.85)

# Slide 4. The polite cat: awkwardly smiling through something it should not be part of.
card("polite_cat.jpeg", f"{K['top_beach']}: not on the\nlake, still #1:",
     "meme_q1_polite_cat.png")

# Slide 6. Something lurking behind a tree.
card("peeking.jpeg", "Yesterday's rain,\non a sunny morning:", "meme_q2_lag.png")

# Slide 7. Fast asleep. Crop the studio watermark off the bottom.
card("sleeping_dragon.png", "Onshore wind\non a dry day:", "meme_q3_sleeping.png",
     crop=(0, 0.88, 0.05, 0.95))

# Slide 8. Sue: confidently stating her own version of events.
card("sue.jpeg", f"The culture test,\nflagging {stricter:.1f}\u00d7 more days:",
     "meme_q4_sue.png", crop=(0.04, 0.96, 0.04, 0.96))

# Slide 9. The trend has not gone away. Trim the black side bars.
card("bonus.jpeg", "Chicago beach bacteria\nsince 2015:", "meme_q5_never.png",
     crop=(0, 1, 0.11, 0.89), overlay=[(0.5, 0.96, "NEVER GONNA GIVE YOU UP", "center", "top", 0.92)])

# Slide 10. Blep: trying its best and not quite getting there.
card("tongue_cat.jpeg", "Our rain-only model,\ndoing its best:", "meme_model_tongue_cat.png")

# Slide 12. Two friends at the beach.
card("football_argument.jpeg", "Every beach trip\nafter a storm:", "meme_swimmer_argument.png",
     overlay=[(0.03, 0.95, "It rained\nyesterday.", "left", "top", 0.36),
              (0.97, 0.95, "It's sunny.\nThe lake\nis fine.", "right", "top", 0.36)])

# Slide 14. The propeller beanie: ready, slightly out of its depth.
card("propeller_cat.png", "Us after ten minutes\nof odds ratios:", "meme_questions_cat.png")

print(f"Wrote memes to {OUT}")
print(f"Culture flags {stricter:.2f}x as many overlap days as DNA (n={len(both)})")
