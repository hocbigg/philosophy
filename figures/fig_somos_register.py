#!/usr/bin/env python3
"""Somos sequences grow as exp(C n^2); a 53-bit register leaves them where the numerator passes 2^53.

See chapter 'Where Integrality Fails' and models/somos_register.py.
"""
import math
from fractions import Fraction

import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from style import SERIES, TEXT2, figure, save


def somos(k, n_terms):
    s = [Fraction(1)] * k
    while len(s) < n_terms:
        n = len(s)
        s.append(sum(s[n - j] * s[n - k + j] for j in range(1, k // 2 + 1)) / s[n - k])
    return s


def somos_float(k, n_terms):
    s = [1.0] * k
    while len(s) < n_terms:
        n = len(s)
        s.append(sum(s[n - j] * s[n - k + j] for j in range(1, k // 2 + 1)) / s[n - k])
    return s


NT = 36
fig, ax = figure()
for i, k in enumerate((4, 5, 6, 7)):
    ex = somos(k, NT)
    fl = somos_float(k, NT)
    ys = [math.log10(float(v)) if v > 0 else None for v in ex]
    ax.plot(range(NT), ys, color=SERIES[i], lw=1.8)
    wrong = next(j for j, (v, w) in enumerate(zip(ex, fl)) if Fraction(w) != v)
    ax.plot([wrong], [ys[wrong]], marker="o", color=SERIES[i], mfc="white", mew=2, ms=7)
    ax.text(NT - 0.7, ys[-1], f"Somos-{k}", color=SERIES[i], fontsize=9, va="center", ha="left")
s8 = somos(8, 24)
ys8 = [math.log10(float(v)) for v in s8]
ax.plot(range(24), ys8, color=TEXT2, lw=1.4, ls=(0, (3, 2)))
ax.plot([17], [ys8[17]], marker="s", color=TEXT2, mfc="white", mew=1.6, ms=7)
ax.text(24.3, ys8[-1], "Somos-8", color=TEXT2, fontsize=9, va="center")
ax.annotate("18th term = 420514/7:\nSomos-8 leaves the integers", (17, ys8[17]), (6, 28), fontsize=8.5, color=TEXT2,
            arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.8))
ax.axhline(53 * math.log10(2), color=TEXT2, lw=1, ls=(0, (1, 2)))
ax.text(0.5, 53 * math.log10(2) + 0.8, "2⁵³: what one double-precision significand can hold", fontsize=8.5, color=TEXT2)
ax.text(0.02, 0.96, "○  first term the 64-bit float run gets wrong", transform=ax.transAxes, fontsize=8.5, color=TEXT2, va="top")
ax.set_xlabel("term index n (from 0)")
ax.set_ylabel("log₁₀ sₙ")
ax.set_title("Where integrality fails, and where a register does")
ax.set_xlim(0, NT + 5); ax.set_ylim(0, 56)
save(fig, "somos_register.png", "Exact rational arithmetic vs IEEE doubles; the exit from exactness is set by the register, not the algebra.")
