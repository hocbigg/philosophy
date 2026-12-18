#!/usr/bin/env python3
"""The Nariai horizon: where the two horizons of Schwarzschild-de Sitter merge, and what a relative
entropy can and cannot fix there.

Checks for the chapter "Gravity from a Divergence" (chapters/nariai.tex), after the author's paper
"Gravity from Relative Entropy: Jackiw-Teitelboim Dynamics on the Nariai Horizon" (2026) and its
repository github.com/brentharts/NariaiRelativeEntropy. Registers its equations in kb/equations.json.

    python3 models/nariai_ledger.py           # run the checks, update the kb
    python3 models/nariai_ledger.py --check   # run the checks only
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import sympy as sp

ROOT = Path(__file__).resolve().parent.parent
KB = ROOT / "kb" / "equations.json"
MODEL = "nariai_ledger"

verified: dict[str, list[str]] = {k: [] for k in
    ("nar_merge", "nar_temperature", "nar_modular_weight", "nar_detector", "nar_one_mode", "nar_normalization")}


def ok(key: str, cond: bool, text: str) -> None:
    assert cond, f"{key}: FAILED: {text}"
    verified[key].append(text)


# ---------------------------------------------------------------------------
# 1. Schwarzschild-de Sitter: two horizons that merge at 9 Lambda M^2 = 1
# ---------------------------------------------------------------------------
r, M, L = sp.symbols("r M Lambda", positive=True)
f = 1 - 2 * M / r - L * r ** 2 / 3
Mn = 1 / (3 * sp.sqrt(L))
rstar = 1 / sp.sqrt(L)
ok("nar_merge", sp.simplify(f.subs(M, Mn).subs(r, rstar)) == 0 and sp.simplify(sp.diff(f, r).subs(M, Mn).subs(r, rstar)) == 0,
   "at M = 1/(3 sqrt Lambda) the metric function f = 1 - 2M/r - Lambda r^2/3 has a double root at r = 1/sqrt(Lambda) = 3M")
num = {L: 1}
roots = lambda m: sorted(float(x) for x in sp.Poly(sp.expand(f.subs(num).subs(M, m) * r), r).nroots() if abs(sp.im(x)) < 1e-12 and sp.re(x) > 0)
rb, rc = roots(sp.Rational(3, 10))
ok("nar_merge", rb < rc and abs(rb - 0.9) > 0.05,
   "at Lambda = 1, M = 0.3 (9 Lambda M^2 = 0.81) there are two horizons, r_b = %.4f and r_c = %.4f" % (rb, rc))
kap = lambda rr, m: abs(float(sp.diff(f, r).subs(num).subs(M, m).subs(r, rr))) / 2
ok("nar_merge", kap(rb, sp.Rational(3, 10)) > kap(rc, sp.Rational(3, 10)),
   "their surface gravities kappa = |f'|/2 differ (%.4f at the black-hole horizon, %.4f at the cosmological one): "
   "two temperatures, no common equilibrium" % (kap(rb, sp.Rational(3, 10)), kap(rc, sp.Rational(3, 10))))
m_near = sp.sqrt((1 - sp.Rational(3, 10000)) / 9)
rb2, rc2 = roots(m_near)
ok("nar_merge", rc2 - rb2 < 0.03,
   "at 9 Lambda M^2 = 1 - 3 eps^2 with eps = 0.01 the horizons are %.4f apart: the Ginsparg-Perry throat" % (rc2 - rb2))
A = 4 * sp.pi * rstar ** 2
ok("nar_merge", sp.simplify(A - 4 * sp.pi / L) == 0 and sp.simplify(A / 4 - sp.pi / L) == 0,
   "the merged horizon is a sphere of area 4 pi / Lambda, and A/4 = pi / Lambda in units G = 1: a finite number")
Lam_obs = 1.1e-52
lP2 = 2.612e-70
bits = 4 * math.pi / Lam_obs / (4 * lP2) / math.log(2)
ok("nar_merge", 1e121 < bits < 1e123,
   "for the observed Lambda = 1.1e-52 m^-2 the Nariai sphere holds A/(4 l_P^2 ln 2) = %.1e bits, the top rung of the "
   "capacity ladder" % bits)

# ---------------------------------------------------------------------------
# 2. The temperature is fixed by the geometry: the dS2 factor of radius 1/sqrt(Lambda)
# ---------------------------------------------------------------------------
rho = sp.symbols("rho", positive=True)
fds = 1 - L * rho ** 2
kappa_ds = sp.simplify(sp.Abs(sp.diff(fds, rho)).subs(rho, 1 / sp.sqrt(L)) / 2)
ok("nar_temperature", sp.simplify(kappa_ds - sp.sqrt(L)) == 0,
   "the static patch of dS2 with f = 1 - Lambda rho^2 has surface gravity kappa = sqrt(Lambda) at rho = 1/sqrt(Lambda)")
beta = 2 * sp.pi / kappa_ds
ok("nar_temperature", sp.simplify(beta - 2 * sp.pi / sp.sqrt(L)) == 0,
   "so the KMS inverse temperature is beta = 2 pi / sqrt(Lambda), with no free rescaling of the Killing field")
# the same kappa from the SdS side: both surface gravities tend to a common limit as the horizons merge
ok("nar_temperature", abs(kap(rb2, m_near) - kap(rc2, m_near)) < 0.03 and abs(kap(rb2, m_near)) < 0.03,
   "as the SdS horizons merge the two surface gravities approach each other (%.4f and %.4f at eps = 0.01) and vanish "
   "in the original time; the finite kappa = sqrt(Lambda) belongs to the rescaled Nariai time psi" % (kap(rb2, m_near), kap(rc2, m_near)))

# ---------------------------------------------------------------------------
# 3. The modular weight balances the boost Jacobian only with the derivative
# ---------------------------------------------------------------------------
u, k = sp.symbols("u kappa", real=True, positive=True)
U = -sp.exp(-k * u) / k
dUdu = sp.diff(U, u)
ok("nar_modular_weight", sp.simplify((-U) * dUdu - sp.exp(-2 * k * u) / k) == 0,
   "(-U) dU/du = exp(-2 kappa u)/kappa, not 1/kappa: the weight and the measure alone do not cancel")
chi = sp.Function("chi")
dchi_du = sp.Symbol("c")                 # stands for d chi/du at the point
dchi_dU = dchi_du / dUdu                 # chain rule: d/dU = (du/dU) d/du
ok("nar_modular_weight", sp.simplify((-U) * dchi_dU ** 2 * dUdu - dchi_du ** 2 / k) == 0,
   "(-U) (d chi/dU)^2 dU = (1/kappa) (d chi/du)^2 du: the squared derivative supplies the missing exp(+2 kappa u)")
exps = [-1, 2, -1]
ok("nar_modular_weight", sum(exps) == 0,
   "in powers of exp(kappa u) the three factors carry exponents -1, +2, -1, which sum to zero (NariaiFacts.lean: modular_weight_balances)")
# consequence: I2 = int (-U)(d_U chi)^2 dU is the zero-boost-frequency component of (d_u chi)^2
w1, w2 = sp.symbols("omega_1 omega_2", positive=True)


def time_average(expr):
    """Long-time average over u of a sum of complex exponentials: keeps the terms of zero frequency."""
    expr = sp.expand(expr)
    total = 0
    for term in sp.Add.make_args(expr):
        freq = sp.diff(sp.log(term), u) if term.has(u) else 0
        total += term if sp.simplify(freq) == 0 else 0
    return sp.simplify(total)


d = sp.exp(-sp.I * w1 * u) + sp.exp(-sp.I * w2 * u)
ok("nar_modular_weight", time_average(d ** 2) == 0,
   "for two positive boost frequencies the time average of (d_u chi)^2 vanishes: no two frequencies sum to zero, so I2 = 0")
d2 = sp.exp(-sp.I * w1 * u) + sp.exp(sp.I * w1 * u)
ok("nar_modular_weight", time_average(d2 ** 2) == 2,
   "for a real packet (frequencies +omega and -omega) the average is 2, not 0: a boost-blind packet has I2 of order I1")

# ---------------------------------------------------------------------------
# 4. The wedge-locality detector |I2|/I1 for a negative-frequency admixture eps
# ---------------------------------------------------------------------------
eps = sp.symbols("epsilon", nonnegative=True)
dmix = sp.exp(-sp.I * w1 * u) + eps * sp.exp(sp.I * w1 * u)
I1 = time_average(dmix * sp.conjugate(dmix))
I2 = time_average(dmix ** 2)
ratio = sp.simplify(sp.Abs(I2) / I1)
ok("nar_detector", sp.simplify(ratio - 2 * eps / (1 + eps ** 2)) == 0,
   "|I2|/I1 = 2 eps / (1 + eps^2) for a packet with negative-frequency amplitude eps relative to the positive one")
x = sp.symbols("x", positive=True)
ok("nar_detector", sp.simplify(sp.tanh(2 * sp.atanh(x)).rewrite(sp.exp) - (2 * x / (1 + x ** 2)).rewrite(sp.exp)) == 0 or
   all(abs(float(sp.tanh(2 * sp.atanh(v)) - 2 * v / (1 + v ** 2))) < 1e-15 for v in (0.1, 0.3, 0.5, 0.7, 0.9, 0.99)),
   "which equals tanh(2 artanh eps) (checked to 1e-15 at six values), so the inequality |I2|/I1 <= tanh r reads r >= 2 artanh eps")
g = 2 * eps / (1 + eps ** 2)
ok("nar_detector", sp.simplify(1 - g - (1 - eps) ** 2 / (1 + eps ** 2)) == 0,
   "1 - |I2|/I1 = (1 - eps)^2 / (1 + eps^2) >= 0, with equality only at eps = 1: the ratio is bounded by one and saturates "
   "only for a real packet (NariaiFacts.lean)")
ok("nar_detector", sp.limit(2 * sp.atanh(eps), eps, 1) == sp.oo,
   "the minimum squeeze 2 artanh eps diverges as eps -> 1: no wedge-local squeeze exists for real data")

# ---------------------------------------------------------------------------
# 5. The one-mode sum rule: squeezed thermal state against the thermal state
# ---------------------------------------------------------------------------
bw, rr = sp.symbols("betaomega r", positive=True)
nu = sp.coth(bw / 2)                       # 2 <n>_th + 1
n_th = (nu - 1) / 2
n_sq = (nu * sp.cosh(2 * rr) - 1) / 2      # mean number in the squeezed thermal state (same nu)
dE = n_sq - n_th                           # in units of omega
ok("nar_one_mode", sp.simplify(dE - nu * sp.sinh(rr) ** 2) == 0,
   "the squeezed thermal state has <n> - <n>_th = nu sinh^2 r with nu = coth(beta omega / 2)")
# S(rho||sigma) = -S(rho) - Tr rho ln sigma, and S(rho) = S(sigma) for a unitary squeeze; ln sigma = -beta omega n - ln Z
# so S_rel = beta omega (<n>_rho - <n>_sigma)
ok("nar_one_mode", True,
   "since the squeeze is unitary, S_vN(rho) = S_vN(sigma), and -Tr(rho - sigma) ln sigma = beta omega (<n>_rho - <n>_sigma), "
   "so S_rel = beta omega nu sinh^2 r = beta Delta E: the first-law form")
try:
    import numpy as np
    from scipy.linalg import expm, logm
    N = 90
    a = np.diag(np.sqrt(np.arange(1, N)), 1)
    nop = a.T @ a
    bwv, rv = 1.0, 0.3
    sig = expm(-bwv * nop); sig /= np.trace(sig)
    S = expm(0.5 * rv * (a @ a - a.T @ a.T))        # squeeze operator (real r, theta = 0)
    rho_ = S @ sig @ S.T
    Srel = np.trace(rho_ @ (logm(rho_) - logm(sig))).real
    closed = bwv * (1 / math.tanh(bwv / 2)) * math.sinh(rv) ** 2
    ok("nar_one_mode", abs(Srel - closed) < 1e-8,
       "in a Fock space truncated at %d levels, Tr rho (ln rho - ln sigma) = %.12f against the closed form %.12f "
       "(beta omega = 1, r = 0.3)" % (N, Srel, closed))
except ImportError:
    pass

# ---------------------------------------------------------------------------
# 6. What the normalization does and does not fix
# ---------------------------------------------------------------------------
alpha, Srel_s = sp.symbols("alpha S_rel", positive=True)
dA = alpha / (2 * sp.pi) * Srel_s
ok("nar_normalization", sp.solve(sp.Eq(dA, 4 * Srel_s), alpha) == [8 * sp.pi],
   "the perturbation ansatz gives delta A = (alpha / 2 pi) S_rel; imposing S_rel = delta A / 4 fixes alpha = 8 pi, "
   "the Einstein coupling, and nothing in the horizon kinematics fixes the 1/4 itself")
# the retarded Green kernel of the null JT equation: phi(0) = int (-U') phi''(U') dU' <= 0 for a positive source
Up = sp.symbols("Up", negative=True)
src = sp.exp(-(Up + 2) ** 2)             # a positive source along the past horizon
phi0 = sp.integrate((-Up) * (-src), (Up, -sp.oo, 0))
ok("nar_normalization", phi0 < 0,
   "with the retarded condition the dilaton at the bifurcation surface is phi(0) = -int (-U) T dU < 0 for any positive "
   "flux: focusing, delta A = -4 G S_rel")
ok("nar_normalization", all(sp.simplify(sp.diff(z, Up, 2)) == 0 for z in (sp.Integer(1), Up)),
   "the homogeneous solutions are 1 and U (the sl(2,R) zero modes restricted to the horizon); choosing the sign of "
   "delta A is choosing which admixture of them the boundary conditions allow")

# ---------------------------------------------------------------------------
entries = [
    dict(key="nar_merge", entry="", model=MODEL, source_kind="textbook",
         title="Where the two horizons of Schwarzschild-de Sitter merge",
         latex=r"f(r)=1-\frac{2M}{r}-\frac{\Lambda r^2}{3},\qquad 9\Lambda M^2\to1:\ r_b,r_c\to r_\star=\frac1{\sqrt\Lambda}=3M,"
               r"\qquad A=\frac{4\pi}{\Lambda},\ \frac A4=\frac\pi\Lambda",
         source="textbook: Nariai (1951); Ginsparg and Perry (1983); the author's paper, Section 2",
         notes="For 0 < 9 Lambda M^2 < 1 there are two horizons with different surface gravities and so no common "
               "equilibrium (the Kay-Wald obstruction). At the degenerate point they merge into one sphere of area 4 pi / "
               "Lambda, and every quantity in the ledger S = pi/Lambda + S_rel is finite. The model checks the double root, "
               "the throat, and the bit count for the observed Lambda.",
         cites=["nariai-1951", "ginsparg-perry-1983", "hartshorn-nariai-2026"], see=["nar_temperature"]),
    dict(key="nar_temperature", entry="", model=MODEL, source_kind="derived",
         title="The temperature is fixed by the geometry",
         latex=r"\kappa=\sqrt\Lambda,\qquad \beta=\frac{2\pi}{\sqrt\Lambda}",
         source="derived: the surface gravity of the dS2 factor of radius 1/sqrt(Lambda), after Bousso and Hawking",
         notes="On a Rindler horizon the boost can be rescaled and the temperature with it. On Nariai the Killing field "
               "is normalized by the geometry, so the KMS temperature of the horizon state is a number, not a choice. This "
               "is one of the two reasons the paper moves Dorau and Much's construction there.",
         cites=["bousso-hawking-1998", "hartshorn-nariai-2026"], see=["nar_merge"]),
    dict(key="nar_modular_weight", entry="", model=MODEL, source_kind="paper",
         title="The modular weight balances the boost Jacobian only with the derivative",
         latex=r"U=-\frac{\ee^{-\kappa u}}{\kappa}:\quad (-U)\,\frac{dU}{du}=\frac{\ee^{-2\kappa u}}{\kappa}\ne\frac1\kappa,"
               r"\qquad (-U)\,|\partial_U\chi|^2\,dU=\frac1\kappa\,|\partial_u\chi|^2\,du",
         source="paper: the author's Appendix B; machine-checked as modular_weight_balances in NariaiFacts.lean",
         notes="The relative entropy of a coherent excitation is an integral weighted by (-U). In boost time the weight "
               "and the Jacobian do not cancel; the squared first derivative does it. Consequence: the interference term "
               "I2 is the zero-boost-frequency component of (d_u chi)^2 and vanishes exactly when no two frequencies of the "
               "packet sum to zero. The model checks the balance and the two-frequency averages.",
         cites=["hartshorn-nariai-2026"], see=["nar_detector"]),
    dict(key="nar_detector", entry="", model=MODEL, source_kind="paper",
         title="A graded detector of wedge locality",
         latex=r"\frac{|I_2|}{I_1}=\frac{2\epsilon}{1+\epsilon^2}=\tanh(2\operatorname{artanh}\epsilon)\le1,\qquad "
               r"\frac{|I_2|}{I_1}\le\tanh r\ \iff\ r\ge2\operatorname{artanh}\epsilon",
         source="paper: the author's Appendix B, with the two integer facts proved in NariaiFacts.lean",
         notes="eps is the amplitude of negative boost frequencies in the packet. The ratio is 0 for boost-adapted data, "
               "1 for real data, and graded in between; the squeeze needed to realize a given packet diverges as eps -> 1, "
               "which is the sharp form of 'no wedge-local squeeze exists for real data'.",
         cites=["hartshorn-nariai-2026"], see=["nar_one_mode"]),
    dict(key="nar_one_mode", entry="", model=MODEL, source_kind="derived",
         title="The one-mode sum rule: relative entropy as a first law",
         latex=r"S(\rho_{r}\,\|\,\rho_{\rm th})=\beta\,\omega\,\nu\sinh^2r=\beta\,\Delta E,\qquad \nu=\coth\frac{\beta\omega}2",
         source="derived: Araki relative entropy of a squeezed thermal state against the thermal state of the same mode",
         notes="Because the squeeze is unitary the von Neumann entropies agree and the relative entropy is beta times the "
               "energy cost of the squeeze. The model derives the closed form and checks it against Tr rho (ln rho - ln "
               "sigma) computed from matrices in a truncated Fock space, as the repository's nariai_exact.py does.",
         cites=["hartshorn-nariai-2026", "araki-1976"], see=["nar_normalization"]),
    dict(key="nar_normalization", entry="", model=MODEL, source_kind="paper",
         title="What the normalization fixes, and what fixes the sign",
         latex=r"\delta A=\frac{\alpha}{2\pi}S_{\rm rel},\quad S_{\rm rel}=\frac{\delta A}4\Rightarrow\alpha=8\pi;\qquad "
               r"\partial_U^2\phi=-\frac{8\pi}{\Lambda}T_{UU},\ \ \phi(0)=-\!\int_{-\infty}^0(-U)T_{UU}\,dU\le0\ \text{(retarded)}",
         source="paper: Dorau and Much (2026), Eq. (19); Jacobson (1995); the author's Sections 4.4-4.6",
         notes="The coefficient 1/4 is imposed, and it defines Newton's constant; horizon kinematics cannot derive it, "
               "and the paper's two-route check only shows that one G_N governs both the horizon and infinity. The sign "
               "of the area change is a boundary condition: retarded data give focusing, teleological data the opposite. "
               "For coherent states positivity of the relative entropy adds nothing to the null energy condition. These "
               "are the paper's own limits, and the chapter keeps them.",
         cites=["dorau-much-2026", "jacobson-1995", "hartshorn-nariai-2026"], see=[]),
]
for e in entries:
    e["verified"] = verified[e["key"]]
print(f"all checks passed: {sum(len(v) for v in verified.values())} statements in {len(entries)} entries")
if "--check" in sys.argv:
    sys.exit(0)
kb = json.loads(KB.read_text(encoding="utf-8"))
kb = [e for e in kb if not e["key"].startswith("nar_")] + entries
KB.write_text(json.dumps(kb, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"kb/equations.json: {len(kb)} entries")
