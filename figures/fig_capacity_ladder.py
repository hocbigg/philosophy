#!/usr/bin/env python3
"""The capacity ladder of 'Closing the Loop Without Time Travel': bits a mind could be, by what it is made of.

Values from the chapter's table (particle-limited counts, Egan & Lineweaver 2010, Lloyd 2002) and the Nariai limit.
"""
import numpy as np

import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from style import SERIES, TEXT2, figure, save

rows = [
    ("basketball of strange matter, particle bits", 42, 0),
    ("basketball, holographic bound", 47.5, 1),
    ("1.5 km lump, particle bits", 54.5, 0),
    ("1.5 km lump, holographic bound", 72.1, 1),
    ("one solar mass strange star, particle bits", 57.1, 0),
    ("solar-mass star, holographic bound", 77.2, 1),
    ("matter and radiation, observable universe", 90, 0),
    ("all black holes in the observable universe", 104.7, 0),
    ("cosmic event horizon", 122.6, 2),
    ("Nariai black hole for the observed Λ", 122, 2),
]
rows.sort(key=lambda r: r[1])
fig, ax = figure(7.2, 4.6)
y = np.arange(len(rows))
labels = {0: "what matter can hold", 1: "holographic bound of the same mass", 2: "a horizon"}
seen = set()
for yi, (name, b, kind) in zip(y, rows):
    ax.barh(yi, b, color=SERIES[kind], height=0.62, label=labels[kind] if kind not in seen else None)
    seen.add(kind)
    ax.text(b + 1.2, yi, name, va="center", fontsize=8.5)
ax.set_yticks([]); ax.set_xlim(0, 205)
ax.set_xlabel("log₁₀ of the number of bits")
ax.set_title("How large can a mind become?")
ax.legend(loc="lower right", frameon=False, fontsize=8.5)
ax.grid(axis="y", visible=False)
save(fig, "capacity_ladder.png", "The largest interior reservoir falls 18 orders short of the horizon: the largest mind must be made of gravitational degrees of freedom.")
