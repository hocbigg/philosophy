#!/usr/bin/env python3
"""A self as a distribution behind a Markov blanket: divergence, support, and what a boundary can share.

Checks for the chapter "The Event Horizon of the Self" (chapters/self_horizon.tex); registers its
equations in kb/equations.json.

    python3 models/self_horizon.py           # run the checks, update the kb
    python3 models/self_horizon.py --check   # run the checks only
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import sympy as sp

ROOT = Path(__file__).resolve().parent.parent
KB = ROOT / "kb" / "equations.json"
MODEL = "self_horizon"
R = sp.Rational
log = sp.log

verified: dict[str, list[str]] = {k: [] for k in
    ("slf_kl_support", "slf_kl_asymmetry", "slf_chain_rule", "slf_blanket", "slf_boundary_bound")}


def ok(key: str, cond: bool, text: str) -> None:
    assert cond, f"{key}: FAILED: {text}"
    verified[key].append(text)


def kl(p: dict, q: dict):
    """D(p||q) = sum_x p(x) log p(x)/q(x) in nats; oo where supp p is not inside supp q."""
    tot = 0
    for x, px in p.items():
        if px == 0:
            continue
        qx = q.get(x, 0)
        if qx == 0:
            return sp.oo
        tot += px * log(px / qx)
    return sp.simplify(tot)


def H(p: dict):
    return sp.simplify(-sum(px * log(px) for px in p.values() if px != 0))


# ---------------------------------------------------------------------------
# 1. Divergence is finite exactly when the support of the self is inside the support of the world
# ---------------------------------------------------------------------------
states = ["a", "b", "c", "d"]
world = {"a": R(1, 2), "b": R(1, 4), "c": R(1, 4), "d": 0}
self_in = {"a": R(1, 10), "b": R(8, 10), "c": R(1, 10), "d": 0}       # inside the world's support
self_out = {"a": R(1, 10), "b": R(8, 10), "c": 0, "d": R(1, 10)}      # occupies a state the world excludes
d_in = kl(self_in, world)
ok("slf_kl_support", d_in.is_finite and d_in > 0,
   "a self whose support lies inside the world's has finite divergence from it: D = %s nats" % sp.nsimplify(d_in))
ok("slf_kl_support", kl(self_out, world) == sp.oo,
   "moving one tenth of the self's probability onto a state the world assigns zero makes the divergence infinite")
ok("slf_kl_support", kl(world, world) == 0 and all(kl(p, p) == 0 for p in (self_in, self_out)),
   "the divergence of any distribution from itself is zero")
# Gibbs' inequality: D >= 0 with equality iff equal, on a symbolic two-state family
t, u = sp.symbols("t u", positive=True)
p2 = {"a": t, "b": 1 - t}
q2 = {"a": u, "b": 1 - u}
d2 = t * log(t / u) + (1 - t) * log((1 - t) / (1 - u))
ok("slf_kl_support", sp.simplify(d2.subs(u, t)) == 0 and sp.simplify(sp.diff(d2, u).subs(u, t)) == 0
   and sp.simplify(sp.diff(d2, u, 2)) == sp.simplify(t / u ** 2 + (1 - t) / (1 - u) ** 2),
   "on two states D(t||u) vanishes at u = t, is stationary there, and is convex in u, so it is positive elsewhere "
   "(Gibbs' inequality)")

# ---------------------------------------------------------------------------
# 2. Divergence is not symmetric: the self can be finite relative to the world while the world is
#    infinite relative to the self. The self is 'inside' the world and not the other way round.
# ---------------------------------------------------------------------------
ok("slf_kl_asymmetry", kl(self_in, world).is_finite and kl(world, self_in).is_finite,
   "when both supports agree both directions are finite but differ: D(self||world) = %s, D(world||self) = %s"
   % (sp.N(kl(self_in, world), 4), sp.N(kl(world, self_in), 4)))
narrow = {"a": 0, "b": 1, "c": 0, "d": 0}
ok("slf_kl_asymmetry", kl(narrow, world).is_finite and kl(world, narrow) == sp.oo,
   "a self concentrated on one state the world allows has finite divergence from the world (ln 4 = %s) while the "
   "world's divergence from it is infinite: being inside is one-directional" % sp.N(kl(narrow, world), 4))
ok("slf_kl_asymmetry", kl(narrow, world) == log(4),
   "that finite value is -log of the world's probability for the state the self occupies")

# ---------------------------------------------------------------------------
# 3. The chain rule: a message and its dictionary. For joint distributions over (context c, content m),
#    D(p(c,m)||q(c,m)) = D(p(c)||q(c)) + sum_c p(c) D(p(m|c)||q(m|c)).
#    Sharing the dictionary means agreeing on c: the first term vanishes and only the content remains.
# ---------------------------------------------------------------------------
C = ["c1", "c2"]
Mm = ["m1", "m2", "m3"]
pj = {("c1", "m1"): R(1, 4), ("c1", "m2"): R(1, 8), ("c1", "m3"): R(1, 8),
      ("c2", "m1"): R(1, 8), ("c2", "m2"): R(1, 4), ("c2", "m3"): R(1, 8)}
qj = {("c1", "m1"): R(1, 12), ("c1", "m2"): R(1, 12), ("c1", "m3"): R(1, 6),
      ("c2", "m1"): R(1, 3), ("c2", "m2"): R(1, 6), ("c2", "m3"): R(1, 6)}
assert sum(pj.values()) == 1 and sum(qj.values()) == 1


def marg(j, which):
    out = {}
    for (c, m), v in j.items():
        k = c if which == 0 else m
        out[k] = out.get(k, 0) + v
    return out


def cond(j, c):
    pc = marg(j, 0)[c]
    return {m: j[(c, m)] / pc for m in Mm}


lhs = kl(pj, qj)
rhs = kl(marg(pj, 0), marg(qj, 0)) + sum(marg(pj, 0)[c] * kl(cond(pj, c), cond(qj, c)) for c in C)
ok("slf_chain_rule", sp.simplify(lhs - rhs) == 0,
   "the chain rule holds on a 2 x 3 example: total divergence = divergence of the context marginals + "
   "the context-weighted divergence of the contents")
# sharing the dictionary: replace q's context marginal by p's, keeping q's conditionals
q_shared = {(c, m): marg(pj, 0)[c] * cond(qj, c)[m] for c in C for m in Mm}
d_shared = kl(pj, q_shared)
ok("slf_chain_rule", sp.simplify(d_shared - sum(marg(pj, 0)[c] * kl(cond(pj, c), cond(qj, c)) for c in C)) == 0
   and d_shared < lhs,
   "agreeing on the context (the dictionary) removes exactly the first term and lowers the divergence from %s to %s "
   "nats; the remainder is the content (the message)" % (sp.N(lhs, 4), sp.N(d_shared, 4)))
# a context that q excludes makes the whole divergence infinite however well the contents agree
q_bad = dict(qj)
for m in Mm:
    q_bad[("c2", m)] = 0
tot = sum(q_bad.values())
q_bad = {k: v / tot for k, v in q_bad.items()}
ok("slf_chain_rule", kl(pj, q_bad) == sp.oo,
   "if the listener's dictionary has no entry for a context the speaker uses, the divergence is infinite whatever the "
   "message: the horizon is in the dictionary, not the message")

# ---------------------------------------------------------------------------
# 4. A Markov blanket screens: for internal -> blanket -> external as a Markov chain,
#    I(internal; external | blanket) = 0 while I(internal; external) > 0.
# ---------------------------------------------------------------------------
def joint_chain(pi, pb_i, pe_b):
    j = {}
    for i, pi_ in pi.items():
        for b, pb in pb_i[i].items():
            for e, pe in pe_b[b].items():
                j[(i, b, e)] = pi_ * pb * pe
    return j


pi = {0: R(1, 2), 1: R(1, 2)}
pb_i = {0: {0: R(3, 4), 1: R(1, 4)}, 1: {0: R(1, 4), 1: R(3, 4)}}
pe_b = {0: {0: R(2, 3), 1: R(1, 3)}, 1: {0: R(1, 3), 1: R(2, 3)}}
J3 = joint_chain(pi, pb_i, pe_b)
assert sum(J3.values()) == 1


def m3(j, idx):
    out = {}
    for k, v in j.items():
        kk = tuple(k[i] for i in idx)
        out[kk] = out.get(kk, 0) + v
    return out


def mutual(j, A, B):
    """I(A;B) from a joint over indices A+B (lists of positions)."""
    pab = m3(j, A + B)
    pa, pb = m3(j, A), m3(j, B)
    return sp.simplify(sum(v * log(v / (pa[k[:len(A)]] * pb[k[len(A):]])) for k, v in pab.items() if v != 0))


def cond_mutual(j, A, B, Cc):
    """I(A;B|C) = H(A,C) + H(B,C) - H(A,B,C) - H(C)."""
    Hh = lambda idx: H(m3(j, idx))
    return sp.simplify(Hh(A + Cc) + Hh(B + Cc) - Hh(A + B + Cc) - Hh(Cc))


I_ie = mutual(J3, [0], [2])
I_ie_b = cond_mutual(J3, [0], [2], [1])
ok("slf_blanket", I_ie > 0 and I_ie_b == 0,
   "in the chain internal -> blanket -> external, I(internal; external) = %s nats > 0 but "
   "I(internal; external | blanket) = 0: the blanket screens" % sp.N(I_ie, 4))
I_ib = mutual(J3, [0], [1])
ok("slf_blanket", I_ie <= I_ib,
   "data processing: I(internal; external) <= I(internal; blanket) (%s <= %s)" % (sp.N(I_ie, 4), sp.N(I_ib, 4)))
# break the chain: let external depend on internal directly; screening fails
J3b = dict(J3)
J3b[(0, 0, 0)] += R(1, 16); J3b[(0, 0, 1)] -= R(1, 16)
J3b[(1, 1, 1)] += R(1, 16); J3b[(1, 1, 0)] -= R(1, 16)
assert sum(J3b.values()) == 1 and all(v >= 0 for v in J3b.values())
ok("slf_blanket", cond_mutual(J3b, [0], [2], [1]) > 0,
   "with a direct internal-external dependence added the conditional mutual information is positive: the set is "
   "no longer a blanket")

# ---------------------------------------------------------------------------
# 5. What a boundary can share is bounded by the boundary's own entropy:
#    I(internal; external) <= H(blanket) <= log |blanket|.
# ---------------------------------------------------------------------------
Hb = H(m3(J3, [1]))
ok("slf_boundary_bound", I_ie <= Hb <= log(2),
   "I(internal; external) = %s <= H(blanket) = %s <= ln 2, the blanket's one bit" % (sp.N(I_ie, 4), sp.N(Hb, 4)))
# with a two-bit blanket the bound doubles; exhaustive check over a family of chains with a 4-state blanket
best = 0
for pb in ((R(1, 2), R(1, 2), 0, 0), (R(1, 4),) * 4, (R(1, 2), R(1, 4), R(1, 4), 0)):
    pb_i4 = {0: {k: pb[k] for k in range(4)}, 1: {k: pb[(k + 2) % 4] for k in range(4)}}
    pe_b4 = {k: {0: R(1) if k < 2 else 0, 1: R(0) if k < 2 else 1} for k in range(4)}
    J4 = joint_chain(pi, pb_i4, pe_b4)
    I4 = mutual(J4, [0], [2]); H4 = H(m3(J4, [1]))
    ok("slf_boundary_bound", I4 <= H4 <= log(4),
       "with a four-state blanket distributed %s: I(internal; external) = %s <= H(blanket) = %s <= ln 4"
       % (tuple(str(x) for x in pb), sp.N(I4, 4), sp.N(H4, 4)))
    best = max(best, I4)
ok("slf_boundary_bound", best <= log(2),
   "and since the internal and external variables here are one bit each, nothing shares more than ln 2 whatever the "
   "blanket: the bound is the smaller of the boundary's capacity and the interior's")

# ---------------------------------------------------------------------------
entries = [
    dict(key="slf_kl_support", entry="", model=MODEL, source_kind="textbook",
         title="The divergence of a self from its world is finite exactly when the self stays inside the world's support",
         latex=r"D(\rho_{\rm self}\,\|\,\rho_{\rm world})=\sum_x\rho_{\rm self}(x)\ln\frac{\rho_{\rm self}(x)}{\rho_{\rm world}(x)}"
               r"\ \ge0,\qquad D<\infty\iff\operatorname{supp}\rho_{\rm self}\subseteq\operatorname{supp}\rho_{\rm world}",
         source="textbook: Kullback and Leibler (1951); Cover and Thomas, Elements of Information Theory, ch. 2",
         notes="The model's 'event horizon of self' is this condition: divergence becomes infinite the moment the self "
               "puts weight on a state the world assigns zero. The chapter keeps the condition and drops the geometry "
               "that the earlier draft hung on it.",
         cites=["kullback-leibler", "cover-thomas"], see=["slf_kl_asymmetry"]),
    dict(key="slf_kl_asymmetry", entry="", model=MODEL, source_kind="textbook",
         title="Being inside is one-directional",
         latex=r"D(\rho_{\rm self}\|\rho_{\rm world})<\infty\ \text{and}\ D(\rho_{\rm world}\|\rho_{\rm self})=\infty"
               r"\quad\text{whenever}\ \operatorname{supp}\rho_{\rm self}\subsetneq\operatorname{supp}\rho_{\rm world}",
         source="derived: the asymmetry of the Kullback-Leibler divergence on a four-state example",
         notes="A self that occupies only states the world allows is finite relative to the world, while the world, "
               "which has states the self never occupies, is infinite relative to the self. This is the precise form the "
               "chapter gives to 'I am because you are': the self is the thing that is inside, and the direction is not "
               "reversible.",
         cites=["cover-thomas"], see=[]),
    dict(key="slf_chain_rule", entry="", model=MODEL, source_kind="textbook",
         title="Message and dictionary: the chain rule for divergence",
         latex=r"D\big(p(c,m)\,\|\,q(c,m)\big)=D\big(p(c)\|q(c)\big)+\sum_c p(c)\,D\big(p(m|c)\,\|\,q(m|c)\big)",
         source="textbook: the chain rule for relative entropy, Cover and Thomas, Theorem 2.5.3",
         notes="The earlier draft split communication into a 'dictionary' and a 'message'. The chain rule is that split: "
               "the first term is disagreement about the context, the second is disagreement about the content given the "
               "context. Agreeing on the context removes the first term exactly, and a context the listener's dictionary "
               "lacks makes the whole divergence infinite however well the contents agree.",
         cites=["cover-thomas"], see=["slf_kl_support"]),
    dict(key="slf_blanket", entry="", model=MODEL, source_kind="paper",
         title="A Markov blanket screens the inside from the outside",
         latex=r"I(\text{int};\text{ext}\,|\,\text{blanket})=0,\qquad I(\text{int};\text{ext})\le I(\text{int};\text{blanket})",
         source="paper: J. Pearl, Probabilistic Reasoning in Intelligent Systems (1988); K. Friston, Life as we know it (2013)",
         notes="Pearl's definition, Friston's use of it for living systems. The model verifies the screening on a small chain "
               "and that it fails as soon as a direct dependence is added. The data-processing inequality is what makes the "
               "blanket a boundary in the book's sense: nothing crosses it that it does not carry.",
         cites=["pearl-1988", "friston-2013"], see=["slf_boundary_bound"]),
    dict(key="slf_boundary_bound", entry="", model=MODEL, source_kind="derived",
         title="What a boundary can share is bounded by its own entropy",
         latex=r"I(\text{int};\text{ext})\ \le\ H(\text{blanket})\ \le\ \ln|\text{blanket}|",
         source="derived: data processing and the entropy bound on mutual information",
         notes="The free bits of a region under the Gauss law of the tilings chapter live on its boundary; here the "
               "statement is probabilistic rather than algebraic, and it says the same thing: the correlation an interior "
               "can have with its exterior is at most the information the boundary holds. The closure chapter's budget "
               "and the cell chapter's membrane are instances.",
         cites=["cover-thomas"], see=["slf_blanket"]),
]
for e in entries:
    e["verified"] = verified[e["key"]]
print(f"all checks passed: {sum(len(v) for v in verified.values())} statements in {len(entries)} entries")
if "--check" in sys.argv:
    sys.exit(0)
kb = json.loads(KB.read_text(encoding="utf-8"))
kb = [e for e in kb if not e["key"].startswith("slf_")] + entries
KB.write_text(json.dumps(kb, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"kb/equations.json: {len(kb)} entries")
