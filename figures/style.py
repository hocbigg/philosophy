"""Shared matplotlib style for the README figures of The Hidden State.

Light surface, recessive axes, thin marks, a fixed categorical order (blue, orange, aqua, yellow,
magenta, green, violet, red) assigned in order and never cycled. Static images: no hover layer,
labels on the marks instead of a legend where the series are few.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT = Path(__file__).resolve().parent
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT = "#191919"
TEXT2 = "#666666"
GRID = "#e6e6e6"
SURFACE = "#ffffff"


def figure(w=7.2, h=4.2):
    plt.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "font.family": "DejaVu Sans", "font.size": 10,
        "axes.edgecolor": GRID, "axes.labelcolor": TEXT, "axes.titlecolor": TEXT,
        "xtick.color": TEXT2, "ytick.color": TEXT2, "text.color": TEXT,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "lines.linewidth": 2, "lines.markersize": 6,
    })
    fig, ax = plt.subplots(figsize=(w, h), dpi=150)
    ax.tick_params(length=0)
    return fig, ax


def save(fig, name, note=None):
    if note:
        fig.text(0.01, 0.005, note, fontsize=7.5, color=TEXT2, ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.03 if note else 0, 1, 1))
    path = OUT / name
    fig.savefig(path)
    plt.close(fig)
    print("wrote", path.relative_to(OUT.parent))
    return path
