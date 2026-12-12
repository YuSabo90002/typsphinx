# Fixture for tests/test_remaining_nodes_render_gate.py (M010, issue #194,
# SC6): registers a test-only body node with NO Typst visitor (via the
# fixture-local ``warn_node_ext`` extension). One instance carries its source
# line, one carries none, so the ``unknown node type`` warning's location and
# its ``typsphinx.unknown_node`` type can be asserted. The tests pass
# ``suppress_warnings`` with ``-D`` so this one fixture covers every variant.

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

project = "Remaining Nodes Warning Gate"
author = "Test Author"
release = "1.0.0"

extensions = ["typsphinx", "warn_node_ext"]

# "master.typ" avoids colliding with the docname-derived content file index.typ.
typst_documents = [
    ("index", "master.typ", "Remaining Nodes Warning Gate", "Test Author"),
]
