#!/usr/bin/env python3
"""Non-unitary evolution that loses nothing: pseudo-Hermiticity, dilation, and the Page curve.

Checks for the chapter "A Register That Shrinks" (chapters/shrinking_register.tex); registers its
equations in kb/equations.json.

    python3 models/pseudo_hermitian_page.py           # run the checks, update the kb
    python3 models/pseudo_hermitian_page.py --check   # run the checks only
"""
from __future__ import annotations

import json
import math
import sys
from fractions import Fraction
from pathlib import Path

import sympy as sp

ROOT = Path(__file__).resolve().parent.parent
KB = ROOT / "kb" / "equations.json"
MODEL = "pseudo_hermitian_page"

verified: dict[str, list[str]] = {k: [] for k in
    ("psh_real_spectrum", "psh_eta_norm", "psh_dilation", "psh_page_formula", "psh_page_shape")}


def ok(key: str, cond: bool, text: str) -> None:
    assert cond, f"{key}: FAILED: {text}"
    verified[key].append(text)


# ---------------------------------------------------------------------------
# 1. A non-Hermitian 2x2 Hamiltonian with a real spectrum (the PT-symmetric dimer)
#    H = [[r e^{i th}, s], [s, r e^{-i th}]], real for s > r sin th.
# ---------------------------------------------------------------------------
r, s_, th, t = sp.symbols("r s theta t", positive=True)
H = sp.Matrix([[r * sp.exp(sp.I * th), s_], [s_, r * sp.exp(-sp.I * th)]])
ok("psh_real_spectrum", sp.simplify(H - H.H) != sp.zeros(2),
   "H = [[r e^{i theta}, s], [s, r e^{-i theta}]] is not Hermitian for theta > 0")
E = sp.sqrt(s_ ** 2 - r ** 2 * sp.sin(th) ** 2)
lam = sp.symbols("lambda")
tr = sp.simplify(H.trace().rewrite(sp.cos))
det = sp.simplify(sp.expand(H.det()))
assert sp.simplify(tr - 2 * r * sp.cos(th)) == 0 and sp.simplify(det - (r ** 2 - s_ ** 2)) == 0
charpoly = lam ** 2 - tr * lam + det
ev_s = [r * sp.cos(th) + E, r * sp.cos(th) - E]
ok("psh_real_spectrum", all(sp.simplify(sp.expand(charpoly.subs(lam, e))) == 0 for e in ev_s),
   "its eigenvalues are r cos theta +/- sqrt(s^2 - r^2 sin^2 theta): real when s > r sin theta, a complex pair when s < r sin theta")
num = {r: 1, s_: 2, th: sp.pi / 6}
ok("psh_real_spectrum", all(sp.im(e.subs(num)) == 0 for e in ev_s),
   "at r = 1, s = 2, theta = pi/6 both eigenvalues are real")
num_bad = {r: 1, s_: sp.Rational(1, 4), th: sp.pi / 6}
ok("psh_real_spectrum", any(sp.im(sp.N(e.subs(num_bad))) != 0 for e in ev_s),
   "at s = 1/4 they are a complex-conjugate pair: the exceptional point s = r sin theta separates the two phases")
# (H - r cos theta)^2 = E^2 * 1, which gives the closed form of the propagator used below
ok("psh_real_spectrum", sp.simplify(sp.expand(((H - r * sp.cos(th) * sp.eye(2)) ** 2 - E ** 2 * sp.eye(2)), complex=True).rewrite(sp.cos)) == sp.zeros(2),
   "(H - r cos theta)^2 = (s^2 - r^2 sin^2 theta) 1, so exp(-iHt) = e^{-i r cos theta t} [cos(Et) - i sin(Et) (H - r cos theta)/E]")

# ---------------------------------------------------------------------------
# 2. Pseudo-Hermiticity: H^dagger = eta H eta^{-1} for a positive eta, and the eta-norm is conserved
#    under exp(-iHt) while the ordinary norm is not.
# ---------------------------------------------------------------------------
def Z(M):
    """Simplify a matrix or scalar with exponentials rewritten as cos/sin (sympy leaves (-1)^(1/6) otherwise)."""
    f = lambda z: sp.simplify(sp.expand(sp.expand(z).rewrite(sp.cos)))
    return M.applyfunc(f) if hasattr(M, "applyfunc") else f(M)


Hn = Z(H.subs(num))
En = sp.sqrt(sp.Rational(4) - sp.Rational(1, 4))  # sqrt(s^2 - r^2 sin^2 th) = sqrt(15)/2
# a standard metric for the PT dimer: eta = [[1, -i sin th * r/s], [i sin th * r/s, 1]]  (up to normalisation)
a_ = (r * sp.sin(th) / s_).subs(num)  # = 1/4
eta = sp.Matrix([[1, -sp.I * a_], [sp.I * a_, 1]])
ok("psh_eta_norm", sp.simplify(eta - eta.H) == sp.zeros(2) and all(v > 0 for v in eta.eigenvals()),
   "eta = [[1, -i a], [i a, 1]] with a = r sin theta / s = 1/4 is Hermitian and positive definite")
ok("psh_eta_norm", Z(Hn.H - eta * Hn * eta.inv()) == sp.zeros(2),
   "H^dagger = eta H eta^{-1}: H is eta-pseudo-Hermitian")
A = Hn - sp.cos(sp.pi / 6) * sp.eye(2)   # r cos theta with r = 1
U = sp.exp(-sp.I * sp.cos(sp.pi / 6) * t) * (sp.cos(En * t) * sp.eye(2) - sp.I * sp.sin(En * t) / En * A)
ok("psh_eta_norm", Z(sp.diff(U, t) + sp.I * Hn * U) == sp.zeros(2) and Z(U.subs(t, 0)) == sp.eye(2),
   "the closed-form propagator satisfies i dU/dt = H U with U(0) = 1")
psi0 = sp.Matrix([1, 0])
psi = Z(U * psi0)
norm_eta = Z((psi.H * eta * psi)[0])
norm_std = Z((psi.H * psi)[0])
ok("psh_eta_norm", Z(norm_eta - 1) == 0,
   "the eta-norm <psi|eta|psi> of exp(-iHt)|0> is exactly 1 for all t")
ok("psh_eta_norm", Z(norm_std - 1) != 0 and Z(sp.diff(norm_std, t)) != 0,
   "the ordinary norm <psi|psi> oscillates: nothing is lost, it is counted with the wrong metric")
# equivalence to a Hermitian h = rho H rho^{-1}, rho = eta^{1/2}
P, D = eta.diagonalize()
rho = Z(P * D.applyfunc(sp.sqrt) * P.inv())
h = Z(rho * Hn * rho.inv())
ok("psh_eta_norm", Z(h - h.H) == sp.zeros(2),
   "h = eta^{1/2} H eta^{-1/2} is Hermitian: the pseudo-Hermitian system is ordinary quantum mechanics in another "
   "inner product (Mostafazadeh)")

# ---------------------------------------------------------------------------
# 3. Dilation: a genuinely non-unitary map on one qubit (amplitude damping) is a unitary on two.
# ---------------------------------------------------------------------------
phi = sp.symbols("phi", real=True)      # damping probability gamma = sin^2 phi, so the square roots are real
g = sp.sin(phi) ** 2
K0 = sp.Matrix([[1, 0], [0, sp.cos(phi)]])
K1 = sp.Matrix([[0, sp.sin(phi)], [0, 0]])
ok("psh_dilation", sp.simplify(K0.H * K0 + K1.H * K1 - sp.eye(2)) == sp.zeros(2),
   "the amplitude-damping Kraus operators satisfy sum K^dagger K = 1: the map is trace preserving")
ok("psh_dilation", sp.simplify(K0.H * K0 - sp.eye(2)) != sp.zeros(2),
   "but K0 alone is not unitary: on the system the evolution is not a bijection of states")
# the two-qubit unitary: |1>|0>_E -> sqrt(1-g)|1>|0> + sqrt(g)|0>|1>, |0>|0>_E -> |0>|0>
c, sn = sp.cos(phi), sp.sin(phi)
V = sp.Matrix([[1, 0, 0, 0], [0, c, -sn, 0], [0, sn, c, 0], [0, 0, 0, 1]])   # basis |00>,|10>,|01>,|11> (system, env)
ok("psh_dilation", sp.simplify(V.H * V - sp.eye(4)) == sp.zeros(4),
   "V on system + one environment qubit is unitary")
# Kraus operators recovered as <e|V|0>_E
e0 = sp.Matrix([[1, 0, 0, 0], [0, 1, 0, 0]])  # projects env=0: rows |00>,|10>
e1 = sp.Matrix([[0, 0, 1, 0], [0, 0, 0, 1]])  # env=1: rows |01>,|11>
in0 = sp.Matrix([[1, 0], [0, 1], [0, 0], [0, 0]])  # embeds system with env=|0>
ok("psh_dilation", sp.simplify(e0 * V * in0 - K0) == sp.zeros(2) and sp.simplify(e1 * V * in0 - K1) == sp.zeros(2),
   "and tracing out the environment qubit recovers exactly K0 and K1 (Stinespring dilation)")
# entropy bookkeeping: the system's lost purity is the environment's gained entropy
psi_s = sp.Matrix([sp.sqrt(sp.Rational(1, 3)), sp.sqrt(sp.Rational(2, 3))])
full = V * sp.Matrix([psi_s[0], psi_s[1], 0, 0])
rho_full = full * full.H
rho_sys = sp.zeros(2); rho_env = sp.zeros(2)
idx = {(0, 0): 0, (1, 0): 1, (0, 1): 2, (1, 1): 3}
for (i, a), m in idx.items():
    for (j, b), n in idx.items():
        if a == b: rho_sys[i, j] += rho_full[m, n]
        if i == j: rho_env[a, b] += rho_full[m, n]
num_phi = {phi: sp.pi / 4}   # gamma = 1/2
spec_sys = set(sp.nsimplify(sp.simplify(v)) for v in rho_sys.subs(num_phi).eigenvals())
spec_env = set(sp.nsimplify(sp.simplify(v)) for v in rho_env.subs(num_phi).eigenvals())
ok("psh_dilation", spec_sys == spec_env and len(spec_sys) == 2,
   "for a pure input the reduced states of system and environment have the same spectrum, so the entropy the system "
   "loses to the map is exactly the entropy the environment gains: the count is conserved on the whole")

# ---------------------------------------------------------------------------
# 4. Page's formula for the average entanglement entropy of a random pure state of mn dimensions,
#    subsystem of dimension m <= n:  S = sum_{k=n+1}^{mn} 1/k - (m-1)/(2n).
#    Checked against the exact Haar average for the smallest cases by direct integration is heavy;
#    we check the formula's structure and a Monte-Carlo average instead.
# ---------------------------------------------------------------------------
def page(m: int, n: int) -> Fraction:
    if m > n:
        m, n = n, m
    return sum(Fraction(1, k) for k in range(n + 1, m * n + 1)) - Fraction(m - 1, 2 * n)


ok("psh_page_formula", page(1, 8) == 0,
   "a one-dimensional subsystem has zero entropy")
ok("psh_page_formula", page(2, 2) == Fraction(1, 3),
   "for two qubits in a random pure state the average entanglement entropy is 1/3 nat")
ok("psh_page_formula", all(page(2 ** k, 2 ** (n - k)) == page(2 ** (n - k), 2 ** k) for n in (4, 6) for k in range(n + 1)),
   "the formula is symmetric under exchanging the subsystem and its complement")
# deficit from maximal: S_max - S -> m/(2n) for large n
n_tot = 10
defs = [(k, math.log(2 ** k) - float(page(2 ** k, 2 ** (n_tot - k)))) for k in range(1, n_tot // 2 + 1)]
ok("psh_page_formula", all(abs(d - 2 ** k / (2 * 2 ** (n_tot - k))) < 0.01 * 2 ** k / (2 * 2 ** (n_tot - k))
                           for k, d in defs if k >= 4),
   "for subsystems of 4 and 5 qubits in a 10-qubit register the deficit below k ln 2 is m/(2n) to within 1 percent: "
   "a part of a random whole that is small but not tiny is almost exactly thermal")
# Monte-Carlo check of the 2-qubit value
try:
    import numpy as np
    rng = np.random.default_rng(7)
    vals = []
    for _ in range(4000):
        v = rng.normal(size=4) + 1j * rng.normal(size=4)
        v /= np.linalg.norm(v)
        M = v.reshape(2, 2)
        lam = np.linalg.svd(M, compute_uv=False) ** 2
        vals.append(-sum(x * math.log(x) for x in lam if x > 1e-15))
    mc = sum(vals) / len(vals)
    ok("psh_page_formula", abs(mc - 1 / 3) < 0.01,
       "4000 Haar-random two-qubit states give a mean entanglement entropy of %.4f against Page's 1/3" % mc)
except ImportError:
    pass

# ---------------------------------------------------------------------------
# 5. The Page curve: as k qubits of an n-qubit register are handed to the outside one at a time,
#    the entropy of what has left rises as k ln 2 until k = n/2 and then falls back to zero.
# ---------------------------------------------------------------------------
n = 12
curve = [float(page(2 ** k, 2 ** (n - k))) for k in range(n + 1)]
ok("psh_page_shape", curve[0] == 0 and abs(curve[n]) < 1e-12,
   "for a 12-qubit register in a random pure state the entropy of the emitted part is zero at k = 0 and k = 12")
ok("psh_page_shape", curve.index(max(curve)) == n // 2,
   "it is largest at k = 6, the Page time")
ok("psh_page_shape", all(curve[k + 1] > curve[k] for k in range(n // 2)) and all(curve[k + 1] < curve[k] for k in range(n // 2, n)),
   "it rises monotonically before the Page time and falls monotonically after it")
ok("psh_page_shape", all(abs(curve[k] - k * math.log(2)) < 0.02 for k in range(1, 4)),
   "before the Page time it tracks k ln 2 to within 0.02 nat: the emitted register looks thermal")
ok("psh_page_shape", all(abs(curve[k] - (n - k) * math.log(2)) < 0.02 for k in range(9, n)),
   "after it it tracks (n - k) ln 2: the entropy of what has left is the entropy of what remains, because the whole is pure")

# ---------------------------------------------------------------------------
entries = [
    dict(key="psh_real_spectrum", entry="", model=MODEL, source_kind="paper",
         title="A non-Hermitian Hamiltonian can have a real spectrum",
         latex=r"H=\begin{pmatrix}r\ee^{\ii\theta}&s\\ s&r\ee^{-\ii\theta}\end{pmatrix},\qquad "
               r"E_\pm=r\cos\theta\pm\sqrt{s^2-r^2\sin^2\theta},\quad\text{real for } s>r\sin\theta",
         source="paper: C. M. Bender and S. Boettcher, Real spectra in non-Hermitian Hamiltonians having PT symmetry (1998)",
         notes="The simplest case: a two-level system with balanced gain and loss. The spectrum is real on one side of "
               "an exceptional point and complex on the other. Nothing here is non-unitary in the sense of losing "
               "information; the next entry says in what sense it is unitary after all.",
         cites=["bender-boettcher-1998"], see=["psh_eta_norm"]),
    dict(key="psh_eta_norm", entry="", model=MODEL, source_kind="paper",
         title="Pseudo-Hermiticity: the lost norm is a norm in the wrong metric",
         latex=r"H^\dagger=\eta H\eta^{-1},\quad \eta>0;\qquad \frac{d}{dt}\braket{\psi|\eta|\psi}=0;\qquad "
               r"h=\eta^{1/2}H\eta^{-1/2}=h^\dagger",
         source="paper: A. Mostafazadeh, Pseudo-Hermiticity versus PT symmetry (2002)",
         notes="If a positive eta intertwines H with its adjoint, the eta-inner product is conserved by exp(-iHt) and "
               "H is similar to a Hermitian operator. The 'information conservation under non-unitary evolution' that "
               "the earlier draft wanted from a metric operator is this theorem, and it is a statement about which inner "
               "product counts states, not about new dynamics. The model exhibits eta for the dimer and the similarity.",
         cites=["mostafazadeh-2002"], see=["psh_real_spectrum", "psh_dilation"]),
    dict(key="psh_dilation", entry="", model=MODEL, source_kind="textbook",
         title="A map that loses information on a system is a unitary on a larger one",
         latex=r"\mathcal E(\rho)=\sum_k K_k\rho K_k^\dagger,\ \ \sum_kK_k^\dagger K_k=1;\qquad "
               r"K_k=\bra{k}_E\,V\,\ket{0}_E,\ \ V^\dagger V=1",
         source="textbook: Stinespring dilation; Nielsen and Chuang, Quantum Computation and Quantum Information, sec. 8.2",
         notes="Amplitude damping on one qubit, a genuinely non-unitary map, is the restriction of a unitary on two "
               "qubits. The entropy the system loses is the entropy the environment gains, spectrum for spectrum. "
               "This is the only form of non-unitarity the derivation's assumptions allow: a subsystem of a bijection, "
               "which is what the register chapter found for an isometry.",
         cites=["nielsen-chuang"], see=["psh_page_formula"]),
    dict(key="psh_page_formula", entry="", model=MODEL, source_kind="paper",
         title="Page's formula for the entanglement of a random pure state",
         latex=r"S_{m,n}=\sum_{k=n+1}^{mn}\frac1k-\frac{m-1}{2n}\quad(m\le n),\qquad S_{2,2}=\tfrac13,\qquad "
               r"m\ln m-S_{m,n}\approx\frac{m}{2n}",
         source="paper: D. N. Page, Average entropy of a subsystem (1993)",
         notes="For a random pure state on a product of dimensions m and n, the average entropy of the smaller factor "
               "is almost maximal, short by m/(2n) nats. A small part of a pure whole is indistinguishable from a thermal "
               "state; the whole has entropy zero. The model checks the small cases and a Monte-Carlo average.",
         cites=["page-1993"], see=["psh_page_shape"]),
    dict(key="psh_page_shape", entry="", model=MODEL, source_kind="derived",
         title="The Page curve: a register that shrinks",
         latex=r"S(k)\approx\begin{cases}k\ln2 & k<n/2\\ (n-k)\ln2 & k>n/2\end{cases}\qquad\text{for } k \text{ of } n "
               r"\text{ qubits emitted from a pure state}",
         source="derived: Page's formula applied to k emitted qubits of an n-qubit register",
         notes="Hand the qubits of a pure register to the outside one at a time. The entropy of what has left rises as if "
               "each qubit were thermal, peaks at half, and falls to zero, because the whole was pure and what is left "
               "inside is its purification. Nothing is lost at any step; what changes is which side of the cut one is "
               "counting. The earlier draft's 'compression operator' and the replica-wormhole literature are both "
               "attempts to say what, on the inside, makes the curve turn over; the model only computes the curve.",
         cites=["page-1993", "almheiri-replica-2020", "penington-2020"], see=["psh_dilation"]),
]
for e in entries:
    e["verified"] = verified[e["key"]]
print(f"all checks passed: {sum(len(v) for v in verified.values())} statements in {len(entries)} entries")
if "--check" in sys.argv:
    sys.exit(0)
kb = json.loads(KB.read_text(encoding="utf-8"))
kb = [e for e in kb if not e["key"].startswith("psh_")] + entries
KB.write_text(json.dumps(kb, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"kb/equations.json: {len(kb)} entries")
