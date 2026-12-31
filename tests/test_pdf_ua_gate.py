"""
Gate for documents that must meet PDF/UA-1 (Issue #309).

Typst refuses a PDF/UA-1 file with an equation or an image that has neither an
alternative text nor the mark of an artifact. The builds are real
``sys.executable -m sphinx`` subprocesses, and the assertions read the
structure tree of the PDF, which is what a screen reader gets.
"""

import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest
from pypdf import PdfReader
from pypdf.generic import ArrayObject, DictionaryObject

from typsphinx.typst_deps import CLUE_FUNCTIONS

SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20">'
    '<rect width="20" height="20"/></svg>'
)

ADMONITIONS = (
    "attention",
    "caution",
    "danger",
    "error",
    "hint",
    "important",
    "note",
    "seealso",
    "tip",
    "warning",
)

DOCUMENT = r"""
Title
=====

.. role:: native(math)
   :class: typst-native

Inline :math:`\frac{a}{b}` and native :native:`x_"max"`.

.. math::
   :label: euler

   e^{i\pi} + 1 = 0

See :eq:`euler`.

.. math::
   :class: typst-native

   sum_(k=1)^n k

* An item with :math:`y_1`

  .. math:: z^2

=============== =====
:math:`h_1`     Head
=============== =====
:math:`c_1`     Cell
=============== =====

.. topic:: A topic

   With :math:`t_1`.

.. todo:: Write this.

.. admonition:: Own title

   .. code-block:: python

      nested = 1

.. code-block:: python
   :linenos:
   :emphasize-lines: 2
   :caption: Listing

   x = 1
   y = 2

.. code-block:: text

   plain

.. code-block:: none

   nothing

.. code-block:: nosuchlanguage

   unknown

>>> 1 + 1
2

.. parsed-literal::

   with *markup* and :math:`p_1`

.. figure:: square.svg
   :alt: A square

   Caption with :math:`f_1`

.. digraph:: g
   :alt: Two nodes

   a -> b
""" + "".join(f"\n.. {name}:: Text of {name}.\n" for name in ADMONITIONS)


def _build(
    src: Path, documents: dict[str, str], config: str = ""
) -> tuple[subprocess.CompletedProcess[str], Path]:
    src.mkdir(exist_ok=True)
    (src / "square.svg").write_text(SVG, encoding="utf-8")
    (src / "conf.py").write_text(
        'project = "Gate"\nauthor = "Author"\n'
        'extensions = ["typsphinx", "sphinx.ext.todo", "sphinx.ext.graphviz"]\n'
        "todo_include_todos = True\n"
        'typst_documents = [("index", "gate", "Gate", "Author")]\n'
        'typst_compile_options = {"pdf_standards": ["ua-1"]}\n' + config,
        encoding="utf-8",
    )
    for name, text in documents.items():
        (src / f"{name}.rst").write_text(text, encoding="utf-8")
    return _run(src)


def _run(src: Path) -> tuple[subprocess.CompletedProcess[str], Path]:
    out = src.parent / "out"
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-b", "typstpdf", str(src), str(out)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=dict(os.environ, LC_ALL="C", PYTHONIOENCODING="utf-8"),
    )
    return result, out


def _elements(element: object) -> Iterator[DictionaryObject]:
    """Yield the elements of a structure tree."""
    if hasattr(element, "get_object"):
        element = element.get_object()
    if isinstance(element, ArrayObject):
        for child in element:
            yield from _elements(child)
    elif isinstance(element, DictionaryObject):
        yield element
        yield from _elements(element.get("/K"))


def _alternative_texts(pdf: Path, kind: str) -> list[str]:
    root = PdfReader(pdf).root_object["/StructTreeRoot"]
    return [
        str(element.get("/Alt"))
        for element in _elements(root)
        if element.get("/S") == kind
    ]


def test_document_meets_pdf_ua_1(tmp_path: Path) -> None:
    result, out = _build(tmp_path / "src", {"index": DOCUMENT})
    assert result.returncode == 0, result.stdout + result.stderr

    # The equations have their source, in the order of the document.
    assert _alternative_texts(out / "gate.pdf", "/Formula") == [
        r"\frac{a}{b}",
        'x_"max"',
        r"e^{i\pi} + 1 = 0",
        "sum_(k=1)^n k",
        "y_1",
        "z^2",
        "h_1",
        "c_1",
        "t_1",
        "p_1",
        "f_1",
    ]
    # Only the image and the diagram are figures: a screen reader skips the icons.
    figures = _alternative_texts(out / "gate.pdf", "/Figure")
    assert [alt for alt in figures if alt != "None"] == ["A square", "Two nodes"]


def test_every_clue_function_meets_pdf_ua_1(tmp_path: Path) -> None:
    calls = "".join(f"   #{name}[Text]\n" for name in CLUE_FUNCTIONS)
    text = (
        "Title\n=====\n\n.. raw:: typst\n\n"
        "   [\n" + calls + '   #mi("a", alt: "own text")\n'
        '   #mitex(`text`, mode: "text")\n   ]\n'
    )
    result, out = _build(tmp_path / "src", {"index": text})
    assert result.returncode == 0, result.stdout + result.stderr
    assert _alternative_texts(out / "gate.pdf", "/Formula") == ["own text"]


def test_images_without_alt_are_named(tmp_path: Path) -> None:
    src = tmp_path / "src"
    documents = {
        "index": "Title\n=====\n\n.. toctree::\n\n   child\n\n"
        ".. image:: square.svg\n   :alt: A square\n",
        "child": "Child\n=====\n\n.. image:: square.svg\n\n"
        ".. only:: html\n\n   .. image:: square.svg\n\n"
        ".. digraph:: g\n\n   a -> b\n",
        "other": ":orphan:\n\nOther\n=====\n\n.. image:: square.svg\n",
    }
    result, out = _build(src, documents)
    # The second build writes no document again.
    for attempt in (result, _run(src)[0]):
        assert attempt.returncode != 0
        named = [
            line.partition("child.rst:")[2]
            for line in attempt.stderr.splitlines()
            if "has no alternative text" in line
        ]
        assert [line.partition(":")[0] for line in named] == ["4", "12"], attempt.stderr
        # Sphinx gives a diagram the line of its content.
        assert "image 'square.svg'" in named[0]
        assert "diagram" in named[1]
    assert not (out / "gate.pdf").exists()


@pytest.mark.parametrize("directive", ["image", "figure"])
def test_images_without_alt_build_without_the_standard(
    tmp_path: Path, directive: str
) -> None:
    result, out = _build(
        tmp_path / "src",
        {"index": f"Title\n=====\n\n.. {directive}:: square.svg\n"},
        "typst_compile_options = {}\n",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "alternative text" not in result.stderr
    assert (out / "gate.pdf").is_file()
