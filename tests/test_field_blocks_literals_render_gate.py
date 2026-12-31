"""
Render gate for blocks in single fields, and for wrapped and nested inline literals.

Sphinx puts the whole description of a lone ``:param:`` into one paragraph. A list or
another block in it aborted the PDF build, and several paragraphs were printed without
anything between them. A line end in an inline literal was printed as a line break, and
a literal in a literal aborted the build. The gate builds the product of its lists:

* ``FIELDS`` x ``BLOCKS``, in reST, and a part of it in MyST and through autodoc
* ``BLOCKS`` in a paragraph that an extension fills, outside of fields
* ``LITERALS`` x ``LINES``, places of a line of text
* ``NESTED`` literals, with the bundled template and one that draws boxes
* ``PLACES`` x a description with many things in it, and x a wrapped literal

Every combination is a document of its own, so that a failure names it. The checks read
the PDF. Text that has to stand on its own is looked up at the start of a line, because
joined paragraphs hold the same words.
"""

import os
import re
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from itertools import pairwise
from pathlib import Path
from textwrap import indent

import pytest
from test_literal_markup_render_gate import (
    HAS_MYST,
    MYST_BREAK,
    PAGEBREAK,
    PLACES,
    Place,
    list_table,
    page_images,
    page_links,
    page_with,
    png,
    run_sphinx,
    squeeze,
    warnings_of,
)
from test_terms_acks_samp_render_gate import (
    BOXES_TEMPLATE,
    SWEEP,
    Line,
    characters,
    in_note,
    linked_lines,
    page_lines,
    sweep,
    sweep_marks,
)

typst = pytest.importorskip("typst")
pypdf = pytest.importorskip("pypdf")

#: Stands for an image on a line of its own, in the lines of a page and in a flow.
IMAGE = "\N{BLACK SQUARE}"
IDENTITY = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)

#: Number of sphinx-build processes that share the documents.
PROJECTS = 4

CONF = """\
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

project = "gate"
author = "gate"
language = "en"
extensions = ["typsphinx", "sphinx.ext.autodoc", "sphinx.ext.napoleon"]
extensions += ["sphinx.ext.graphviz", "gate_nodes"] + {extensions!r}
myst_enable_extensions = ["attrs_inline", "colon_fence", "deflist", "fieldlist"]
smartquotes = False
add_module_names = False
suppress_warnings = ["ref.citation", "ref.footnote", "typsphinx.unknown_node"]
rst_prolog = '''
.. role:: typ(raw)
   :format: typst

.. role:: py(code)
   :language: python

.. |img| image:: dot.png
'''
typst_documents = {documents!r}
typst_document_templates = {{
    "lists": {{"template": "_lists/lists.typ"}},
    "boxes": {{"template": "_boxes/boxes.typ"}},
}}
"""

#: An extension with nodes that neither reST nor MyST can make.
EXTENSION = """\
from docutils import nodes

from typsphinx.translator import TypstTranslator


class icon(nodes.Inline, nodes.Element):
    pass


class visited_icon(nodes.Inline, nodes.Element):
    pass


class block_icon(nodes.General, nodes.Element):
    pass


class visited_block_icon(nodes.General, nodes.Element):
    pass


class wrapper(nodes.General, nodes.Element):
    pass


class code_node(nodes.Inline, nodes.Element):
    pass


ICONS = dict(icon=icon, visited=visited_icon, block=block_icon)
ICONS["visited-block"] = visited_block_icon


def visit_icon(self, node):
    self._begin_inline_leaf()
    self.add_text('text("ICON")')
    self._end_inline_leaf()
    raise nodes.SkipNode


def visit_code_node(self, node):
    self._begin_inline_leaf()
    self.add_text('raw("extcode")')
    self._end_inline_leaf()
    raise nodes.SkipNode


def icon_role(name, rawtext, text, lineno, inliner, options=None, content=None):
    node = ICONS[text]()
    if not text.startswith("visited"):
        node += nodes.Text("ICON")
    return [node], []


def literal(*children):
    parts = [nodes.Text(c) if isinstance(c, str) else c for c in children]
    return nodes.literal("", "", *parts)


def link(*children):
    return nodes.reference("", "", *children, refuri="https://a.example/")


def nested_role(name, rawtext, text, lineno, inliner, options=None, content=None):
    raw = nodes.raw("", '[#raw("rawcode") `tick`]', format="typst")
    image = nodes.image(uri="dot.png")
    node = dict(
        literal=lambda: literal("out ", literal("in"), " end"),
        same=lambda: literal(literal("same")),
        twice=lambda: literal("same ", literal("same"), " ", literal("same")),
        deep=lambda: literal("out ", literal("in ", literal("deep"), " x"), " end"),
        samp=lambda: literal("out ", literal("in ", nodes.emphasis("", "var")), " end"),
        link=lambda: literal("out ", link(literal("in")), " end"),
        only_link=lambda: literal(link(literal("in"))),
        image=lambda: literal("out ", image, " end"),
        image_literal=lambda: literal("out ", image, literal("in"), " end"),
        raw=lambda: literal("out ", raw, " end"),
        raw_literal=lambda: literal("out ", raw, literal("in"), " end"),
        strong=lambda: literal("out ", nodes.strong("", "", literal("in")), " end"),
        code_node=lambda: literal("out ", code_node(), " end"),
        wrapped=lambda: literal("out\\n", literal("in\\nner"), "\\nend"),
        spaces=lambda: literal("a \\n b  c\\r\\nd"),
        carriage=lambda: literal("a\\r\\nb\\n\\nc\\u2028d"),
    )[text]()
    return [node], []


def note_role(name, rawtext, text, lineno, inliner, options=None, content=None):
    # A literal around a note.
    parsed, messages = inliner.parse("[#" + text + "]_", lineno, inliner, None)
    return [literal("out ", *parsed, " end")], messages


def dissolved(node):
    parts = []
    for child in node.children:
        parts += child.children if isinstance(child, nodes.paragraph) else [child]
    return parts


def bold(*children):
    return nodes.strong("", "", nodes.strong("", "", *children), nodes.Text(" bold"))


#: Class of a container -> inline node that takes the content of the container.
INLINES = dict(linked=link, bold=bold)
INLINES["inlined"] = lambda *children: nodes.inline("", "", *children)


def make_nodes(app, doctree):
    for node in list(doctree.findall(nodes.container)):
        if "fill" not in node["classes"]:
            continue
        # Paragraphs are dissolved, up to those in the class "keep".
        paragraph = nodes.paragraph()
        for child in node.children:
            if isinstance(child, nodes.container) and "keep" in child["classes"]:
                paragraph.extend(child.children)
            elif isinstance(child, nodes.container) and "wrap" in child["classes"]:
                paragraph += wrapper("", *child.children)
            elif isinstance(child, nodes.container) and child["classes"][0] in INLINES:
                paragraph += INLINES[child["classes"][0]](*dissolved(child))
            elif isinstance(child, nodes.paragraph):
                paragraph.extend(child.children)
            else:
                paragraph += child
        node.replace_self(paragraph)


def setup(app):
    for node in (icon, block_icon, wrapper):
        app.add_node(node)
    app.add_node(visited_icon)
    app.add_node(visited_block_icon)
    app.add_node(code_node)
    # Visitors on the class work as well as those that add_node() takes.
    TypstTranslator.visit_visited_icon = visit_icon
    TypstTranslator.visit_visited_block_icon = visit_icon
    TypstTranslator.visit_code_node = visit_code_node
    app.add_role("icon", icon_role)
    app.add_role("nested", nested_role)
    app.add_role("noted", note_role)
    app.connect("doctree-read", make_nodes)
"""

#: A user template that lets a table with a caption continue on the next page.
LISTS_TEMPLATE = """\
#let project(title: "", authors: (), date: none, body, ..rest) = {
  show figure.where(kind: table): set block(breakable: true)
  title
  pagebreak()
  body
}
"""

TEMPLATES = {"lists": LISTS_TEMPLATE, "boxes": BOXES_TEMPLATE}


@dataclass
class Case:
    """One document, and what its PDF has to hold. White space does not count.

    ``@@`` stands for letters of the document, for names that a Sphinx project may
    define only once.
    """

    name: str
    source: str
    #: Text in order. Behind ``|`` it begins a line, and behind ``||`` it does so at
    #: the left edge of the line in front that has a ``||`` too. ``IMAGE`` stands for
    #: an image without text beside it.
    flow: list[str]
    #: Text on a page -> number of images there.
    images: dict[str, int] = field(default_factory=dict)
    #: Text of a note, with its number -> text on the page that has to show it.
    notes: dict[str, str] = field(default_factory=dict)
    #: For each link in the line with ``REFERS``, the start of the line it leads to.
    refers: list[str] = field(default_factory=list)
    #: Addresses of the links in the document.
    urls: list[str] = field(default_factory=list)
    #: Text that each page of a long table shows.
    header: list[str] = field(default_factory=list)
    #: Text with its spaces, none of which may be a line break.
    spaced: list[str] = field(default_factory=list)
    #: Text that must not be printed.
    absent: list[str] = field(default_factory=list)
    #: The Python module that the document describes.
    module: str = ""
    template: str = "typst"
    suffix: str = ".rst"

    def numbered(self, number: int) -> "Case":
        """Fill in the ``@@``."""
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        unique = "".join(letters[number // 26**n % 26] for n in (2, 1, 0))

        def fill(value):
            if isinstance(value, dict):
                return {fill(key): fill(item) for key, item in value.items()}
            if isinstance(value, list):
                return [fill(item) for item in value]
            return value.replace("@@", unique) if isinstance(value, str) else value

        return replace(
            self,
            **{
                name: fill(value)
                for name, value in vars(self).items()
                if name not in ("name", "template", "suffix")
            },
        )


# --------------------------------------------------------------------------
# Blocks in the description of a single field
# --------------------------------------------------------------------------


@dataclass
class Block:
    source: str
    #: See ``Case.flow``. ``IMAGE`` stands for an image.
    flow: list[str]
    images: int = 0
    #: The same block in MyST, if it is written in another way.
    myst: str = ""


BLOCKS: dict[str, Block] = {
    "bullet-list": Block("* bone\n* btwo", ["||•bone", "||•btwo"]),
    "enumerated-list": Block("1. none\n2. ntwo", ["||1.none", "||2.ntwo"]),
    "nested-list": Block(
        "* bone\n\n  * deep\n\n* btwo", ["||•bone", "|‣deep", "||•btwo"]
    ),
    "definition-list": Block(
        "term\n   meaning\nother\n   more",
        ["||term", "meaning", "||other", "more"],
        myst="term\n: meaning\n\nother\n: more",
    ),
    "option-list": Block(
        "-a  first\n-b  second",
        ["|-a", "first", "|-b", "second"],
        myst="```{eval-rst}\n-a  first\n-b  second\n```",
    ),
    "field-list": Block(":one: fone\n:two: ftwo", ["|one:fone", "two:ftwo"]),
    "literal-block": Block(
        "::\n\n   code = 1\n   more = 2",
        ["|code=1", "|more=2"],
        myst="```\ncode = 1\nmore = 2\n```",
    ),
    "code-block": Block(
        ".. code-block:: python\n\n   code = 1\n   more = 2",
        ["|code=1", "|more=2"],
        myst="```python\ncode = 1\nmore = 2\n```",
    ),
    "code-block-caption": Block(
        ".. code-block:: python\n   :caption: captext\n\n   code = 1",
        ["|code=1", "|Listing1:captext"],
        myst="```{code-block} python\n:caption: captext\ncode = 1\n```",
    ),
    "parsed-literal": Block(
        ".. parsed-literal::\n\n   code *var*\n   more",
        ["|codevar", "|more"],
        myst="```{parsed-literal}\ncode *var*\nmore\n```",
    ),
    "doctest": Block(
        ">>> 1 + 6\n7",
        ["|>>>1+6", "|7"],
        myst="```{eval-rst}\n>>> 1 + 6\n7\n```",
    ),
    "math": Block(".. math:: x + 7", ["|\U0001d465+7"], myst="```{math}\nx + 7\n```"),
    "math-label": Block(
        ".. math:: x + 7\n   :label: eq@@",
        ["|\U0001d465+7"],
        myst="```{math}\n:label: eq@@\nx + 7\n```",
    ),
    "image": Block(
        ".. image:: dot.png", [f"||{IMAGE}"], 1, myst="```{image} dot.png\n```"
    ),
    "image-link": Block(
        ".. image:: dot.png\n   :target: https://image.example/",
        [f"||{IMAGE}"],
        1,
        myst="```{image} dot.png\n:target: https://image.example/\n```",
    ),
    "two-images": Block(
        ".. image:: dot.png\n\n.. image:: dot.png\n   :name: im@@",
        [f"||{IMAGE}", f"||{IMAGE}"],
        2,
        myst="```{image} dot.png\n```\n\n```{image} dot.png\n```",
    ),
    "figure": Block(
        ".. figure:: dot.png\n\n   figcap\n\n   figlegend",
        [f"|{IMAGE}", "|figlegend", "|Figure1:figcap"],
        1,
        myst="```{figure} dot.png\n\nfigcap\n\nfiglegend\n```",
    ),
    "table": Block(
        list_table([["thead", "x"], ["tbody", "y"]]),
        ["|theadx", "|tbodyy"],
        myst="| thead | x |\n|---|---|\n| tbody | y |",
    ),
    "table-caption": Block(
        list_table([["thead", "x"], ["tbody\n\n* cellitem", "y"]], "tabcap"),
        ["|theadx", "|tbodyy", "|•cellitem", "|Table1:tabcap"],
        myst="```{list-table} tabcap\n:header-rows: 1\n\n* - thead\n  - x\n"
        "* - tbody\n\n    * cellitem\n  - y\n```",
    ),
    "note": Block(
        ".. note::\n\n   inside\n\n   * deep",
        ["|Note", "|inside", "|•deep"],
        myst=":::{note}\ninside\n\n* deep\n:::",
    ),
    "titled-admonition": Block(
        ".. admonition:: Title *slant*\n\n   inside",
        ["|Titleslant", "|inside"],
        myst=":::{admonition} Title *slant*\ninside\n:::",
    ),
    "seealso": Block(
        ".. seealso:: inside",
        ["|Seealso", "|inside"],
        myst="```{seealso}\ninside\n```",
    ),
    "versionadded": Block(
        ".. versionadded:: 2.0\n   inside",
        ["||Addedinversion2.0:inside"],
        myst="```{versionadded} 2.0\ninside\n```",
    ),
    "deprecated": Block(
        ".. deprecated:: 3.0",
        ["||Deprecatedsinceversion3.0"],
        myst="```{deprecated} 3.0\n```",
    ),
    "block-quote": Block(
        "..\n\n   quoted\n\n   -- someone",
        ["|quoted", "|—someone"],
        myst="```{epigraph}\nquoted\n\n-- someone\n```",
    ),
    "line-block": Block(
        "| lineone\n| linetwo",
        ["||lineone", "||linetwo"],
        myst="```{eval-rst}\n| lineone\n| linetwo\n```",
    ),
    "rubric": Block(
        ".. rubric:: Rubtitle", ["||Rubtitle"], myst="```{rubric} Rubtitle\n```"
    ),
    "rubric-in-container": Block(
        ".. container:: c\n\n   .. rubric:: Rubtitle\n\n   inside",
        ["||Rubtitle", "||inside"],
        myst="::::{container} c\n:::{rubric} Rubtitle\n:::\n\ninside\n::::",
    ),
    "raw-typst": Block(
        ".. raw:: typst\n\n   rect[rawbox]",
        ["|rawbox"],
        myst="```{raw} typst\nrect[rawbox]\n```",
    ),
    "raw-typst-text": Block(
        ".. raw:: typst\n\n   [rawone] // a comment\n\n"
        ".. raw:: typst\n\n   emph[rawtwo]",
        ["||rawone", "||rawtwo"],
        myst="```{raw} typst\n[rawone] // a comment\n```\n\n"
        "```{raw} typst\nemph[rawtwo]\n```",
    ),
    "glossary": Block(
        ".. glossary::\n\n   gterm@@\n   gother@@\n      meaning",
        ["||gterm@@", "||gother@@", "meaning"],
        myst="```{glossary}\ngterm@@\ngother@@\n  meaning\n```",
    ),
    "function": Block(
        ".. py:function:: inner@@(y)\n\n   docs\n\n   :param y: innertext",
        ["||inner@@(y)", "|docs", "|Parameters:y--innertext"],
        myst="```{py:function} inner@@(y)\n\ndocs\n\n:param y: innertext\n```",
    ),
    "function-with-list": Block(
        ".. py:function:: inner@@(y)\n\n   :param y: innertext\n\n      * deep\n\n"
        "      innerend\n   :returns: * only",
        ["||inner@@(y)", "|Parameters:y--innertext", "|•deep", "|innerend"]
        + ["|Returns:", "|•only"],
        myst="```{py:function} inner@@(y)\n\n:param y: innertext\n\n  * deep\n\n"
        "  innerend\n:returns:\n  * only\n```",
    ),
    "graphviz": Block(
        '.. graphviz::\n\n   digraph { a [label="north"] }',
        ["|north"],
        myst='```{graphviz}\ndigraph { a [label="north"] }\n```',
    ),
    "acks": Block(
        ".. acks::\n\n   * Ann\n   * Bob",
        ["||Ann,Bob."],
        myst="```{acks}\n* Ann\n* Bob\n```",
    ),
    "hlist": Block(
        ".. hlist::\n   :columns: 2\n\n   * hone\n   * htwo",
        ["|•hone", "htwo"],
        myst="```{hlist}\n:columns: 2\n\n* hone\n* htwo\n```",
    ),
    "production-list": Block(
        ".. productionlist::\n   tok@@: other",
        ["|tok@@::=other"],
        myst="```{productionlist} tok@@: other\n```",
    ),
    "centered": Block(
        ".. centered:: midtext", ["|midtext"], myst="```{centered} midtext\n```"
    ),
    "paragraph": Block("second", ["||second"]),
    "paragraphs-with-markup": Block(
        "*em* start\n\n``lit`` middle **bold**\n\n`site <https://site.example/>`__",
        ["||emstart", "||litmiddlebold", "||site"],
        myst="*em* start\n\n`lit` middle **bold**\n\n[site](https://site.example/)",
    ),
    "mixed": Block(
        "* bone\n\nmiddle\n\n.. rubric:: Rubtitle\n\n.. image:: dot.png\n\nlast",
        ["||•bone", "||middle", "||Rubtitle", f"||{IMAGE}", "||last"],
        1,
        myst="* bone\n\nmiddle\n\n```{rubric} Rubtitle\n```\n\n"
        "```{image} dot.png\n```\n\nlast",
    ),
}

URLS = {
    "image-link": ["https://image.example/"],
    "paragraphs-with-markup": ["https://site.example/"],
}


@dataclass
class Field:
    #: Directive with the object that the field describes.
    head: str
    #: The field up to its description.
    lead: str
    #: What the PDF shows for that.
    shown: str
    #: A field behind it, and what the PDF shows.
    behind: str = ":returns: NEXT"
    behind_shown: str = "||Returns:NEXT"


PY = "py:function:: f@@(x)"
FIELDS: dict[str, Field] = {
    "param": Field(PY, ":param x:", "Parameters:x--"),
    "param-typed": Field(PY, ":param int x:", "Parameters:x(int)--"),
    "param-type-field": Field(
        PY,
        ":type x: `int <https://type.example/>`__\n:param x:",
        "Parameters:x(int)--",
    ),
    "keyword": Field(PY, ":keyword x:", "KeywordArguments:x--"),
    "ivar": Field("py:class:: f@@(x)", ":ivar x:", "Variables:x--"),
    "returns": Field(
        PY, ":returns:", "Returns:", ":raises E: NEXT", "||Raises:E--NEXT"
    ),
    "rtype": Field(PY, ":rtype:", "Returntype:", ":raises E: NEXT", "||Raises:E--NEXT"),
    "raises": Field(PY, ":raises E:", "Raises:E--"),
    "cpp-param": Field("cpp:function:: void f@@(int x)", ":param x:", "Parameters:x--"),
    "cpp-tparam": Field(
        "cpp:function:: template <typename T> void f@@(T x)",
        ":tparam T:",
        "TemplateParameters:T--",
    ),
    "cpp-throws": Field("cpp:function:: void f@@(int x)", ":throws E:", "Throws:E--"),
    "c-retval": Field("c:function:: int f@@(int x)", ":retval 7:", "Returnvalues:7--"),
    "c-returns": Field(
        "c:function:: int f@@(int x)",
        ":returns:",
        "Returns:",
        ":retval 7: NEXT",
        "||Returnvalues:7--NEXT",
    ),
    "js-throws": Field("js:function:: f@@(x)", ":throws E:", "Throws:E--"),
    "js-returns": Field(
        "js:function:: f@@(x)",
        ":returns:",
        "Returns:",
        ":throws E: NEXT",
        "||Throws:E--NEXT",
    ),
}

#: Blocks that go into the fields of the other domains and into all places.
SOME = ["bullet-list", "code-block", "image", "table", "rubric", "paragraph", "mixed"]


def described(where: Field, text: str) -> str:
    """Put a description into a field, on the line below its name."""
    body = f"{where.lead}\n{indent(text, '   ')}\n{where.behind}"
    return f".. {where.head}\n\n{indent(body, '   ')}"


def field_case(name: str, block: str, first: bool = False) -> Case:
    """Put a block behind text and in front of a paragraph, or at the start.

    Sphinx drops the description of a parameter that has no text, so only a returned
    value has nothing but the block.
    """
    where, content = FIELDS[name], BLOCKS[block]
    urls = list(URLS.get(block, []))
    if name == "param-type-field":
        urls.append("https://type.example/")
    if first:
        text, flow = content.source, [f"||{where.shown}", *content.flow]
        if name == "param":
            text, flow = f"{text}\n\nPOST", [*flow, "||POST"]
        elif not any(entry.strip("|" + IMAGE) for entry in content.flow):
            # The document tree is the same as for images from substitutions.
            del flow[1:]
    else:
        text = f"PRE *em*\n\n{content.source}\n\nPOST"
        flow = [f"||{where.shown}PREem", *content.flow, "||POST"]
    return Case(
        f"{'first' if first else 'field'}-{name}-{block}",
        f"BODY\n\n{described(where, text)}\n\nCLOSE",
        [*flow, where.behind_shown, "|CLOSE"],
        images={where.shown: content.images},
        urls=urls,
    )


FIELD_CASES = [
    *(
        field_case(name, block)
        for name in FIELDS
        for block in (BLOCKS if name[:2] not in ("cp", "c-", "js") else SOME)
    ),
    *(
        field_case(name, block, first=True)
        for name in ("param", "returns")
        for block in BLOCKS
        # A paragraph at the start is the text of the line, and so is raw Typst
        # without anything else, which can come from a role as well.
        if not block.startswith("paragraph")
        and (name, block) != ("returns", "raw-typst-text")
    ),
]

#: Name -> parts at the start of a description, and their number of images.
IMAGE_PARTS: dict[str, tuple[str, int]] = {
    "image": (".. image:: dot.png", 1),
    "linked": (".. image:: dot.png\n   :target: https://a.example/", 1),
    "sized": (".. image:: dot.png\n   :width: 40px", 1),
    "aligned": (".. image:: dot.png\n   :width: 20%\n   :align: right", 1),
    "two": (".. image:: dot.png\n\n.. image:: dot.png", 2),
    "target": (".. _im@@:\n\n.. image:: dot.png", 1),
    "columns": (".. tabularcolumns:: |l|\n\n.. image:: dot.png", 1),
    "note": (".. [#] unused\n\n.. image:: dot.png", 1),
}
#: Name -> a block, and its text.
BEHIND = {
    "paragraph": ("After text", ["||Aftertext"]),
    "list": ("* item", ["||•item"]),
    "table": (list_table([["head"], ["cell"]]), ["|head", "|cell"]),
}
#: First paragraph with an image, or behind something that prints nothing -> its text.
FIRST_LINES = {
    "image-in-text": ("see |img| more", "seemore"),
    "image-before-text": ("|img| more", "more"),
    "image-behind-text": ("see |img|", "see"),
    "image-in-paragraph": ("|img|", ""),
    "text-behind-columns": (".. tabularcolumns:: |l|\n\nfirst |img|", "first"),
    "text-behind-note": (".. [#] unused\n\nfirst |img|", "first"),
    "all-hidden": (
        ".. a comment\n\n.. tabularcolumns:: |l|\n\n.. _fi@@:\n\n.. [#] unused\n\n"
        ".. only:: html\n\n   no\n\nfirst |img|",
        "first",
    ),
}


def start_case(name: str, start: str, behind: str) -> Case:
    """Begin a description with images, or with a paragraph that holds one."""
    where = FIELDS[name]
    if start in IMAGE_PARTS:
        text, images = IMAGE_PARTS[start]
        flow = [f"||{where.shown}", *[f"||{IMAGE}"] * images]
    else:
        text, words = FIRST_LINES[start]
        flow, images = [f"||{where.shown}{words}"], 1
    block, shown = BEHIND[behind]
    source = described(where, f"{text}\n\n{block}\n\nlast")
    return Case(
        f"start-{name}-{start}-{behind}",
        f"BODY\n\n{source}\n\nCLOSE",
        [*flow, *shown, "||last", where.behind_shown, "|CLOSE"],
        images={where.shown: images},
        urls=["https://a.example/"] if start == "linked" else [],
        absent=["unused", "no"],
    )


FIELD_CASES += [
    start_case(name, start, behind)
    for name in ("param", "returns", "raises")
    for start in (*IMAGE_PARTS, *FIRST_LINES)
    for behind in BEHIND
]


# --------------------------------------------------------------------------
# MyST, and docstrings
# --------------------------------------------------------------------------


def myst_case(name: str, block: str) -> Case:
    where, content = FIELDS[name], BLOCKS[block]
    text = f"PRE *em*\n\n{content.myst or content.source}\n\nPOST"
    body = f"{where.lead} {indent(text, '  ').strip()}\n{where.behind}"
    directive, signature = where.head.split(":: ")
    return Case(
        f"myst-{name}-{block}",
        f"BODY\n\n`````{{{directive}}} {signature}\n\n{body}\n`````\n\nCLOSE",
        [f"||{where.shown}PREem", *content.flow, "||POST", where.behind_shown]
        + ["|CLOSE"],
        images={where.shown: content.images},
        urls=URLS.get(block, []),
        suffix=".md",
    )


# Napoleon makes one paragraph of an exception's description, also in HTML.
GOOGLE = {
    "param": ("Args:\n    x: {}\n\nReturns:\n    NEXT", 8),
    "returns": ("Returns:\n    {}\n\nRaises:\n    E: NEXT", 4),
    "keyword": ("Keyword Args:\n    x: {}\n\nReturns:\n    NEXT", 8),
}
NUMPY = {
    "param": ("Parameters\n----------\nx\n    {}\n\nReturns\n-------\nNEXT", 4),
}


def docstring_case(style: str, name: str, block: str) -> Case:
    template, spaces = (GOOGLE if style == "google" else NUMPY)[name]
    where, content = FIELDS[name], BLOCKS[block]
    text = f"PRE *em*\n\n{content.source}\n\nPOST"
    docstring = template.format(indent(text, " " * spaces).strip())
    body = indent(f'r"""Summary.\n\n{docstring}\n"""', "    ")
    behind = where.behind_shown
    if style == "numpy":
        # NumPy docstrings name the type of what is returned.
        behind = "||Returntype:NEXT"
    if name == "keyword":
        where = replace(where, shown="KeywordArguments:x--")
    return Case(
        f"{style}-{name}-{block}",
        "BODY\n\n.. autofunction:: mod@@.f@@\n\nCLOSE",
        [f"||{where.shown}PREem", *content.flow, "||POST", behind, "|CLOSE"],
        images={where.shown: content.images},
        urls=URLS.get(block, []),
        module=f"def f@@(x):\n{body}\n",
    )


SOURCE_CASES = [
    *(myst_case("param", block) for block in BLOCKS),
    *(myst_case(name, block) for name in ("returns", "raises") for block in SOME),
    *(docstring_case("google", "param", block) for block in BLOCKS),
    *(
        docstring_case(style, name, block)
        for style, name in [
            ("google", "returns"),
            ("google", "keyword"),
            ("numpy", "param"),
        ]
        for block in SOME
    ),
]


# --------------------------------------------------------------------------
# Paragraphs that an extension fills
# --------------------------------------------------------------------------


def filled(text: str) -> str:
    """Make one paragraph out of paragraphs and blocks."""
    return f".. container:: fill\n\n{indent(text, '   ')}"


def filled_case(block: str) -> Case:
    content = BLOCKS[block]
    source, flow = content.source, content.flow
    if block.startswith("paragraph"):
        source = f".. container:: keep\n\n{indent(source, '   ')}"
    if block == "mixed":
        # The last paragraph is dissolved: the image is a part of its line.
        flow = [*flow[:-2], "last"]
    if "image" in block:
        # So it is with the text behind the block.
        flow = []
    return Case(
        f"filled-{block}",
        "BODY\n\n" + filled(f"PRE *em*\n\n{source}\n\n*POST* end") + "\n\nCLOSE",
        ["||PREem", *flow, "POSTend", "||CLOSE"],
        images={"PREem": content.images},
        urls=URLS.get(block, []),
    )


# --------------------------------------------------------------------------
# Line ends in literals
# --------------------------------------------------------------------------

LITERALS = {
    "literal": "``{}``",
    "samp": ":samp:`{}`",
    "file": ":file:`{}`",
    "code": ":code:`{}`",
    "code-python": ":py:`{}`",
    "kbd": ":kbd:`{}`",
    "program": ":program:`{}`",
    "command": ":command:`{}`",
    "mimetype": ":mimetype:`{}`",
    "regexp": ":regexp:`{}`",
    "class": ":py:class:`{}`",
    "download": ":download:`{} <dot.png>`",
}


def argument(directive: str, body: str = "") -> Callable[[str], str]:
    """Return a function that writes text over several lines behind a directive."""
    return lambda text: (
        f".. {directive}:: {indent(text, '   ').strip()}"
        + (f"\n\n{indent(body, '   ')}" if body else "")
    )


#: Place in a line of text -> source around the text, which has several lines.
LINES: dict[str, Callable[[str], str]] = {
    "text": lambda text: text,
    "strong-neighbours": lambda text: f"**b**\\ {text}\\ *e*",
    "rubric": argument("rubric"),
    "centered": argument("centered"),
    "admonition-title": argument("admonition", "content"),
    "topic-title": argument("topic", "content"),
    "table-title": argument("list-table", "* - cell"),
    "figure-caption": lambda text: f".. figure:: dot.png\n\n{indent(text, '   ')}",
    "code-caption": lambda text: (
        f".. code-block:: c\n   :caption: {indent(text, '      ').strip()}\n\n   x"
    ),
    "version-directive": lambda text: argument("versionadded")(f"2 {text}"),
    "attribution": lambda text: (
        f"open\n\n   quote\n\n   -- {indent(text, '      ').strip()}"
    ),
    "line-block": lambda text: f"| {indent(text, '  ').strip()}\n| next",
    "acks": lambda text: f".. acks::\n\n   * {indent(text, '     ').strip()}\n   * b",
    "substitution": lambda text: (
        f"see |v@@|\n\n.. |v@@| replace:: {indent(text, '   ').strip()}"
    ),
    # Terms are one line long in the source.
    "glossary-term": lambda text: (
        f".. glossary::\n\n   |v@@| a@@\n   b@@\n      m\n\n"
        f".. |v@@| replace:: {indent(text, '   ').strip()}"
    ),
    "param": lambda text: described(FIELDS["param"], text),
    "raises": lambda text: described(FIELDS["raises"], text),
    "params": lambda text: (
        f".. {PY}\n\n   :param x: {indent(text, '      ').strip()}\n   :param y: z"
    ),
    "cell": lambda text: list_table([["a"], [text]]),
    "header-cell": lambda text: list_table([[text], ["a"]]),
}


def line_case(place: str, kind: str) -> Case:
    text = LITERALS[kind].format("one two\nthree four")
    return Case(
        f"line-{place}-{kind}",
        f"BODY\n\n{LINES[place](f'left {text}')}\n\nCLOSE",
        ["||BODY"]
        + [f"|{IMAGE}"] * (place == "figure-caption")
        + ["onetwothreefour", "||CLOSE"],
        images={"BODY": int(place == "figure-caption")},
        spaced=["left one two three four"],
    )


# --------------------------------------------------------------------------
# Literals that an extension puts into a literal
# --------------------------------------------------------------------------

#: Content of the ``nested`` role -> (its text, whether it holds an image, a link)
NESTED: dict[str, tuple[str, bool, bool]] = {
    "literal": ("out in end", False, False),
    "same": ("same", False, False),
    "twice": ("same same same", False, False),
    "deep": ("out in deep x end", False, False),
    "samp": ("out in var end", False, False),
    "link": ("out in end", False, True),
    "only_link": ("in", False, True),
    "image": ("out", True, False),
    "image_literal": ("out", True, False),
    "raw": ("out rawcode tick end", False, False),
    "raw_literal": ("out rawcode tickin end", False, False),
    "strong": ("out in end", False, False),
    "code_node": ("out extcode end", False, False),
    "wrapped": ("out in ner end", False, False),
    "spaces": ("a   b  c d", False, False),
    "carriage": ("a b  c d", False, False),
}

#: Place -> source around the text of one line.
NESTED_PLACES: dict[str, Callable[[str], str]] = {
    "text": lambda text: text,
    "heading": lambda text: f"{text}\n{'-' * 60}\n\nunder",
    "list-item": lambda text: f"* {text}\n* next",
    "term": lambda text: f"{text}\n   meaning",
    "field-name": lambda text: f":x {text}: value",
    "param": lambda text: described(FIELDS["param"], text),
    "strong-title": lambda text: f".. admonition:: {text}\n\n   content",
    "figure-caption": lambda text: f".. figure:: dot.png\n\n   {text}",
    "code-caption": lambda text: f".. code-block:: c\n   :caption: {text}\n\n   x",
    "parsed-literal": lambda text: f".. parsed-literal::\n\n   {text}\n   more",
    "cell": lambda text: list_table([["a"], [text]]),
    "header-cell": lambda text: list_table(
        [[text]] + [[f"row{n} :typ:`box(height: 250pt)`"] for n in range(1, 5)]
    ),
    "footnote": lambda text: f"cite [#n]_\n\n.. [#n] {text}",
}


def nested_case(place: str, kind: str, template: str = "typst") -> Case:
    text, has_image, has_link = NESTED[kind]
    source = NESTED_PLACES[place](f"LEFT ``plain`` :nested:`{kind}` RIGHT")
    printed = f"LEFTplain{squeeze(text)}"
    images = int(has_image) + int(place == "figure-caption")
    if kind == "image_literal":
        text = "in end"
    return Case(
        f"nested-{place}-{kind}{'' if template == 'typst' else '-' + template}",
        f"BODY\n\n{source}\n\nCLOSE",
        ["||BODY"] + [f"|{IMAGE}"] * (place == "figure-caption") + [printed, "RIGHT"],
        # The front pages do not count.
        images={"row1" if place == "header-cell" else "LEFT": images},
        urls=["https://a.example/"] if has_link else [],
        header=[printed] if place == "header-cell" else [],
        spaced=[text],
        absent=["tick`"],
        template=template,
    )


NESTED_CASES = [
    *(
        nested_case(place, kind)
        for place in NESTED_PLACES
        for kind in NESTED
        # A parsed-literal keeps the line ends.
        if place != "parsed-literal" or kind not in ("wrapped", "spaces", "carriage")
    ),
    *(nested_case("text", kind, "boxes") for kind in NESTED),
]


# --------------------------------------------------------------------------
# Places
# --------------------------------------------------------------------------

METHOD_PLACES: dict[str, Place] = {
    "method": Place(
        lambda block: (
            ".. py:class:: Cls@@\n\n   open\n\n   .. py:method:: meth@@(x)\n\n"
            f"      docs\n\n{indent(block, '      ')}"
        ),
        ["Cls@@", "open", "meth@@(x)", "docs", None],
    ),
    "description-of-params": Place(
        lambda block: (
            f".. py:function:: g@@(z)\n\n   :param z: open\n\n{indent(block, '      ')}"
            "\n   :param y: other"
        ),
        ["g@@(z)", "Parameters:", "z--", "open", None, "y--other"],
    ),
    "container": Place(
        lambda block: f".. container:: c\n\n{indent(block, '   ')}", [None]
    ),
}
ALL_PLACES = {
    **PLACES,
    **METHOD_PLACES,
}
for _name, _place in list(ALL_PLACES.items()):
    # Another cell stands beside the first line of the block.
    _flow = [words for words in _place.flow if words not in ("two", "neighbour")]
    if _place.images:
        # The image of the figure.
        _flow.insert(0, f"|{IMAGE}")
    ALL_PLACES[_name] = replace(_place, flow=_flow)

#: Places that center their content.
CENTERED = ("figure-legend", "header-cell-captioned")

DEFINITIONS = ".. [#one] notetext"


def place_case(place: str, name: str) -> Case:
    """Put a field with a note, a list, an image, a target and more in a place."""
    place_of, where = ALL_PLACES[place], FIELDS[name]
    number = 2 if place.startswith("footnote") else 1
    text = (
        "PRE |img| [#one]_ **bold**\n\n"
        "* ibone ``lit.x``\n* ibtwo :typ:`emph[raw]` _`spot@@`\n\n"
        ".. image:: dot.png\n\n"
        ".. _tar@@:\n\nsecond :program:`one two\nthree four` rest\n\n"
        ".. rubric:: Rubtitle\n\n"
        "last ``one two\nthree four`` end"
    )
    block = [f"||{where.shown}PRE{number}bold", "||•ibonelit.x", "||•ibtworawspot@@"]
    block += [
        f"||{IMAGE}",
        "||secondonetwothreefourrest",
        "||Rubtitle",
        "||lastonetwothreefourend",
    ]
    block.append(where.behind_shown)
    flow = ["BODY"]
    if place in CENTERED:
        block = [words.replace("||", "|") for words in block]
    for words in place_of.flow:
        flow += block if words is None else [words]
    if place_of.header:
        # The note stands on the first page, below the rows of the table.
        found = "row1"
        refers = []
    else:
        found = f"{where.shown}PRE"
        refers = ["ibtworawspot@@", "secondonetwo"]
    links = "`go <spot@@_>`__ :ref:`go <tar@@>`"
    return Case(
        f"place-{place}-{name}",
        f"BODY{PAGEBREAK}{place_of.make(described(where, text))}{PAGEBREAK}"
        f"REFERS {links} rest\n\n{DEFINITIONS}",
        [*flow, "REFERS"],
        images={found: 2 + place_of.images},
        notes={f"{number}notetext": found},
        refers=refers,
        header=(
            [f"{where.shown}PRE{number}bold", "secondonetwothreefourrest", "last"]
            if place_of.header
            else []
        ),
        spaced=["one two three four rest", "one two three four end"],
        template=place_of.template,
    )


def wrapped_case(place: str) -> Case:
    """Put wrapped literals in a place, and a block that keeps its line ends."""
    place_of = ALL_PLACES[place]
    source = (
        "left ``one two\nthree four`` end\n\nlast :command:`five six\nseven eight` end"
        "\n\n.. parsed-literal::\n\n   ``lit one\n   lit two``"
    )
    block = ["leftonetwothreefourend", "|lastfivesixseveneightend"]
    block += ["|litone", "|littwo"]
    flow = ["BODY"]
    for words in place_of.flow:
        flow += block if words is None else [words]
    return Case(
        f"place-{place}-wrapped",
        f"BODY\n\n{place_of.make(source)}",
        flow,
        images={"BODY" if not place_of.header else "row1": place_of.images},
        header=["leftonetwothreefourend"] if place_of.header else [],
        spaced=["left one two three four end", "last five six seven eight end"],
        template=place_of.template,
    )


PLACE_CASES = [
    *(place_case(place, name) for place in ALL_PLACES for name in ("param", "returns")),
    *(wrapped_case(place) for place in ALL_PLACES),
]


# --------------------------------------------------------------------------
# Single documents
# --------------------------------------------------------------------------


def param(text: str, behind: str = ":returns: NEXT") -> str:
    return described(replace(FIELDS["param"], behind=behind), text)


LEAD = "||Parameters:x--"
NEXT = "||Returns:NEXT"

OTHER_CASES = [
    Case(
        "three-paragraphs",
        param("one **bold**\n\ntwo ``lit``\n\n*three*"),
        [f"{LEAD}onebold", "||twolit", "||three", NEXT],
    ),
    *(
        Case(
            f"paragraphs-ends-{name}",
            described(FIELDS[name], f"a {markup}\n\n{markup}\n\n{markup} b"),
            [f"||{FIELDS[name].shown}a{text}", f"||{text}", f"||{text}b"]
            + [FIELDS[name].behind_shown],
            urls=["https://a.example/"] if "http" in markup else [],
        )
        for name in ("param", "returns", "raises")
        for markup, text in [
            ("*em*", "em"),
            ("**bold**", "bold"),
            ("``lit``", "lit"),
            ("`site <https://a.example/>`__", "site"),
        ]
        if name == "param" or text == "bold"
    ),
    *(
        # Images in the line of a paragraph that also holds a block.
        Case(
            f"image-and-diagram-{name}-{'text' if words else 'alone'}",
            described(FIELDS[name], f"{words} |img| |dia|".strip())
            + '\n\n.. |dia| graphviz::\n\n   digraph { a [label="north"] }',
            [f"||{FIELDS[name].shown}{words}", "|north", FIELDS[name].behind_shown],
            images={FIELDS[name].shown: 1},
        )
        for name in ("param", "returns")
        for words in ("see", "")
    ),
    Case(
        "hidden-parts",
        param(
            ".. a comment\n\n.. raw:: html\n\n   <b>no</b>\n\n.. _ta@@:\n\nPRE\n\n"
            ".. a comment\n\n.. _tb@@:\n\n* item\n\n.. raw:: html\n\n   <b>no</b>\n\n"
            ".. _tc@@:\n\nsecond\n\n.. _td@@:\n\n.. rubric:: Rub\n\n"
            ".. _te@@:\n\n.. image:: dot.png\n\n.. _tf@@:\n\n.. code-block:: c\n\n   x7\n\n"
            ".. a comment"
        )
        + PAGEBREAK
        + "REFERS "
        + " ".join(f"`go <t{letter}@@_>`__" for letter in "abcdf"),
        [
            f"{LEAD}PRE",
            "||•item",
            "||second",
            "||Rub",
            f"||{IMAGE}",
            "|x7",
            NEXT,
            "REFERS",
        ],
        images={"PRE": 1},
        refers=["Parameters:x--PRE", "item", "second", "Rub", "x7"],
        absent=["comment", "<b>", "no"],
    ),
    Case(
        "hidden-parts-in-returns",
        described(
            FIELDS["returns"],
            ".. a comment\n\n.. _ta@@:\n\nPRE\n\n.. _tb@@:\n\n.. a comment\n\nlast",
        )
        + PAGEBREAK
        + "REFERS `go <ta@@_>`__ `go <tb@@_>`__",
        ["||Returns:PRE", "||last", "||Raises:E--NEXT", "REFERS"],
        refers=["Returns:PRE", "last"],
        absent=["comment"],
    ),
    Case(
        "target-between-hidden-parts-in-list-item",
        "* open\n\n"
        + indent(param("PRE\n\n.. _tb@@:\n\n.. a comment\n\nlast\n\n* sub"), "  ")
        + PAGEBREAK
        + "REFERS `go <tb@@_>`__",
        ["open", f"{LEAD}PRE", "||last", "||•sub", NEXT, "REFERS"],
        refers=["last"],
    ),
    # The tests below compare the positions in these two.
    Case("gap-without", param("PRE\n\n* item\n\nlast"), ["PRE", "|•item", "||last"]),
    Case(
        "gap-with",
        param(
            "PRE\n\n.. a comment\n\n* item\n\n.. raw:: html\n\n   <b>no</b>\n\nlast"
            "\n\n.. a comment"
        ),
        ["PRE", "|•item", "||last"],
    ),
    *(
        Case(
            f"icon-{kind}-{where}",
            source.format(f":icon:`{kind}`"),
            flow,
        )
        for kind in ("icon", "visited", "block", "visited-block")
        for where, source, flow in [
            ("paragraph", "a {} b", ["||aICONb"]),
            ("param", param("a {} b"), [f"{LEAD}aICONb", NEXT]),
            (
                "param-with-list",
                param("a {} b\n\n* item\n\n{0} last".replace("{0}", "{0}")).replace(
                    "{}", "{0}"
                ),
                [f"{LEAD}aICONb", "||•item", "||ICONlast", NEXT],
            ),
            (
                "filled",
                filled("a {0} b\n\n* item\n\nc {0} d\n\n* more"),
                ["||aICONb", "||•item", "||cICONd", "||•more"],
            ),
            (
                "cell",
                list_table([["head"], [param("a {0} b\n\n* item")]]),
                [f"{LEAD}aICONb", "||•item", NEXT],
            ),
        ]
    ),
    Case(
        "unknown-node-with-blocks",
        param("PRE\n\n.. container:: x\n\n   y")
        + "\n\n"
        + filled("open\n\n.. container:: wrap\n\n   inside\n\n   * item\n\nclose"),
        [f"{LEAD}PRE", "||y", NEXT, "|open", "|inside", "|•item", "|close"],
    ),
    *(
        Case(
            f"linked-diagram-{name}",
            source
            + "\n\n.. _dia: https://a.example/"
            + '\n\n.. |dia| graphviz::\n\n   digraph { a [label="north"] }',
            flow,
            urls=["https://a.example/"],
        )
        for name, source, flow in [
            ("paragraph", "see |dia|_ now", ["||see", "|north", "||now"]),
            ("alone", "OPEN\n\n|dia|_\n\nEND", ["||OPEN", "|north", "||END"]),
            ("item", "* see |dia|_ now", ["|•see", "|north", "|now"]),
            (
                "param",
                param("see |dia|_ now"),
                [f"{LEAD}see", "|north", "||now", NEXT],
            ),
            (
                "param-with-paragraph",
                param("see |dia|_ now\n\nlast"),
                ["||Parameters:x--", "||see", "|north", "||now", "||last", NEXT],
            ),
        ]
    ),
    *(
        # A block in an inline node, alone and with text beside it.
        Case(
            f"filled-{kind}-{name}",
            filled(f"open\n\n.. container:: {kind}\n\n{indent(inside, '   ')}\n\nend"),
            ["||open", *flow, *(["bold"] if kind == "bold" else []), "||end"],
            urls=["https://a.example/"] if kind == "linked" else [],
            images={"open": inside.count("|img|")},
        )
        for kind in ("linked", "inlined", "bold")
        for name, inside, flow in [
            ("code", ".. code-block:: c\n\n   x7", ["|x7"]),
            ("list", "* item\n* more", ["|•item", "|•more"]),
            ("container", ".. container:: x\n\n   one\n\n   two", ["|one", "|two"]),
            ("rubric", ".. rubric:: Rub", ["|Rub"]),
            (
                "text",
                "in |img|\n\n.. code-block:: c\n\n   x7\n\n* item\n\nout",
                ["|in", "|x7", "|•item", "|out"],
            ),
        ]
    ),
    Case(
        "bold-in-bold-in-second-paragraph",
        param(f"PRE\n\n{filled('a\n\n.. container:: bold\n\n   b\n\nc')}\n\nlast"),
        [f"{LEAD}PRE", "||abboldc", "||last", NEXT],
    ),
    Case(
        "image-in-an-unknown-node",
        param(
            "PRE\n\n"
            + filled("a\n\n.. container:: wrap\n\n   .. image:: dot.png\n\nb")
            + "\n\nlast"
        ),
        [f"{LEAD}PRE", "||ab", "||last", NEXT],
        images={"PRE": 1},
    ),
    Case(
        "filled-in-places",
        "* first\n\n"
        + indent(filled("open\n\n* sub\n\nclose"), "  ")
        + "\n\n"
        + list_table([["head"], [filled("copen\n\n1. sub\n\ncclose |img|")]])
        + "\n\n:x: y\n\n"
        + indent(filled("fopen\n\n* sub\n\nfclose"), "    ")
        + "\n\ncite [#n]_\n\n.. [#n] note\n\n"
        + indent(filled("nopen\n\n* sub\n\nnclose"), "   "),
        ["•first", "||open", "||•sub", "||close", "|head", "|copen", "|1.sub"]
        + ["|cclose", "|fopen", "|•sub", "|fclose", "cite1", "nopen", "|•sub"]
        + ["|nclose"],
        images={"cclose": 1},
    ),
    Case(
        "filled-with-directive-images",
        filled(
            "* item\n\n.. image:: dot.png\n\n.. raw:: typst\n\n   rect[box]\n\n* more"
        ),
        ["||•item", f"||{IMAGE}", "|box", "||•more"],
        images={"item": 1},
    ),
    Case(
        "single-field-in-single-field",
        param(
            f"PRE\n\n.. {PY.replace('f@@', 'g@@')}\n\n   :param x: in ``one\n      two``\n\n"
            "      * item [#n]_\n\n      behind\n   :returns:\n      * only\n\nPOST"
        )
        + "\n\n.. [#n] notetext",
        [f"{LEAD}PRE", "||g@@(x)", "|Parameters:x--inonetwo", "|•item1", "|behind"]
        + ["|Returns:", "|•only", "||POST", NEXT],
        notes={"1notetext": "PRE"},
        spaced=["in one two"],
    ),
    Case(
        "note-with-single-field-in-single-field",
        param("PRE [#n]_ mid\n\n* item\n\nPOST [#n]_")
        + f"\n\n.. [#n] notetext\n\n{indent(param('q').replace('f@@', 'g@@'), '   ')}\n\n"
        + indent(param("in\n\n* deep\n\nend").replace("f@@", "h@@"), "   "),
        [f"{LEAD}PRE1mid", "||•item", "||POST1", NEXT, "1notetext"]
        + ["g@@(x)", "|Parameters:x--q", "h@@(x)", "|Parameters:x--in", "|•deep"]
        + ["|end", "|Returns:NEXT"],
        notes={"1notetext": "PRE"},
    ),
    Case(
        "confval",
        ".. confval:: conf@@\n\n   :type: PRE\n\n      * item\n\n      POST\n"
        "   :default: ``one\n      two``",
        ["conf@@", "Type:", "PRE", "|•item", "|POST", "Default:onetwo"],
        spaced=["one two"],
    ),
    *(
        Case(
            f"type-{name}",
            f".. {PY}\n\n   :param x: text\n   :type x: some long\n      type\n"
            "   :rtype: other long\n      type",
            [f"{LEAD}text"[:-4].replace("--", "(somelongtype)--text"), "otherlongtype"],
            spaced=["some long type", "other long type"],
        )
        for name in ["wrapped"]
    ),
    Case(
        "plain-captions",
        ".. code-block:: c\n   :caption: left one\n      two right\n\n   x7\n\n"
        ".. literalinclude:: sample.py\n   :caption: left three\n      four right",
        ["|x7", "Listing1:leftonetworight", "Listing2:leftthreefourright"],
        spaced=["left one two right", "left three four right"],
    ),
    Case(
        "kept-line-ends",
        "a ``x   y`` b\n\n.. parsed-literal::\n\n   ``one\n   two`` :samp:`three\n   four`"
        " *five\n   six*\n\n.. code-block:: text\n\n   seven\n     eight",
        ["ax", "|one", "|twothree", "|fourfive", "|six", "|seven", "|eight"],
        spaced=["x   y", "  eight"],
    ),
    Case(
        "carriage-returns",
        "a ``one\r\ntwo`` :program:`three\r\nfour` b\r\n\r\n" + param("PRE\n\n* item"),
        ["aonetwothreefourb", f"{LEAD}PRE", "||•item"],
        spaced=["one two three four"],
    ),
    Case(
        "note-in-literal",
        "a :noted:`n` b\n\n* c :noted:`m` d\n\n"
        + param(":noted:`k`\n\n* item")
        + "\n\n.. [#n] ntext ``lit`` :nested:`deep` end\n.. [#m] mtext :samp:`a {b}`\n"
        "\n   .. code-block:: c\n\n      code\n.. [#k] ktext :nested:`raw`",
        ["aout1endb", "cout2endd", f"{LEAD}out3end", "||•item"]
        + ["1ntextlitoutindeepxendend", "2mtextab", "code", "3ktextoutrawcodetickend"],
        notes={"1ntext": "aout", "2mtext": "aout", "3ktext": "aout"},
    ),
    *(
        Case(f"page-end-{name}", sweep(make), ["BODY", *sweep_marks(name)])
        for name, make in {
            "param": lambda n: param(f"mark{n} [#n{n}]_\n\n* item\n\nlast").replace(
                "f@@", f"f@@{n}"
            ),
            "param-list": lambda n: param(
                f"PRE\n\n* mark{n} [#n{n}]_\n\nlast [#n{n}]_"
            ).replace("f@@", f"f@@{n}"),
            "returns-second": lambda n: described(
                FIELDS["returns"], f"PRE\n\nmark{n} [#n{n}]_"
            ).replace("f@@", f"f@@{n}"),
            "param-in-item": lambda n: "* open\n\n"
            + indent(param(f"PRE\n\nmark{n} [#n{n}]_\n\n* item"), "  ").replace(
                "f@@", f"f@@{n}"
            ),
            "param-in-note": lambda n: in_note(
                param(f"PRE\n\n* item [#n{n}]_\n\nlast").replace("f@@", f"f@@{n}"), n
            ),
        }.items()
    ),
]

MYST_CASES = [
    Case(
        "myst-nested-emphasis",
        "BODY\n\nsee **a __b__ c** and *d _e_ f*\n\n* **g __h__ i** j\n\nCLOSE",
        ["||BODY", "||seeabcanddef", "|•ghij", "||CLOSE"],
        suffix=".md",
    ),
    Case(
        "myst-nested-in-link",
        "BODY\n\n[a `one` {nested}`literal` b](https://a.example/) end\n\nCLOSE",
        ["||aoneoutinendb"],
        urls=["https://a.example/"],
        suffix=".md",
    ),
    Case(
        "myst-ids",
        f"BODY\n\n```{{py:function}} f@@(x)\n\n:param x: PRE `one\n  two`{{#lit@@}}\n\n"
        f"  * [item]{{#it@@}} ![](dot.png)\n\n  last\n```{MYST_BREAK}"
        "REFERS [go](#lit@@) [go](#it@@) rest",
        [f"{LEAD}PREonetwo", "||•item", "||last", "REFERS"],
        images={"PRE": 1},
        refers=["Parameters:x--PRE", "•item"],
        spaced=["one two"],
        suffix=".md",
    ),
]


def with_body(case: Case) -> Case:
    return replace(case, source=f"BODY\n\n{case.source}")


CASES = {
    case.name: case.numbered(number)
    for number, case in enumerate(
        [
            *FIELD_CASES,
            *SOURCE_CASES,
            # Raw Typst between words belongs to the line, as from a role.
            *(filled_case(block) for block in BLOCKS if block[:3] != "raw"),
            *(line_case(place, kind) for place in LINES for kind in LITERALS),
            *NESTED_CASES,
            *PLACE_CASES,
            *(
                case if case.source.startswith("BODY") else with_body(case)
                for case in OTHER_CASES
            ),
            *MYST_CASES,
        ]
    )
}


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------


def write_case(folder: Path, case: Case) -> None:
    """Write the document of a case, and the module that it describes."""
    line = "# Page" if case.suffix == ".md" else "Page\n===="
    text = f"{line}\n\n{case.source}\n"
    # Bytes, because write_text() changes the line ends on Windows.
    (folder / f"{case.name}{case.suffix}").write_bytes(text.encode("utf-8"))
    if case.module:
        name = re.search(r"autofunction:: (\w+)", case.source)[1]
        (folder / f"{name}.py").write_text(case.module, encoding="utf-8")


@pytest.fixture(scope="module")
def builds(tmp_path_factory) -> dict[str, tuple[Path, str]]:
    """Build all documents; map each name to its PDF path and the output of its build."""
    root = tmp_path_factory.mktemp("field_blocks_literals")
    names = [name for name, case in CASES.items() if HAS_MYST or case.suffix == ".rst"]
    running = []
    for number in range(PROJECTS):
        share = names[number::PROJECTS]
        source = root / f"source{number}"
        for name, template in TEMPLATES.items():
            (source / f"_{name}").mkdir(parents=True)
            path = source / f"_{name}" / f"{name}.typ"
            path.write_text(template, encoding="utf-8")
        conf = CONF.format(
            extensions=["myst_parser"] if HAS_MYST else [],
            documents=[
                (name, f"{name}-out", name, "gate", CASES[name].template)
                for name in share
            ],
        )
        (source / "conf.py").write_text(conf, encoding="utf-8")
        (source / "gate_nodes.py").write_text(EXTENSION, encoding="utf-8")
        (source / "dot.png").write_bytes(png(8, 8))
        (source / "sample.py").write_text("code = 1\n", encoding="utf-8")
        index = "Index\n=====\n\n.. toctree::\n\n" + indent("\n".join(share), "   ")
        (source / "index.rst").write_text(index, encoding="utf-8")
        for name in share:
            write_case(source, CASES[name])
        out = root / f"out{number}"
        log = root / f"log{number}.txt"
        with open(log, "w", encoding="utf-8") as stream:
            process = subprocess.Popen(
                [sys.executable, "-m", "sphinx", "-b", "typstpdf", source, out],
                stdout=stream,
                stderr=subprocess.STDOUT,
                env={**os.environ, "PYTHONIOENCODING": "utf-8", "NO_COLOR": "1"},
            )
        running.append((process, share, out, log))
    result = {}
    for process, share, out, log in running:
        process.wait()
        output = log.read_text(encoding="utf-8", errors="replace")
        for name in share:
            result[name] = (out / f"{name}-out.pdf", output)
    return result


def content(builds, name: str) -> str:
    """Return the Typst code of the document of a case."""
    if name not in builds:
        pytest.skip("needs myst-parser")
    folder = builds[name][0].parent
    return (folder / f"{name}.typ").read_text(encoding="utf-8")


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------


def image_places(content, resources, cm) -> list[tuple[float, float]]:
    """Return the lower left corners of the images in a content stream."""
    places = []
    saved = []
    for operands, operator in content.operations:
        if operator == b"q":
            saved.append(cm)
        elif operator == b"Q":
            cm = saved.pop()
        elif operator == b"cm":
            cm = pypdf.mult([float(number) for number in operands], cm)
        elif operator == b"Do":
            drawn = resources["/XObject"][operands[0]]
            if drawn["/Subtype"] == "/Image":
                places.append((cm[4], cm[5]))
                continue
            matrix = [float(number) for number in drawn.get("/Matrix", IDENTITY)]
            places += image_places(
                pypdf.generic.ContentStream(drawn, None),
                drawn.get("/Resources") or resources,
                pypdf.mult(matrix, cm),
            )
    return places


def lines_with_images(page: pypdf.PageObject, number: int) -> list[Line]:
    """Return the lines of a page, with ``IMAGE`` for each image beside no text."""
    lines = page_lines(page, number)
    images = image_places(page.get_contents(), page["/Resources"], IDENTITY)
    alone = [
        Line(number, x, y, IMAGE)
        for x, y in images
        # The text can be raised a little above the lower edge of the image.
        if not any(abs(line.y - y) < 5 for line in lines)
    ]
    return sorted([*lines, *alone], key=lambda line: -line.y)


def body_lines(name: str, reader: pypdf.PdfReader, pages: list[str]) -> list[Line]:
    """Return the lines behind the front pages."""
    body = page_with(name, pages, "BODY")
    return [
        line
        for number in range(body, len(pages))
        for line in lines_with_images(reader.pages[number], number)
    ]


def assert_flow(name: str, lines: list[Line], flow: list[str]) -> None:
    """Look for text in order, see ``Case.flow``."""
    shown = "\n".join(f"{line.x:7.2f} {line.text}" for line in lines)
    whole = ""
    starts = []
    for line in lines:
        starts.append((len(whole), line.x))
        # The sign depends on the depth of the list.
        whole += re.sub("[‣–]", "•", line.text)
    position = 0
    edge = None
    for entry in flow:
        words = entry.lstrip("|").replace("‣", "•")
        bars = len(entry) - len(entry.lstrip("|"))
        if not bars:
            found = whole.find(words, position)
            assert found >= 0, f"{name}: {words!r} is missing\n{shown}"
            position = found + len(words)
            continue
        # Code has a line number in front.
        begin = re.compile(rf"\d?{re.escape(words)}")
        found = next(
            (
                (match.end(), x)
                for (start, x), (end, _) in pairwise([*starts, (len(whole), 0)])
                if start >= position and (match := begin.match(whole, start, end))
            ),
            None,
        )
        assert found, f"{name}: no line begins with {words!r}\n{shown}"
        position, x = found
        if bars == 2:
            edge = x if edge is None else edge
            assert x == pytest.approx(
                edge, abs=0.6
            ), f"{name}: {words!r} is not at the edge\n{shown}"


@pytest.mark.parametrize("name", CASES)
def test_everything_is_in_the_pdf(builds, name):
    if name not in builds:
        pytest.skip("needs myst-parser")
    case = CASES[name]
    pdf, output = builds[name]
    problems = warnings_of(name, output)
    assert not problems, f"{name}: {problems}\nsource:\n{case.source}"
    assert pdf.exists(), f"{name}: no PDF\nsource:\n{case.source}\n{output[-2000:]}"

    reader = pypdf.PdfReader(pdf)
    pages = [squeeze(page.extract_text()) for page in reader.pages]
    body = page_with(name, pages, "BODY")
    lines = body_lines(name, reader, pages)
    assert_flow(name, lines, case.flow)
    # An image beside text has no entry, so none may be missing in the flow.
    alone = sum(line.text == IMAGE for line in lines)
    expected = sum(IMAGE in entry for entry in case.flow)
    if case.header:
        expected *= sum(bool(re.search(r"row\d", page)) for page in pages[body:])
    assert alone == expected, f"{name}: {alone} images stand alone"
    text = "".join(pages[body:])
    for code in ("metadata", r"text\(", "typsphinx", "parbreak", *case.absent):
        assert not re.search(code, text), f"{name}: {code!r} printed\n{pages}"

    for words, expected in case.images.items():
        images = page_images(reader.pages[page_with(name, pages, words)])
        assert images == expected, f"{name}: {images} images at {words!r}\n{pages}"

    for note, words in case.notes.items():
        counts = [page.count(note.lstrip("0123456789")) for page in pages]
        assert sum(counts) == 1, f"{name}: note {note!r} on pages {counts}\n{pages}"
        assert note in text, f"{name}: number of note {note!r}\n{pages}"
        assert counts[page_with(name, pages, words)] == 1, f"{name}: {counts}\n{pages}"

    if case.header:
        table_pages = [i for i, page in enumerate(pages) if re.search(r"row\d", page)]
        assert len(table_pages) > 1, f"{name}: the table is on one page\n{pages}"
        for index in table_pages:
            for words in case.header:
                assert words in pages[index], f"{name}: header lacks {words!r}\n{pages}"
            images = page_images(reader.pages[index])
            assert images == sum(case.images.values()), f"{name}: page {index}"

    urls = [url for page in reader.pages[body:] for url in page_links(reader, page)[1]]
    assert sorted(set(urls)) == sorted(case.urls), f"{name}: {urls}"
    if case.refers:
        page = reader.pages[page_with(name, pages, "REFERS")]
        found = linked_lines(reader, page)
        assert len(found) == len(case.refers), f"{name}: {found}"
        for line, words in zip(found, case.refers, strict=True):
            assert words in line, f"{name}: a link leads to {line!r}, not {words!r}"

    whole = "\n".join(page.extract_text() for page in reader.pages[body:])
    whole = whole.replace("\u200b", "")
    for words in case.spaced:
        assert words in whole, f"{name}: {words!r} is not in a line\n{whole}"


@pytest.mark.parametrize("name", [n for n in CASES if n.startswith("nested-")])
def test_code_in_a_literal_looks_like_the_literal(builds, name):
    case = CASES[name]
    boxes = 0
    pages = pypdf.PdfReader(builds[name][0]).pages
    plain = squeeze(case.flow[-2]).removeprefix("LEFT")
    found = 0
    for page in pages:
        shown, orange = characters(page)
        boxes += orange
        whole = "".join(character.text for character in shown)
        for match in re.finditer(re.escape(plain), whole):
            found += 1
            literal = shown[match.start() : match.end()]
            sizes = {character.size for character in literal}
            assert len(sizes) == 1, f"{name}: sizes {sizes}\n{whole}"
            fonts = {character.font.split("-")[0] for character in literal}
            assert len(fonts) == 1 and "Mono" in fonts.pop(), f"{name}\n{literal}"
    # The contents page repeats a heading.
    expected = {"heading": 2, "header-cell": 2}.get(name[7:].rsplit("-", 1)[0], 1)
    assert found >= expected, f"{name}: {found}"
    # One around the plain literal, and one around the other.
    assert boxes == (2 if case.template == "boxes" else 0), f"{name}: {boxes} boxes"


@pytest.mark.parametrize("name", [n for n in CASES if n.startswith("page-end-")])
def test_note_at_the_end_of_a_page_is_printed_once(builds, name):
    pages = [squeeze(p.extract_text()) for p in pypdf.PdfReader(builds[name][0]).pages]
    text = "".join(pages)
    for words, height in zip(sweep_marks(name), SWEEP, strict=True):
        assert text.count(f"note{height}text") == 1, f"{name}: at {height}\n{pages}"
        assert words in text, f"{name}: at {height}\n{pages}"
    if "* item" in CASES[name].source:
        assert len(re.findall("[•‣]item", text)) == len(SWEEP), f"{name}\n{pages}"
    # The sweep reaches the end of the page.
    assert len(pages) > len(SWEEP) + 5


def test_hidden_parts_leave_no_gap(builds):
    places = []
    for name in ("gap-without", "gap-with"):
        reader = pypdf.PdfReader(builds[name][0])
        pages = [squeeze(page.extract_text()) for page in reader.pages]
        lines = body_lines(name, reader, pages)
        places.append([(round(li.x, 1), round(li.y, 1), li.text) for li in lines])
    first, second = places
    # The names of the functions differ.
    assert [line[:2] for line in first] == [line[:2] for line in second], places


def test_builds_print_no_warning(builds):
    """Also catch warnings that do not name a document."""
    warnings = [
        line
        for output in {output for _, output in builds.values()}
        for line in output.splitlines()
        if re.search("WARNING|ERROR", line)
    ]
    assert not warnings


#: Name -> document, and a part of its Typst code without empty lines.
CODE = {
    "single-param": (
        ".. py:function:: f(x)\n\n   :param x: PRE\n\n      * item\n\n      last\n"
        "   :returns: NEXT",
        'strong(raw("x")) + text(" -- ") + text("PRE")\n'
        "list({\nparbreak()\n"
        'text("item")\n})\n'
        'par({text("last")})\n'
        "parbreak()\n"
        'strong(text("Returns") + text(": "))\ntext("NEXT")\n',
    ),
    "images-at-the-start": (
        ".. py:function:: f(x)\n\n   :param x:\n      .. image:: dot.png\n\n"
        "      |img| last\n   :returns:\n      .. image:: dot.png\n\n      * item",
        'strong(raw("x")) + text(" -- ")\n'
        'par({box(image("dot.png"))\n})\n'
        'par({box(image("dot.png", alt: "img"))\ntext(" last")})\n'
        "parbreak()\n"
        'strong(text("Returns") + text(": "))\n'
        'par({box(image("dot.png"))\n})\n'
        'list({\nparbreak()\ntext("item")\n})\n',
    ),
    "one-paragraph": (
        ".. py:function:: f(x)\n\n   :param x: PRE *em*\n   :returns: NEXT",
        'strong(raw("x")) + text(" -- ") + text("PRE ") + emph({text("em")})\n'
        "parbreak()\n"
        'strong(text("Returns") + text(": "))\ntext("NEXT")\n',
    ),
    "two-params": (
        ".. py:function:: f(x, y)\n\n   :param x: PRE\n\n      * item\n\n      last\n"
        "   :param y: other",
        "list({\nparbreak()\n"
        'strong(raw("x"))\ntext(" -- ")\nparbreak()\n'
        'text("PRE")\nlist({\nparbreak()\n'
        'text("item")\n})\nparbreak()\n'
        'text("last")\n}, {\nparbreak()\n'
        'strong(raw("y"))\ntext(" -- ")\ntext("other")\n})\n',
    ),
    "two-params-image-and-raw": (
        ".. py:function:: f(x, y)\n\n   :param x: PRE\n\n      .. image:: dot.png\n\n"
        "   :param y: PRE\n\n      .. raw:: typst\n\n         rect[box]",
        'text("PRE")\nparbreak()\nbox(image("dot.png"))\n}, {\nparbreak()\n'
        'strong(raw("y"))\ntext(" -- ")\nparbreak()\n'
        'text("PRE")\nparbreak()\nrect[box]\n})\n',
    ),
    "wrapped-literal": (
        "a ``one\ntwo`` :program:`three\nfour` ``x   y`` b",
        'text("a ")\nraw("one two")\ntext(" ")\nstrong(raw("three four"))\n'
        'text(" ")\nraw("x   y")\ntext(" b")',
    ),
    "samp": (
        ":samp:`a {b} c`",
        '{\nshow raw.line: _ => {\ntext("a ")\nemph({text("b")})\ntext(" c")\n}\n'
        'raw("a b c")\n}',
    ),
    "literal-in-literal": (
        ":nested:`literal`",
        '{\nshow raw.line: _ => {\ntext("out ")\ntext("in")\ntext(" end")\n}\n'
        'raw("out in end")\n}',
    ),
    "raw-typst-in-literal": (
        ":nested:`raw`",
        "{\nshow raw.line: _ => {\ncontext {\nlet typsphinx-size = text.size\n"
        "show raw: set text(size: typsphinx-size)\n"
        "show raw: it => it.lines.map(line => line.body).join(linebreak())\n"
        'text("out ")\n[#raw("rawcode") `tick`]\ntext(" end")\n}\n}\n',
    ),
}


def gate_project(folder: Path, documents: dict[str, str]) -> Path:
    """Write a project with the extension of this gate."""
    source = folder / "source"
    source.mkdir()
    conf = CONF.format(extensions=[], documents=[])
    conf = re.sub("typst_document_templates = {.*?^}\n", "", conf, flags=re.S | re.M)
    (source / "conf.py").write_text(conf, encoding="utf-8")
    (source / "gate_nodes.py").write_text(EXTENSION, encoding="utf-8")
    (source / "dot.png").write_bytes(png(8, 8))
    names = indent("\n".join(documents), "   ")
    index = f"Index\n=====\n\n.. toctree::\n\n{names}\n"
    (source / "index.rst").write_text(index, encoding="utf-8")
    for name, text in documents.items():
        (source / f"{name}.rst").write_text(f"Page\n====\n\n{text}\n", encoding="utf-8")
    return source


def test_emitted_code(tmp_path):
    source = gate_project(tmp_path, {k: text for k, (text, _) in CODE.items()})
    # The functions have the same name.
    run_sphinx(source, "typst", "-D", "suppress_warnings=")
    for name, (_, expected) in CODE.items():
        code = (tmp_path / "typst" / f"{name}.typ").read_text(encoding="utf-8")
        assert expected in re.sub("\n+", "\n", code), f"{name}:\n{code}"


@pytest.mark.parametrize(("action", "dash"), [("qDe", "–"), ("qd", "—"), ("e", "--")])
def test_the_first_paragraph_stands_behind_each_kind_of_dash(tmp_path, action, dash):
    """``smartquotes_action`` changes the dash that Sphinx puts behind a name."""
    texts = {
        "text": "first\n\nsecond",
        "image": ".. image:: dot.png\n\nsecond",
        # Only the dash of Sphinx leaves room for a paragraph.
        "own-dash": "*first* --\n\nsecond",
    }
    source = gate_project(
        tmp_path,
        {name: described(FIELDS["param"], text) for name, text in texts.items()},
    )
    options = ["-D", "smartquotes=1", "-D", f"smartquotes_action={action}"]
    run_sphinx(source, "typst", *options, "-D", "suppress_warnings=")
    name = f'strong(raw("x")) + text(" {dash} ")'
    second = 'par({text("second")})\n'
    for document, expected in {
        "text": f'{name} + text("first")\n{second}',
        "image": f'{name}\npar({{box(image("dot.png"))\n}})\n{second}',
        "own-dash": f'{name} + emph({{text("first")}}) + text(" {dash}")\n{second}',
    }.items():
        code = (tmp_path / "typst" / f"{document}.typ").read_text(encoding="utf-8")
        assert expected in re.sub("\n+", "\n", code), f"{document}:\n{code}"


def test_other_builders_see_the_same_document_tree(tmp_path):
    names = ["mixed", "function-with-list", "table-caption", "raw-typst-text"]
    documents = {
        name: described(FIELDS["param"], f"PRE\n\n{BLOCKS[name].source}\n\nPOST")
        + "\n\n:nested:`deep` :nested:`wrapped`"
        for name in names
    }
    documents["filled"] = filled("PRE\n\n* item\n\nPOST ``one\ntwo``")
    documents = {
        name: text.replace("@@", f"{number}")
        for number, (name, text) in enumerate(documents.items())
    }
    source = gate_project(tmp_path, documents)

    def outputs(builder: str, suffix: str) -> list[str]:
        return [
            (tmp_path / builder / f"{name}{suffix}").read_text(encoding="utf-8")
            for name in documents
        ]

    run_sphinx(source, "html", "-W")
    html = outputs("html", ".html")
    run_sphinx(source, "typst", "-W", "-a")
    typst_code = outputs("typst", ".typ")
    run_sphinx(source, "html", "-W", "-a")
    assert outputs("html", ".html") == html
    run_sphinx(source, "typst", "-W", "-a")
    assert outputs("typst", ".typ") == typst_code
