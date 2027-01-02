"""
Gate for the number in ``:numref:`` to a figure, a table or a code block (#283).

The gate reads the PDFs: the number is that of the caption in the same PDF, whatever
number Sphinx has for the target.
"""

import base64
import re
import subprocess
import sys

import pytest

pytest.importorskip("typst")
pypdf = pytest.importorskip("pypdf")

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6"
    "kgAAAABJRU5ErkJggg=="
)

CONF = """\
project = "gate"
author = "gate"
language = "en"
extensions = ["typsphinx"]
numfig = True
smartquotes = False
exclude_patterns = ["_*"]
typst_document_templates = {
    name: {"template": f"_{name}/{name}.typ"} for name in ("chapters", "none")
}
typst_documents = [
    ("index", "a", "A", "gate"),
    ("other", "b", "B", "gate"),
    ("other", "chapters", "B", "gate", "chapters"),
    ("other", "none", "B", "gate", "none"),
]
"""

TEMPLATE = """\
#let project(title: "", authors: (), date: none, body, ..rest) = {{
  set heading(numbering: "1.")
  {rules}
  body
}}
"""

#: A numbering that depends on the place of the figure, not of the reference.
CHAPTERS = """\
set figure(numbering: n => numbering("1-1", counter(heading).at(here()).at(1), n))
  show heading.where(level: 2): it => {
    for kind in (image, table, raw) { counter(figure.where(kind: kind)).update(0) }
    it
  }
"""


def items(name: str) -> str:
    """A captioned figure, table and code block, with the label in front or as option."""
    return f"""
.. _{name}-fig:

.. figure:: dot.png

   {name} figcap

.. table:: {name} tabcap
   :name: {name}-tab

   == ==
   a  b
   == ==

.. _{name}-code:

.. code-block:: python
   :caption: {name} codecap

   x = 1
   y = 2

"""


def refs(name: str) -> str:
    return f"""
| {name} plain :numref:`{name}-fig`, :numref:`{name}-tab`, :numref:`{name}-code` end
| {name} old :numref:`P %s Q <{name}-fig>` end
| {name} new :numref:`P {{number}} Q {{name}} <{name}-tab>` end
| {name} name :numref:`only {{name}} <{name}-fig>` end
"""


SOURCES = {
    "index": "A\n=\n\n.. toctree::\n   :numbered:\n\n   first\n   shared\n",
    "other": ":orphan:\n\nB\n=\n\n.. toctree::\n\n   only\n   shared\n",
    "first": "First\n=====\n" + items("first") + refs("first"),
    "only": "Only\n====\n" + items("only") + items("more") + refs("only"),
    "shared": "Shared\n======\n"
    + items("shared")
    + refs("shared")
    + refs("only")
    + refs("first")
    + """
.. figure:: dot.png

   In caption :numref:`shared-fig` end

.. parsed-literal::

   In code :numref:`shared-fig` end

- In item
- :numref:`shared-fig` end

Term :numref:`shared-fig` end
   Text.
""",
}


@pytest.fixture(scope="module")
def build(tmp_path_factory):
    source = tmp_path_factory.mktemp("numref")
    (source / "conf.py").write_text(CONF, encoding="utf-8")
    (source / "dot.png").write_bytes(PNG)
    for name, text in SOURCES.items():
        (source / f"{name}.rst").write_text(text, encoding="utf-8")
    rules = {"chapters": CHAPTERS, "none": "set figure(numbering: none)"}
    for name, text in rules.items():
        (source / f"_{name}").mkdir()
        (source / f"_{name}/{name}.typ").write_text(
            TEMPLATE.format(rules=text), encoding="utf-8"
        )
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-b", "typstpdf", source, source / "out"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert result.returncode == 0, result.stderr
    assert "WARNING" not in result.stderr, result.stderr

    def text(name: str) -> str:
        reader = pypdf.PdfReader(source / "out" / f"{name}.pdf")
        pages = " ".join(page.extract_text() for page in reader.pages)
        return re.sub(r"\s+", " ", pages)

    return text


def check(text: str, name: str, number: str) -> None:
    """The captions of ``name`` and the references to them have ``number``."""
    for kind, caption in {
        "Fig.": "figcap",
        "Table": "tabcap",
        "Listing": "codecap",
    }.items():
        assert f"{kind} {number}: {name} {caption}" in text
    plain = f"Fig. {number}, Table {number}, Listing {number}"
    assert f"{name} plain {plain} end" in text
    assert f"{name} old P {number} Q end" in text
    assert f"{name} new P {number} Q {name} tabcap end" in text
    assert f"{name} name only {name} figcap end" in text


def test_numbered_toctree(build):
    text = build("a")
    check(text, "first", "1.1.1")
    check(text, "shared", "1.2.1")


def test_document_that_root_doc_does_not_reach(build):
    text = build("b")
    check(text, "only", "1.1.1")
    check(text, "shared", "1.2.1")


def test_numbering_that_depends_on_the_place(build):
    """The references to ``only`` in ``shared`` have the chapter of the caption."""
    text = build("chapters")
    check(text, "only", "1-1")
    check(text, "shared", "2-1")
    assert text.count("only plain Fig. 1-1, Table 1-1, Listing 1-1 end") == 2


@pytest.mark.parametrize("place", ["In caption", "In code", "In item •", "Term"])
def test_places(build, place):
    assert f"{place} Fig. 1.2.1 end" in build("a")
    assert f"{place} Fig. 1.2.1 end" in build("b")


def check_captions(text: str, name: str) -> None:
    """The captions of ``name`` stand in for the references to them."""
    assert f"{name} plain {name} figcap, {name} tabcap, {name} codecap end" in text
    assert f"{name} old {name} figcap end" in text
    assert f"{name} new {name} tabcap end" in text
    assert f"{name} name only {name} figcap end" in text


def test_target_in_another_pdf(build):
    """Also for ``first``, which Sphinx numbers (#287)."""
    check_captions(build("a"), "only")
    check_captions(build("b"), "first")


def test_template_without_numbers(build):
    """Never the number that Sphinx has for ``shared`` and ``first``."""
    text = build("none")
    for name in ("shared", "only", "first"):
        check_captions(text, name)
