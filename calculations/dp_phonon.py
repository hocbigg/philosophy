#!/usr/bin/env python3
"""Diosi-Penrose reduction time for a phonon condensate in a microtubule lattice.

The question (chapter From Mind to Cell, section The calculation): a phonon condensate is a persistent
superposition of very little displaced mass. How long would gravitational (Diosi-Penrose) reduction take
for such a superposition, compared with the 25 ms that Orch OR needs and with the 1/0.314 THz period of
the mode?

Model. A superposition of two mass distributions that differ by displacing N nuclei, each of mass m and
Gaussian width a (the DP smearing length), by a distance d. For one nucleus the DP self-energy of the
difference is

    E_G(1) = G m^2 [ 1/(sqrt(pi) a) - erf(d/(2a))/d ],

which is G m^2 d^2 / (12 sqrt(pi) a^3) for d << a and saturates at G m^2/(sqrt(pi) a) for d >> a. For N
nuclei displaced by much less than their spacing the self-energies add, E_G = N E_G(1), and the reduction
time is tau = hbar/E_G. The displacement of a |0>+|1> superposition of a uniform collective mode of N
atoms at angular frequency w is the zero-point amplitude x_zp = sqrt(hbar/(2 N m w)) per atom; a
coherent-state superposition of amplitude alpha has d = alpha x_zp and E_G scales as alpha^2 until it
saturates. Nuclei are taken as carbon (12 u); a tubulin dimer as 110 kDa, i.e. about 9,170 such nuclei;
a 1 um microtubule as 1,625 dimers; a neuron as 1e9 dimers. Three values of a: 1 fm (Penrose's nucleon
scale), 0.05 A (the nuclear wavefunction width of the parameter-free DP model) and 0.54 A (the lower
bound from the Gran Sasso test, Donadi et al. 2021).

    python3 calculations/dp_phonon.py      # prints the table and writes calculations/dp_phonon_table.csv
"""
import numpy as np
import pandas as pd
from scipy.special import erf

G = 6.67430e-11
hbar = 1.054571817e-34
u = 1.66053907e-27
f = 0.314e12                      # Nardecchia et al. 2018
w = 2 * np.pi * f
m_atom = 12 * u
m_tub = 110e3 * u
N_atom_tub = m_tub / m_atom


def EG_pair(m, d, sigma):
    """DP self-energy of a Gaussian mass m of width sigma superposed with its copy displaced by d."""
    with np.errstate(divide="ignore", invalid="ignore"):
        mutual = np.where(d > 0, erf(d / (2 * sigma)) / d, 1 / (np.sqrt(np.pi) * sigma))
    return G * m * m * (1 / (np.sqrt(np.pi) * sigma) - mutual)


def tau_saturated(N, sigma):
    """Fastest possible DP reduction for N nuclei each fully separated from its copy (d >> sigma)."""
    return hbar / (N * G * m_atom**2 / (np.sqrt(np.pi) * sigma))


SIGMAS = {"1 fm": 1e-15, "0.05 A": 0.05e-10, "0.54 A": 0.54e-10}
SYSTEMS = {"one tubulin dimer": 1, "1 um microtubule (1625 dimers)": 1625,
           "one neuron (1e9 dimers)": 1e9, "whole brain (1e20 dimers)": 1e20}


def main() -> None:
    rows = []
    for sysname, ndim in SYSTEMS.items():
        N = ndim * N_atom_tub
        x_zp = np.sqrt(hbar / (2 * N * m_atom * w))
        for sname, sig in SIGMAS.items():
            EG = N * EG_pair(m_atom, x_zp, sig)
            rows.append(dict(system=sysname, N_dimers=ndim, N_atoms=N, sigma=sname, x_zp_m=x_zp,
                             E_G_J=EG, tau_s=hbar / EG, tau_saturated_s=tau_saturated(N, sig)))
    df = pd.DataFrame(rows)
    pd.set_option("display.width", 220)
    pd.set_option("display.float_format", "{:.3e}".format)
    print(df.to_string(index=False))
    print("mode period 1/f =", 1 / f, "s; age of the universe = 4.35e17 s")
    need = hbar / (0.025 * G * m_atom**2 / (np.sqrt(np.pi) * 0.54e-10)) / N_atom_tub
    print(f"dimers needed for tau = 25 ms at a = 0.54 A with fully separated nuclei: {need:.3e}")
    df.to_csv("calculations/dp_phonon_table.csv", index=False)


if __name__ == "__main__":
    main()
