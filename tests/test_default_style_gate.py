"""
The default styles of elements in ``/_typsphinx/style.typ`` (#303).

They hold for every template, also with a ``typst_dependencies`` file of the project, and
the rules of the template are stronger. What the template draws itself is not styled.
"""

import re
import subprocess
import sys
from pathlib import Path

import pypdf
import pytest
from test_external_link_style_render_gate import BLUE, _read_page_link_styles

from typsphinx.typst_deps import render_default_deps
from typsphinx.typst_style import STYLE_IMPORT_PATH, render_style

# Typst's `red`, #ff4136, as the PDF writes it
RED = (1.0, 0.255, 0.212)
BLACK = (0.0,)

INDEX = """\
Title
=====

See `named <https://example.com/named>`_ and `other <https://example.com/other>`__.

.. raw:: typst

   link("https://example.com/raw")[raw]

.. list-table::
   :stub-columns: 1

   * - StubCell
     - PlainCell
"""

TEMPLATE = """\
#let project(title: "", authors: (), date: none, lang: "en", body) = {{
  link("https://example.com/template")[Template]
  {rules}
  body
}}
"""


def _build(tmp_path: Path, rules: str = "", conf: str = "") -> tuple[dict, dict]:
    """Return the style of each link by the end of its URL, and the font of each cell."""
    source = tmp_path / "source"
    (source / "_typst").mkdir(parents=True)
    (source / "index.rst").write_text(INDEX, encoding="utf-8")
    template = TEMPLATE.format(rules=rules)
    (source / "_typst" / "own.typ").write_text(template, encoding="utf-8")
    (source / "deps.typ").write_text(render_default_deps(), encoding="utf-8")
    (source / "conf.py").write_text(
        'extensions = ["typsphinx"]\n'
        'typst_documents = [("index", "book", "Title", "Author")]\n'
        'typst_dependencies = "deps.typ"\n'
        + (conf or 'typst_template = "_typst/own.typ"\n'),
        encoding="utf-8",
    )
    out = tmp_path / "out"
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "-b", "typstpdf", str(source), str(out)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    style = out / "_typsphinx" / "style.typ"
    assert style.read_text(encoding="utf-8") == render_style()

    links, fonts = {}, {}

    def visit(text, _cm, _tm, font, _size):
        for word in re.findall(r"StubCell|PlainCell", text):
            fonts[word] = str(font["/BaseFont"])

    for page in pypdf.PdfReader(out / "book.pdf").pages:
        for link in _read_page_link_styles(page):
            if link.uri:
                links[link.uri.rsplit("/", 1)[1]] = (link.fills, link.lines)
        page.extract_text(visitor_text=visit)
    return links, fonts


def test_a_template_without_rules_gets_the_styles(tmp_path):
    links, fonts = _build(tmp_path)
    assert links == {
        "named": ({BLUE}, 1),
        "other": ({BLUE}, 1),
        "raw": ({BLACK}, 0),
        "template": ({BLACK}, 0),
    }
    assert "Bold" in fonts["StubCell"]
    assert "Bold" not in fonts["PlainCell"]


@pytest.mark.parametrize("target", ["link", "<typsphinx-external-link>"])
def test_simple_rules_of_the_template_win(tmp_path, target):
    rules = f"""
  show {target}: set text(fill: red)
  show <typsphinx-external-link>: set underline(stroke: 0pt + red)
  show <typsphinx-stub>: set text(weight: "regular", style: "italic")
"""
    links, fonts = _build(tmp_path, rules)
    assert links["named"][0] == links["other"][0] == {RED}
    assert links["raw"][0] == ({RED} if target == "link" else {BLACK})
    assert "Italic" in fonts["StubCell"]
    assert "Bold" not in fonts["StubCell"]


@pytest.mark.parametrize(
    "rule",
    [
        "show underline: it => it.body",
        "show <typsphinx-external-link>: set underline(stroke: 0pt)",
    ],
)
def test_a_template_can_remove_the_underline(tmp_path, rule):
    links, _ = _build(tmp_path, rule)
    assert links["named"] == links["other"] == ({BLUE}, 0)


def test_the_styles_hold_with_a_template_from_typst_universe(tmp_path):
    links, fonts = _build(
        tmp_path,
        conf='typst_template_package = "@preview/charged-ieee:0.1.4"\n'
        'typst_template_function = {"name": "ieee", "params": {"title": "Title"}}\n',
    )
    assert links["named"] == links["other"] == ({BLUE}, 1)
    assert re.search("Bold|Medi", fonts["StubCell"])


def test_only_the_wrapper_applies_the_styles(tmp_path):
    _build(tmp_path)
    wrapper = (tmp_path / "out" / "book.typ").read_text(encoding="utf-8")
    content = (tmp_path / "out" / "index.typ").read_text(encoding="utf-8")
    assert wrapper.index("#show: typsphinx-style") < wrapper.index("#show: project")
    assert STYLE_IMPORT_PATH not in content
    assert "show <" not in content
