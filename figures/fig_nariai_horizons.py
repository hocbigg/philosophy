#!/usr/bin/env python3
"""Schwarzschild–de Sitter: the black-hole and cosmological horizons merge at the Nariai limit 9ΛM² = 1.

See chapter 'Gravity from a Divergence' and models/nariai_ledger.py. Λ = 1 throughout.
"""
import numpy as np

import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from style import SERIES, TEXT2, figure, save

xs = np.linspace(0.001, 1.0, 600)   # 9 Λ M^2
rb, rc, kb, kc = [], [], [], []
for x in xs:
    M = np.sqrt(x / 9)
    roots = np.roots([-1 / 3, 0, 1, -2 * M])          # -r^3/3 + r - 2M = 0  (Λ = 1)
    pos = sorted(r.real for r in roots if abs(r.imag) < 1e-9 and r.real > 0)
    if len(pos) < 2:
        pos = [1.0, 1.0]
    b, c = pos[0], pos[-1]
    fp = lambda r: abs(2 * M / r ** 2 - 2 * r / 3) / 2
    rb.append(b); rc.append(c); kb.append(fp(b)); kc.append(fp(c))

import matplotlib.pyplot as plt
_f, _a = figure(); plt.close(_f)          # set the shared style
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.2, 4.0), dpi=150, gridspec_kw=dict(width_ratios=[1.35, 1]))
for a in (ax, ax2):
    a.tick_params(length=0)
ax.plot(xs, rc, color=SERIES[0])
ax.plot(xs, rb, color=SERIES[1])
ax.plot([1], [1], marker="o", color=TEXT2, mfc="white", mew=2, ms=8, zorder=5)
ax.annotate("Nariai: r_b = r_c = 1/√Λ,\narea 4π/Λ", (1, 1), (0.62, 0.78), fontsize=8.5, color=TEXT2, ha="center", va="top",
            arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.8))
ax.text(0.03, 1.62, "cosmological horizon r_c", color=SERIES[0], fontsize=9)
ax.text(0.12, 0.12, "black-hole horizon r_b", color=SERIES[1], fontsize=9)
ax.set_xlabel("9ΛM²")
ax.set_ylabel("horizon radius, in units of 1/√Λ")
ax.set_title("Two horizons become one")
ax.set_xlim(0, 1.05); ax.set_ylim(0, 1.85)
ax2.plot(xs, kc, color=SERIES[0]); ax2.plot(xs, kb, color=SERIES[1])
ax2.text(0.05, 0.42, "κ_c", color=SERIES[0], fontsize=9); ax2.text(0.3, 0.62, "κ_b", color=SERIES[1], fontsize=9)
ax2.text(0.97, 1.05, "unequal: two temperatures,\nno common equilibrium;\nequal only at the limit", ha="right", fontsize=8.5, color=TEXT2, va="top")
ax2.set_xlabel("9ΛM²")
ax2.set_ylabel("surface gravity κ = |f′|/2")
ax2.set_title("...and their temperatures")
ax2.set_xlim(0, 1.05); ax2.set_ylim(0, 1.15)
save(fig, "nariai_horizons.png", "f(r) = 1 − 2M/r − Λr²/3 at Λ = 1. At the limit the relative entropy of a horizon excitation is finite and its temperature is fixed.")
