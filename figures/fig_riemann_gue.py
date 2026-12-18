#!/usr/bin/env python3
"""Unfolded nearest-neighbour spacings of the first 400 Riemann zeros against the GUE surmise and Poisson.

See the Riemann section of 'A Substrate, Its Ceilings, and the Anatomy of a Mind'. Zeros from mpmath.
"""
import math

import mpmath
import numpy as np

import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from style import SERIES, TEXT2, figure, save

NZ = 400
g = np.array([float(mpmath.im(mpmath.zetazero(n))) for n in range(1, NZ + 1)])
u = g / (2 * math.pi) * np.log(g / (2 * math.pi * math.e))      # unfolded
sp_ = np.diff(u)
fig, ax = figure()
bins = np.linspace(0, 3, 16)
ax.hist(sp_, bins=bins, density=True, color=SERIES[0], alpha=0.85, edgecolor="white", linewidth=1.5)
x = np.linspace(0.001, 3, 300)
ax.plot(x, 32 / math.pi ** 2 * x ** 2 * np.exp(-4 * x ** 2 / math.pi), color=SERIES[1], lw=2)
ax.plot(x, np.exp(-x), color=TEXT2, lw=1.4, ls=(0, (3, 3)))
ax.text(1.32, 0.78, "GUE surmise", color=SERIES[1], fontsize=9)
ax.text(2.1, 0.17, "Poisson", color=TEXT2, fontsize=9)
ax.text(0.98, 0.96, f"spacings of the first {NZ} zeros\n(all on the critical line, proved Nov. 2026)", transform=ax.transAxes,
        fontsize=8.5, color=TEXT2, va="top", ha="right")
ax.set_xlabel("unfolded spacing s")
ax.set_ylabel("density")
ax.set_title("Riemann zeros repel like eigenvalues")
ax.set_xlim(0, 3); ax.set_ylim(0, 1.3)
save(fig, "riemann_gue.png", "Zeros computed with mpmath; unfolding u = (γ/2π) ln(γ/2πe). The organs of the thought experiment's mind do not interfere.")
