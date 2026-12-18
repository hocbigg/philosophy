#!/usr/bin/env python3
"""The Page curve: entropy of k qubits emitted from a 12-qubit register in a random pure state.

Page's exact formula S_{m,n} = sum_{k=n+1}^{mn} 1/k - (m-1)/(2n); see chapter 'A Register That Shrinks'
and models/pseudo_hermitian_page.py.
"""
import math
from fractions import Fraction

import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from style import SERIES, TEXT2, figure, save


def page(m, n):
    if m > n:
        m, n = n, m
    return sum(Fraction(1, k) for k in range(n + 1, m * n + 1)) - Fraction(m - 1, 2 * n)


N = 12
ks = list(range(N + 1))
S = [float(page(2 ** k, 2 ** (N - k))) for k in ks]

fig, ax = figure()
ax.plot(ks, [k * math.log(2) for k in ks], color=TEXT2, lw=1, ls=(0, (3, 3)))
ax.plot(ks, [(N - k) * math.log(2) for k in ks], color=TEXT2, lw=1, ls=(0, (3, 3)))
ax.plot(ks, S, color=SERIES[0], marker="o", mfc="white", mew=2)
ax.set_xlabel("qubits handed to the outside, k")
ax.set_ylabel("entropy of what has left (nats)")
ax.set_title("A register that shrinks: the Page curve for 12 qubits")
ax.text(0.15, 4.95, "k ln 2: each emitted\nqubit looks thermal", fontsize=8.5, color=TEXT2, ha="left", va="top")
ax.text(12.1, 4.95, "(12 − k) ln 2: the whole is pure,\nso what left holds no more\nthan what stayed", fontsize=8.5,
        color=TEXT2, ha="right", va="top")
ax.annotate("Page time", (6, S[6]), (6, S[6] + 1.0), fontsize=9, ha="center",
            arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.8))
ax.set_xlim(-0.3, 12.3); ax.set_ylim(0, 5.2)
ax.set_xticks(range(0, 13, 2))
save(fig, "page_curve.png", "Exact values from Page (1993); nothing is lost at any step, only counted from the other side of a cut.")
