"""
Gate for ``.. inheritance-diagram::``: it is drawn like a ``graphviz`` diagram (#278).
"""

import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

pypdf = pytest.importorskip("pypdf")
pytest.importorskip("typst")

pytestmark = pytest.mark.slow

CONF = """\
import os
import sys

sys.path.insert(0, os.path.abspath("."))
project = "Inheritance"
extensions = ["typsphinx", "sphinx.ext.inheritance_diagram"]
typst_documents = [("index", "master", "Inheritance", "Author")]
"""

# The backslash in the last docstring ends the DOT string too late if the
# docstring becomes a tooltip.
MODULE = '''\
class Wexbase:
    """Sentinel docstring."""


class Wexbaselong(Wexbase):
    pass


class Jontar(Wexbaselong):
    r"""Ends with a backslash \\
    here."""
'''


def _build(
    tmp_path: Path, pages: dict[str, str], conf: str = ""
) -> tuple[str, str, pypdf.PdfReader]:
    """Build the PDF; return the warnings, the index content file and the PDF."""
    source_dir = tmp_path / "source"
    build_dir = tmp_path / "_build"
    source_dir.mkdir()
    (source_dir / "conf.py").write_text(CONF + conf, encoding="utf-8")
    (source_dir / "wexmod.py").write_text(MODULE, encoding="utf-8")
    for name, page in pages.items():
        (source_dir / f"{name}.rst").write_text(page, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-q", "-b", "typstpdf"]
        + [str(source_dir), str(build_dir)],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    assert result.returncode == 0, result.stderr
    return (
        result.stderr,
        (build_dir / "index.typ").read_text(encoding="utf-8"),
        pypdf.PdfReader(str(build_dir / "master.pdf")),
    )


def _text(reader: pypdf.PdfReader) -> str:
    return "\n".join(page.extract_text() for page in reader.pages)


def _drawn(text: str) -> Counter[str]:
    """Count the class names. The labels of one diagram can be on one line."""
    return Counter(re.findall(r"(?:wexmod\.)?(?:Jontar|Wexbaselong|Wexbase)", text))


def _diagram_page(reader: pypdf.PdfReader) -> pypdf.PageObject:
    """Return the page with the text ``Beginmark``."""
    (page,) = [page for page in reader.pages if "Beginmark" in page.extract_text()]
    return page


def _links(page: pypdf.PageObject) -> list[pypdf.generic.DictionaryObject]:
    """Return the links of a page from left to right."""
    links = [link.get_object() for link in page.get("/Annots") or []]
    return sorted(links, key=lambda link: float(link["/Rect"][0]))


def test_diagram_is_drawn_without_a_warning(tmp_path):
    """The plain, the captioned and the list item form are all in the PDF."""
    warnings, content, reader = _build(
        tmp_path,
        {
            "index": "Title\n=====\n\n"
            ".. inheritance-diagram:: wexmod.Jontar\n\n"
            ".. _captioned:\n\n"
            ".. inheritance-diagram:: wexmod.Jontar\n"
            "   :caption: Captionquorl\n"
            "   :parts: 1\n\n"
            "See :numref:`captioned`.\n\n"
            "- Item\n\n"
            "  .. inheritance-diagram:: wexmod.Jontar\n\n"
            "  Rest\n"
        },
        "numfig = True\n",
    )
    text = _text(reader)
    drawn = _drawn(text)

    assert warnings == ""
    assert "omitted" not in text
    for name in ("Wexbase", "Wexbaselong", "Jontar"):
        assert drawn[f"wexmod.{name}"] == 2, text
        assert drawn[name] == 1, text
    assert "Captionquorl" in text
    assert "Rest" in text
    assert re.search(r"See\s+Fig\.\s+1", text), text
    assert content.count('alt: "Inheritance diagram of wexmod.Jontar"') == 3
    # No description of the classes: no links, and no tooltips either.
    assert "let targets" not in content
    assert "tooltip" not in content


def test_attribute_settings_reach_the_diagram(tmp_path):
    """The settings win over the defaults of Sphinx and of typsphinx."""
    _, content, _ = _build(
        tmp_path,
        {"index": "Title\n=====\n\n.. inheritance-diagram:: wexmod.Jontar\n"},
        'inheritance_graph_attrs = {"rankdir": "TB"}\n'
        'inheritance_node_attrs = {"fontname": "Quorlfont", "fontcolor": "red"}\n'
        'inheritance_edge_attrs = {"color": "blue"}\n',
    )

    assert "rankdir=TB;" in content
    assert "rankdir=LR" not in content
    assert content.count("fontname=Quorlfont") == 3
    assert content.count("fontcolor=red") == 3
    assert content.count("color=blue") == 2


@pytest.mark.parametrize("options", ["", "   :parts: 1\n", "   :caption: Text\n"])
def test_class_names_link_to_their_descriptions(tmp_path, options):
    """
    The descriptions are in the same document and in another one.

    ``Wexbase`` is a part of ``Wexbaselong``, which must get only its own link.
    Each description is on a page of its own, which shows where a link goes.
    """
    pagebreak = ".. raw:: typst\n\n   pagebreak()\n\n"
    warnings, _, reader = _build(
        tmp_path,
        {
            "index": "Title\n=====\n\nBeginmark\n\n"
            ".. inheritance-diagram:: wexmod.Jontar\n"
            + options
            + "\n"
            + pagebreak
            + ".. py:class:: wexmod.Jontar\n\n   Here is Jontar.\n\n"
            + pagebreak
            + ".. toctree::\n\n   other\n",
            "other": "Other\n=====\n\n"
            ".. py:class:: wexmod.Wexbase\n\n   Here is Wexbase.\n\n"
            + pagebreak
            + ".. py:class:: wexmod.Wexbaselong\n\n   Here is Wexbaselong.\n",
        },
    )
    texts = {
        page.indirect_reference.idnum: page.extract_text() for page in reader.pages
    }
    targets = [
        re.findall(
            r"Here is (\w+)",
            texts[list.__getitem__(link["/Dest"].get_object(), 0).idnum],
        )
        for link in _links(_diagram_page(reader))
    ]

    assert warnings == ""
    assert targets == [["Wexbase"], ["Wexbaselong"], ["Jontar"]]


def test_description_outside_of_the_pdf_gets_no_link(tmp_path):
    """The page is in the project, but not in this PDF, so the name stays text."""
    warnings, content, reader = _build(
        tmp_path,
        {
            "index": "Title\n=====\n\nBeginmark\n\n"
            ".. inheritance-diagram:: wexmod.Wexbase\n",
            "other": ":orphan:\n\nOther\n=====\n\n.. py:class:: wexmod.Wexbase\n",
        },
    )

    assert warnings == ""
    assert "<other:wexmod.Wexbase>" in content
    assert _drawn(_text(reader)) == {"wexmod.Wexbase": 1}
    assert _links(_diagram_page(reader)) == []


def test_class_of_another_project_links_to_its_url(tmp_path):
    """intersphinx makes such a reference. The test needs no network."""
    warnings, _, reader = _build(
        tmp_path,
        {
            "index": "Title\n=====\n\nBeginmark\n\n"
            ".. inheritance-diagram:: wexmod.Wexbase\n"
        },
        "from docutils import nodes\n"
        "def _resolve(app, env, node, contnode):\n"
        '    url = "https://example.org/api.html#" + node["reftarget"]\n'
        '    return nodes.reference("", "", contnode, internal=False, refuri=url)\n'
        "def setup(app):\n"
        '    app.connect("missing-reference", _resolve)\n',
    )

    assert warnings == ""
    (link,) = _links(_diagram_page(reader))
    assert link["/A"]["/URI"] == "https://example.org/api.html#wexmod.Wexbase"


def test_wide_diagram_in_an_admonition_and_a_table(tmp_path):
    """The containers make the same room as for a graphviz diagram."""
    warnings, content, reader = _build(
        tmp_path,
        {
            "index": "Title\n=====\n\n"
            ".. note::\n\n   .. inheritance-diagram:: wexmod.Jontar\n\n"
            ".. list-table::\n\n"
            "   * - Cell\n"
            "     - .. inheritance-diagram:: wexmod.Jontar\n"
        },
    )

    assert warnings == ""
    assert content.count("let typsphinx-probe") == 2
    assert _drawn(_text(reader))["wexmod.Jontar"] == 2
