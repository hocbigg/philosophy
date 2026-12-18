## The book in figures

Each figure is drawn by a script in [`figures/`](figures/) from the book's own models and tables; `python3 figures/make_all.py` regenerates them.

| | |
|:--:|:--:|
| [![The Page curve for 12 qubits](figures/page_curve.png)](figures/fig_page_curve.py) | [![Somos sequences and a 53-bit register](figures/somos_register.png)](figures/fig_somos_register.py) |
| *A register that shrinks.* Hand the qubits of a pure register to the outside one at a time: the entropy of what has left rises as if each were thermal, peaks at half, and falls to zero. Nothing is lost; it is counted from the other side of a cut. (Part IV) | *Where integrality fails.* Somos-4 to -7 are integer forever by the Laurent phenomenon; Somos-8 gives seventeen integers and then 420514/7. A 64-bit float run leaves the exact sequence where the numerator passes 2⁵³, at an index the growth law predicts. (Part V) |
| [![Diósi–Penrose reduction time of a phonon condensate](figures/dp_reduction.png)](figures/fig_dp_reduction.py) | [![Riemann zero spacings against GUE](figures/riemann_gue.png)](figures/fig_riemann_gue.py) |
| *From mind to cell.* The gravitational reduction time of a phonon condensate in a microtubule lattice is 10⁵ to 10¹⁹ s; Orch OR's 25 ms is out of reach for every smearing length the Gran Sasso experiment allows. (Part IV) | *The anatomy of a mind.* The unfolded spacings of the first 400 Riemann zeros repel like the eigenvalues of a random Hermitian matrix. The zeros were proved to lie on the critical line in November 2026; the chapter says what that did to the thought experiment. (Part I) |
| [![The event horizon of the self](figures/self_horizon.png)](figures/fig_self_horizon.py) | [![The capacity ladder](figures/capacity_ladder.png)](figures/fig_capacity_ladder.py) |
| *The event horizon of the self.* A self is a distribution behind a Markov blanket. Its divergence from the world is finite while it stays inside the world's support and infinite the moment it does not; the reverse divergence is infinite already. *I am because you are*, as information theory. (Part I) | *How large can a mind become?* Bits by what a mind is made of: matter falls 18 orders short of the cosmic horizon, so the largest mind must be made of gravitational degrees of freedom, and the Nariai limit is the top rung. (Part I) |
| [![Two horizons become one](figures/nariai_horizons.png)](figures/fig_nariai_horizons.py) | [![Squeezed flux on the Nariai horizon](figures/nariai_flux.png)](figures/fig_nariai_flux.py) |
| *Gravity from a divergence.* The black-hole and cosmological horizons of Schwarzschild–de Sitter merge at the Nariai limit into one sphere of area 4π/Λ with one temperature. There the entropic derivation of the Einstein equations (Jacobson; Dorau and Much) has every term finite, and the chapter says what it still does not derive: the 1/4, and the sign of the area change. (Part II) | *Borrowing and paying back.* A squeezed excitation of the horizon violates the null energy condition in windows of boost time; weighted by the modular weight the windows sum to zero. The algebra behind the cancellation is proved in Lean; the companion repository is [NariaiRelativeEntropy](https://github.com/brentharts/NariaiRelativeEntropy). (Part II) |

## A result worth reading first

The book's chapter on the cell ends with a calculation that nobody had done. A phonon condensate in a microtubule lattice is a persistent superposition of very little displaced mass: in the zero-point superposition of the 0.314 THz collective mode, each nucleus moves by about 10⁻¹⁷ m. Put that into the Diósi–Penrose reduction time τ = ħ/E_G and, for a neuron's 10⁹ tubulin dimers, τ is 6 × 10⁴ s on Penrose's most aggressive smearing length (1 fm) and 10¹⁹ s, twenty times the age of the universe, on the length the Gran Sasso experiment allows (0.54 Å). The same table shows that the 25 ms Orch OR needs is unreachable even with every nucleus of those 10⁹ dimers fully separated from its copy unless the smearing length is at or below 1 fm, the version the Gran Sasso test excludes.

So the biology of the cell chapter and Penrose's gravitational argument point the same way at exactly one place: a phonon condensate is in the regime where gravitational reduction is slow, and whatever ends it is the environment, not gravity. That fits Neven et al.'s conjecture that experience accompanies the *formation* of a superposition better than Orch OR's reduction. The table is in `calculations/dp_phonon_table.csv`, the code in `calculations/dp_phonon.py` (numpy, scipy, pandas), and the discussion in the chapter *From Mind to Cell*.

## Introduction by Hocbigg

Philosophy is the systematic examination of fundamental questions concerning reality, knowledge, reason, mind, and value. Unlike disciplines that rely on empirical data collection or laboratory experimentation, philosophy operates through conceptual analysis, logical deduction, thought experiments, and disciplined argument evaluation. Studying philosophy trains you to identify unexamined assumptions, detect fallacious reasoning, and articulate complex positions with precision.

This curriculum is designed for self-directed learners starting from scratch, with no prior formal background assumed. It provides a lean, rigorous foundation covering the central historical traditions, logical tools, and systematic subfields that define an undergraduate education in philosophy. 

This core does not attempt to cover the entire discipline. Advanced subfields, specialized methodologies, and technical concentrations (such as modal logic, decision theory, philosophy of science, and critical theory) are reserved for [Advanced Topics](advanced_topics.md). To engage directly with primary source literature, refer to [Readings](extras/readings.md); to explore structured lecture series, consult [Courses](extras/courses.md); and to apply these methods through independent writing and argument analysis, visit [Projects](projects.md). The Philosophy of Physics track ends in a book kept in this repository, [*The Hidden State: Consciousness, Crystals and the Count of States in a Universe beyond Determinism*](book/book.pdf), which opens with a relational account of the self taken to a thought experiment at cosmological scale, presents Adlam's laws as constraints, Barbour's relational universe, Kastner's transactional interpretation and Penrose and Hameroff's objective reduction, carried down to the single cell, with small computed models beside each, and sets the derivation of mechanics from experimental practice (Carcassi, Aidala and collaborators) in an appendix; see [Building the book](#building-the-book).

### Recommended Study Path

The subjects are sequenced intentionally into three progressive phases, moving from basic reasoning mechanics to historical frameworks and systematic questions:

- **Orientation and Philosophical Tools:** Begin with *Introduction to Philosophy* and *Critical Reasoning and Informal Logic*, followed by *Formal Logic*. Logic functions as the operating system of philosophy. Learning how to translate claims, test validity, and spot informal fallacies provides the analytical equipment you will need to engage with every subsequent subject.
- **Historical Foundations:** Next, study *Ancient Greek Philosophy* and *Early Modern Philosophy*. Philosophical problems rarely make sense in isolation; they are parts of an ongoing historical dialectic. Understanding Plato and Aristotle, followed by early modern debates between rationalists (Descartes, Spinoza, Leibniz) and empiricists (Locke, Berkeley, Hume) culminating in Kant, establishes the vocabulary and conceptual problems that modern philosophers still debate.
- **Systematic Core Fields:** With logical methods and historical context in place, proceed to the primary areas of systematic inquiry: *Epistemology*, *Metaphysics*, *Ethics*, *Political Philosophy*, and *Philosophy of Mind*. While these systematic fields can be studied in any order according to your intellectual focus, tackling *Epistemology* and *Metaphysics* first is advantageous, as questions of justification, truth, and ontology frequently inform positions in ethics, political philosophy, and philosophy of mind.

### Communities

- Forums:
    - [The Philosophy Forum](https://thephilosophyforum.com/)
    - [Online Philosophy Club](https://onlinephilosophyclub.com/forums/)
    - [Philosophy Now Forum](https://forum.philosophynow.org/)
    - [Able2Know Philosophy](https://able2know.org/forum/philosophy/)
- Subreddits:
    - [r/philosophy](https://www.reddit.com/r/philosophy/)
    - [r/askphilosophy](https://www.reddit.com/r/askphilosophy/)
    - [r/AcademicPhilosophy](https://www.reddit.com/r/AcademicPhilosophy/)
    - [r/historyofphilosophy](https://www.reddit.com/r/historyofphilosophy/)
    - [r/Ethics](https://www.reddit.com/r/Ethics/)
    - [r/EasternPhilosophy](https://www.reddit.com/r/EasternPhilosophy/)
- Discord servers:
    - [The Philosophy Chat](https://discord.com/invite/philosophy)
    - [The Philosophy Cafe](https://discord.com/invite/thephilosophycafe)
    - [Brainiac](https://discord.gg/brainiac)
    - [Colloquiallum](https://discord.com/invite/XRyNqtFZcq)
- Other:
    - [FediPhilosophy (Mastodon Instance)](https://fediphilosophy.org/)
    - [zirk.us (Arts & Humanities Mastodon)](https://zirk.us/)
    - [hcommons.social (Humanities Commons Mastodon)](https://hcommons.social/)
- You can also interact through [GitHub issues](https://github.com/hocbigg/philosophy/issues). If there is a problem with a course, or a change needs to be made to the curriculum, this is the place to start the conversation. Read more [here](/CONTRIBUTING.html).

## Curriculum

### Introduction to Philosophy

Surveys foundational questions regarding reality, knowledge, consciousness, personal identity, and the examined life.

[The Problems of Philosophy (Bertrand Russell / Project Gutenberg)](https://www.gutenberg.org/ebooks/5827) - A concise, public-domain foundational text focusing on the distinction between appearance and reality, the limits of knowledge, and the intrinsic value of philosophical contemplation.

[Think: A Compelling Introduction to Philosophy (Simon Blackburn / Oxford University Press)](https://books.google.com/books?isbn=9780192854216) - A modern, highly accessible thematic alternative to Russell, exploring central problems such as free will, mind-body interaction, God, and moral reasoning.

[Philosophy and the Science of Human Nature (Open Yale Courses / Tamar Szabo Gendler)](https://oyc.yale.edu/philosophy/phil-181) - A video lecture course pairing canonical philosophical texts from Plato, Aristotle, and Mill with contemporary cognitive science and psychology; ideal as a multimedia companion to either introductory book.

### Critical Reasoning and Informal Logic

Covers the identification, diagramming, and evaluation of everyday natural-language arguments, with emphasis on deductive validity, inductive strength, and common informal fallacies.

[Critical Reasoning for Beginners (University of Oxford Podcasts / Marianne Talbot)](https://podcasts.ox.ac.uk/series/critical-reasoning-beginners) - A foundational six-part audio lecture series that guides beginners through recognizing arguments, parsing premises and conclusions, and avoiding standard fallacies.

[Introduction to Philosophy: Logic (Open Textbook Library / Rebus Community)](https://open.umn.edu/opentextbooks/textbooks/937) - An open-access introductory reader that reinforces argument analysis, fallacy detection, and the transition toward formal methods; designed to be read alongside Talbot's lectures.

### Formal Logic

Introduces formal deductive systems, symbolic propositional logic, truth tables, natural deduction proofs, and basic first-order predicate calculus.

[forall x: An Introduction to Formal Logic (P.D. Magnus)](https://www.fecundity.com/logic/) - A standard open-access textbook covering truth-functional propositional logic, formal semantics, and natural deduction proofs.

[Logic I (MIT OpenCourseWare / Jack Spencer)](https://ocw.mit.edu/courses/24-241-logic-i-fall-2009/) - A complete university-level introductory formal logic course providing lecture handouts, problem sets, and exams; complements the *forall x* text with structured exercises.

### Ancient Greek Philosophy

Examines the origins of Western philosophy in classical Greece, centering on the Presocratics, Socrates, Plato, and Aristotle.

[Readings in Ancient Greek Philosophy: From Thales to Aristotle (S. Marc Cohen, Patricia Curd, & C.D.C. Reeve, eds. / Hackett Publishing)](https://books.google.com/books?isbn=9781624665325) - The canonical undergraduate survey anthology containing primary translations, introductory overviews, and explanatory notes from the Milesians through Aristotle.

[The Internet Classics Archive (MIT)](http://classics.mit.edu/) - A free public-domain collection providing direct access to Benjamin Jowett's translations of Plato's dialogues (including the *Apology*, *Crito*, *Meno*, and *Republic*) and Aristotle's major treatises; an open alternative to commercial anthologies.

[Ancient Philosophy (MIT OpenCourseWare / Sally Haslanger)](https://ocw.mit.edu/courses/24-200-ancient-philosophy-fall-2004/) - A structured course framework with syllabi, reading schedules, and lecture notes covering early Greek metaphysics, epistemology, and virtue theory.

[A History of Philosophy: Lectures 1 to 24 (Wheaton College / Arthur Holmes)](https://www.youtube.com/playlist?list=PL9GwT4_YRZdBf9nIUHs0zjrnUVl-KBNSM) - An in-depth recorded classroom lecture series tracing Western thought chronologically from Thales to Hellenistic philosophy; use as a sequential narrative lecture companion to the primary readings.

### Early Modern Philosophy

Studies the profound philosophical revolution from Descartes through Kant, focusing on the debates between rationalism and empiricism concerning knowledge, substance, and causation.

[Modern Philosophy: An Anthology of Primary Sources (Roger Ariew & Eric Watkins, eds. / Hackett Publishing)](https://books.google.com/books?isbn=9780872209787) - The standard academic collection containing the primary texts of Descartes, Spinoza, Leibniz, Locke, Berkeley, Hume, and Kant.

[Early Modern Texts (Jonathan Bennett)](https://www.earlymoderntexts.com/) - A freely accessible repository featuring modern-spelling, lightly annotated editions of essential early modern works designed to make historical syntax and terminology accessible to self-taught readers.

[General Philosophy (University of Oxford Podcasts / Peter Millican)](https://podcasts.ox.ac.uk/series/general-philosophy) - An eight-week introductory lecture series tracing modern epistemology and metaphysics through Descartes, Locke, Berkeley, and Hume.

[A History of Philosophy: Lectures 32 to 54 (Wheaton College / Arthur Holmes)](https://www.youtube.com/playlist?list=PL9GwT4_YRZdBf9nIUHs0zjrnUVl-KBNSM) - Builds on Holmes's ancient series, providing exhaustive historical lectures covering the continental rationalists, British empiricists, and the Kantian critical philosophy.

### Epistemology

Investigates the nature, sources, and scope of knowledge, justified belief, perception, skepticism, and the analysis of truth.

[Knowledge: A Very Short Introduction (Jennifer Nagel / Oxford University Press)](https://books.google.com/books?isbn=9780199661268) - A concise, lucid introduction to the foundational concepts of epistemology, including Gettier problems, skepticism, reliabilism, and contextualism.

[Theory of Knowledge (MIT OpenCourseWare / Declan Smithies)](https://ocw.mit.edu/courses/24-211-theory-of-knowledge-spring-2014/) - A structured university syllabus with reading lists, paper topics, and lecture handouts examining skepticism, perceptual justification, and responses to Moore and Descartes; best studied after reading Nagel.

### Metaphysics

Investigates the fundamental structure of reality, including existence, universals, substance, causation, time, persistence, and modal necessity.

[Metaphysics: An Introduction (Alyssa Ney / Routledge)](https://books.google.com/books?isbn=9780815350491) - A comprehensive, rigorous introductory textbook covering contemporary ontology, persistence through time, mind-body physicalism, causation, and possible worlds.

[Reality Bites: Introduction to Metaphysics (Coursera / Erasmus University Rotterdam / Tim De Mey)](https://www.coursera.org/learn/metaphysics) - A structured, free-to-audit video course that introduces core metaphysical puzzles—such as universals, substance, persistence, and composition—using intuitive analogies; ideal to take concurrently with Ney's textbook.

### Ethics

Analyzes moral theory and normativity, focusing on metaethics, the three major normative frameworks (utilitarianism, deontology, and virtue ethics), and applied ethical problems.

[The Fundamentals of Ethics (Russ Shafer-Landau / Oxford University Press)](https://books.google.com/books?isbn=9780197697474) - The most widely assigned undergraduate ethics textbook, notable for its clear reconstructive arguments evaluating hedonism, utilitarianism, Kantian ethics, social contract theory, and moral realism.

[Justice with Michael Sandel (Harvard University)](https://www.youtube.com/playlist?list=PL30C13C91CFFEFEA6) - A full-semester Harvard video course introducing moral and political philosophy by confronting students with classic dilemmas and theoretical critiques from Aristotle, Kant, and Mill; serves as an engaging audio-visual counterpart to Shafer-Landau.

### Political Philosophy

Examines the legitimacy of the state, political authority, liberty, justice, property distribution, and the rights and duties of citizens.

[An Introduction to Political Philosophy (Jonathan Wolff / Oxford University Press)](https://books.google.com/books?isbn=9780192847904) - A foundational, problem-oriented introduction organized around central questions: the state of nature, the justification of political power, the distribution of property, and the demands of democracy.

[Introduction to Political Philosophy (Open Yale Courses / Steven B. Smith)](https://oyc.yale.edu/political-science/plsc-114) - A complete university lecture series walking through seminal political treatises from Plato and Aristotle to Machiavelli, Hobbes, Locke, Rousseau, and Tocqueville; intended to be used alongside Wolff's topical text.

### Philosophy of Mind

Studies the relationship between the mental and the physical, the nature of consciousness, intentionality, functionalism, and artificial intelligence.

[Philosophy of Mind: Classical and Contemporary Readings (David J. Chalmers, ed. / Oxford University Press)](https://books.google.com/books?isbn=9780195145816) - The definitive anthology in the field, gathering essential primary texts on dualism, behaviorism, identity theory, functionalism, qualia, and the explanatory gap.

[Minds and Machines (MIT OpenCourseWare / Alex Byrne)](https://ocw.mit.edu/courses/24-09-minds-and-machines-fall-2011/) - A structured course with detailed lecture notes, study materials, and syllabi exploring the Chinese Room argument, functionalism, and physicalist theories of consciousness; works as a syllabus guide through the Chalmers reader.

[Philosophy of Mind Lectures (UC Berkeley / John Searle)](https://www.youtube.com/playlist?list=PL553DCA4DB88B0408) - An audio lecture course covering intentionality, dualism, behaviorism, and consciousness directly from one of the discipline's most influential contributors; provides an alternative, conversational lecture format to Byrne's course notes.

## Building the book

The capstone book of the Philosophy of Physics track, *The Hidden State* (formerly *Where Determinism Ends*), is compiled from source in this repository: `book/book.tex` is the spine and `chapters/` holds the twenty-three chapters and the generated appendix. Appendices A to C present the *Assumptions of Physics* programme of Carcassi, Aidala and collaborators in the author's own words, crediting the ideas and citing the authors' open-access papers for the proofs; no text from their papers is reproduced. A prebuilt `book/book.pdf` is kept in the repository.

    make book       # builds book/book.pdf with latexmk (TeX Live)
    make stats      # the book as a graph: counts, cross-chapter links, problems found
    make graph      # JSON, Graphviz and a PDF map of the graph in build/graph/

`tools/build_book.py` and `tools/book_graph.py` come from the [physics repository](https://github.com/brentharts/physics).

Three chapters of Part I are adapted by `tools/import_hidden_state.py` from the author's paper *Counting the Mind at Both Ends of Time* (`sources/the_hidden_state.tex`), with its narrative passages dropped and its bibliography merged. Seven chapters (Parts III to VI) are adapted from the hand-written sections of the [metaphysics repository](https://github.com/crustos/metaphysics) by `tools/import_metaphysics.py`, which re-points their references into this book and adds the figures; the figures in `book/figures/` and `kb/equations.json` are copied from that repository's `sympy_models/build/` (commit aaf0f37, 260 equations, 996 checks passing). `tools/kb_appendix.py` reads the chapters, finds every knowledge-base equation they point to with `\eqref{ceq:...}`, and writes `chapters/appendix_checks.tex`: the equation as registered, its source, its note, and what the sympy model verified. `make appendix` regenerates it. The models written for this book, as opposed to those imported from the metaphysics repository, are in `models/`; each runs its checks and registers its equations in `kb/equations.json` (`python3 models/<name>.py --check` runs the checks alone). `make figures` redraws the figures at the top of this page from `figures/`; `make import META=/path/to/metaphysics` re-imports the chapters. The graph reads every part, chapter, section and theorem-like statement (assumptions, theses, claims) and every `\ref` and `\cite` between them, so the links from the later chapters into Part II are checked on every build. `book/bbm.sty` is a one-line shim for a font package that is not in every TeX Live; remove it if yours has `bbm`.
