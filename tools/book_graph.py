#!/usr/bin/env python3
"""The book as a graph, read from its own LaTeX source.

    root  Book
      └ part
          └ chapter                (\\chapter in book/book.tex, source file from its \\input)
              └ section / subsection
                  └ statement      (assumptions, propositions, theorems, ... : every \\newtheorem environment)

Edges, all read off the text and nothing inferred from similarity:

  contains   parent -> child
  ref        \\ref / \\eqref to a label in the same chapter
  xref       \\ref / \\eqref to a label in another chapter
  cites      \\cite to an entry of the bibliography (book/references.tex)

A reference inside a justification, proof or rationale is charged to the statement it supports (the last
statement before it in the same section), so "proposition P refers to Q" means P's justification uses Q. A
reference elsewhere is charged to the enclosing section, or to the chapter for the linking text in book.tex.
A \\label on an equation, figure or other environment is an alias for the statement or section that contains it.

    python3 tools/book_graph.py --stats                # counts, cross-chapter links, problems found
    python3 tools/book_graph.py --json graph.json      # nodes and edges
    python3 tools/book_graph.py --dot graph.dot        # chapters and the statements linked across chapters (Graphviz)
    python3 tools/book_graph.py --md map.md            # a readable map: per chapter, what it uses and what uses it
    python3 tools/book_graph.py --pdf DIR              # the same map as a PDF (needs latexmk)
    python3 tools/book_graph.py --selftest

Standard library only. Nothing is written to the repository unless an output option is given.
"""
from __future__ import annotations
import argparse, collections, json, pathlib, re, subprocess, sys, tempfile
from dataclasses import dataclass, field

ROOT = pathlib.Path(__file__).resolve().parent.parent
BOOK = ROOT / "book"

SECTIONS = ("section", "subsection", "subsubsection")
REF_CMDS = r"ref|eqref|cref|Cref|autoref|pageref|hyperref\[(?P<hr>[^\]]*)\]"
SUPPORT = {"rationale", "justification", "proof"}      # environments that belong to the statement before them


@dataclass
class Node:
    id: str
    kind: str                 # root | part | chapter | section | statement
    title: str = ""
    chapter: str = ""         # chapter node id ("" for root and parts)
    env: str = ""             # statement environment, e.g. prop
    parent: str = ""
    file: str = ""
    line: int = 0
    labelled: bool = True     # False for a statement with no \label (its id is made up)
    url: str = ""             # for a bibliography entry that carries a \url{...}


@dataclass
class Graph:
    nodes: dict = field(default_factory=dict)         # id -> Node
    edges: collections.Counter = field(default_factory=collections.Counter)   # (src, dst, kind) -> count
    problems: list = field(default_factory=list)
    bib: dict = field(default_factory=dict)           # key -> (text, url)

    def add(self, n: Node) -> Node:
        if n.id in self.nodes:
            self.problems.append(f"{n.file}:{n.line}: duplicate id {n.id!r}")
        self.nodes[n.id] = n
        return n


# ---- reading TeX --------------------------------------------------------------------------------
def strip_comments(s: str) -> str:
    """Remove % comments (not \\%), keeping every newline so line numbers stay right."""
    return re.sub(r"(?<!\\)%[^\n]*", "", s)


def brace_arg(s: str, i: int) -> tuple[str, int]:
    """s[i] == '{': return (contents, index after the closing brace)."""
    depth, j = 0, i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1
    return s[i + 1:], len(s)


def plain(t: str, limit: int = 90) -> str:
    """A title or first sentence as plain text."""
    t = re.sub(r"\\(?:label|ref|eqref|cite|footnote)\{[^{}]*\}", "", t)
    t = re.sub(r"\\(?:emph|textbf|textit|mathcal|mathbb|text|textrm|mathrm)\{([^{}]*)\}", r"\1", t)
    t = re.sub(r"\\[a-zA-Z]+\*?", " ", t)
    t = re.sub(r"[{}$~\\]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return (t[:limit - 1] + "…") if len(t) > limit else t


def theorem_envs(preamble: str) -> set:
    """Names declared by \\newtheorem (starred or not) in the shared preamble."""
    return set(re.findall(r"\\newtheorem\*?\{([A-Za-z]+)\}", preamble))


def bibliography(text: str) -> dict:
    """key -> (plain text, url or "") for every \\bibitem; the url is the first \\url{...} of the entry."""
    out, text = {}, strip_comments(text)
    for m in re.finditer(r"\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}", text):
        end = text.find("\\bibitem", m.end())
        body = text[m.end(): end if end > 0 else len(text)]
        u = re.search(r"\\url\{([^}]*)\}", body)
        out[m.group(1).strip()] = (plain(re.sub(r"\\url\{[^}]*\}", "", body), 120), u.group(1) if u else "")
    return out


# ---- the book's structure -----------------------------------------------------------------------
def book_structure(book_tex: str) -> list:
    """[(kind, title, line, start, end)] for \\part and \\chapter (and the text after each, up to the next)."""
    s = strip_comments(book_tex)
    marks = []
    for m in re.finditer(r"\\(part|chapter)(\*?)\{", s):
        title, end = brace_arg(s, m.end() - 1)
        marks.append((m.group(1), m.group(2) == "*", plain(title, 120), s.count("\n", 0, m.start()) + 1, m.start(), end))
    out = []
    for k, (kind, star, title, line, start, end) in enumerate(marks):
        stop = marks[k + 1][4] if k + 1 < len(marks) else len(s)
        out.append((kind, star, title, line, end, stop))
    return out, s


class Reader:
    """Walks one chunk of TeX, building nodes and edges. One Reader per chapter (and per part's own text)."""

    def __init__(self, g: Graph, chapter: Node, theorems: set, file: str):
        self.g, self.ch, self.theorems, self.file = g, chapter, theorems, file
        self.alias: dict = {}                       # label -> node id
        self.pending: list = []                     # (src node id, label, line) resolved once all labels are known
        self.counter = collections.Counter()
        self.section_stack: list = [chapter.id]
        self.last_statement: dict = {}              # section id -> last statement id
        self.env_stack: list = []

    # one pass over a chunk of text
    def read(self, text: str, line0: int = 1):
        s = strip_comments(text)
        env_stack = self.env_stack = []             # (env name, node id or None); _rename keeps it current
        tok = re.compile(
            r"\\(?P<sec>section|subsection|subsubsection)\*?\s*(?:\[[^\]]*\])?\{"
            r"|\\begin\{(?P<b>[A-Za-z*]+)\}(?:\[(?P<opt>[^\]]*)\])?"
            r"|\\end\{(?P<e>[A-Za-z*]+)\}"
            r"|\\label\{(?P<lab>[^}]*)\}"
            r"|\\(?P<ref>" + REF_CMDS + r")(?:\[[^\]]*\])?\{(?P<rl>[^}]*)\}"
            r"|\\(?:cite[a-z]*)(?:\[[^\]]*\])*\{(?P<cite>[^}]*)\}")
        for m in tok.finditer(s):
            line = line0 + s.count("\n", 0, m.start())
            if m.group("sec"):
                title, _ = brace_arg(s, m.end() - 1)
                self._section(m.group("sec"), plain(title), line)
            elif m.group("b"):
                name = m.group("b")
                nid = None
                if name in self.theorems or name.rstrip("*") in self.theorems:
                    nid = self._statement(name.rstrip("*"), m.group("opt"), s, m.end(), line)
                env_stack.append((name, nid))
            elif m.group("e"):
                for k in range(len(env_stack) - 1, -1, -1):
                    if env_stack[k][0] == m.group("e"):
                        del env_stack[k:]
                        break
            elif m.group("lab") is not None:
                self._label(m.group("lab").strip(), env_stack, line)
            elif m.group("ref"):
                src = self._source(env_stack)
                target = m.group("rl").strip()
                for t in re.split(r"\s*,\s*", target):
                    if t:
                        self.pending.append((src, t, line))
            elif m.group("cite") is not None:
                src = self._source(env_stack)
                for k in re.split(r"\s*,\s*", m.group("cite").strip()):
                    if k:
                        self.pending.append((src, "\0cite:" + k, line))

    # --- helpers
    def _current(self, env_stack):
        for name, nid in reversed(env_stack):
            if nid:
                return nid
        return self.section_stack[-1]

    def _source(self, env_stack) -> str:
        """The node a reference at this point is charged to."""
        for name, nid in reversed(env_stack):
            if name in SUPPORT:
                return self.last_statement.get(self.section_stack[-1], self.section_stack[-1])
            if nid:
                return nid
        return self.section_stack[-1]

    def _section(self, level: str, title: str, line: int):
        depth = SECTIONS.index(level)
        del self.section_stack[depth + 1:]
        while len(self.section_stack) < depth + 1:
            self.section_stack.append(self.section_stack[-1])
        self.counter["sec"] += 1
        nid = f"{self.ch.id}#sec{self.counter['sec']}"
        self.g.add(Node(nid, "section", title, self.ch.id, parent=self.section_stack[depth - 1] if depth else self.ch.id,
                        file=self.file, line=line, labelled=False))
        self.section_stack[depth:] = [nid]
        self.heading_unlabelled = nid

    def _statement(self, env: str, opt, s: str, pos: int, line: int) -> str:
        self.counter[env] += 1
        nid = f"{self.ch.id}#{env}{self.counter[env]}"
        if opt and opt.strip():
            title = plain(opt)
        else:
            end = s.find("\\end{", pos)
            body = s[pos: end if end > 0 else pos + 400]
            body = re.sub(r"\\label\{[^}]*\}", "", body)
            title = plain(body, 80)
        sec = self.section_stack[-1]
        self.g.add(Node(nid, "statement", title, self.ch.id, env=env, parent=sec, file=self.file, line=line, labelled=False))
        self.last_statement[sec] = nid
        return nid

    def _label(self, label: str, env_stack, line: int):
        if not label:
            return
        target = None
        for name, nid in reversed(env_stack):          # innermost statement the label sits in
            if nid:
                target = nid
                break
            if name in SUPPORT:                         # a label inside a justification names the statement it supports
                target = self.last_statement.get(self.section_stack[-1])
                break
        if target is None:
            target = self.section_stack[-1]
        if label in self.alias and self.alias[label] != target:
            self.g.problems.append(f"{self.file}:{line}: label {label!r} defined twice")
        self.alias[label] = target
        n = self.g.nodes[target]
        if n.kind in ("statement", "section") and not n.labelled and target != self.ch.id:
            # the first label on a statement or section becomes its id
            self._rename(target, label)

    def _rename(self, old: str, new: str):
        if new in self.g.nodes:
            self.g.problems.append(f"{self.file}: label {new!r} clashes with an existing node id")
            return
        n = self.g.nodes.pop(old)
        n.id, n.labelled = new, True
        self.g.nodes[new] = n
        for n2 in self.g.nodes.values():
            if n2.parent == old:
                n2.parent = new
        for k, v in list(self.alias.items()):
            if v == old:
                self.alias[k] = new
        self.section_stack = [new if x == old else x for x in self.section_stack]
        self.env_stack[:] = [(e, new if i == old else i) for e, i in self.env_stack]
        self.last_statement = {(new if k == old else k): (new if v == old else v) for k, v in self.last_statement.items()}
        self.pending = [(new if a == old else a, b, c) for a, b, c in self.pending]


# ---- putting the book together --------------------------------------------------------------------
def build(root: pathlib.Path = ROOT, tiny: bool = False) -> Graph:
    """tiny=True reads the condensed edition (book/tiny_book.tex and the tiny_*.tex files it inputs)."""
    g = Graph()
    book = root / "book"
    px = "tiny_" if tiny else ""
    pre = (book / f"{px}preamble.tex").read_text() if (book / f"{px}preamble.tex").exists() else ""
    theorems = theorem_envs(pre) | {"thrm", "thm", "cor", "lem", "prop", "defn", "assump"}
    ref_file = book / f"{px}references.tex"
    if ref_file.exists():
        g.bib = bibliography(ref_file.read_text())
    book_tex = (book / f"{px}book.tex").read_text()
    structure, stripped = book_structure(book_tex)
    g.add(Node("book", "root", "Book"))
    part, readers = "book", []
    for kind, star, title, line, start, stop in structure:
        if kind == "part":
            nid = f"part{sum(1 for n in g.nodes.values() if n.kind == 'part') + 1}"
            g.add(Node(nid, "part", title, "", parent="book", file="book/book.tex", line=line))
            part = nid
            continue
        if star:                                       # Preface, Bibliography: not chapters
            continue
        n_ch = sum(1 for n in g.nodes.values() if n.kind == "chapter") + 1
        inputs = re.findall(r"\\input\{([^}]*)\}", stripped[start:stop])
        skip = ("references", "preamble", px + "references", px + "preamble")
        files = [i for i in inputs if i not in skip]
        stem = pathlib.Path(files[0]).stem.removeprefix(px) if files else f"chapter{n_ch}"
        src = (pathlib.Path(files[0]).as_posix().lstrip("./").replace("../", "") + ".tex") if files else "book/book.tex"
        ch = g.add(Node(f"ch:{stem}", "chapter", title, f"ch:{stem}", parent=part, file=src, line=line))
        rd = Reader(g, ch, theorems, "book/book.tex")
        text = stripped[start:stop]
        # the linking text in book.tex, then each \input file in place
        pos = 0
        for m in re.finditer(r"\\input\{([^}]*)\}", text):
            rd.read(text[pos:m.start()], 1 + stripped.count("\n", 0, start + pos))
            pos = m.end()
            rel = m.group(1)
            if rel in skip:
                continue
            p = (book / (rel + ".tex")).resolve()
            if not p.exists():
                g.problems.append(f"book/book.tex:{line}: \\input{{{rel}}} not found")
                continue
            rd.file = str(p.relative_to(root)) if root in p.parents else str(p)
            rd.read(p.read_text(), 1)
            rd.file = "book/book.tex"
            rd.section_stack = [ch.id]
        rd.read(text[pos:], 1 + stripped.count("\n", 0, start + pos))
        readers.append(rd)
    # resolve references now that every label is known
    alias = {}
    for rd in readers:
        for k, v in rd.alias.items():
            if k in alias and alias[k] != v:
                g.problems.append(f"label {k!r} is defined in two places")
            alias[k] = v
    for rd in readers:
        for src, tgt, line in rd.pending:
            src = src if src in g.nodes else next((n for n in g.nodes if n == src), rd.ch.id)
            if tgt.startswith("\0cite:"):
                key = tgt[6:]
                if key not in g.bib:
                    g.problems.append(f"{rd.ch.id}: \\cite{{{key}}} has no bibliography entry")
                    continue
                bid = "bib:" + key
                if bid not in g.nodes:
                    g.add(Node(bid, "bib", g.bib[key][0], url=g.bib[key][1]))
                g.edges[(src, bid, "cites")] += 1
                continue
            dst = alias.get(tgt)
            if dst is None:
                g.problems.append(f"{rd.ch.id}: \\ref{{{tgt}}} has no matching \\label (line {line})")
                continue
            if dst not in g.nodes:                     # renamed since
                dst = alias.get(tgt, dst)
            if src == dst:
                continue
            same = g.nodes[src].chapter == g.nodes[dst].chapter
            g.edges[(src, dst, "ref" if same else "xref")] += 1
    for n in list(g.nodes.values()):
        if n.kind != "statement" and n.kind != "section":
            continue
    return g


# ---- derived views ------------------------------------------------------------------------------
def chapter_of(g: Graph, nid: str) -> str:
    n = g.nodes[nid]
    return n.chapter or n.id


def stats(g: Graph) -> dict:
    kinds = collections.Counter(n.kind for n in g.nodes.values())
    edge_kinds = collections.Counter()
    for (_, _, k), c in g.edges.items():
        edge_kinds[k] += c
    return {"nodes": dict(kinds), "edge_counts": dict(edge_kinds), "problems": len(g.problems)}


def chapter_links(g: Graph) -> collections.Counter:
    """(chapter, chapter) -> number of cross-chapter references."""
    out = collections.Counter()
    for (s, d, k), c in g.edges.items():
        if k == "xref":
            out[(chapter_of(g, s), chapter_of(g, d))] += c
    return out


def most_referenced(g: Graph, n: int = 12) -> list:
    cnt = collections.Counter()
    for (s, d, k), c in g.edges.items():
        if k in ("ref", "xref") and g.nodes[d].kind == "statement":
            cnt[d] += c
    return cnt.most_common(n)


def to_json(g: Graph) -> dict:
    return {"nodes": [vars(n) for n in g.nodes.values()],
            "edges": [{"src": s, "dst": d, "kind": k, "count": c} for (s, d, k), c in sorted(g.edges.items())],
            "problems": g.problems}


def to_dot(g: Graph) -> str:
    """Chapters as clusters; only statements that take part in a cross-chapter link are drawn."""
    linked = {(s, d) for (s, d, k) in g.edges if k == "cites" and g.nodes[d].url}
    shown = ({s for (s, d, k) in g.edges if k == "xref"} | {d for (s, d, k) in g.edges if k == "xref"}
             | {s for s, d in linked})
    chapters = [n for n in g.nodes.values() if n.kind == "chapter"]
    lines = ["digraph book {", "  rankdir=LR; node [shape=box, fontsize=10]; compound=true;"]
    for ch in chapters:
        lines.append(f'  subgraph "cluster_{ch.id}" {{ label="{ch.title[:50]}"; style=rounded;')
        lines.append(f'    "{ch.id}" [shape=folder, label="{ch.id.split(":",1)[1]}"];')
        for nid in sorted(shown):
            n = g.nodes[nid]
            if n.chapter == ch.id and n.kind in ("statement", "section"):
                label = (n.env + " " if n.env else "") + nid.split("#")[-1] if "#" in nid else nid
                lines.append(f'    "{nid}" [label="{label}\\n{n.title[:30].replace(chr(34), "")}"];')
        lines.append("  }")
    for bid in sorted({d for s, d in linked}):
        t = g.nodes[bid].title.replace('"', "")
        lines.append(f'  "{bid}" [shape=note, style=filled, fillcolor=lightyellow, URL="{g.nodes[bid].url}", '
                     f'label="{t[:40]}"];')
    for (s, d, k), c in sorted(g.edges.items()):
        if k == "xref":
            lines.append(f'  "{s}" -> "{d}" [label="{c}"];')
        elif (s, d) in linked and k == "cites":
            lines.append(f'  "{s}" -> "{d}" [style=dashed];')
    lines.append("}")
    return "\n".join(lines)


def short(t: str, n: int = 44) -> str:
    """Cut a title at a word boundary."""
    if len(t) <= n:
        return t
    return t[:n].rsplit(" ", 1)[0] + "…"


def label(g: Graph, nid: str) -> str:
    n = g.nodes[nid]
    if n.kind == "statement":
        return f"{n.env} `{nid}`" + (f": {n.title}" if n.title else "")
    if n.kind == "bib":
        return nid
    return f"{n.kind} `{nid}`" + (f": {n.title}" if n.title else "")


def to_markdown(g: Graph) -> str:
    out = ["# Map of the book", "", "Read from the LaTeX source by `tools/book_graph.py`; nothing here is inferred.", ""]
    st = stats(g)
    out += [f"- nodes: {', '.join(f'{v} {k}' for k, v in st['nodes'].items())}",
            f"- references: {st['edge_counts'].get('ref', 0)} within a chapter, {st['edge_counts'].get('xref', 0)} across chapters, "
            f"{st['edge_counts'].get('cites', 0)} citations", f"- problems found: {st['problems']}", ""]
    cl = chapter_links(g)
    chapters = [n for n in g.nodes.values() if n.kind == "chapter"]
    out += ["## Cross-chapter links", "", "| from | to | references |", "|---|---|---|"]
    for (a, b), c in cl.most_common():
        out.append(f"| {short(g.nodes[a].title)} | {short(g.nodes[b].title)} | {c} |")
    out += ["", "## Most referenced statements", ""]
    for nid, c in most_referenced(g):
        out.append(f"- {label(g, nid)}  ({c}; in {g.nodes[nid].chapter})")
    ext = collections.defaultdict(list)
    for (sname, dname, k), c in sorted(g.edges.items()):
        if k == "cites" and g.nodes[dname].url:
            ext[dname].append(sname)
    if ext:
        out += ["", "## Cited works with a link", ""]
        for bid, srcs in ext.items():
            where = ", ".join(f"`{x}`" for x in srcs)
            out.append(f"- {g.nodes[bid].title}  <{g.nodes[bid].url}>  cited from {where}")
    for ch in chapters:
        out += ["", f"## {ch.title}", "", f"Source: `{ch.file}`", ""]
        uses = collections.Counter(); used_by = collections.Counter()
        for (s, d, k), c in g.edges.items():
            if k == "xref" and chapter_of(g, s) == ch.id:
                uses[chapter_of(g, d)] += c
            if k == "xref" and chapter_of(g, d) == ch.id:
                used_by[chapter_of(g, s)] += c
        out.append("- uses: " + (", ".join(f"{short(g.nodes[c].title, 36)} ({n})" for c, n in uses.most_common()) or "nothing from other chapters"))
        out.append("- used by: " + (", ".join(f"{short(g.nodes[c].title, 36)} ({n})" for c, n in used_by.most_common()) or "no other chapter"))
        sts = [n for n in g.nodes.values() if n.kind == "statement" and n.chapter == ch.id and n.env in ("assump", "assumpClassical", "assumpInfRed", "assumpDetRev", "assumpKinEq")]
        if sts:
            out += ["", "Assumptions:"] + [f"- {label(g, n.id)}" for n in sts]
        deps = collections.defaultdict(list)
        for (s, d, k), c in sorted(g.edges.items()):
            if k in ("ref", "xref") and g.nodes[s].kind == "statement" and g.nodes[s].chapter == ch.id and g.nodes[d].kind == "statement":
                deps[s].append(d)
        if deps:
            out += ["", "Statements and the statements their arguments use:"]
            for s, ds in deps.items():
                out.append(f"- {label(g, s)} ← " + ", ".join(f"`{d}`" for d in ds))
    if g.problems:
        out += ["", "## Problems", ""] + [f"- {p}" for p in g.problems]
    return "\n".join(out) + "\n"


def tex_escape(s: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", s.replace("\\", " ")).replace("~", " ").replace("^", " ").replace("…", "...")


def build_pdf(md: str, outdir: pathlib.Path) -> bool:
    """The Markdown map as a plain LaTeX document (headings, bullets, one table) and compile it."""
    outdir.mkdir(parents=True, exist_ok=True)
    body, intable = [], False
    for ln in md.splitlines():
        if ln.startswith("# "):
            body.append(f"\\section*{{{tex_escape(ln[2:])}}}")
        elif ln.startswith("## "):
            body.append(f"\\subsection*{{{tex_escape(ln[3:])}}}")
        elif ln.startswith("|---"):
            continue
        elif ln.startswith("|"):
            cells = [tex_escape(c.strip()) for c in ln.strip("|").split("|")]
            if not intable:
                body.append("\\begin{tabular}{p{.4\\linewidth}p{.4\\linewidth}r}")
                intable = True
            body.append(" & ".join(cells) + " \\\\")
        else:
            if intable:
                body.append("\\end{tabular}\\par")
                intable = False
            ln2 = re.sub(r"`([^`]*)`", lambda m: "\\texttt{" + tex_escape(m.group(1)) + "}", tex_escape(ln.replace("`", "\x00")).replace("\x00", "`")) if "`" in ln else tex_escape(ln)
            body.append(("\\noindent " + ln2[2:] + "\\par") if ln.startswith("- ") else ln2 + "\n")
    if intable:
        body.append("\\end{tabular}")
    doc = ("\\documentclass[10pt]{article}\\usepackage[margin=1in]{geometry}\\usepackage{lmodern}\\usepackage[T1]{fontenc}"
           "\\usepackage{parskip}\\begin{document}\n" + "\n".join(body) + "\n\\end{document}\n")
    t = outdir / "book_map.tex"
    t.write_text(doc)
    r = subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", t.name], cwd=outdir,
                       capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return r.returncode == 0


# ---- self-test ------------------------------------------------------------------------------------
def selftest() -> int:
    n_ok = [0]

    def ok(c, m=""):
        if not c:
            raise AssertionError(m)
        n_ok[0] += 1

    with tempfile.TemporaryDirectory() as d:
        r = pathlib.Path(d)
        (r / "book").mkdir()
        (r / "A").mkdir()
        (r / "B").mkdir()
        (r / "book" / "preamble.tex").write_text("\\newtheorem{prop}{Proposition}\\newtheorem{assump}{Assumption}\n")
        (r / "book" / "references.tex").write_text("% a header comment\n\\begin{thebibliography}{9}\\bibitem{K1} Key, One (2000)\n\\bibitem{K2} Key, Two (2001). \\url{https://example.org/two.pdf}\\end{thebibliography}")
        (r / "book" / "book.tex").write_text(
            "\\part{P}\\chapter*{Preface}Hi \\ref{a:prop}.\n"
            "\\chapter{First}\\input{../A/a}\n"
            "\\chapter{Second}See \\ref{a:ass} and \\ref{missing}.\\input{../B/b}\n"
            "\\chapter*{Bibliography}\\input{references}\n")
        (r / "A" / "a.tex").write_text(
            "\\section{Intro}\\label{a:sec}\n"
            "\\begin{assump}\\label{a:ass}Everything is deterministic.\\end{assump}\n"
            "\\begin{rationale} 100\\% sure; see \\ref{a:sec}\\cite{K1}. \\end{rationale}\n"
            "\\begin{prop}[Counting]\\label{a:prop}\\begin{equation}\\label{a:eq} x=1\\end{equation}\n\\end{prop}\n"
            "\\begin{justification} By \\eqref{a:eq} and \\ref{a:ass}. \\end{justification}\n"
            "% \\ref{ignored}\n")
        (r / "B" / "b.tex").write_text(
            "\\section{Use}\\begin{prop}\\label{b:prop}Uses things.\\end{prop}\n"
            "\\begin{justification} From \\ref{a:prop}, \\cite{K1,K2,K9}. \\end{justification}\n")
        g = build(r)
        nodes = g.nodes
        ok({"a:ass", "a:prop", "b:prop"} <= set(nodes), sorted(nodes))
        ok(nodes["a:ass"].env == "assump" and nodes["a:prop"].title == "Counting" and nodes["a:ass"].chapter == "ch:a")
        ok(nodes["a:eq" if "a:eq" in nodes else "a:prop"].kind == "statement")                 # an equation label never becomes a node
        ok("a:eq" not in nodes)
        ok(g.edges[("a:prop", "a:ass", "ref")] == 1, dict(g.edges))                            # justification charged to its proposition
        ok(g.edges[("a:ass", "a:sec", "ref")] == 1)                                            # rationale charged to its assumption
        ok(g.edges[("b:prop", "a:prop", "xref")] == 1)
        ok(g.edges[("ch:b", "a:ass", "xref")] == 1)                                            # linking text in book.tex
        ok(g.edges[("a:prop", "a:prop", "ref")] == 0 and ("a:prop", "a:eq", "ref") not in g.edges)   # a label inside itself is no edge
        ok(g.edges[("a:ass", "bib:K1", "cites")] == 1 and g.edges[("b:prop", "bib:K2", "cites")] == 1)
        ok(nodes["bib:K1"].title.startswith("Key, One") and nodes["bib:K1"].url == "" and nodes["bib:K2"].url == "https://example.org/two.pdf"
           and "example.org" not in nodes["bib:K2"].title, (nodes["bib:K1"], nodes["bib:K2"]))
        ok("https://example.org/two.pdf" in to_markdown(g) and 'URL="https://example.org/two.pdf"' in to_dot(g)
           and '"b:prop" -> "bib:K2" [style=dashed]' in to_dot(g))
        ok(any("missing" in p for p in g.problems) and any("K9" in p for p in g.problems), g.problems)
        ok(not any("ignored" in p for p in g.problems))                                        # comments are skipped
        ok(chapter_links(g)[("ch:b", "ch:a")] == 2, chapter_links(g))
        ok(nodes["part1"].kind == "part" and "ch:a" in nodes and "ch:b" in nodes and len([n for n in nodes.values() if n.kind == "chapter"]) == 2)
        for f in ("book/book.tex", "book/preamble.tex", "book/references.tex"):          # the same fixture as a tiny edition
            src = (r / f).read_text()
            if f.endswith("book.tex"):
                src = src.replace("../A/a", "../A/tiny_a").replace("../B/b", "../B/tiny_b")
            (r / "book" / ("tiny_" + pathlib.Path(f).name)).write_text(src)
        (r / "A" / "tiny_a.tex").write_text((r / "A" / "a.tex").read_text())
        (r / "B" / "tiny_b.tex").write_text((r / "B" / "b.tex").read_text())
        gt = build(r, tiny=True)
        ok(set(gt.nodes) == set(g.nodes) and dict(gt.edges) == dict(g.edges) and gt.nodes["ch:a"].file.endswith("tiny_a.tex"), (sorted(gt.nodes), sorted(g.nodes)))
        js = to_json(g)
        ok(json.loads(json.dumps(js))["edges"] and "digraph" in to_dot(g) and "Map of the book" in to_markdown(g))
    print(f"book_graph: {n_ok[0]} checks ok")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--json", metavar="FILE")
    ap.add_argument("--dot", metavar="FILE")
    ap.add_argument("--md", metavar="FILE")
    ap.add_argument("--pdf", metavar="DIR")
    ap.add_argument("--tiny", action="store_true", help="read the condensed edition (book/tiny_book.tex)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    g = build(pathlib.Path(a.root), tiny=a.tiny)
    if a.stats or not (a.json or a.dot or a.md or a.pdf):
        print(json.dumps(stats(g), indent=1))
        for p in g.problems[:40]:
            print("problem:", p)
        print("chapter links:")
        for (x, y), c in chapter_links(g).most_common():
            print(f"  {x} -> {y}: {c}")
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(to_json(g), indent=1))
    if a.dot:
        pathlib.Path(a.dot).write_text(to_dot(g))
    if a.md or a.pdf:
        md = to_markdown(g)
        if a.md:
            pathlib.Path(a.md).write_text(md)
        if a.pdf and not build_pdf(md, pathlib.Path(a.pdf)):
            print("latexmk failed", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
