# Where Determinism Ends: the book in book/, built from Part II's physics sources and the chapters in chapters/
book:
	python3 tools/build_book.py

# The book as a graph (tools/book_graph.py): JSON, Graphviz and a PDF map in build/graph/
graph:
	mkdir -p build/graph
	python3 tools/book_graph.py --json build/graph/graph.json --dot build/graph/graph.dot --md build/graph/book_map.md --pdf build/graph

stats:
	python3 tools/book_graph.py --stats

clean:
	python3 tools/build_book.py --clean
