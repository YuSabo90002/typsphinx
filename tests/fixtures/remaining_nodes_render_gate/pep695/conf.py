# Fixture for tests/test_remaining_nodes_render_gate.py (M010, issue #194):
# PEP 695 type parameters in py-domain signatures (SC5) through -b typstpdf.

project = "Remaining Nodes Render Gate"
author = "Test Author"
release = "1.0.0"

extensions = ["typsphinx"]

# Keep straight double quotes literal instead of letting SmartQuotes curl them.
smartquotes = False

# "master.typ" avoids colliding with the docname-derived content file index.typ.
typst_documents = [
    ("index", "master.typ", "Remaining Nodes Render Gate", "Test Author"),
]
