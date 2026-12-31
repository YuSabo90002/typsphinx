"""
Gate for the index at the end of the PDF (#273).

The gate reads the PDFs: which entries are in the index of each PDF, the page numbers
behind them, and that the numbers lead to the page of the target.
"""

import re
import subprocess
import sys

import pytest

pytest.importorskip("typst")
pypdf = pytest.importorskip("pypdf")

CONF = """\
project = "gate"
author = "gate"
language = "en"
extensions = ["typsphinx"]
typst_document_templates = {
    name: {"template": f"_{name}/{name}.typ"} for name in ("silent", "roman")
}
typst_documents = [
    ("index", "a", "A", "gate"),
    ("other", "b", "B", "gate"),
    ("plain", "c", "C", "gate"),
    ("index", "silent-out", "A", "gate", "silent"),
    ("index", "roman-out", "A", "gate", "roman"),
]
"""

SILENT = """\
#let project(title: "", authors: (), date: none, body, ..rest) = body
"""

ROMAN = """\
#import "/_typsphinx/index.typ": typsphinx-index
#let project(title: "", authors: (), date: none, body, ..rest) = {
  set page(numbering: "i")
  set heading(numbering: "1.")
  body
  {
    set text(size: 8pt)
    set columns(gutter: 1cm)
    show emph: it => text(fill: gray, it.body)
    show link: set text(fill: blue)
    show heading: it => align(right, upper(it.body))
    show pagebreak: none
    typsphinx-index(title: [Words], columns: 3)
  }
}
"""

SOURCES = {
    "index": "A\n=\n\n.. toctree::\n\n   one\n   sub/shared\n   genindex\n",
    "other": """\
:orphan:

B
=

.. toctree::

   sub/shared

.. index:: only other
.. index:: see: ghost; apple

Text.
""",
    "plain": ":orphan:\n\nC\n=\n\nText.\n",
    "one": """\
.. index:: before section

One
===

.. index::
   single: apple; red
   pair: loop; statement
   triple: aa; bb; cc
   see: fruit; apple
   seealso: apple; pear
   single: "quote\\ # $x$ *a* _b_ <c>"

Text with :index:`role word` and :index:`!main thing`. :index:`main thing` again.

.. py:function:: func()
   :module: first

.. envvar:: MY_VAR

.. option:: --opt

.. glossary::

   some term
      Definition.

.. table:: Caption

   ==================== =====
   :index:`head word`   b
   ==================== =====
   :index:`cell word`   c
   ==================== =====

Note [#f]_.

.. [#f] :index:`note word`.

.. raw:: typst

   pagebreak()

.. index:: apple, main thing

Heading with :index:`title word`
--------------------------------

Text.
""",
    "sub/shared": """\
Shared
======

.. index:: apple; red

.. py:function:: func()
   :module: second
""",
}


@pytest.fixture(scope="module")
def build(tmp_path_factory):
    source = tmp_path_factory.mktemp("index")
    files = {f"{name}.rst": text for name, text in SOURCES.items()}
    files |= {"conf.py": CONF}
    files |= {"_silent/silent.typ": SILENT, "_roman/roman.typ": ROMAN}
    for name, text in files.items():
        (source / name).parent.mkdir(exist_ok=True)
        (source / name).write_text(text, encoding="utf-8")
    out = source / "_build"
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "-b", "typstpdf", source, out],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return out


def index_lines(pdf):
    """Return the lines of the index, without the numbers of its pages."""
    pages = [
        [
            line.strip().replace("\u200b", "")
            for line in page.extract_text().splitlines()
        ]
        for page in pypdf.PdfReader(pdf).pages
    ]
    first = [lines[0] for lines in pages].index("Index")
    return [line for lines in pages[first:] for line in lines[:-1]][1:]


def test_entries_and_pages(build):
    """Title and contents are pages 1 and 2, the page break is behind page 3."""
    assert index_lines(build / "a.pdf") == [
        "Symbols",
        '"quote\\ # $x$ *a* _b_ <c>", 3',
        "--opt",
        "command line option, 3",
        "A",
        "aa",
        "bb cc, 3",
        "apple, 4, see also pear",
        "red, 3, 4",
        "B",
        "bb",
        "cc, aa, 3",
        "before section, 3",
        "C",
        "cc",
        "aa bb, 3",
        "cell word, 3",
        "command line option",
        "--opt, 3",
        "E",
        "environment variable",
        "MY_VAR, 3",
        "F",
        "fruit, see apple",
        "func() (in module first), 3",
        "func() (in module second), 4",
        "H",
        "head word, 3",
        "L",
        "loop",
        "statement, 3",
        "M",
        "main thing, 3, 4",
        "N",
        "note word, 3",
        "R",
        "role word, 3",
        "S",
        "some term, 3",
        "statement",
        "loop, 3",
        "T",
        "title word, 4",
    ]


def test_only_entries_of_the_same_pdf(build):
    """``func()`` of the first module is not in this PDF, but the second one is."""
    assert index_lines(build / "b.pdf") == [
        "A",
        "apple",
        "red, 3",
        "F",
        "func() (in module second), 3",
        "G",
        "ghost, see apple",
        "O",
        "only other, 3",
    ]


def test_numbers_link_to_the_pages(build):
    reader = pypdf.PdfReader(build / "a.pdf")
    page = reader.pages[-1]
    numbers = re.findall(r"(?<=, )\d+", "\n".join(index_lines(build / "a.pdf")))
    pages = {p.indirect_reference.idnum: i + 1 for i, p in enumerate(reader.pages)}
    targets = []
    for annotation in page["/Annots"]:
        action = annotation.get_object()
        dest = action["/A"]["/D"] if "/A" in action else action["/Dest"]
        if isinstance(dest, str):
            dest = reader.named_destinations[dest].dest_array
        targets.append(pages[dest[0].idnum])
    assert sorted(targets) == sorted(map(int, numbers))


def test_main_entry_is_bold(build):
    """The page has the main entry and a second one, so the number is there once."""
    runs = []
    pypdf.PdfReader(build / "a.pdf").pages[-1].extract_text(
        visitor_text=lambda text, cm, tm, font, size: runs.append(
            (text.strip(), "Bold" in (font or {}).get("/BaseFont", ""))
        )
    )
    # The letters are bold as well.
    bold = [text for text, is_bold in runs if is_bold and text.isdigit()]
    # "main thing" and "some term"
    assert bold == ["3", "3"], runs


def test_index_is_in_the_contents(build):
    contents = pypdf.PdfReader(build / "a.pdf").pages[1].extract_text()
    assert re.search(r"^Index[ .]+5$", contents, re.M), contents


def test_no_entries_print_nothing(build):
    pages = [page.extract_text() for page in pypdf.PdfReader(build / "c.pdf").pages]
    assert len(pages) == 3
    assert "Index" not in "".join(pages)


def test_template_decides(build):
    """No call prints no index; arguments, rules and the page numbering have an effect."""
    silent = pypdf.PdfReader(build / "silent-out.pdf")
    assert len(silent.pages) == 2
    assert "role word" in silent.pages[0].extract_text()

    # Behind the text of the last page, because of the rule for page breaks.
    styled = pypdf.PdfReader(build / "roman-out.pdf")
    assert len(styled.pages) == 2
    text = styled.pages[1].extract_text()
    assert "WORDS" in text and "\nred, i, ii\n" in text, text


def test_title_is_translated(tmp_path):
    conf = 'project = "p"\nlanguage = "ja"\nextensions = ["typsphinx"]\n'
    (tmp_path / "conf.py").write_text(conf, encoding="utf-8")
    text = "A\n=\n\n.. index:: see: b; c\n"
    (tmp_path / "index.rst").write_text(text, encoding="utf-8")
    out = tmp_path / "_build"
    subprocess.run(
        [sys.executable, "-m", "sphinx", "-q", "-b", "typst", tmp_path, out], check=True
    )
    generated = (out / "_typsphinx" / "index.typ").read_text(encoding="utf-8")
    assert '#let default-title = "索引"' in generated
    # The label of "see" is found although its text is translated.
    assert 'labels: ("index:index-0",)' in generated


def test_long_names_stay_in_the_column(tmp_path):
    """A name that is wider than a column breaks instead of running into the next."""
    conf = 'project = "p"\nlanguage = "en"\nextensions = ["typsphinx"]\n'
    conf += 'typst_documents = [("index", "out", "P", "a")]\n'
    (tmp_path / "conf.py").write_text(conf, encoding="utf-8")
    scope = "a_package.with_modules.that_have.quite_long_names.and.one_more.AClass"
    text = f"A\n=\n\n.. py:method:: {scope}.method()\n"
    (tmp_path / "index.rst").write_text(text, encoding="utf-8")
    out = tmp_path / "_build"
    subprocess.run(
        [sys.executable, "-m", "sphinx", "-q", "-b", "typstpdf", tmp_path, out],
        check=True,
    )
    lines = index_lines(out / "out.pdf")
    assert lines[1].startswith("method()")
    assert len(lines) > 3, lines
    assert max(map(len, lines)) < 50, lines
    # The explanation is in italics.
    fonts = pypdf.PdfReader(out / "out.pdf").pages[-1]["/Resources"]["/Font"]
    assert any("Italic" in font["/BaseFont"] for font in fonts.values()), fonts
