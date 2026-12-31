# Sphinx configuration for tests/test_graphviz_external_dot_gate.py: diagrams
# whose DOT code is in a file of its own (``.. graphviz:: some.dot``).

project = "Graphviz External Dot Gate"
author = "Test Author"
release = "1.0.0"

extensions = [
    "typsphinx",
    "sphinx.ext.graphviz",
]

numfig = True

# The target is not "index", which is the name of the content file.
typst_documents = [
    ("index", "master.typ", "Graphviz External Dot Gate", "Test Author"),
]
