"""
Gate for the ``autosummary`` directive (#269).

Its two nodes are subclasses of ``nodes.comment``, so the table and the generated
pages were dropped without a warning.
"""

import re
import subprocess
import sys

import pytest

pytest.importorskip("typst")
pypdf = pytest.importorskip("pypdf")

CONF = """\
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
project = "gate"
author = "gate"
language = "en"
extensions = ["typsphinx", "sphinx.ext.autodoc", "sphinx.ext.autosummary"]
typst_documents = [("index", "manual", "Manual", "gate")]
"""

#: Not the standard library: the docstrings of ``os.path`` differ on Windows.
MODULE = '''\
def join(a, *p):
    """Join the parts.

    Only the generated page has this sentence.
    """


def exists(path):
    """Test whether a path exists."""


def split(p):
    """Split a pathname."""


def isabs(s):
    """Test whether a path is absolute."""
'''

INDEX = """\
Top
===

Before.

.. autosummary::
   :toctree: gen

   demopaths.join
   demopaths.exists

After.

- item

  .. autosummary::

     demopaths.split

  tail

.. list-table::
   :widths: 30 70

   * - cell
     - .. autosummary::

          demopaths.isabs
"""


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    root = tmp_path_factory.mktemp("autosummary")
    source, out = root / "source", root / "out"
    source.mkdir()
    (source / "conf.py").write_text(CONF, encoding="utf-8")
    (source / "demopaths.py").write_text(MODULE, encoding="utf-8")
    (source / "index.rst").write_text(INDEX, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "-b", "typstpdf", source, out],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    reader = pypdf.PdfReader(out / "manual.pdf")
    pdf = "\n".join(page.extract_text() for page in reader.pages)
    # Drop the zero-width break points inside the names.
    pdf = re.sub(r"\s+", " ", pdf.replace("\u200b", ""))
    return (out / "index.typ").read_text(encoding="utf-8"), pdf


def test_table_stands_between_the_paragraphs(built):
    typ, _ = built
    between = typ[typ.index('"Before."') : typ.index('"After."')]
    assert "table(" in between
    assert "Test whether a path exists." in between


def test_generated_pages_are_in_the_pdf(built):
    typ, pdf = built
    assert 'include("gen/demopaths.join.typ")' in typ
    assert 'include("gen/demopaths.exists.typ")' in typ
    assert "Only the generated page has this sentence." in pdf


def test_names_link_to_the_generated_pages(built):
    typ, _ = built
    assert "link(<gen_u2f_demopaths.join:demopaths.join>" in typ


@pytest.mark.parametrize(
    "summary", ["Split a pathname", "Test whether a path is absolute"]
)
def test_table_in_a_list_item_and_in_a_cell(built, summary):
    assert summary in built[1]


def test_ordinary_table_keeps_its_widths(built):
    typ, _ = built
    assert "columns: (30fr, 70fr)" in typ
    assert "10fr" not in typ


def test_name_column_is_as_wide_as_the_longest_name(tmp_path):
    """
    Short names leave the room to the summaries, a long one stays on one line,
    and one that is too long still leaves room for its summary.
    """
    long = "interpolate_missing_values_of_frame"
    too_long = "_".join(["very"] * 24)
    (tmp_path / "conf.py").write_text(CONF, encoding="utf-8")
    (tmp_path / "widthdemo.py").write_text(
        "".join(
            f'def {name}():\n    """Summary of {number}."""\n\n\n'
            for number, name in enumerate(["f", long, too_long])
        ),
        encoding="utf-8",
    )
    table = ".. autosummary::\n   :nosignatures:\n\n   ~widthdemo.{}\n\nText.\n\n"
    (tmp_path / "index.rst").write_text(
        "Top\n===\n\n" + "".join(table.format(n) for n in ("f", long, too_long)),
        encoding="utf-8",
    )
    out = tmp_path / "out"
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "-b", "typstpdf", tmp_path, out],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    assert result.returncode == 0, result.stdout + result.stderr

    starts, names = {}, set()

    def visit(text, cm, tm, _font, _size):
        text = text.replace("\u200b", "").strip()
        names.add(text)
        if match := re.match(r"Summary of (\d)", text):
            starts[int(match[1])] = tm[4] * cm[0] + tm[5] * cm[2] + cm[4]

    for page in pypdf.PdfReader(out / "manual.pdf").pages:
        page.extract_text(visitor_text=visit)
    assert long in names
    assert starts[0] < 120 < 250 < starts[1] < starts[2] < 370
