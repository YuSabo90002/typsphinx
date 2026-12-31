"""
Gate for labels in Graphviz diagrams: they are plain text, never a formula (#295).

By default, diagraph evaluates a label without a longer word as Typst math. A
quote, ``$`` or ``#`` in it then aborts the build, and other labels lose
characters or change their glyphs.
"""

import subprocess
import sys

import pytest

pypdf = pytest.importorskip("pypdf")
pytest.importorskip("typst")

pytestmark = pytest.mark.slow

CONF = """\
project = "Labels"
extensions = ["typsphinx", "sphinx.ext.graphviz"]
typst_documents = [("index", "master", "Labels", "Author")]
"""

# DOT code -> the lines of text that it has to put into the PDF.
DIAGRAMS = {
    r'digraph { n [label="5\""]; }': ['5"'],
    r'digraph { n [label="q\"z"]; }': ['q"z'],
    r'digraph { n [label="19\" rack"]; }': ['19" rack'],
    r'digraph { n [label="$x"]; }': ["$x"],
    r'digraph { n [label="#a"]; }': ["#a"],
    r'digraph { n [label="x_1"]; }': ["x_1"],
    r'digraph { n [label="a/b"]; }': ["a/b"],
    r'digraph { n [label="1\"\n2\""]; }': ['1"', '2"'],
    r'digraph { "6\"" -> alpha -> k; }': ['6"', "alpha", "k"],
    r'digraph { n [label="N", xlabel="7\""]; }': ["N", '7"'],
    r'digraph { L -> R [label="8\""]; }': ["L", "R", '8"'],
    r'digraph { L -> R [xlabel="#b"]; }': ["L", "R", "#b"],
    r'digraph { L -> R [headlabel="$h", taillabel="#t"]; }': ["L", "R", "$h", "#t"],
    r'digraph { subgraph cluster_c { label="9\""; M; } }': ['9"', "M"],
}


def test_short_labels_are_plain_text(tmp_path):
    """Each diagram is a section of its own, on a page of its own."""
    source_dir = tmp_path / "source"
    source_dir.mkdir()
    (source_dir / "conf.py").write_text(CONF, encoding="utf-8")
    page = "Labels\n======\n"
    for dot in DIAGRAMS:
        page += (
            "\n.. raw:: typst\n\n   pagebreak()\n\nBeginmark\n"
            f"\n.. graphviz::\n\n   {dot}\n\nEndmark\n"
        )
    (source_dir / "index.rst").write_text(page, encoding="utf-8")

    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-q", "-b", "typstpdf"]
        + [str(source_dir), str(tmp_path / "_build")],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""

    reader = pypdf.PdfReader(str(tmp_path / "_build" / "master.pdf"))
    texts = [page.extract_text() for page in reader.pages]
    texts = [text for text in texts if "Beginmark" in text]
    assert len(texts) == len(DIAGRAMS)
    for (dot, labels), text in zip(DIAGRAMS.items(), texts, strict=True):
        drawn = text.split("Beginmark")[1].split("Endmark")[0]
        lines = [line.strip() for line in drawn.splitlines() if line.strip()]
        assert sorted(lines) == sorted(labels), dot
