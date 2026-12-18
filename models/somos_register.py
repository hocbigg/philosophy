#!/usr/bin/env python3
"""Somos sequences, the Laurent phenomenon, and a register of fixed width.

Checks for the chapter "Where Integrality Fails" (chapters/somos.tex) and
registers its equations in kb/equations.json so that tools/kb_appendix.py
lists them in the appendix of checked equations.

    python3 models/somos_register.py           # run the checks, update the kb
    python3 models/somos_register.py --check   # run the checks only

Every assertion below must pass before the kb is written.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import sympy as sp

ROOT = Path(__file__).resolve().parent.parent
KB = ROOT / "kb" / "equations.json"
MODEL = "somos_register"

verified: dict[str, list[str]] = {k: [] for k in
    ("sms_recurrence", "sms_break_at_17", "sms_laurent", "sms_qrt_invariant", "sms_float_register")}


def ok(key: str, cond: bool, text: str) -> None:
    assert cond, f"{key}: FAILED: {text}"
    verified[key].append(text)


# ---------------------------------------------------------------------------
# 1. The Somos-k recurrence with unit initial terms, in exact rationals
# ---------------------------------------------------------------------------
def somos(k: int, n_terms: int, init=None):
    """s_{n} s_{n-k} = sum_{j=1}^{k//2} s_{n-j} s_{n-k+j}, exact arithmetic."""
    s = list(init) if init is not None else [Fraction(1)] * k
    s = [Fraction(x) for x in s]
    while len(s) < n_terms:
        n = len(s)
        rhs = sum(s[n - j] * s[n - k + j] for j in range(1, k // 2 + 1))
        s.append(rhs / s[n - k])
    return s


first_nonint = {}
for k in range(4, 9):
    seq = somos(k, 60)
    idx = next((i for i, x in enumerate(seq) if x.denominator != 1), None)
    first_nonint[k] = idx

ok("sms_recurrence", all(first_nonint[k] is None for k in (4, 5, 6, 7)),
   "Somos-4, -5, -6 and -7 with unit initial terms are integers through the first 60 terms")
s4 = somos(4, 12)
ok("sms_recurrence", [int(x) for x in s4] == [1, 1, 1, 1, 2, 3, 7, 23, 59, 314, 1529, 8209],
   "Somos-4 begins 1, 1, 1, 1, 2, 3, 7, 23, 59, 314, 1529, 8209 (OEIS A006720)")
s5 = somos(5, 12)
ok("sms_recurrence", [int(x) for x in s5] == [1, 1, 1, 1, 1, 2, 3, 5, 11, 37, 83, 274],
   "Somos-5 begins 1, 1, 1, 1, 1, 2, 3, 5, 11, 37, 83, 274 (OEIS A006721)")

# ---------------------------------------------------------------------------
# 2. Somos-8 leaves the integers at the 17th term (index 16 from zero)
# ---------------------------------------------------------------------------
s8 = somos(8, 24)
ok("sms_break_at_17", first_nonint[8] == 17,
   "the first non-integer term of Somos-8 with unit initial terms is the 18th term (index 17 counted from zero)")
ok("sms_break_at_17", s8[17] == Fraction(420514, 7),
   "that term is 420514/7")
ok("sms_break_at_17", [int(x) for x in s8[:17]] == [1, 1, 1, 1, 1, 1, 1, 1, 4, 7, 13, 25, 61, 187, 775, 5827, 14815],
   "the seventeen integer terms before it are 1 (eight times), 4, 7, 13, 25, 61, 187, 775, 5827, 14815 (OEIS A030127)")
ok("sms_break_at_17", all(x.denominator != 1 for x in s8[17:24]) and s8[18].denominator == 91,
   "the next terms stay rational with growing denominators (the 19th is 28670773/91)")
# Somos-8 with other unit-like starts also fails, which is what the manuscript's K=17 count records
starts = {(1,) * 8: 17, (1, 1, 1, 1, 1, 1, 1, 2): None, (1, 1, 1, 1, 1, 1, 2, 1): None}
for st in starts:
    seq = somos(8, 24, st)
    starts[st] = next((i for i, x in enumerate(seq) if x.denominator != 1), None)
ok("sms_break_at_17", starts[(1,) * 8] == 17 and all(v is not None and v <= 22 for v in starts.values()),
   "with the last or second-to-last initial term changed to 2 the sequence also leaves the integers within 23 terms")

# ---------------------------------------------------------------------------
# 3. The Laurent phenomenon: Somos-4 terms are Laurent polynomials in the
#    initial terms; Somos-8 cannot be, since a Laurent polynomial at x_i = 1
#    is an integer and the 17th term is 420514/7.
# ---------------------------------------------------------------------------
x = sp.symbols("x1:5", positive=True)
S = list(x)
for n in range(4, 11):
    S.append(sp.cancel((S[n - 1] * S[n - 3] + S[n - 2] ** 2) / S[n - 4]))


def is_laurent(expr, gens) -> bool:
    num, den = sp.fraction(sp.together(expr))
    den = sp.Poly(den, *gens)
    return den.is_monomial and sp.Poly(num, *gens) is not None


ok("sms_laurent", all(is_laurent(S[n], x) for n in range(4, 11)),
   "the 5th to 11th terms of Somos-4 with symbolic initial terms x1..x4 are Laurent polynomials: "
   "polynomials divided by a monomial")
den_degrees = [sp.Poly(sp.fraction(sp.together(S[n]))[1], *x).total_degree() for n in range(4, 11)]
ok("sms_laurent", den_degrees == sorted(den_degrees) and den_degrees[0] == 1,
   "the monomial denominators have total degrees %s, growing with the index" % den_degrees)
ok("sms_laurent", all(S[n].subs({xi: 1 for xi in x}) == int(s4[n]) for n in range(4, 11)),
   "setting x1 = ... = x4 = 1 recovers the integer sequence term by term")
num8 = sp.Poly(sp.fraction(sp.together(S[8]))[0], *x)
ok("sms_laurent", all(c > 0 for c in num8.coeffs()),
   "the numerator of the 9th term has only positive integer coefficients (the positivity that cluster algebras exhibit)")
ok("sms_laurent", s8[17].denominator == 7,
   "Somos-8 is not Laurent: a Laurent polynomial with integer coefficients evaluates to an integer at x_i = 1, "
   "and the 18th term at x_i = 1 is 420514/7")

# ---------------------------------------------------------------------------
# 4. The Somos-4 map has a conserved quantity, and its level set is an
#    elliptic curve. With f_n = s_{n-1} s_{n+1} / s_n^2 the recurrence
#    s_{n+2} s_{n-2} = a s_{n+1} s_{n-1} + b s_n^2 reads
#    f_{n+1} f_n^2 f_{n-1} = a f_n + b, a QRT map, and
#    J = f_n f_{n+1} + a (1/f_n + 1/f_{n+1}) + b/(f_n f_{n+1}) is constant.
# ---------------------------------------------------------------------------
a, b = sp.symbols("alpha beta", positive=True)
fm, f0 = sp.symbols("f_prev f_0", positive=True)
f1 = (a * f0 + b) / (f0 ** 2 * fm)               # the QRT step
J = lambda p, q: p * q + a * (1 / p + 1 / q) + b / (p * q)
ok("sms_qrt_invariant", sp.simplify(J(fm, f0) - J(f0, f1)) == 0,
   "J(f_{n-1}, f_n) = J(f_n, f_{n+1}) identically under the step f_{n+1} = (alpha f_n + beta) / (f_n^2 f_{n-1})")
# the recurrence in terms of f: s_{n+2} s_{n-2} / (s_{n+1} s_{n-1}) = f_{n+1} f_n^2 f_{n-1}... check on symbols
s_ = sp.symbols("s_m2 s_m1 s_0 s_1", positive=True)
s2 = (a * s_[3] * s_[1] + b * s_[2] ** 2) / s_[0]
fprev = s_[1] * s_[3] / s_[2] ** 2 * 0 + s_[0] * s_[2] / s_[1] ** 2   # f_{-1} = s_{-2} s_0 / s_{-1}^2
fzero = s_[1] * s_[3] / s_[2] ** 2                                    # f_0 = s_{-1} s_1 / s_0^2
fnext = s_[2] * s2 / s_[3] ** 2                                       # f_1 = s_0 s_2 / s_1^2
ok("sms_qrt_invariant", sp.simplify(fnext * fzero ** 2 * fprev - (a * fzero + b)) == 0,
   "the substitution f_n = s_{n-1} s_{n+1} / s_n^2 turns the Somos-4 recurrence into that step")
# numerical value of J for the unit sequence (alpha = beta = 1)
fs = [s4[i - 1] * s4[i + 1] / s4[i] ** 2 for i in range(1, 10)]
Jvals = {fs[i] * fs[i + 1] + 1 / fs[i] + 1 / fs[i + 1] + 1 / (fs[i] * fs[i + 1]) for i in range(8)}
ok("sms_qrt_invariant", Jvals == {Fraction(4)},
   "for the unit Somos-4 sequence the invariant is J = 4 at every step")
# the level set J = const is a biquadratic in (p, q): an elliptic curve
p, q, c = sp.symbols("p q c")
curve = sp.expand((J(p, q) - c) * p * q)
ok("sms_qrt_invariant", sp.Poly(curve, p).degree() == 2 and sp.Poly(curve, q).degree() == 2,
   "the level set J = c, cleared of denominators, is a biquadratic p^2 q^2 - c p q + alpha (p + q) + beta = 0, "
   "of degree 2 in each variable: a curve of genus one")

# ---------------------------------------------------------------------------
# 5. A register of fixed width: IEEE double has a 53-bit significand. The
#    recurrence run in doubles leaves the exact sequence at the first term
#    above 2^53, and the index of that term is predicted by the exact run.
# ---------------------------------------------------------------------------
def somos_float(k: int, n_terms: int):
    s = [1.0] * k
    while len(s) < n_terms:
        n = len(s)
        rhs = sum(s[n - j] * s[n - k + j] for j in range(1, k // 2 + 1))
        s.append(rhs / s[n - k])
    return s


report = []
for k in (4, 5, 6, 7):
    exact = somos(k, 80)
    fl = somos_float(k, 80)
    # the number that must fit in the register is the numerator sum_j s_{n-j} s_{n-k+j}, not the term
    numer = [None] * k + [sum(exact[n - j] * exact[n - k + j] for j in range(1, k // 2 + 1)) for n in range(k, 80)]
    first_big = next(i for i, v in enumerate(numer) if v is not None and v > 2 ** 53)
    first_wrong = next((i for i, (v, w) in enumerate(zip(exact, fl)) if Fraction(w) != v), None)
    report.append((k, first_big, first_wrong))
ok("sms_float_register", all(fw is not None and fb <= fw <= fb + k for k, fb, fw in report),
   "for Somos-4 to -7 the double-precision run never differs from the exact integers before the first term whose "
   "numerator exceeds 2^53, and differs within k terms after it (a rounded numerator can still divide exactly for a "
   "step or two); (k, first numerator > 2^53, first wrong term) = %s" % report)
# growth is quadratic in the exponent: log s_n = C n^2 + D n + E, fitted on n = 20..79
import math
s4long = somos(4, 80)
ns = list(range(20, 80))
ys = [math.log(int(s4long[n])) for n in ns]
M = sp.Matrix([[n ** 2, n, 1] for n in ns])
Cf, Df, Ef = [float(v) for v in (M.T * M).solve(M.T * sp.Matrix(ys))]
resid = max(abs(Cf * n ** 2 + Df * n + Ef - y) for n, y in zip(ns, ys))
ok("sms_float_register", resid < 0.2 and 0.09 < Cf < 0.11,
   "log s_n for Somos-4 fits C n^2 + D n + E with C = %.4f and residual below 0.2 over n = 20..79: the terms grow as "
   "exp(C n^2), so a register of w bits holds about sqrt(w ln 2 / (2C)) terms before a product of two terms overflows it"
   % Cf)
# the numerator at step n is about s_{n-2}^2, so the exit is two past the m with log s_m = 53 ln 2 / 2
m = max(sp.Poly([Cf, Df, Ef - 53 * math.log(2) / 2], sp.Symbol("n")).nroots())
pred = float(m) + 2
ok("sms_float_register", abs(pred - report[0][1]) <= 1,
   "that estimate gives an exit at term %.1f for 53 bits, against the observed %d" % (pred, report[0][1]))
# an integer-only breakdown index exists for Somos-8 in floats too: the rational terms cannot be represented
fl8 = somos_float(8, 24)
ok("sms_float_register", abs(fl8[17] - 420514 / 7) < 1e-9 and fl8[17] != round(fl8[17]),
   "Somos-8 in doubles reaches 60073.428... at the 18th term, so the exit from the integers is visible in floats "
   "but the denominator is not")

# ---------------------------------------------------------------------------
# Register in the knowledge base
# ---------------------------------------------------------------------------
entries = [
    dict(key="sms_recurrence", entry="", model=MODEL, source_kind="derived",
         title="The Somos-k recurrence and its first terms",
         latex=r"s_n\,s_{n-k}=\sum_{j=1}^{\lfloor k/2\rfloor} s_{n-j}\,s_{n-k+j},\qquad s_1=\dots=s_k=1;\quad "
               r"\text{Somos-4}: 1,1,1,1,2,3,7,23,59,314,1529,8209,\dots",
         source="derived: the recurrences of M. Somos, as surveyed by Gale [The strange and surprising saga of the Somos sequences]",
         notes="Each new term is a ratio, so nothing in the formula says the terms are integers. For k = 4, 5, 6, 7 they are, "
               "for every n; this is a theorem (Malouf for k = 4, and Fomin and Zelevinsky for all four through the Laurent "
               "phenomenon), not an observation. The check here is only the first 60 terms.",
         cites=["gale-somos", "fomin-zelevinsky-laurent", "malouf-somos4"], see=[]),
    dict(key="sms_break_at_17", entry="", model=MODEL, source_kind="derived",
         title="Somos-8 leaves the integers at the eighteenth term",
         latex=r"s_{18}=\frac{420514}{7}\quad\text{for Somos-8 with } s_1=\dots=s_8=1",
         source="derived: Somos-8 computed in exact rational arithmetic",
         notes="The failure is a fact about one sequence, exactly computable, and it is where the manuscript's count of "
               "'integer break points' peaks at K = 17, the zero-based index of this term: that peak is this theorem seen through a histogram. Changing the "
               "initial terms moves the exit by a few places and does not remove it.",
         cites=["gale-somos"], see=["sms_laurent"]),
    dict(key="sms_laurent", entry="", model=MODEL, source_kind="paper",
         title="The Laurent phenomenon, and why Somos-8 cannot have it",
         latex=r"s_n\in\mathbb Z[x_1^{\pm1},\dots,x_k^{\pm1}]\ \ (k\le7);\qquad "
               r"s_n\big|_{x_i=1}\in\mathbb Z\ \Rightarrow\ \text{Somos-8 is not Laurent, since } s_{18}=420514/7",
         source="paper: S. Fomin and A. Zelevinsky, The Laurent phenomenon (2002)",
         notes="A Laurent polynomial is a polynomial divided by a monomial in the initial terms. Fomin and Zelevinsky prove "
               "that Somos-4 to Somos-7 have this property for symbolic initial terms, which is why their integer sequences "
               "are integer: setting every x_i to 1 kills the denominator. The property is global, a statement about every "
               "term at once, and no finite stretch of integer terms certifies it; Somos-8 has seventeen integer terms and is "
               "not Laurent. The model checks the property directly for the first eleven terms of Somos-4 and infers its "
               "failure for Somos-8 from the eighteenth term.",
         cites=["fomin-zelevinsky-laurent"], see=["sms_break_at_17"]),
    dict(key="sms_qrt_invariant", entry="", model=MODEL, source_kind="paper",
         title="Somos-4 is a map on an elliptic curve",
         latex=r"f_n=\frac{s_{n-1}s_{n+1}}{s_n^2},\quad f_{n+1}f_n^2f_{n-1}=\alpha f_n+\beta,\qquad "
               r"J=f_nf_{n+1}+\alpha\Big(\frac1{f_n}+\frac1{f_{n+1}}\Big)+\frac{\beta}{f_nf_{n+1}}\ \text{is constant}",
         source="paper: A. N. W. Hone, Elliptic curves and quadratic recurrence sequences (2005)",
         notes="The ratio f_n turns the four-term recurrence into a second-order map of QRT type with a conserved quantity J, "
               "whose level set is a biquadratic curve of genus one. The Somos-4 terms are then values of elliptic functions "
               "along a lattice, which is Hone's theorem; the model checks the invariance and the degrees, and that J = 4 "
               "for the unit sequence. This is the sense in which an integer sequence 'knows' a curve, and the only sense the "
               "chapter uses.",
         cites=["hone-somos4"], see=[]),
    dict(key="sms_float_register", entry="", model=MODEL, source_kind="derived",
         title="A register of fixed width leaves the sequence where the terms pass its count",
         latex=r"\log s_n\approx C n^2,\qquad n_{\max}\approx\sqrt{\frac{w\ln2}{C}}\ \ (w=53\text{ bits}),\qquad "
               r"\text{Somos-4: } n_{\max}=%d" % report[0][1],
         source="derived: the recurrences run in IEEE double precision beside exact arithmetic",
         notes="A double holds 2^53 distinguishable significands. The sequences grow as exp(C n^2), so the term that first "
               "exceeds 2^53 is at a predictable index, and from there the floating-point run is a different sequence. This "
               "is the only 'phase transition' in a floating-point Somos experiment: not a property of the algebra but of "
               "the register, a count of states in the sense of the derivation. The check reproduces the exit index for "
               "k = 4 to 7 and predicts it from the growth constant.",
         cites=["gale-somos"], see=["sms_break_at_17"]),
]
for e in entries:
    e["verified"] = verified[e["key"]]

print(f"all checks passed: {sum(len(v) for v in verified.values())} statements in {len(entries)} entries")
if "--check" in sys.argv:
    sys.exit(0)

kb = json.loads(KB.read_text(encoding="utf-8"))
kb = [e for e in kb if not e["key"].startswith("sms_")] + entries
KB.write_text(json.dumps(kb, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"kb/equations.json: {len(kb)} entries")
