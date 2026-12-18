#!/usr/bin/env python3
"""Import the hand-written sections of github.com/crustos/metaphysics into this book.

Sources (written by Brent Hartshorn and Tristan Romanov for the combined "micro" book of that repository):
  book/micro_philosophy.tex   twelve subsections of philosophy of physics around the derivation
  book/micro_primer.tex       the primer: counting, area and tiles
  book/micro_monotile.tex     the monotile models in brief

The script cuts the subsections by label, re-points references that went to that book's appendices
(mc:*, mm:*, generated sec:*) to this book's chapters, adds the figures the text refers to with the
captions of the generated paper, and writes the chapters listed in CHAPTERS. Prose is kept as written;
the wrapping (abstract, keywords, opening and closing paragraphs) is in this file.

    python3 tools/import_metaphysics.py /path/to/metaphysics
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "chapters"

# References into the micro book's appendices -> this book's sections.
REMAP = {
    r"Section~\\ref\{mf:philosophy\} asks what the same ideas mean; this one says what they are\.": "The chapters of Parts~III to~V ask what the same ideas mean; this one says what they are.",
    r"Appendix~\\ref\{mc:counting\}": r"section~\\ref{pm:sec:count}",
    r"Appendix~\\ref\{mc:classical\}": r"section~\\ref{pm:sec:count}",
    r"Appendix~\\ref\{mc:information\}": r"thesis~\\ref{pm:thesis:information}",
    r"Appendix~\\ref\{mc:quantum\}": r"section~\\ref{pm:sec:mereology}",
    r"Appendix~\\ref\{mc:relativity\}": r"section~\\ref{pm:sec:count}",
    r"Appendix~\\ref\{mc:states\}": r"section~\\ref{pm:sec:topology}",
    r"Appendix~\\ref\{mc:boosts\}": r"section~\\ref{pm:sec:count}",
    r"App\.~\\ref\{mc:counting\}": r"\\S\\ref{pm:sec:count}",
    r"App\.~\\ref\{mc:classical\}": r"\\S\\ref{pm:sec:count}",
    r"App\.~\\ref\{mc:information\}": r"thesis~\\ref{pm:thesis:information}",
    r"App\.~\\ref\{mc:quantum\}": r"\\S\\ref{pm:sec:mereology}",
    r"Appendix~\\ref\{mm:(\w+)\}": r"section~\\ref{mm:\1}",
    r"App\.~\\ref\{mm:(\w+)\}": r"\\S\\ref{mm:\1}",
    r"Section~\\ref\{mf:(\w+)\}": r"section~\\ref{mf:\1}",
    r"Sections~\\ref\{mf:(\w+)\}": r"sections~\\ref{mf:\1}",
    r"Section~\\ref\{mm:(\w+)\}": r"section~\\ref{mm:\1}",
    # generated-paper sections that do not exist here
    r"\s*\(Section~\\ref\{sec:kb\}\)": "",
    r"\s*\(Section~\\ref\{sec:sp-figures\}\)": "",
    r"\s*\(Section~\\ref\{sec:hat\}\)": "",
    r"Section~\\ref\{sec:tilings\} reads": "The knowledge base reads",
    r"Section~\\ref\{sec:related\} sets this": "The knowledge base sets this",
    r"\(Figure~\\ref\{fig:sp-\w+\}\)": "",
    r" \(Figure~\\ref\{fig:ct-chair\}\)": "",
    r"Appendix~\\ref\{app:hr\}": "the knowledge-base paper",
    r"in Section~\\ref\{mf:copying\}": r"in section~\\ref{mf:copying}",
}

FIG = {
    "fig:ph-exchange": ("fig_ph_exchange.pdf", r"Labels and exchange. (a)~Two particles in $N$ levels: $N(N+1)/2$ symmetric and $N(N-1)/2$ antisymmetric states make up the $N^2$. (b)~The intensity for two identical spinless particles, with a model amplitude: the exchange term doubles it at $90^\circ$ for the symmetric state and removes it for the antisymmetric one."),
    "fig:ct-relational": ("fig_ct_relational.pdf", r"Relative descriptions. (a)~Wigner's friend: the entropy of the system is zero relative to the friend and up to $\ln2$ relative to Wigner; in the conjugate basis the records agree with probability $\tfrac12+ab$, which a mixture cannot give. (b)~Positions relative to a reference of spread $\sigma_1$: two independent systems acquire mutual information, zero only for a sharp reference."),
    "fig:ph-allatonce": ("fig_ph_allatonce.pdf", r"All at once, and the conjugate point. (a)~The paths of the harmonic oscillator fixed by $q(0)=0$ and $q(T)=1$: as $T$ approaches $\pi/\omega$ the path's amplitude grows without bound. (b)~The derivative $\partial q_T/\partial p_0$ vanishes at the conjugate points (dots), where the end conditions cannot be met or are met by a family; the inset shows three different paths of a Lagrangian linear in the velocity with exactly the same action, so no end condition chooses one."),
    "fig:ph-waves": ("fig_ph_waves.pdf", r"Retarded and advanced. (a)~The two Green functions of the one-dimensional wave equation, one in each light cone. (b)~A Schr\"odinger packet $\psi(x,2)$ and the time reverse of its conjugate, $\psi^*(x,-2)$: for real symmetric initial data they coincide, and with a momentum kick they do not (red)."),
    "fig:ph-kasner": ("fig_ph_kasner.pdf", r"Kasner exponents. (a)~The exponent triples of the closed Mixmaster orbit of $3+\sqrt{15}$ on the Kasner circle, the intersection of the plane $\sum p_i=1$ with the sphere $\sum p_i^2=1$; the squares mark the pure axes. (b)~The exponents against epoch, repeating after seven epochs."),
    "fig:ph-rational": ("fig_ph_rational.pdf", r"Rational states, after~\cite{palmer-raqm}. (a--c)~The points of the level-$L$ sphere in the coordinates $(\phi/2\pi,\cos\theta)$, in which area is uniform: $L-1$ circles of $L$ points and the two poles (red), on a grid of $L^2$ equal cells. (d)~The twelve directions at multiples of $30^\circ$: eight have a rational cosine (Niven's theorem) and four have $\pm\sqrt3/2$; the numbers count the edges of the Spectre in each direction."),
    "fig:hr-tile": ("fig_hr_tile.pdf", r"The tile and the levels. (a)~The Spectre, $\mathrm{Tile}(1,1)$, and the Hat, $\mathrm{Tile}(1,\sqrt3)$: fourteen edges each, one flat vertex (dot), areas $3+3\sqrt3$ and $8\sqrt3$. (b)~Dimension of the gauge-invariant space of twelve spin-$\tfrac12$ punctures at level $k$, the closed twelve-step walks on a path; it reaches the Catalan number $132$."),
    "fig:hr-bounds": ("fig_hr_bounds.pdf", r"Two bounds. (a)~The ratio $R_n/\lambda^n$ of the radius of a hole to the length factor, from the recursion $R_{n+1}=R_n+r\lambda^n+D\lambda^{n+1}$ with $r=10$, $D=3.5$: it rises to the fixed point $10.98$. (b)~Configurations of the parities of $n$ cut edges: $2^n$ in all and $2^{n-1}$ at fixed enclosed charge, so the entropy is at most $(n-1)\ln2$."),
    "fig:ct-variance": ("fig_ct_variance.pdf", r"Fluctuations of a count. (a)~One dimension: the variance of the number of points in a window of length $L$ for independent points (a volume law), the integers ($f(1-f)\le\tfrac14$, dashed bound) and the Fibonacci chain (bounded). (b)~The square lattice in a disc: the variance scatters about a line proportional to the perimeter, far below $\pi R^2$."),
    "fig:ct-window": ("fig_ct_window.pdf", r"The edge of the window. (a)~On the integers a sharp window has variance up to $\tfrac14$ at any size; a Gaussian window has $4\pi R^2e^{-4\pi^2R^2}$, far below the value for independent points. (b)~The entropy of the count on the integers never exceeds $\ln2$, one bit, while for independent points it grows as $\tfrac12\ln L$."),
    "fig:ct-flow": ("fig_ct_flow.pdf", r"The Spectre--Hat flow with $\omega_0=60^\circ$. (a)~The outlines for the two values of the bit at $\tau=0,\tfrac12,1$; at the Hat they are one polygon. (b)~The two areas $A(1,b)\pm h$ and their difference $2ah$, which closes at $\tau=1$: two states become one."),
}


def figure(label: str) -> str:
    f, cap = FIG[label]
    return ("\\begin{figure}[htbp]\\centering\n\\includegraphics[width=\\linewidth]{figures/%s}\n\\caption{%s}\\label{%s}\n\\end{figure}\n" % (f, cap, label))


def subsections(text: str) -> dict[str, str]:
    """Split a micro file into its \\subsection blocks keyed by label; the key 'head' is the text before the first."""
    parts = re.split(r"(?=\\subsection\{)", text)
    out = {"head": parts[0]}
    for p in parts[1:]:
        m = re.search(r"\\label\{(\w+:\w+)\}", p)
        out[m.group(1)] = p
    return out


def demote(block: str) -> str:
    """\\subsection -> \\section (the micro files are one \\section each; here each file is a chapter)."""
    return block.replace("\\subsection{", "\\section{").replace("\\paragraph{", "\\paragraph{")


def remap(text: str) -> str:
    for a, b in REMAP.items():
        text = re.sub(a, b, text)
    return text


def place_figures(text: str) -> str:
    """Insert each figure environment after the paragraph that first refers to it."""
    for label in FIG:
        if ("\\ref{%s}" % label) in text and ("\\label{%s}" % label) not in text:
            i = text.index("\\ref{%s}" % label)
            j = text.find("\n\n", i)
            j = len(text) if j == -1 else j
            text = text[:j] + "\n\n" + figure(label) + text[j:]
    return text


def chapter(name: str, abstract: str, keywords: str, opening: str, blocks: list[str], closing: str, label_note: str) -> None:
    body = "\n".join(demote(b) for b in blocks)
    body = place_figures(remap(body))
    text = (
        "% " + label_note + "\n"
        "% Adapted by tools/import_metaphysics.py from book/micro_*.tex of github.com/crustos/metaphysics (B. Hartshorn and\n"
        "% T. Romanov). The prose is theirs as written there; references into that book's appendices are re-pointed here.\n"
        "\\begin{abstract}\n" + abstract + "\n\\keywords{" + keywords + "}\n\\end{abstract}\n\n" + opening + "\n\n" + body + "\n" + closing + "\n"
    )
    (OUT / (name + ".tex")).write_text(text, encoding="utf-8")
    print("wrote", name, len(text.split()), "words")


def main(src: Path) -> None:
    ph = subsections((src / "book/micro_philosophy.tex").read_text(encoding="utf-8"))
    pr = (src / "book/micro_primer.tex").read_text(encoding="utf-8")
    mm = subsections((src / "book/micro_monotile.tex").read_text(encoding="utf-8"))

    chapter(
        "relational",
        "Four questions on which the derivation and Emily Adlam's recent work meet, each with a small model in which the property at issue can be counted: whether two things can differ only in number (Leibniz, and quantum indiscernibility); whether permuting the labels of identical particles is physical (a caution of Kastner's); what it means to describe a system relative to another, with Wigner's friend worked out in two lines of arithmetic; and what a theory with relational observables predicts, with a clock of four ticks and a change of quantum reference frame. Every computation is checked in the knowledge base of the metaphysics repository and listed in the appendix. The chapter is a map and not an argument: the connections are ours, and the authors need not accept them.",
        "Discernibility $\\cdot$ Identical particles $\\cdot$ Relational quantum mechanics $\\cdot$ Wigner's friend $\\cdot$ Reference frames",
        "The thesis of the opening chapter, that a self is established by a relation to what it is not, has a counterpart in physics that is older and more precise: that a state is a description of one system relative to another. This chapter follows that idea through four of Emily Adlam's recent papers and one of Ruth Kastner's, and sets each beside the derivation of Part~II and, where a finite model helps, beside the tilings of Part~VI. We read most of these works through abstracts or automated summaries, as the sources note at the end says, and each connection drawn here is ours.",
        [ph["mf:discernibility"], ph["mf:labels"], ph["mf:relational"], ph["mf:frames"]],
        "\\section*{Sources}\nAdlam on indiscernibility~\\cite{adlam-indiscernibility}, kinds of relationality~\\cite{adlam-relationality}, collapse in relational approaches~\\cite{adlam-collapse}, observing relational observables~\\cite{adlam-observing-relational}, quiddities~\\cite{adlam-quiddities} and black holes and Wigner's friend~\\cite{adlam-black-holes-friend}; Kastner on symmetrization~\\cite{kastner-symmetrization}. The first three and the last three of Adlam's were read in the text through automated summaries that did not reach the end of each; the others as abstracts. The computations are in the models \\texttt{adlam\\_kastner.py} and \\texttt{adlam\\_relational.py} of the metaphysics repository~\\cite{MetaphysicsRepo} and are listed in Appendix~\\ref{app:checks}.",
        "Chapter source for Part III. Label prefix: mf: (kept from the source so the pointers between imported chapters resolve).",
    )

    # time: split the subsection at the waves paragraph; the first half (all at once) goes with the taxonomy
    time_block = ph["mf:time"]
    i = time_block.index("\\paragraph{Retarded, advanced, and half of each.}")
    time_all_at_once, time_waves = time_block[:i], time_block[i:]
    chapter(
        "taxonomy",
        "The words retrocausal, all-at-once, superdeterministic and deterministic have been used with different meanings, and Adlam, Hance, Hossenfelder and Palmer have proposed a common terminology. This chapter adopts it, computes the elementary cases that its two central definitions rest on (time-reversibility as a bijection, and statistical independence as the premise of the CHSH bound), and then makes the all-at-once picture of Part~III concrete in mechanics: the harmonic oscillator with its position fixed at two times, whose action is the generating function of the canonical map and whose end-condition form fails exactly at the conjugate points. An aperiodic tiling is offered as the cleanest all-at-once structure we know, with a record that reads one way and no arrow.",
        "Superdeterminism $\\cdot$ Retrocausality $\\cdot$ Statistical independence $\\cdot$ Boundary conditions $\\cdot$ Generating function",
        "Part~III presented Adlam's case that laws constrain whole histories. This chapter does two things with it. It fixes the vocabulary, following a taxonomy that Adlam wrote with Hance, Hossenfelder and Palmer, so that the comparison table of the final Part can use the words in one sense; and it asks what the all-at-once form amounts to in the one setting where everything can be computed, the mechanics of Part~II.",
        [ph["mf:independence"], time_all_at_once],
        "\\section*{Sources}\nThe taxonomy~\\cite{ahhp-taxonomy} was read in full. Adlam's \\emph{Two Roads to Retrocausality}~\\cite{adlam-retrocausality} through an automated summary that did not reach the end; Kastner on time~\\cite{kastner-time} as an abstract; CHSH~\\cite{chsh}. Models \\texttt{adlam\\_taxonomy.py} and \\texttt{adlam\\_kastner.py}; Appendix~\\ref{app:checks}.",
        "Chapter source for Part III. Label prefix: mf:.",
    )

    chapter(
        "cost",
        "Kastner argues that Maxwell's demon is defeated by the entropy cost of measurement, not of erasure, and with Schlatter models the entropy produced when an absorption localizes an absorber. The quantity is one bit, $\\ln 2$, and this chapter shows that the same number appears in the derivation's entropy law, in Boltzmann's formula, in the tiling register, in the classical uncertainty relation and in the measurement of a qubit, so that the cost of a measurement can be stated in several languages that agree. It then sets two elementary facts under the transactional interpretation of Part~IV, the retarded and advanced Green functions and the time-reversed conjugate of a Schr\\\"odinger solution, and notes that interference needs every component of a state.",
        "Entropy $\\cdot$ Landauer $\\cdot$ Maxwell's demon $\\cdot$ Advanced waves $\\cdot$ Born rule",
        "Part~IV presented the transactional interpretation as an account of what a measurement is. This chapter asks what it costs, and finds that the derivation of Part~II, the tilings of Part~VI and Kastner's thermodynamic papers give the same answer in different units. It then isolates the two pieces of textbook mathematics that the transactional picture rests on, so that a reader can see exactly which of its claims go beyond them.",
        [ph["mf:bit"], time_waves.replace("\\paragraph{Retarded, advanced, and half of each.}", "\\section{Retarded, advanced, and half of each}\\label{mf:waves}"), ph["mf:interference"]],
        "\\section*{Sources}\nKastner on the demon~\\cite{kastner-demon}, Schlatter and Kastner on entropy production~\\cite{schlatter-kastner}, Kastner's overview of the transactional interpretation~\\cite{kastner-ti-overview} and on nested interferometers~\\cite{kastner-photons}, all as abstracts or excerpts. Models \\texttt{carcassi\\_bridges.py}, \\texttt{adlam\\_kastner.py}, \\texttt{carcassi\\_zizzi.py}; Appendix~\\ref{app:checks}.",
        "Chapter source for Part IV. Label prefix: mf:.",
    )

    chapter(
        "register",
        "Paola Zizzi models the inflationary universe as a register of qubits on de Sitter horizons that grows by one Planck area per Planck time, and reads the decoherence of this history as an objective reduction in Penrose's sense and a conscious event, comparing its scale with the Hameroff--Penrose tubulin count. We read both papers in full. The claims about consciousness are not statements a computation can reach; the arithmetic is, and this chapter checks it, with four corrections, and then reads the model with the derivation: the growth of the register is an isometry and not a unitary, so it is not deterministic reversible evolution of one system, which is why time can come from it; and the no-cloning theorem that Zizzi invokes is a consequence of the derivation's assumptions, while her way out, copying after collapse, produces correlated records and not independent registers.",
        "Objective reduction $\\cdot$ Holography $\\cdot$ Qubits $\\cdot$ No-cloning $\\cdot$ Cosmology",
        "Part~V presented objective reduction as a process with a gravitational trigger and Orch~OR as its biological application. Zizzi's proposal is its cosmological application: a universe-sized register whose single decoherence event is an objective reduction. It belongs in this book because it is a counting model, and counting is what the derivation of Part~II says mechanics is.",
        [ph["mf:copying"]],
        "\\section*{Sources}\nZizzi~\\cite{zizzi-holography,zizzi-consciousness}, read in full; Penrose~\\cite{penrose-reduction}; on cloning and broadcasting~\\cite{wootters-zurek-cloning,daffertshofer-classical-cloning,barnum-broadcasting}. Models \\texttt{zizzi\\_qubits.py} and \\texttt{carcassi\\_zizzi.py}; Appendix~\\ref{app:checks}.",
        "Chapter source for Part V. Label prefix: mf:.",
    )

    chapter(
        "rational",
        "The derivation obtains the continuum from assumptions about states. Tim Palmer argues the opposite, that the continuum of Hilbert space is the source of quantum mechanics' puzzles, and proposes to keep only the states of a qubit whose squared amplitude and phase are rational with a common denominator. This chapter checks the mathematics underneath, Niven's theorem and the count of points on the rational sphere, and finds that the discretization is a count of states by cells of the very measure the derivation reaches from the other direction, so the two programmes disagree about which is primary and not about the measure. A second section follows a number that recurs through Part~VI, $4+\\sqrt{15}$, from the Spectre tiling to the Kasner solutions of general relativity, and says why the coincidence is a fact about continued fractions and not about cosmology.",
        "Discreteness $\\cdot$ Rational quantum mechanics $\\cdot$ Niven's theorem $\\cdot$ Kasner $\\cdot$ Continued fractions",
        "Every programme so far has accepted the continuum of states that Part~II derives. This Part asks what changes if one does not. The first chapter takes a proposal that keeps only finitely many states of a qubit; the second takes the aperiodic tilings, which are discrete state spaces that can be counted exactly, and asks what the derivation's ideas mean on them.",
        [ph["mf:rational"], ph["mf:kasner"]],
        "\\section*{Sources}\nPalmer~\\cite{palmer-raqm}, read through an automated summary of a preprint in which several equations were garbled; Kasner~\\cite{kasner-1921}. Models \\texttt{rational\\_states.py} and \\texttt{adlam\\_kastner.py}; Appendix~\\ref{app:checks}.",
        "Chapter source for Part VI. Label prefix: mf:.",
    )

    # tilings: primer (as an opening section) then the monotile subsections
    primer = pr.replace("\\section{A primer: counting, area and tiles}\\label{mp:primer}", "\\section{A primer: counting, area and tiles}\\label{mp:primer}")
    primer = re.sub(r"\\paragraph\{How the book is built\.\}.*", "", primer, flags=re.S)
    primer = primer.replace("% Section 2 of the combined book (book/micro_book.tex). Label prefix: mp:\n", "")
    mono_blocks = [mm[k] for k in ("mm:tile", "mm:substitution", "mm:ribbons", "mm:register", "mm:spins", "mm:gauge", "mm:arrow", "mm:connections", "mm:windows", "mm:limits")]
    mono_head = mm["head"].replace("\\section{The monotile models in brief}\\label{mm:monotile}", "\\section{The monotile models}\\label{mm:monotile}")
    mono_head = re.sub(r"^%.*\n", "", mono_head, flags=re.M)
    mono_head = mono_head.replace("\\emph{Background for Appendix~\\ref{app:hr}. Sources:", "\\emph{Sources:")
    chapter(
        "tilings",
        "The hat and the Spectre are single tiles that cover the plane only without a period. This chapter first gives a primer that states four ideas of the derivation in the order a newcomer needs them and shows where each has an exact counterpart on a tiling; then it summarizes the models of Hartshorn and Romanov on the two tiles: the bit carried by a pair of tiles, the substitution as a change of unit that costs $\\ln\\lambda$ of entropy, the finite register of hat tilings on a closed surface, its reading as spins with a Temperley--Lieb algebra, a Gauss law that bounds the entropy of a region by its boundary, and a handedness that is independent of time reversal. A closing section on counting in windows connects the boundary bound to hyperuniformity. The tilings are toy models; the chapter says at the end what is not claimed.",
        "Aperiodic tilings $\\cdot$ Monotile $\\cdot$ Entropy $\\cdot$ Gauss law $\\cdot$ Area law",
        "",
        [primer, mono_head] + mono_blocks,
        "\\section*{Sources}\nSmith, Myers, Kaplan and Goodman-Strauss on the hat~\\cite{smith-hat} and the Spectre~\\cite{smith-spectre}; Hartshorn and Romanov, \\emph{Gauging the Monotile}~\\cite{hr-gauging-monotile} and its repository~\\cite{spectre-monotile-py}; Hartshorn on bit threads~\\cite{hartshorn-bit-threads}; Tsiokos's Chair44~\\cite{tsiokos-chair44}; Seifnashri and Shao~\\cite{seifnashri-shao}. The models are \\texttt{gauging\\_monotile.py}, \\texttt{hyperuniform\\_counting.py}, \\texttt{chair44\\_slices.py} and \\texttt{flow\\_spectre\\_hat.py}; Appendix~\\ref{app:checks}.",
        "Chapter source for Part VI. Label prefixes: mp: and mm:.",
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "metaphysics")
