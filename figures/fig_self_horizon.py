#!/usr/bin/env python3
"""The event horizon of the self: divergence from the world as the self puts weight on an unlikely state.

D(self || world) for a self that moves a fraction eps of its probability onto a state the world gives
probability delta; as delta -> 0 the wall becomes vertical. See chapter 'The Event Horizon of the Self'.
"""
import numpy as np

import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from style import SERIES, TEXT2, figure, save

# world: three states with probabilities (1/2, 1/4, 1/4) plus a fourth of probability delta (renormalised)
# self: (0.1, 0.8, 0.1) on the first three, moving a fraction eps of its mass to the fourth
base_w = np.array([0.5, 0.25, 0.25])
base_s = np.array([0.1, 0.8, 0.1])
eps = np.linspace(0, 0.5, 400)
fig, ax = figure()
for i, delta in enumerate((1e-1, 1e-2, 1e-3, 1e-4)):
    w = np.concatenate([base_w * (1 - delta), [delta]])
    D = []
    for e in eps:
        s = np.concatenate([base_s * (1 - e), [e]])
        m = s > 0
        D.append(np.sum(s[m] * np.log(s[m] / w[m])))
    ax.plot(eps, D, color=SERIES[i], lw=1.8)
    ax.text(0.505, D[-1], "world gives it $10^{%d}$" % int(np.log10(delta)), color=SERIES[i], fontsize=8.5, va="center")
ax.axvline(0, color=TEXT2, lw=1, ls=(0, (1, 2)))
ax.text(0.008, 4.6, "ε = 0: finite distance,\nthe self is inside the world", fontsize=8.5, color=TEXT2, va="top")
ax.set_xlabel("fraction ε of the self placed on a state the world nearly excludes")
ax.set_ylabel("D(self ‖ world)  (nats)")
ax.set_title("The event horizon of the self")
ax.set_xlim(-0.01, 0.62); ax.set_ylim(0, 5)
save(fig, "self_horizon.png", "Kullback–Leibler divergence; at a state the world assigns exactly zero the distance is infinite. Being inside is one-directional.")
