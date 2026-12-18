# Where Determinism Ends: the book in book/, built from Part II's physics sources and the chapters in chapters/
book: appendix
	python3 tools/build_book.py

# Regenerate chapters/appendix_checks.tex from kb/equations.json (the checked equations the chapters cite)
appendix:
	python3 tools/kb_appendix.py

# Re-import the chapters adapted from ../metaphysics (set META=/path/to/clone)
META ?= ../metaphysics
import:
	python3 tools/import_metaphysics.py $(META)
	python3 tools/kb_appendix.py

# The book as a graph (tools/book_graph.py): JSON, Graphviz and a PDF map in build/graph/
graph:
	mkdir -p build/graph
	python3 tools/book_graph.py --json build/graph/graph.json --dot build/graph/graph.dot --md build/graph/book_map.md --pdf build/graph

stats:
	python3 tools/book_graph.py --stats

clean:
	python3 tools/build_book.py --clean
