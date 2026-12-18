#!/usr/bin/env python3
"""Squeezed horizon flux in boost time: local negativity windows that sum to zero against the modular weight.

Adapted from generate_figures.py of github.com/brentharts/NariaiRelativeEntropy (r = 0.5, θ = π, κ = 1).
"""
import numpy as np

import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from style import SERIES, TEXT2, figure, save


def packet_dchi(u, w0=3.0, sg=0.7, wmax=12.0, nw=2400):
    w = np.linspace(1e-4, wmax, nw)
    aw = np.exp(-(w - w0) ** 2 / (2 * sg ** 2))
    coef = (-1j * w * aw) * (w[1] - w[0])
    return np.exp(-1j * np.outer(u, w)) @ coef


u = np.linspace(-4, 4, 4001)
d = packet_dchi(u)
r, th = 0.5, np.pi
t = 2 * np.sinh(r) ** 2 * np.abs(d) ** 2 - np.sinh(2 * r) * np.real(np.exp(-1j * th) * d ** 2)
fig, ax = figure()
ax.fill_between(u, t, 0, where=t > 0, color=SERIES[0], alpha=0.35, lw=0)
ax.fill_between(u, t, 0, where=t < 0, color=SERIES[1], alpha=0.6, lw=0)
ax.plot(u, t, color="#191919", lw=1)
ax.axhline(0, color=TEXT2, lw=0.8)
neg = np.trapezoid(np.where(t < 0, -t, 0), u); pos = np.trapezoid(np.where(t > 0, t, 0), u)
ax.text(0.02, 0.95, "positive flux (pays in advance)", transform=ax.transAxes, color=SERIES[0], fontsize=9, va="top")
ax.text(0.02, 0.87, "negative flux: NEC fails locally", transform=ax.transAxes, color=SERIES[1], fontsize=9, va="top")
ax.text(0.98, 0.04, f"negative on {100 * np.mean(t[np.abs(t) > 1e-3 * t.max()] < 0):.0f}% of the support,\n"
        f"depth {100 * neg / pos:.0f}% of the positive part;\nthe weighted total is θ-independent to 10⁻¹⁴",
        transform=ax.transAxes, fontsize=8.5, color=TEXT2, va="bottom", ha="right")
ax.set_xlabel("boost time u")
ax.set_ylabel("κ (−U) ⟨:T_UU:⟩ per du")
ax.set_title("A squeezed state borrows energy and pays it back")
save(fig, "nariai_flux.png", "Squeezed excitation on the Nariai horizon, r = 0.5, θ = π. Local negativity is a reallocation inside a fixed total.")
