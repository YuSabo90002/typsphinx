"""
Gate for ``.. graphviz:: some.dot``: a diagram whose DOT code is in a file.

Sphinx reads the file into ``node["code"]``, so the output must be the same as
for the same code in the directive body. Only a file can be empty or start with
a byte order mark, and Graphviz fails on both, so these have tests of their own.
Those files are written by the tests, because editors and git hooks change them.
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pypdf = pytest.importorskip("pypdf")
pytest.importorskip("typst")

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "graphviz_external_dot_gate"

# Quoted labels in external.dot. index.rst does not name them.
LABELS = ("Wexlorbprime", "Jontarbsecond")

pytestmark = pytest.mark.slow


def _build(source_dir: Path, tmp_path: Path) -> tuple[str, str, str]:
    """Build the PDF; return the warnings, the content file and the PDF text."""
    build_dir = tmp_path / "_build"
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-q", "-b", "typstpdf"]
        + [str(source_dir), str(build_dir)],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    assert result.returncode == 0, result.stderr
    reader = pypdf.PdfReader(str(build_dir / "master.pdf"))
    return (
        result.stderr,
        (build_dir / "index.typ").read_text(encoding="utf-8"),
        "\n".join(page.extract_text() for page in reader.pages),
    )


@pytest.fixture
def project(tmp_path):
    """Return a function that makes a project from a page and a ``.dot`` file."""

    def make(index: str, dot: bytes) -> Path:
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        shutil.copy(FIXTURE_DIR / "conf.py", source_dir)
        (source_dir / "index.rst").write_text(index, encoding="utf-8")
        (source_dir / "file.dot").write_bytes(dot)
        return source_dir

    return make


def test_every_external_file_is_drawn_without_a_warning(tmp_path):
    """The plain, the captioned and the list item form are all in the PDF."""
    warnings, content, text = _build(FIXTURE_DIR, tmp_path)

    assert warnings == ""
    assert "omitted" not in text
    for label in LABELS:
        assert text.count(label) == 3, text
    assert content.count('render("') == 3
    assert 'engine: "neato"' in content
    assert 'alt: "Alternative text"' in content
    assert "Captionquorl" in text
    assert re.search(r"See\s+Fig\.\s+1", text), text


def test_output_is_the_same_as_for_inline_code(tmp_path):
    """The page gives the same Typst code when the DOT code is in the body."""
    _, external, _ = _build(FIXTURE_DIR, tmp_path / "external")

    source_dir = tmp_path / "source"
    shutil.copytree(FIXTURE_DIR, source_dir)
    dot = (FIXTURE_DIR / "diagrams" / "external.dot").read_text(encoding="utf-8")
    page = (FIXTURE_DIR / "index.rst").read_text(encoding="utf-8")

    def to_inline(match: re.Match[str]) -> str:
        indent = match[1] + "   "
        body = "".join(f"{indent}{line}\n" for line in dot.splitlines())
        return f"{match[1]}.. graphviz::\n{match[2]}\n{body}"

    page, count = re.subn(
        r"(?m)^( *)\.\. graphviz:: \S+\n((?: +:.+\n)*)", to_inline, page
    )
    assert count == 3
    (source_dir / "index.rst").write_text(page, encoding="utf-8")
    _, inline, _ = _build(source_dir, tmp_path / "inline")

    # Only the file ends with a line end.
    assert external.replace('}\\n"', '}"') == inline


def test_byte_order_mark_is_removed(project, tmp_path):
    """Graphviz reports a syntax error for a byte order mark."""
    source_dir = project(
        "Title\n=====\n\n.. graphviz:: file.dot\n",
        b'\xef\xbb\xbfdigraph { a [label="Wexlorbprime"]; }\n',
    )
    warnings, content, text = _build(source_dir, tmp_path)

    assert warnings == ""
    assert "\ufeff" not in content
    assert "Wexlorbprime" in text


@pytest.mark.parametrize("dot", [b"", b" \n\n", b"\xef\xbb\xbf"])
def test_empty_file_gives_one_warning_and_no_diagram(project, tmp_path, dot):
    """The page still builds, and a caption keeps its number and its label."""
    source_dir = project(
        "Title\n=====\n\n"
        "Before\n\n"
        ".. graphviz:: file.dot\n\n"
        "See :numref:`empty`.\n\n"
        "- Item\n\n"
        "  .. graphviz:: file.dot\n\n"
        "  Rest\n\n"
        ".. graphviz:: file.dot\n"
        "   :caption: Captionquorl\n"
        "   :name: empty\n\n"
        "After\n",
        dot,
    )
    warnings, content, text = _build(source_dir, tmp_path)

    assert warnings.count("WARNING") == 3, warnings
    assert warnings.count("Graphviz file 'file.dot' is empty") == 3, warnings
    assert "render(" not in content
    assert re.search(r"See\s+Fig\.\s+1", text), text
    for word in ("Before", "Item", "Rest", "Captionquorl", "After"):
        assert word in text


def test_diagram_in_an_admonition_may_cross_the_page(project, tmp_path):
    """A container makes the same room for a diagram from a file."""
    page = "Title\n=====\n\n.. note::\n\n   .. graphviz:: {}\n"
    dot = "digraph { a; }"
    _, external, _ = _build(
        project(page.format("file.dot"), dot.encode()), tmp_path / "external"
    )
    source_dir = tmp_path / "source"
    (source_dir / "index.rst").write_text(
        page.format(f"\n\n      {dot}"), encoding="utf-8"
    )
    _, inline, _ = _build(source_dir, tmp_path / "inline")

    assert external == inline
