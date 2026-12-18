#!/usr/bin/env python3
"""Diósi–Penrose reduction time of a phonon condensate against the smearing length, per system.

Reads calculations/dp_phonon_table.csv (from calculations/dp_phonon.py); see chapter 'From Mind to Cell'.
"""
import pandas as pd

import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from style import SERIES, TEXT2, figure, save

d = pd.read_csv(__file__.rsplit("/figures/", 1)[0] + "/calculations/dp_phonon_table.csv")
systems = list(dict.fromkeys(d["system"]))
short = {"one tubulin dimer": "one dimer", "1 um microtubule (1625 dimers)": "1 µm microtubule",
         "one neuron (1e9 dimers)": "one neuron (10⁹ dimers)", "whole brain (1e11 neurons x 1e9)": "whole brain"}
fig, ax = figure()
for i, sy in enumerate(systems):
    r = d[d["system"] == sy].sort_values("sigma_m")
    ax.plot(r["sigma_m"] * 1e10, r["tau_s"], color=SERIES[i], marker="o", mfc="white", mew=2, label=short[sy])
ax.set_xscale("log"); ax.set_yscale("log")
ax.axhline(0.025, color=TEXT2, lw=1, ls=(0, (3, 3)))
ax.text(1.3e-5, 0.06, "25 ms: the time Orch OR needs", fontsize=8.5, color=TEXT2)
ax.axhline(4.35e17, color=TEXT2, lw=1, ls=(0, (1, 2)))
ax.text(1.3e-5, 1.2e18, "age of the universe", fontsize=8.5, color=TEXT2)
ax.axvline(0.54, color=TEXT2, lw=1, ls=(0, (1, 2)))
ax.text(0.47, 3e-3, "Gran Sasso lower bound on a", fontsize=8.5, color=TEXT2, rotation=90, va="bottom", ha="right")
ax.set_xlabel("mass-smearing length a (Å)")
ax.set_ylabel("Diósi–Penrose reduction time τ = ħ/E_G (s)")
ax.set_title("A phonon condensate reduces slowly under gravity")
ax.set_xlim(8e-6, 4); ax.set_ylim(1e-3, 1e21)
ax.legend(loc="lower right", frameon=False, fontsize=8.5, bbox_to_anchor=(0.74, 0.02))
save(fig, "dp_reduction.png", "Zero-point superposition of the 0.314 THz mode; calculations/dp_phonon.py. Whatever ends the superposition, it is not gravity.")
