#!/usr/bin/env python3
"""Import "Counting the Mind at Both Ends of Time" (B. Hartshorn, sources/the_hidden_state.tex) into Part I.

The paper's narrative boxes are dropped; its physics, propositions, tables and figures are kept; its labels get
the prefix hs:, its citation keys are mapped onto this book's bibliography (entries it alone needs are appended
to book/references.tex from its own bibliography), and the subsection on Zizzi's register is shortened to what
the chapter "A Register That Grows" (Part V) does not already say. Bridging paragraphs that tie the paper to the
rest of the book are in this file, marked in the output with a comment.

    python3 tools/import_hidden_state.py
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sources" / "the_hidden_state.tex"
OUT = ROOT / "chapters"
REFS = ROOT / "book" / "references.tex"

# paper key -> this book's key (same work)
KEYMAP = {
    "adlam2022roads": "adlam-retrocausality", "adlam2024tax": "ahhp-taxonomy", "adlam2025rel": "adlam-observing-relational",
    "adlam2025syn": "adlam-quiddities", "adlam2026ind": "adlam-indiscernibility", "adlam2026bh": "adlam-black-holes-friend",
    "banks24": "banks-observers", "barnum96": "barnum-broadcasting", "bassi13": "BassiReview2013",
    "carcassi15": "CompleteDerivation", "carcassi22": "ReversePhysics", "chsh69": "chsh",
    "daffertshofer02": "daffertshofer-classical-cloning", "diosi87": "Diosi1987", "donadi21": "Donadi2021",
    "frauchiger18": "frauchiger-renner", "hameroffpenrose14": "HameroffPenrose2014", "hamette20": "hamette-galley-frames",
    "hartshornromanov26": "hr-gauging-monotile", "hartshornromanov26b": "hartshorn-romanov",
    "hausmann25": "hausmann-renner-firewall", "horowitzmaldacena04": "horowitz-maldacena",
    "kastner25demon": "kastner-demon", "kastner16ti": "kastner-ti-overview", "kiefer24": "kiefer-time",
    "page93": "page-entropy", "pagewootters83": "page-wootters", "palmer26": "palmer-raqm",
    "penrose89": "PenroseEmperor", "penrose96": "Penrose1996", "rovelli02": "rovelli-partial-observables",
    "smith24hat": "smith-hat", "smith24spectre": "smith-spectre", "tegmark00": "Tegmark2000",
    "woottersz82": "wootters-zurek-cloning", "zizzi00": "zizzi-consciousness", "zizzi99": "zizzi-holography",
    "barbour26a": "BarbourLourenco2026a", "barbour26b": "BarbourLourenco2026b", "barbourlobo26": "BarbourLobo2026",
    "barbourcomplexity24": "BarbourComplexity2024", "barbourquantum23": "BarbourQuantum2023",
    "carcassibarbour21": "CarcassiAidalaBarbour2021", "hartshornphonon26": "HartshornPhonon2026", "spectremonotilepy": "spectre-monotile-py",
}

# "Section~\ref{sec:X}.N" in the paper -> a labelled subsection here
SUBSEC_LABELS = {
    ("sec:count", "A state is what can be told apart"): "hs:sec:count-state",
    ("sec:count", "Three limits the story must respect"): "hs:sec:count-limits",
    ("sec:count", "Tilings as state spaces that can be counted exactly"): "hs:sec:count-tilings",
    ("sec:time", "Zizzi's register, in numbers"): "hs:sec:zizzi",
    ("sec:erepr", "ER = EPR and the entanglement budget"): "hs:sec:erepr-budget",
    ("sec:closure", "Thermodynamic versus algorithmic information"): "hs:sec:algorithmic",  # source labels it sec:algorithmic
    ("sec:closure", "Words, semantics and the arrow of time"): "hs:sec:words",
}
DOTTED = {
    r"Section~\\ref\{sec:count\}\.2\(i\)": r"section~\\ref{hs:sec:count-limits}(i)",
    r"Section~\\ref\{sec:count\}\.2": r"section~\\ref{hs:sec:count-limits}",
    r"Section~\\ref\{sec:count\}\.3": r"section~\\ref{hs:sec:count-tilings}",
    r"Section~\\ref\{sec:time\}\.4": r"section~\\ref{hs:sec:zizzi}",
    r"Section~\\ref\{sec:erepr\}\.1": r"section~\\ref{hs:sec:erepr-budget}",
    r"Sec\.~\\ref\{sec:closure\}\.2": r"section~\\ref{hs:sec:algorithmic}",
    r"Sec\.~\\ref\{sec:closure\}\.7": r"section~\\ref{hs:sec:words}",
}


# ---- cross-references into the rest of the book (editor), applied to the paper's text ----
LINKS = [
    ("Reversible evolution then preserves the inner product and is unitary \\cite{CompleteDerivation}.",
     "Reversible evolution then preserves the inner product and is unitary \\cite{CompleteDerivation}. Appendices~\\ref{app:mechanics}--\\ref{app:edges} give the argument in the editor's words, and thesis~\\ref{pm:thesis:information} states its content: determinism-plus-reversibility and information conservation are one assumption."),
    ("The arrow must come from a boundary condition (Section~\\ref{hs:sec:closure}).",
     "The arrow must come from a boundary condition (Section~\\ref{hs:sec:closure}), or from one of the other sources the book considers: a global constraint (Part~II), irreversible absorption (Part~III), or the generic growth of structure about a Janus point, which needs no boundary condition at all (the chapter on Barbour in Part~II); thesis~\\ref{pm:thesis:time} states the limit."),
    ("A Big-Wow reduction (Section~\\ref{hs:sec:time}) is therefore a separate process, not a special case of the dynamics.",
     "A Big-Wow reduction (Section~\\ref{hs:sec:time}) is therefore a separate process, not a special case of the dynamics (thesis~\\ref{pm:thesis:measurement}); Parts~III and~IV are two theories of what that process is."),
    ("which is why she takes time from the growth of entropy rather than from a Hamiltonian (section~\\ref{hs:sec:zizzi}).",
     "which is why she takes time from the growth of entropy rather than from a Hamiltonian (section~\\ref{hs:sec:zizzi}; the arithmetic is checked in section~\\ref{mf:copying})."),
    ("On a closed triangulated surface the hat tilings of one hand are exactly one bit per vertex (cone point): $2^{12}$ tilings of sixty hats on the icosahedron. A flip is a bijection of the $2^{12}$ states.",
     "On a closed triangulated surface the hat tilings of one hand are exactly one bit per vertex (cone point): $2^{12}$ tilings of sixty hats on the icosahedron. A flip is a bijection of the $2^{12}$ states (section~\\ref{mm:register})."),
    (" S(R)\\le(|\\partial R|-1)\\ln2 .\n\\end{equation}",
     " S(R)\\le(|\\partial R|-1)\\ln2 .\n\\end{equation}\nThe count is worked in section~\\ref{mm:gauge} and set beside the one-bit cost of a measurement in section~\\ref{mf:bit}."),
    ("but no dynamics of the model prefers a direction.\n\\end{itemize}",
     "but no dynamics of the model prefers a direction (section~\\ref{mm:arrow}).\n\\end{itemize}"),
    ("\\emph{A constraint on the whole fixes each part, with no signal passing between them.}",
     "\\emph{A constraint on the whole fixes each part, with no signal passing between them.} This is the form of Adlam's all-at-once law (Part~II) in a setting where nothing is quantum and nothing is causal; the tiling's version is in section~\\ref{mm:ribbons}."),
    ("with loop value $d=2$ \\cite{hr-gauging-monotile}.",
     "with loop value $d=2$ \\cite{hr-gauging-monotile} (section~\\ref{mm:spins})."),
    ("the best physical reply to the decoherence objection that ionic superpositions in a warm brain decohere in $10^{-13}$--$10^{-20}\\,$s against dynamics at \\SIrange{1}{100}{ms} \\cite{Tegmark2000}.",
     "the best physical reply to the decoherence objection that ionic superpositions in a warm brain decohere in $10^{-13}$--$10^{-20}\\,$s against dynamics at \\SIrange{1}{100}{ms} \\cite{Tegmark2000}; the objection and the replies to it for Orch~OR are in section~\\ref{orr:sec:evidence}."),
    ("The mean zero density is $\\frac1{2\\pi}\\ln\\frac T{2\\pi}$.\n\\end{prop}",
     "The mean zero density is $\\frac1{2\\pi}\\ln\\frac T{2\\pi}$.\n\\end{prop}\nThat $N(T)$ is a phase-space area divided by $2\\pi\\hbar$ is the same counting of states that gives mechanics its symplectic structure (thesis~\\ref{pm:thesis:information}, section~\\ref{pm:sec:count}); here the count is of eigenvalues, there of distinguishable states."),
    ("and the inflation factor $4+\\sqrt{15}$ is the fundamental unit of $\\mathbb Z[\\sqrt{15}]$ (the smallest solution of $x^2-15y^2=1$), so tile counts at successive levels obey an integer recurrence as primes obey the explicit formula.",
     "and the inflation factor $4+\\sqrt{15}$ is the fundamental unit of $\\mathbb Z[\\sqrt{15}]$ (the smallest solution of $x^2-15y^2=1$), so tile counts at successive levels obey an integer recurrence as primes obey the explicit formula. The same unit closes the Kasner orbit of section~\\ref{mf:kasner}, and the same rigidity is what Part~II will call a constraint on a whole mosaic."),
    ("Speed times size is bounded by a constant.",
     "Speed times size is bounded by a constant. The philosophical point was made in the Stockton chapter from hypnosis and psychedelics: a unified self is assembled, not given, and here the assembly has a frame rate."),
    ("The Penrose--Hameroff identification of $10^9$ tubulins ($\\sim\\SI{1.8e-13}{kg}$) with a \\SI{25}{ms} moment \\cite{HameroffPenrose2014} differs from this scaling by two to seven orders of magnitude; the scaling is a guide, not a prediction.",
     "The Penrose--Hameroff identification of $10^9$ tubulins ($\\sim\\SI{1.8e-13}{kg}$) with a \\SI{25}{ms} moment \\cite{HameroffPenrose2014} differs from this scaling by two to seven orders of magnitude; the scaling is a guide, not a prediction. Part~IV presents the proposal and its standing; the Gran Sasso bound on the parameter $a$ used here is the one experiment that bears on the mechanism."),
    ("Adlam uses the analogy to separate quantum mechanics being right for each observer's own predictions from its being right for joint predictions across observers \\cite{adlam-black-holes-friend}.",
     "Adlam uses the analogy to separate quantum mechanics being right for each observer's own predictions from its being right for joint predictions across observers \\cite{adlam-black-holes-friend}; the four pieces of arithmetic under her discussion, the Frauchiger--Renner state, Page's curve, monogamy and the final-state condition, are checked in section~\\ref{mf:frames}."),
    ("Omega can \\emph{be} $10^{122}$ bits without any sub-mind being able to \\emph{read} them.",
     "Omega can \\emph{be} $10^{122}$ bits without any sub-mind being able to \\emph{read} them. Discernibility relative to an internal reference is the subject of section~\\ref{mf:discernibility}, and the hyperuniform counting behind the boundary law is section~\\ref{mm:windows}."),
    ("An Omega mind saturating that ceiling would have exactly enough capacity to carry the specification of Alpha, in the Boltzmann sense.",
     "An Omega mind saturating that ceiling would have exactly enough capacity to carry the specification of Alpha, in the Boltzmann sense. The Boltzmann reading is not the only one: Barbour's relational programme (Part~II) holds that the uniform early universe is the most probable shape for structure to grow out of, so that there is no deficit to explain; claim~\\ref{jb:claim:past} says what that would do to this section."),
    ("the conditional states evolve, and without the clock the qubit is in a stationary diagonal state.",
     "the conditional states evolve, and without the clock the qubit is in a stationary diagonal state; the example is computed and checked in section~\\ref{mf:frames}."),
    ("in it Omega is the universe's final absorber.",
     "in it Omega is the universe's final absorber (Part~III presents the interpretation; section~\\ref{mf:waves} the two facts under it)."),
    ("The tiling shows that the form is consistent, not that nature has it \\stC.",
     "The tiling shows that the form is consistent, not that nature has it \\stC. The oscillator computation is checked in section~\\ref{mf:time}, and the taxonomy of section~\\ref{mf:independence} is where the words all-at-once, retrocausal and superdeterministic are fixed."),
    ("The two are reconciled only if the hidden entanglement lives in degrees of freedom outside those whose decoherence defines the arrow, a restriction on where in Alpha the shared registers may sit, or if the Big-Wow frame is exempt by fiat \\stF.",
     "The two are reconciled only if the hidden entanglement lives in degrees of freedom outside those whose decoherence defines the arrow, a restriction on where in Alpha the shared registers may sit, or if the Big-Wow frame is exempt by fiat \\stF. Thesis~\\ref{pm:thesis:time} lists the other places an arrow can come from, and the Barbour chapter of Part~II gives one that needs no initial condition on entanglement."),
    ("The portion of Omega's choices tied to Alpha is bounded by Proposition~\\ref{hs:prop:budget}(c).",
     "The portion of Omega's choices tied to Alpha is bounded by Proposition~\\ref{hs:prop:budget}(c). The CHSH computations with and without independence are in section~\\ref{mf:independence}, and Palmer's proposal is examined in section~\\ref{mf:rational}."),
    ("Whether a copied record has ``the same organization'' as what was measured is where the arithmetic stops and the postulate begins \\stF.",
     "Whether a copied record has ``the same organization'' as what was measured is where the arithmetic stops and the postulate begins \\stF. The three parts of the proposition are checked in section~\\ref{mf:copying}."),
    ("The size of the cost is not in dispute; halving the range of a uniform distribution lowers its entropy by $\\ln2$ (Proposition~\\ref{hs:prop:count}c with $J=2$), the entropy of one tiling bit and the bound per cut edge in Eq.~\\eqref{hs:eq:gauss}.",
     "The size of the cost is not in dispute; halving the range of a uniform distribution lowers its entropy by $\\ln2$ (Proposition~\\ref{hs:prop:count}c with $J=2$), the entropy of one tiling bit and the bound per cut edge in Eq.~\\eqref{hs:eq:gauss}; section~\\ref{mf:bit} states the same cost in five languages."),
    ("Penrose proposes a collapse that is \\emph{neither} random \\emph{nor} computable \\cite{PenroseEmperor}, a strong hypothesis that is not established, and the arguments that insight requires it are contested.",
     "Penrose proposes a collapse that is \\emph{neither} random \\emph{nor} computable \\cite{PenroseEmperor}, a strong hypothesis that is not established, and the arguments that insight requires it are contested (section~\\ref{orr:sec:godel})."),
    ("\\emph{Co-creation} is the right word:",
     "\\emph{Co-creation} is the right word, and it is the Stockton thesis (thesis~\\ref{st:thesis:relational}) in the vocabulary of constraints:"),
    ("Penrose's conformal cyclic cosmology, where the remote future of one aeon is the Big Bang of the next \\cite{penrose10};",
     "Penrose's conformal cyclic cosmology, where the remote future of one aeon is the Big Bang of the next \\cite{penrose10}; Barbour's Janus point, where the arrow runs both ways from a most-uniform middle and the beginning needs no explanation (Part~II);"),
]


def apply_links(t: str) -> str:
    for a, b in LINKS:
        assert a in t, ("link anchor missing", a[:60])
        t = t.replace(a, b, 1)
    return t


def strip_story(t: str) -> str:
    return re.sub(r"\\begin\{story\}.*?\\end\{story\}\s*", "", t, flags=re.S)


def rename_labels(t: str) -> str:
    for pre in ("sec", "prop", "eq", "post", "fig", "tab", "rem"):
        t = re.sub(r"\\(label|ref|eqref)\{%s:" % pre, r"\\\1{hs:%s:" % pre, t)
    return t


def remap_cites(t: str) -> str:
    def fix(m: re.Match) -> str:
        keys = [KEYMAP.get(k.strip(), k.strip()) for k in m.group(1).split(",")]
        return "\\cite{" + ",".join(keys) + "}"
    return re.sub(r"\\cite\{([^}]*)\}", fix, t)


def envs(t: str) -> str:
    t = t.replace("\\begin{proposition}", "\\begin{prop}").replace("\\end{proposition}", "\\end{prop}")
    return t


def label_subsections(t: str) -> str:
    for (_, title), lab in SUBSEC_LABELS.items():
        head = "\\subsection{%s}" % title
        if head + "\\label{" in t:
            continue  # the source already labels it (renamed to hs: below)
        t = t.replace(head, head + "\\label{%s}" % lab)
    for a, b in DOTTED.items():
        t = re.sub(a, b, t)
    return t


def sections(body: str) -> dict[str, str]:
    parts = re.split(r"(?=\\section\{)", body)
    out = {}
    for p in parts[1:]:
        m = re.match(r"\\section\{([^}]*)\}", p)
        out[m.group(1)] = p
    return out


def demote(t: str) -> str:
    """The paper's \\section becomes a chapter section with the same heading (kept); nothing to change."""
    return t


def condense_zizzi(t: str) -> str:
    """Keep items (ii) and (v) of the Zizzi subsection; point to Part V for the rest."""
    start = t.index("\\subsection{Zizzi's register, in numbers}")
    end = t.index("\\section{", start) if "\\section{" in t[start:] else len(t)
    block = t[start:end]
    m = re.search(r"\\begin\{enumerate\}\[label=\(\\roman\*\)\](.*?)\\end\{enumerate\}", block, flags=re.S)
    items = re.split(r"\\item ", m.group(1))[1:]
    keep = [it for it in items if it.startswith("\\emph{The threshold is self-consistent.}") or it.startswith("\\emph{Today.}")]
    new_enum = ("\\begin{enumerate}[label=(\\roman*)]\n\\item " + "\\item ".join(keep) + "\\end{enumerate}")
    block2 = block[:m.start()] + new_enum + block[m.end():]
    block2 = block2.replace(
        "The arithmetic of both papers can be checked, and the checks sharpen the story in five ways.",
        "The arithmetic of both papers is checked in the chapter \\emph{A Register That Grows} (section~\\ref{mf:copying}), which also shows that $10^9$ is a step index for a register of $10^{18}$ qubits, that the quantum and horizon entropies differ by the factor $4\\ln2$, and that the growth of the register is an isometry and not a unitary. Two further points matter here.")
    return t[:start] + block2 + t[end:]


BRIDGE_A = r"""
% ---- bridge (editor): how this chapter sits in the book ----
\section{Why this chapter opens the book}\label{hs:sec:why}
The previous chapter proposed that a self is established by a relation to what it is not, and promised that the proposal was the shape of a problem in physics. This chapter and the two that follow make the promise concrete by the crudest possible method: they take the proposal to the largest scale there is and ask what it costs. A mind that is two machines until they merge; a mind whose existence at the end of time is fixed by a correlation with the beginning; a mind whose free choices are bounded by what it shares with something it never signals to. Each of these is \emph{I am because you are} with numbers attached, and the numbers are the point. Where the Stockton chapter argued, these chapters count.

The three limits listed in section~\ref{hs:sec:count-limits} are the ones Part~II will derive from the Assumptions of Physics programme and state as theses: no arrow (thesis~\ref{pm:thesis:time}), no measurement (thesis~\ref{pm:thesis:measurement}), and, in the form of a register that grows, the fact that deterministic reversible evolution describes one system of fixed size and nothing else. The tilings of section~\ref{hs:sec:count-tilings} are worked in full in Part~VI. A reader who wants the foundations before the thought experiment can read Part~II first and return; the chapters are written so that either order works, and the status tags say at every step which claims are established, which are live hypotheses, and which the thought experiment simply needs.
"""

BRIDGE_B = r"""
% ---- bridge (editor) ----
\section{What this chapter adds to the philosophy}\label{hs:sec:bridge-b}
Three things in this chapter will recur. The speed--size trade-off of section~\ref{hs:sec:speedsize} is the physical form of the observation, made in the Stockton chapter from hypnosis and psychedelics, that a unified self is not given but assembled: a mind has a frame rate set by how long its parts take to reach one another, and below that scale there are only patches. The coherent-mass table of section~\ref{hs:sec:coherent} takes Penrose's reduction time seriously enough to compute with it, and finds that a planet-sized body cannot be one superposition; this is the quantitative reason that Part~V's Orch~OR must be a theory of patches, and that Zizzi's cosmological version (Part~V, section~\ref{mf:copying}) must fix its threshold by something other than the reduction time. And the rigidity remark of section~\ref{hs:sec:rigid} is the first appearance of an idea that Part~III will state as Adlam's: a global condition that forbids every local move. Here it is a property of two mathematical objects, the zeros of a function and an aperiodic tiling; there it will be a proposal about what a law is.
"""

BRIDGE_C = r"""
% ---- bridge (editor) ----
\section{Where this chapter meets the rest of the book}\label{hs:sec:bridge-c}
The closure argued for here is a position on each of the five questions the book's final Part uses to compare its programmes, and it is worth saying which.

On \emph{laws}, the closure is all-at-once in Adlam's sense (Part~III, and the taxonomy of section~\ref{mf:independence}): a condition on the whole history, with a future input requirement and no signal to the past. On the \emph{state}, it is relational in the Page--Wootters sense of section~\ref{hs:sec:pw}, which is the same construction that the chapter \emph{Described Relative to What} works for a clock of four ticks (section~\ref{mf:frames}). On \emph{measurement}, it takes the collapse to hand on a record and never a clone, which is the content of the chapter \emph{A Register That Grows} (section~\ref{mf:copying}) stated as a design rule. On the \emph{arrow of time}, it makes the low-entropy boundary an input, exactly as thesis~\ref{pm:thesis:time} says any reversible dynamics must; and it owns the tension between a hidden entanglement at the beginning and an arrow defined by growing entanglement. On the \emph{experimenter}, finally, it is the one place in the book where a mind is a physical system with a budget: the Stockton chapter's claim that a self needs an other becomes Proposition~\ref{hs:prop:budget}, in which the part of Omega that is Omega's own, and the part it shares with Alpha, are the same bits counted twice, so that what makes it a self is also what it cannot read without spending.

The pancake of section~\ref{hs:sec:pancake} is where the book's threads cross most densely: the Weyl-flat beginning is Penrose's (Part~IV), the removal of scale is Barbour's (Part~II), the register with no locally readable bit is the tilings' (Part~V, section~\ref{mm:gauge}), the reflected minority of one in $\varphi^4+1$ is a count of the kind Appendices~\ref{app:mechanics}--\ref{app:edges} make fundamental, and the two sides born together are the Stockton thesis as cosmology. Every one of its postulates is tagged~\stF, and the ledger says what would change each.

On free will the chapter is deliberately modest. Proposition~\ref{hs:prop:noncomp} is a reminder that Penrose's argument in Part~V (section~\ref{orr:sec:godel}) needs more than non-computability, since randomness supplies that for free; what it needs is a process that is neither random nor computable, and the thought experiment keeps that as a postulate rather than a result. The curriculum's unit on free will is the place to take the question further.
"""


def chapter(name: str, abstract: str, keywords: str, body: str, sources: str) -> None:
    text = ("% Chapter source for Part I. Label prefix: hs:. Adapted by tools/import_hidden_state.py from\n"
            "% sources/the_hidden_state.tex (B. Hartshorn, \"Counting the Mind at Both Ends of Time\"): the paper's narrative\n"
            "% boxes are dropped and the Zizzi subsection shortened; bridging sections are marked.\n"
            "\\begin{abstract}\n" + abstract + "\n\\keywords{" + keywords + "}\n\\end{abstract}\n\n" + body + "\n" + sources + "\n")
    (OUT / (name + ".tex")).write_text(text, encoding="utf-8")
    print("wrote", name, len(text.split()), "words")


def main() -> None:
    src = SRC.read_text(encoding="utf-8")
    body = src[src.index("\\begin{document}"):src.index("\\begin{thebibliography}")]
    body = body[body.index("\\end{abstract}") + len("\\end{abstract}"):]
    body = strip_story(body)
    body = label_subsections(body)
    body = rename_labels(body)
    body = remap_cites(body)
    body = envs(body)
    body = apply_links(body)
    body = body.replace("\\appendix\n\\section{Computations}", "\\section{Computations}\\label{hs:sec:computations}")
    body = re.sub(r"%=+\n", "", body)
    body = body.replace("\\end{proof}\n", "\\end{proof}\n\n")
    body = body.replace("All numbers were computed explicitly (Appendix).", "All numbers were computed explicitly (section~\\ref{hs:sec:computations}).")
    body = body.replace("a fictional postulate the story needs.", "a fictional postulate the thought experiment needs.")
    body = body.replace("the story's", "the thought experiment's").replace("The story's", "The thought experiment's").replace("the story ", "the thought experiment ")
    secs = sections(body)

    # ---- chapter 2: the thought experiment and the thread
    intro = secs["Introduction"].replace("\\section{Introduction}", "\\section{The premise}\\label{hs:sec:premise}")
    intro = intro.replace("Section~\\ref{hs:sec:count} states the counting principles once, following Carcassi's derivation of mechanics from assumptions about states \\cite{CompleteDerivation,ReversePhysics} and a set of exactly countable models on the aperiodic monotiles \\cite{hr-gauging-monotile,hartshorn-romanov}; later sections refer back to it.",
                          "Section~\\ref{hs:sec:count} states the counting principles once, following Carcassi's derivation of mechanics from assumptions about states \\cite{CompleteDerivation,ReversePhysics}, which Part~II presents in full, and a set of exactly countable models on the aperiodic monotiles \\cite{hr-gauging-monotile,hartshorn-romanov}, which Part~VI presents; the later chapters refer back to it.")
    intro = intro.replace("The story has a closed ontological circle:", "The thought experiment, told at length in the paper from which these three chapters are taken, has a closed ontological circle:")
    count = secs["Counting states"]
    count = count.replace("Three limits the story must respect", "Three limits the thought experiment must respect")
    count = count.replace("each omission is a place where the story needs an extra ingredient", "each omission is a place where the thought experiment needs an extra ingredient")
    chapter("hidden_premise",
            "A thought experiment at the largest scale: two planetary quantum computers run one computation, implode into strange quark matter, are joined by a wormhole, and reduce together into a single mind whose end state is entangled with the low-entropy beginning of the universe, without any signal to the past. This chapter states the premise and the design constraint, fixes the status tags used throughout ([E] established, [C] conjectural, [F] fictional postulate), and sets out the one thread that runs through every stage, counting states: a deterministic reversible evolution is a bijection and conserves a count, so it can supply neither a measurement nor an arrow of time nor the growth of a register. Finite models on the aperiodic monotiles, in which states can be counted exactly, give the thread something to hold.",
            "Thought experiment $\\cdot$ Counting states $\\cdot$ Reversibility $\\cdot$ Isometry $\\cdot$ Aperiodic order",
            intro + "\n" + count + BRIDGE_A,
            "\\section*{Sources}\nThis chapter and the two that follow are adapted from the author's paper \\emph{Counting the Mind at Both Ends of Time}, whose narrative passages are omitted here; its bibliography is merged into the book's. Carcassi et al.~\\cite{CompleteDerivation,ReversePhysics}; the monotile papers~\\cite{smith-hat,smith-spectre} and models~\\cite{hr-gauging-monotile,hartshorn-romanov}.")

    # ---- chapter 3: substrate, ceilings, anatomy, time
    cfl = secs["Strange quark matter and the CFL phase"]
    comp = secs["Computing inside a color superconductor"]
    rie = secs["The Riemann core: mathematics as anatomy"]
    rie = rie.replace("RH is unproven, and the story's proof is a fictional premise \\stF; everything below it is standard mathematics unless marked.",
                      "The Riemann Hypothesis is unproven, and the thought experiment's proof of it is a fictional premise \\stF; everything below is standard mathematics unless marked. The conceit, stated once, is that a mind whose weights locked around such a proof would have the zeros as organs and the primes as a vascular system; what follows is the mathematics the conceit borrows.")
    rie = rie.replace("\\begin{remark}[two rigid bodies]\\label{hs:rem:rigid}", "\\begin{remark}[two rigid bodies]\\label{hs:rem:rigid}\\label{hs:sec:rigid}")
    time = condense_zizzi(secs["Time, frames, and the speed of a mind this size"])
    time = time.replace("\\subsection{The speed--size trade-off}", "\\subsection{The speed--size trade-off}\\label{hs:sec:speedsize}")
    time = time.replace("\\subsection{How much matter can stay coherent?}", "\\subsection{How much matter can stay coherent?}\\label{hs:sec:coherent}")
    time = time.replace("In what follows ``$10^9$ registers'' is the story's Big-Wow frame size;", "In what follows ``$10^9$ registers'' is the thought experiment's Big-Wow frame size;")
    chapter("hidden_substrate",
            "What a mind of this kind would be made of, how fast it could think, and what its mathematics would look like from inside. The chapter derives the equation of state, stability window and mass--radius relation of self-bound colour--flavour-locked strange quark matter; takes the superfluid vortices of that phase as a register and reads them through the Temperley--Lieb algebra of the tiling models, which says which level of anyon a universal computer needs; states three computational ceilings and the speed--size trade-off that bounds any unified thought; computes how much matter a Di\\'osi--Penrose reduction lets stay coherent for a given frame rate; and recasts the Riemann zeros as counted by a phase-space area, with random-matrix statistics, the explicit formula checked numerically, and a remark on why a zero and a Spectre tile are rigid in the same way.",
            "Strange quark matter $\\cdot$ Topological computation $\\cdot$ Speed limits $\\cdot$ Objective reduction $\\cdot$ Riemann zeros",
            cfl + "\n" + comp + "\n" + rie + "\n" + time + BRIDGE_B,
            "\\section*{Sources}\nAdapted from the author's \\emph{Counting the Mind at Both Ends of Time}. The physics of strange matter and colour superconductivity follows the reviews~\\cite{weber05,asrs08}; topological computation~\\cite{nayak08}; the Riemann material~\\cite{schumayer11,berrykeating99,rudnicksarnak96}; objective reduction~\\cite{Penrose1996,Diosi1987,Donadi2021}. All numbers were recomputed for the paper (section~\\ref{hs:sec:computations}).")

    # ---- chapter 4: closing the loop
    erepr = secs["The twin cores and the wormhole"]
    cap = secs["How large can a mind become?"]
    pancake = secs["A flat beginning: the pancake at the Janus point"]
    clo = secs["Closing the loop without time travel"]
    clo = clo.replace("\\subsection{Time as entanglement}", "\\subsection{Time as entanglement}\\label{hs:sec:pw}")
    free = secs["Free will in a closed universe"]
    disc = secs["Discussion"].replace("\\section{Discussion}", "\\section{Discussion and open problems}")
    disc = disc.replace("The story's structure has predecessors:", "The closure's structure has predecessors:")
    comp_app = secs["Computations"]
    chapter("hidden_closure",
            "How the end of time could be correlated with its beginning without a message to the past, and what the beginning might have been. The chapter prices a long-lived micro-wormhole in ebits and shows what a bridge cannot do (no signalling); builds a ladder of information capacities to the cosmic horizon and explains, with the Gauss-law model of the tilings, why the largest mind is a boundary phenomenon; shows that a near-copy of the first conscious event cannot arise by recurrence and must be forced; sets out, as postulates with the mathematics under each, a picture of the Big Bang as a flat aperiodic register on which the two time directions, the two kinds of flipped tile and the two signs of charge are born together; and then makes the closure precise: the Past Hypothesis as an information deficit, Zurek's distinction between thermodynamic and algorithmic information, Page--Wootters time as clock correlation, two-boundary precedents and what a final state may be, Barbour's Janus-point alternative to the Past Hypothesis, a monogamy budget that caps the shared entanglement at twice the entropy of the beginning, what can be copied across a collapse, and the thermodynamics of choosing a word. It closes with free will in such a universe and a ledger of every claim's status.",
            "Entanglement $\\cdot$ Past Hypothesis $\\cdot$ Page--Wootters $\\cdot$ Monogamy $\\cdot$ Free will",
            erepr + "\n" + cap + "\n" + pancake + "\n" + clo + "\n" + free + BRIDGE_C + "\n" + disc + "\n" + comp_app,
            "\\section*{Sources}\nAdapted from the author's \\emph{Counting the Mind at Both Ends of Time}. ER=EPR~\\cite{maldacena03,maldacenasusskind13,vanraamsdonk10}; the entropy of the universe~\\cite{egan10,lloyd02}; Page--Wootters~\\cite{page-wootters,hoehn21}; two-boundary formalisms~\\cite{aharonov64,horowitz-maldacena,kastner-ti-overview}; Adlam~\\cite{adlam-retrocausality,ahhp-taxonomy}; cloning~\\cite{wootters-zurek-cloning,barnum-broadcasting,daffertshofer-classical-cloning}; thermodynamics of information~\\cite{landauer61,bennett82,sagawa08,kastner-demon,kolchinsky18}; the Free Will Theorem~\\cite{conwaykochen06}.")

    # ---- bibliography: append entries the paper alone needs
    have = set(re.findall(r"\\bibitem\{([^}]+)\}", REFS.read_text(encoding="utf-8")))
    bib = src[src.index("\\begin{thebibliography}"):src.index("\\end{thebibliography}")]
    items = re.findall(r"\\bibitem\{([^}]+)\}([^\n]*)", bib)
    add = []
    for k, rest in items:
        key = KEYMAP.get(k, k)
        if key in have:
            continue
        rest = re.sub(r"\s*\\href\{[^}]*\}\{([^}]*)\}", r" \1", rest)  # plain doi text; hyperref is hidelinks here
        add.append("\\bibitem{%s}%s" % (key, rest))
        have.add(key)
    if add:
        t = REFS.read_text(encoding="utf-8")
        marker = "% ---- entries from the paper Counting the Mind at Both Ends of Time (sources/the_hidden_state.tex) ----"
        block = ("" if marker in t else "\n" + marker + "\n") + "\n".join(add) + "\n"
        t = t.replace("\\end{thebibliography}", block + "\\end{thebibliography}")
        REFS.write_text(t, encoding="utf-8")
        print("bibliography: added", len(add), "entries")


if __name__ == "__main__":
    main()
