"""
Handlers that a project registers with ``app.add_node(..., typst=...)``.

Each project is built in a subprocess. The ``conf.py`` registers the
handlers, and a ``mark`` directive makes the nodes.
"""

import ast
import inspect
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
from pypdf import PdfReader

from typsphinx.translator import TypstTranslator

#: The nodes stand in a module, because Sphinx pickles them.
BOXES = """\
from docutils import nodes
from docutils.parsers.rst import Directive


class plain_box(nodes.General, nodes.Element): pass
class pair_box(nodes.General, nodes.Element): pass
class skipped_box(nodes.General, nodes.Element): pass
class html_box(nodes.General, nodes.Element): pass
class visit_box(nodes.container): pass


class Mark(Directive):
    required_arguments = 1
    has_content = True

    def run(self):
        node = globals()[self.arguments[0]]()
        self.state.nested_parse(self.content, self.content_offset, node)
        return [node]


def write(text):
    def handler(self, node):
        self.add_text(text)
    return handler


def skip(text):
    def handler(self, node):
        self.add_text(text)
        raise nodes.SkipNode
    return handler


def never(self, node):
    raise AssertionError("must not be called")
"""
CONF = """\
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from boxes import *

extensions = ["typsphinx"]
project = "Handlers"
typst_documents = [("index", "book.typ", "Handlers", "Author")]


def setup(app):
    app.add_directive("mark", Mark)
"""


def build(tmp_path: Path, builder: str, setup: str, index: str) -> tuple[str, str, str]:
    """Return the ``.typ`` text, the PDF text (or ``""``) and the messages."""
    source, out = tmp_path / "source", tmp_path / builder
    source.mkdir(exist_ok=True)
    (source / "boxes.py").write_text(BOXES, encoding="utf-8")
    conf = CONF + "".join(f"    {line}\n" for line in setup.splitlines())
    (source / "conf.py").write_text(conf, encoding="utf-8")
    (source / "index.rst").write_text(index, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-b", builder, "-E", str(source), str(out)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "LC_ALL": "C", "PYTHONIOENCODING": "utf-8"},
    )
    assert result.returncode == 0, result.stdout + result.stderr
    pdf = ""
    if builder == "typstpdf":
        reader = PdfReader(out / "book.pdf")
        pdf = " ".join(page.extract_text() for page in reader.pages)
    return (out / "index.typ").read_text(encoding="utf-8"), pdf, result.stderr


NEW_NODES_SETUP = r"""
app.add_node(plain_box, typst=(write('rect({\n'), write('})\n')))
app.add_node(
    pair_box,
    typst=(skip('rect[from-typst]\n'), never),
    typstpdf=(skip('rect[from-typstpdf]\n'), never),
)
app.add_node(skipped_box, typst=(skip('rect[skipped-mark]\n'), never))
app.add_node(html_box, html=(never, never), latex=(never, never))
app.add_node(visit_box, typst=(write('rect[visit-only]\n'), None))
"""
NEW_NODES_INDEX = """\
Handlers
========

First paragraph.

.. mark:: plain_box

   inside-plain

.. mark:: pair_box

.. mark:: skipped_box

   hidden-child

.. mark:: visit_box

   inside-visit

.. mark:: html_box

   inside-html

Last paragraph.
"""


@pytest.mark.parametrize("builder", ["typst", "typstpdf"])
def test_handlers_of_new_nodes_run(tmp_path, builder):
    """Both builders use ``typst=``, and ``typstpdf`` prefers its own handler."""
    typ, pdf, messages = build(tmp_path, builder, NEW_NODES_SETUP, NEW_NODES_INDEX)

    own, other = "from-typst", "from-typstpdf"
    if builder == "typstpdf":
        own, other = other, own
    # The children of a node are written between visit and depart.
    assert re.search(r'rect\(\{\npar\(\{text\("inside-plain"\)\}\)\s+\}\)\n', typ)
    assert f"rect[{own}]" in typ
    assert f"rect[{other}]" not in typ
    assert "rect[skipped-mark]" in typ
    assert "hidden-child" not in typ
    # Without a function for the departure nothing is called, also not that of
    # the base class.
    assert typ.count("rect[visit-only]") == 1
    assert "inside-visit" in typ

    unknown = [line for line in messages.splitlines() if "unknown node type" in line]
    assert len(unknown) == 1, messages
    assert "unknown node type: <html_box>" in unknown[0]
    assert "inside-html" in typ

    if builder == "typstpdf":
        for text in ("inside-plain", own, "skipped-mark", "visit-only", "inside-html"):
            assert text in pdf
        assert "hidden-child" not in pdf


KNOWN_NODES_SETUP = r"""
from sphinx import addnodes
app.add_node(nodes.emphasis, override=True, typst=(write('\n[emph-mark]\n'), None))
app.add_node(nodes.strong, override=True, typst=(skip('\n[strong-mark]\n'), None))
for node in (nodes.literal_block, nodes.definition_list, nodes.definition):
    app.add_node(node, override=True, typst=(skip('[known-mark]\n'), never))
"""
KNOWN_NODES_INDEX = """\
Known
=====

A *real* one, **thick**, `a title`, :manpage:`ls(1)` and :abbr:`LIFO (last in)`.

.. versionadded:: 1.2
   Something.

.. describe:: signature

.. rubric:: A rubric

>>> doctest_line

-a  option-text
"""


def test_handler_wins_and_gets_only_its_own_nodes(tmp_path):
    """typsphinx writes other nodes with the same methods, but its own ones."""
    typ, pdf, messages = build(
        tmp_path, "typstpdf", KNOWN_NODES_SETUP, KNOWN_NODES_INDEX
    )

    assert typ.count("[emph-mark]") == 1
    # The departure of typsphinx for ``emphasis`` would close a bracket here.
    assert re.search(r'\[emph-mark\]\n\ntext\("real"\)\ntext\(" one, "\)', typ)
    assert typ.count("[strong-mark]") == 1
    assert "thick" not in typ
    assert "[known-mark]" not in typ
    for text in ("a title", "ls(1)", "Added in version 1.2", "last in", "option-text"):
        assert text in pdf
    assert "doctest_line" in pdf
    assert "unknown node type" not in messages


def test_dummy_nodes_do_not_reach_handlers_of_inline_and_text(tmp_path):
    """An acks list gets an empty ``inline`` for ids, an abbreviation a ``Text``."""
    setup = r"""
def write_text(self, node):
    self.text_nodes = getattr(self, "text_nodes", 0) + 1
    TypstTranslator.visit_Text(self, node)
from typsphinx.translator import TypstTranslator
app.add_node(nodes.Text, override=True, typst=(write_text, None))
app.add_node(nodes.inline, override=True, typst=(write('\n[inline-mark]\n'), None))
app.add_node(
    nodes.section, override=True, typst=(write(''), lambda self, node:
    self.add_text(f'[text-nodes: {self.text_nodes}]\n')),
)
"""
    index = """\
Known
=====

.. role:: shout

A :shout:`loud` word for :abbr:`LIFO (last in)`.

.. acks::

   * .. _someone:

     Alice
   * Bob
"""
    typ, _, _ = build(tmp_path, "typst", setup, index)

    assert "someone>" in typ
    # The one of ``shout``, but not the one with the anchor.
    assert typ.count("[inline-mark]") == 1
    assert "(last in)" in typ
    # The title, "A ", "loud", " word for ", "LIFO", "." and the names, whose
    # separators belong to the text.
    assert "[text-nodes: 7]" in typ


def test_translator_calls_no_handler_by_name():
    """
    The methods of typsphinx call each other through the class.

    ``self.visit_emphasis()`` would run a registered handler for another node.
    """
    tree = ast.parse(inspect.getsource(TypstTranslator))
    calls = [
        f"{node.lineno}: self.{node.func.attr}()"
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "self"
        and node.func.attr.startswith(("visit_", "depart_"))
    ]
    assert calls == []
