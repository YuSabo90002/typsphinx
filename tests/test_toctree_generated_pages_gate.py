"""
Regression gate for ``genindex``, ``modindex`` or ``search`` in a toctree
aborting the PDF build (issue #270).

Sphinx accepts these names in a toctree although no source document exists, so
visit_toctree() emitted an include() of a file that no one writes. The entries
are now skipped, without a warning because they are valid. Any other entry
whose document does not exist is skipped with a warning.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

try:
    import typst  # noqa: F401

    TYPST_AVAILABLE = True
except ImportError:
    TYPST_AVAILABLE = False

needs_typst = pytest.mark.skipif(not TYPST_AVAILABLE, reason="typst-py is required")

GENERATED = ("genindex", "modindex", "search")

CONF = """\
extensions = ["typsphinx"]
typst_documents = [("index", "manual", "Title", "Author")]
"""

# Runs before Sphinx collects the toctrees, so the entry reaches both the
# doctree and env.toctree_includes.
ADD_GHOST_ENTRY = """
from sphinx import addnodes


def add_ghost(app, doctree):
    for toctree in doctree.findall(addnodes.toctree):
        toctree["entries"].append((None, "ghost"))
        toctree["includefiles"].append("ghost")


def setup(app):
    app.connect("doctree-read", add_ghost, priority=1)
"""


def _write_project(
    srcdir: Path, entries: tuple[str, ...], documents: tuple[str, ...] = ()
) -> None:
    srcdir.mkdir()
    (srcdir / "conf.py").write_text(CONF, encoding="utf-8")
    toctree = "".join(f"   {entry}\n" for entry in entries)
    (srcdir / "index.rst").write_text(
        f"Top\n===\n\n.. toctree::\n\n{toctree}", encoding="utf-8"
    )
    for docname in documents:
        (srcdir / f"{docname}.rst").write_text(
            f"Real {docname}\n=================\n\nBody of {docname}.\n",
            encoding="utf-8",
        )


def _build(
    builder: str, srcdir: Path, outdir: Path, *options: str
) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "sphinx",
            "-b",
            builder,
            *options,
            str(srcdir),
            str(outdir),
        ],
        capture_output=True,
        text=True,
        env={**os.environ, "LC_ALL": "C", "LANGUAGE": "en"},
    )


def _warning(docname: str) -> str:
    return f"toctree contains ref to nonexisting file '{docname}'"


@needs_typst
@pytest.mark.parametrize("name", GENERATED)
def test_only_entry_is_skipped_and_pdf_is_built(tmp_path, name):
    src, out = tmp_path / "src", tmp_path / "out"
    _write_project(src, (name,))
    # -W: a valid entry must not break a build that fails on warnings.
    result = _build("typstpdf", src, out, "-W")
    assert result.returncode == 0, result.stderr
    assert (out / "manual.pdf").is_file()
    assert "nonexisting" not in result.stderr
    # Nothing is left to include, so no empty context block is emitted.
    typ = (out / "index.typ").read_text(encoding="utf-8")
    assert "include(" not in typ
    assert "context {" not in typ
    assert f">{name}" not in (out / "manual.typ").read_text(encoding="utf-8")


@needs_typst
def test_real_documents_around_skipped_entries_are_kept(tmp_path):
    src, out = tmp_path / "src", tmp_path / "out"
    _write_project(src, ("one", *GENERATED, "two"), ("one", "two"))
    result = _build("typstpdf", src, out)
    assert result.returncode == 0, result.stderr
    typ = (out / "index.typ").read_text(encoding="utf-8")
    assert typ.count("include(") == 2
    pypdf = pytest.importorskip("pypdf")
    reader = pypdf.PdfReader(str(out / "manual.pdf"))
    text = "\n".join(page.extract_text() for page in reader.pages)
    assert "Body of one." in text
    assert "Body of two." in text


@needs_typst
def test_own_document_with_a_generated_name_is_included(tmp_path):
    src, out = tmp_path / "src", tmp_path / "out"
    _write_project(src, ("search",), ("search",))
    result = _build("typstpdf", src, out)
    assert result.returncode == 0, result.stderr
    assert _warning("search") not in result.stderr
    assert 'include("search.typ")' in (out / "index.typ").read_text(encoding="utf-8")


@needs_typst
def test_other_missing_document_is_skipped_with_a_warning(tmp_path):
    """An extension can leave a docname in the toctree that has no document."""
    src, out = tmp_path / "src", tmp_path / "out"
    _write_project(src, ("one",), ("one",))
    with (src / "conf.py").open("a", encoding="utf-8") as conf:
        conf.write(ADD_GHOST_ENTRY)
    result = _build("typstpdf", src, out)
    assert result.returncode == 0, result.stderr
    assert result.stderr.count(_warning("ghost")) == 1, result.stderr
    assert "[toc.not_readable]" in result.stderr
    typ = (out / "index.typ").read_text(encoding="utf-8")
    assert 'include("one.typ")' in typ
    assert "ghost" not in typ
