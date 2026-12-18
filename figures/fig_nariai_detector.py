#!/usr/bin/env python3
"""The wedge-locality detector |I2|/I1 = 2ε/(1+ε²) and the minimum squeeze r ≥ 2 artanh ε.

See chapter 'Gravity from a Divergence' and models/nariai_ledger.py.
"""
import numpy as np

import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from style import SERIES, TEXT2, figure, save

eps = np.linspace(0, 0.999, 500)
ratio = 2 * eps / (1 + eps ** 2)
rmin = 2 * np.arctanh(eps)
fig, ax = figure()
ax.plot(eps, ratio, color=SERIES[0])
ax.plot(eps, np.minimum(rmin, 4.5) / 4.5, color=SERIES[1], ls=(0, (4, 2)))
ax.axhline(1, color=TEXT2, lw=0.8, ls=(0, (1, 2)))
ax.text(0.03, 0.62, "|I₂|/I₁ = 2ε/(1+ε²)\n0 for boost-adapted data,\n1 for real (boost-blind) data", color=SERIES[0], fontsize=9)
ax.text(0.52, 0.18, "minimum squeeze r = 2 artanh ε\n(scaled to the axis; diverges at ε = 1)", color=SERIES[1], fontsize=9)
ax.text(0.99, 1.03, "bound: the ratio never exceeds one", color=TEXT2, fontsize=8.5, ha="right")
ax.set_xlabel("ε: amplitude of negative boost frequencies in the packet")
ax.set_ylabel("|I₂| / I₁")
ax.set_title("How wedge-local is a packet?  A graded detector")
ax.set_xlim(0, 1); ax.set_ylim(0, 1.12)
save(fig, "nariai_detector.png", "Closed form verified to 10⁻¹⁵; the two integer facts beneath it (bounded by one, saturated only at ε = 1) are proved in Lean.")
