# Fixture for tests/test_graphviz_fit_render_gate.py: Graphviz diagrams that do
# and do not fit the space they are in. Every document except ``index`` is
# its own master.
#
# The first node of each diagram is magenta and the last one is cyan. A green
# bar, where there is one, is as wide as the container the diagram is in.
# The ``*_bare`` documents draw the diagrams of the document they are named after
# with a hand-written ``render()`` call, without any fitting.

from pathlib import Path

project = "Graphviz fit"
author = "Test Author"
release = "1.0.0"
extensions = ["typsphinx", "sphinx.ext.graphviz"]
numfig = True

_docnames = sorted(
    path.stem for path in Path(__file__).parent.glob("*.rst") if path.stem != "index"
)

typst_documents = [
    (name, f"{name}-out.typ", "Graphviz fit", "Test Author") for name in _docnames
]
