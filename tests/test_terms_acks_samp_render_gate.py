"""
Render gate for glossary terms, ``acks`` lists and the variable part of ``:samp:``.

All three used to lose content without a warning: of the terms of a glossary entry
only the last one was printed, the items of an ``acks`` list were printed from their
plain text, and nothing marked the variable part of ``:samp:`` and ``:file:``. The gate
builds the product of its lists:

* ``KINDS`` x an earlier term of a glossary entry and an item of an ``acks`` list
* ``GLOSSARIES`` and ``MYST_DEFINITIONS``
* ``SAMP_PLACES`` x ``:samp:`` and ``:file:``
* ``PLACES`` x ``BLOCKS``

Every combination is a document of its own, so that a failure names it. The checks
read the PDF: the text in order, the place of each term, the number of images on a
page, how often a note is printed, the line that each link leads to, and the font of
the characters.
"""

import os
import re
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from pathlib import Path
from textwrap import indent

import pytest
from test_literal_markup_render_gate import (
    DEFINITIONS,
    HAS_MYST,
    KINDS,
    MYST_BREAK,
    PAGEBREAK,
    PLACES,
    font_characters,
    list_table,
    page_images,
    page_links,
    page_with,
    png,
    run_sphinx,
    small_project,
    squeeze,
    warnings_of,
)

typst = pytest.importorskip("typst")
pypdf = pytest.importorskip("pypdf")

#: Number of sphinx-build processes that share the documents.
PROJECTS = 4

CONF = """\
from docutils import nodes
from sphinx import addnodes

project = "gate"
author = "gate"
language = "en"
extensions = ["typsphinx"] + {extensions!r}
myst_enable_extensions = ["attrs_block", "attrs_inline", "colon_fence", "deflist"]
smartquotes = False
suppress_warnings = ["ref.footnote", "ref.citation"]
rst_prolog = '''
.. role:: typ(raw)
   :format: typst

.. |img| image:: dot.png
.. |imglink| image:: dot.png
   :target: https://image.example/
.. |imgsize| image:: dot.png
   :width: 30px
   :height: 10px
.. |imgbig| image:: big.png
.. |sub| replace:: some **strong** text
.. |html| raw:: html

   <b>left out</b>
'''
typst_documents = {documents!r}
typst_document_templates = {{
    "lists": {{"template": "_lists/lists.typ"}},
    "boxes": {{"template": "_boxes/boxes.typ"}},
    "rules": {{"template": "_rules/rules.typ"}},
}}


def rich_literal(name, rawtext, text, lineno, inliner, options=None, content=None):
    link = nodes.reference("", text, refuri="https://a.example/")
    strong = nodes.strong("", "bold")
    return [nodes.literal("", "", nodes.Text("a "), link, nodes.Text(" b "), strong)], []


def make_nodes(app, doctree):
    # Nodes that only other extensions build.
    for node in list(doctree.findall(nodes.container)):
        if "acks-of-blocks" in node["classes"]:
            node.replace_self(addnodes.acks("", *node.children))
        elif "acks-of-text" in node["classes"]:
            node.replace_self(addnodes.acks("", *node[0].children))
        elif "empty-acks" in node["classes"]:
            node.replace_self(addnodes.acks())
        elif "no-definition" in node["classes"]:
            for definition in list(node.findall(nodes.definition)):
                definition.parent.remove(definition)


def setup(app):
    app.add_role("rich", rich_literal)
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

#: A user template that sets the look of inline code.
RULES_TEMPLATE = """\
#let project(title: "", authors: (), date: none, body, ..rest) = {
  show raw: set text(fill: rgb("#0044cc"), size: 9pt)
  show raw.where(block: false): it => highlight(strong(it))
  title
  pagebreak()
  body
}
"""

#: A user template that draws a box around inline code.
BOXES_TEMPLATE = """\
#let project(title: "", authors: (), date: none, body, ..rest) = {
  show raw.where(block: false): it => box(fill: rgb("#ff8800"), inset: 2pt, it)
  title
  pagebreak()
  body
}
"""

TEMPLATES = {"lists": LISTS_TEMPLATE, "boxes": BOXES_TEMPLATE, "rules": RULES_TEMPLATE}


@dataclass
class Case:
    """One document, and what its PDF has to hold. White space does not count.

    ``@@`` stands for two letters of the document, for names that a Sphinx project
    may define only once, and ``%%`` for the name of the document.
    """

    name: str
    source: str
    #: Text behind the front pages, in order.
    flow: list[str]
    #: A second document, included at the end of the first.
    other: str = ""
    #: Lines that follow each other and begin at the same place, one per term.
    terms: list[str] = field(default_factory=list)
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
    #: Literals, with ``«`` and ``»`` around the parts in italics.
    literals: list[str] = field(default_factory=list)
    #: Text that must not be printed.
    absent: list[str] = field(default_factory=list)
    #: Part of the Typst code of the document.
    code: str = ""
    template: str = "typst"
    suffix: str = ".rst"

    def numbered(self, number: int) -> "Case":
        """Fill in the ``@@`` and the ``%%``."""
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        unique = letters[number // 26] + letters[number % 26]

        def fill(value):
            if isinstance(value, dict):
                return {fill(key): fill(item) for key, item in value.items()}
            if isinstance(value, list):
                return [fill(item) for item in value]
            if isinstance(value, str):
                return value.replace("@@", unique).replace("%%", self.name)
            return value

        names = ("source", "flow", "terms", "images", "notes", "refers", "header")
        names += ("literals", "other", "code")
        return replace(self, **{name: fill(getattr(self, name)) for name in names})


def document(block: str, refers: str = "") -> str:
    """Put a block on a page of its own, and references to it on the next one."""
    return (
        f"BODY{PAGEBREAK}{block}{PAGEBREAK}REFERS {refers} rest{PAGEBREAK}{DEFINITIONS}"
    )


# --------------------------------------------------------------------------
# Kinds of markup, in an earlier term and in an item
# --------------------------------------------------------------------------

#: Kind -> its text for ``:term:``, which is that of the source, if one can write it.
#: An automatic number is not known when Sphinx reads the glossary.
TERM_NAMES = {
    "samp": "cp src dst",
    "footnote": None,
    "footnote-twice": None,
    "citation": "Cit@@",
    "image": "img",
    "image-link": "imglink",
    "image-size": "imgsize",
    "image-big": "imgbig",
    "substitution": "sub",
    "math": "x + 7",
    "raw-typst": "emph[rawtext]",
    "abbreviation": "LIFO",
    "doc": None,
    "ref": None,
    "term": None,
    "download": None,
    "command": "rm",
    "expression": None,
    "index": None,
}


def lead_of(markup, text: str) -> list[str]:
    return [text] * len(markup.refers)


def term_case(kind: str) -> Case:
    """Put the markup in the first of three terms, and in the second one alone."""
    markup = KINDS[kind]
    first = f"first@@{markup.text}tail"
    refers = [*markup.refers, ":term:`second@@`", ":term:`third@@`"]
    expected = [first] * len(markup.refers) + ["second@@", "third@@"]
    name = TERM_NAMES.get(kind, markup.text)
    if name is not None:
        refers.append(f":term:`go <first@@ {name} tail>`")
        expected.append(first)
    block = (
        f".. glossary::\n\n   first@@ {markup.source} tail\n   second@@\n"
        "   third@@\n      meaning"
    )
    return Case(
        f"term-{kind}",
        document(block, " ".join(refers)),
        ["BODY", first, "second@@", "third@@", "meaning", "REFERS", "DEFINITIONS"],
        other="OTHERPAGE" if kind == "doc" else "",
        terms=[first, "second@@", "third@@"],
        images={"meaning": markup.images},
        notes=dict.fromkeys(markup.notes, "third@@"),
        refers=expected,
        urls=markup.urls,
        code=markup.code,
    )


def acks_case(kind: str) -> Case:
    """Put the markup inside of an item, and alone in the last one."""
    markup = KINDS[kind]
    inside = f"Ann{markup.text}tail"
    last = "" if "target" in kind else markup.source
    again = markup.text if last else ""
    if kind.startswith("footnote"):
        again = again.replace("notetext", "")
    text = f"{inside},Bob" + (f",{again}." if last else ".")
    block = f".. acks::\n\n   * Ann {markup.source} tail\n   * Bob"
    if last:
        block += f"\n   * {last}"
    return Case(
        f"acks-{kind}",
        document(block, " ".join(markup.refers)),
        ["BODY", text, "REFERS", "DEFINITIONS"],
        other="OTHERPAGE" if kind == "doc" else "",
        images={inside: 2 * markup.images},
        notes=dict.fromkeys(markup.notes, inside),
        refers=[inside] * len(markup.refers),
        urls=markup.urls,
        code=markup.code,
        absent=["•"],
    )


# --------------------------------------------------------------------------
# Glossaries, and definition lists of MyST
# --------------------------------------------------------------------------

GLOSSARY = """\
.. glossary::
{options}
   zeta@@{key}
   beta@@ with *markup*{key}
      The first definition.

      Its second paragraph.

   alone@@{key}
      Second.

   last@@{key}
   gamma@@{key}
   {long}{key}
      Third.
"""

LONG = "verylong@@ " + "term that needs more than one line " * 3 + "end"

GLOSSARIES = {
    "plain": (GLOSSARY.format(options="", key="", long=LONG), False),
    "sorted": (GLOSSARY.format(options="   :sorted:\n", key="", long=LONG), True),
    "key": (GLOSSARY.format(options="", key=" : key", long=LONG), False),
    "sorted-key": (
        GLOSSARY.format(options="   :sorted:\n", key=" : k", long=LONG),
        True,
    ),
}


def glossary_case(name: str, myst: bool = False) -> Case:
    source, is_sorted = GLOSSARIES[name]
    entries = [
        (["zeta@@", "beta@@withmarkup"], ["Thefirstdefinition.", "Itssecond"]),
        (["alone@@"], ["Second."]),
        (["last@@", "gamma@@", "verylong@@term"], ["Third."]),
    ]
    if is_sorted:
        # Sphinx sorts the entries by their first term.
        entries = [entries[1], entries[2], entries[0]]
    flow = [words for terms, texts in entries for words in [*terms, *texts]]
    names = ["zeta@@", "beta@@ with markup", "alone@@", "last@@", "gamma@@"]
    refers = [f":term:`{name}`" for name in names]
    refers.append(f":term:`go <{LONG}>`")
    expected = [name.replace(" ", "") for name in names] + ["verylong@@term"]
    text = document(source, " ".join(refers))
    if myst:
        body = source.split("::", 1)[1].strip("\n")
        body = "\n".join(line.removeprefix("   ") for line in body.split("\n"))
        body = body.replace(":sorted:\n\n", ":sorted:\n\n", 1)
        text = (
            f"BODY{MYST_BREAK}```{{glossary}}\n{body}\n```{MYST_BREAK}REFERS "
            + " ".join(refer.replace(":term:", "{term}") for refer in refers)
            + " rest"
        )
    return Case(
        f"glossary-{name}{'-myst' if myst else ''}",
        text,
        ["BODY", *flow, "REFERS"],
        terms=["zeta@@", "beta@@withmarkup"],
        refers=expected,
        suffix=".md" if myst else ".rst",
        absent=["key"],
    )


#: Definitions of one term -> their text.
MYST_DEFINITIONS: dict[str, tuple[list[str], list[str]]] = {
    "paragraphs": (["one", "two\n\nmore", "three"], ["one", "two", "more", "three"]),
    "blocks": (
        ["```python\ncode = 1\n```", "* item", "![](dot.png)", "> quote", "last"],
        ["code=1", "item", "quote", "last"],
    ),
    "lists": (
        ["1. num", "1. again", "inner\n: deep\n: deeper", "end"],
        ["1.num", "1.again", "inner", "deep", "deeper", "end"],
    ),
    "raw": (
        ["```{raw} typst\n[raw1]\n```", "```{raw} typst\n[raw2] // no\n```", "end"],
        ["raw1", "raw2", "end"],
    ),
    "admonitions": (
        [
            "```{note}\nin\n```",
            "```{math}\nx\n```",
            ":::{table} capt\n| a |\n|--|\n:::",
        ],
        ["Note", "in", "a", "capt"],
    ),
    "note": (["one [^n]", "two [^n]", "three [x]{#sp@@}"], ["one1", "two1", "threex"]),
}


def myst_definition_case(name: str, glossary: bool, in_list: bool) -> Case:
    definitions, texts = MYST_DEFINITIONS[name]
    entry = "word@@\n" + "\n".join(
        f": {indent(text, '  ').strip()}\n" for text in definitions
    )
    # The entry behind it must keep its definitions for itself.
    source = f"{entry}\nother@@\n: four\n: five"
    flow = ["word@@", *texts, "other@@", "four", "five"]
    if glossary:
        source = f"{{.glossary}}\n{source}"
    if in_list:
        source = f"* open\n\n{indent(source, '  ')}\n\n  close"
        flow = ["open", *flow, "close"]
    noted = name == "note"
    refers = ["[go](#sp@@)"] if noted else []
    refers += ["{term}`word@@`", "{term}`other@@`"] if glossary else []
    where = "-glossary" if glossary else ""
    return Case(
        f"definitions-{name}{where}{'-in-item' if in_list else ''}",
        f"BODY{MYST_BREAK}{source}{MYST_BREAK}REFERS {' '.join(refers)} rest\n\n"
        "[^n]: notetext",
        ["BODY", *flow, "REFERS"],
        images={"word@@": int(name == "blocks")},
        notes={"1notetext": "word@@"} if noted else {},
        refers=(["threex"] if noted else [])
        + (["word@@", "other@@"] if glossary else []),
        suffix=".md",
    )


# --------------------------------------------------------------------------
# The variable part of literals
# --------------------------------------------------------------------------

#: Place -> (source around the text of a line, text in front of it)
SAMP_PLACES: dict[str, Callable[[str], str]] = {
    "text": lambda text: f"open {text} close",
    "strong-neighbours": lambda text: f"**b**\\ {text}\\ *e*",
    "heading": lambda text: f"{text}\n{'-' * (len(text) + 2)}\n\nunder",
    "rubric": lambda text: f".. rubric:: {text}",
    "figure-caption": lambda text: f".. figure:: dot.png\n\n   {text}",
    "table-caption": lambda text: list_table([["a", "b"], ["c", "d"]], text),
    "code-caption": lambda text: f".. code-block:: c\n   :caption: {text}\n\n   x",
    "cell": lambda text: list_table([["a", "b"], [text, "d"]]),
    "header-cell": lambda text: list_table([[text, "b"], ["c", "d"]]),
    "substitution": lambda text: f"see |v@@|\n\n.. |v@@| replace:: {text}",
    "term": lambda text: f"{text}\n   meaning",
    "classifier": lambda text: f"word : {text}\n   meaning",
    "glossary-term": lambda text: f".. glossary::\n\n   {text} @@\n   b@@\n      m",
    "field-name": lambda text: f":x {text}: value",
    "field-body": lambda text: f":name: {text}\n:other: value",
    "param": lambda text: f".. py:function:: f@@(a)\n\n   :param a: {text}",
    "parsed-literal": lambda text: f".. parsed-literal::\n\n   a {text} b\n   more",
    "parsed-literal-python": lambda text: (
        f".. parsed-literal::\n   :class: python\n\n   a = {text} b\n   more"
    ),
    "acks": lambda text: f".. acks::\n\n   * a {text}\n   * b",
    "admonition-title": lambda text: f".. admonition:: {text}\n\n   content",
    "topic-title": lambda text: f".. topic:: {text}\n\n   content",
    "attribution": lambda text: f"open\n\n   quote\n\n   -- {text}",
    "line-block": lambda text: f"| one {text}\n| two",
    "centered": lambda text: f".. centered:: {text}",
    "footnote": lambda text: f"cite [#s]_\n\n.. [#s] {text}",
    "reference-text": lambda text: (
        f".. _head@@:\n\n{text}\n{'-' * (len(text) + 2)}\n\nsee :ref:`head@@`"
    ),
}

ROLES = {
    "samp": (":samp:`print({name}.x_{a b}, 1)`", "print(«name».x_«ab»,1)"),
    "file": (":file:`/usr/{ver}/lib`", "/usr/«ver»/lib"),
}


def samp_case(place: str, role: str) -> Case:
    source, printed = ROLES[role]
    text = re.sub("[«»]", "", printed)
    if place == "classifier":
        # A classifier is in italics, and emphasis in it is upright.
        printed = f"«{printed.translate(str.maketrans('«»', '»«'))}»"
    return Case(
        f"{role}-in-{place}",
        f"BODY\n\n{SAMP_PLACES[place](source)}\n\nCLOSE",
        ["BODY", text],
        literals=[printed],
    )


MYST_SAMP = "{samp}`print({name}.x, 1)`"

MYST_SAMP_PLACES = {
    "text": f"open {MYST_SAMP} close",
    "heading": f"## {MYST_SAMP}\n\nunder",
    "link": f"[{MYST_SAMP}](https://a.example/) close",
    "strong-link": f"**[{MYST_SAMP}](https://a.example/)**",
    "term": f"{MYST_SAMP}\n: meaning\n: more",
    "cell": f"| a |\n|---|\n| {MYST_SAMP} |",
    "tabs": "{samp}`print({name}.x,\t1)`",
}


# --------------------------------------------------------------------------
# Places
# --------------------------------------------------------------------------

#: Block -> (source, its lines with ``#`` for the number of the note, references to
#: it, the lines that they lead to, and its literals)
BLOCKS: dict[str, tuple[str, list[str], str, list[str], list[str]]] = {
    "glossary": (
        ".. glossary::\n\n   first@@ |img| [#one]_ end\n   second@@ _`spot@@`\n"
        "   third@@ :samp:`a{var}`\n      meaning",
        ["first@@#end", "second@@spot@@", "third@@avar", "meaning"],
        "`go <spot@@_>`__ :term:`second@@ spot@@` :term:`third@@ avar`",
        ["second@@", "second@@", "third@@"],
        ["a«var»"],
    ),
    "acks": (
        ".. acks::\n\n   * Ann |img| [#one]_ end\n   * *Bob* _`spot@@`\n\n"
        "     .. _next@@:\n\n   * :samp:`a{var}`",
        ["Ann#end,Bobspot@@,avar."],
        "`go <spot@@_>`__ :ref:`go <next@@>`",
        ["Ann", "Ann"],
        ["a«var»"],
    ),
    "samp": (
        "left |img| [#one]_ _`spot@@` :samp:`a.b_{var_x}.c` right",
        ["left#spot@@a.b_var_x.cright"],
        "`go <spot@@_>`__",
        ["left"],
        ["a.b_«var_x».c"],
    ),
}


def place_case(place: str, name: str) -> Case:
    where = PLACES[place]
    block, lines, refers, expected, literals = BLOCKS[name]
    number = "2" if place.startswith("footnote") else "1"
    lines = [line.replace("#", number) for line in lines]
    flow = ["BODY"]
    for words in where.flow:
        flow += lines if words is None else [words]
    if where.header:
        # The labels stand in front of the table.
        expected = []
    return Case(
        f"place-{place}-{name}",
        document(where.make(block), refers),
        [*flow, "REFERS", "DEFINITIONS"],
        images={"row1" if where.header else lines[0]: 1 + where.images},
        notes={f"{number}notetext": "row1" if where.header else lines[0]},
        # In a list item with a bullet the first line begins with it.
        refers=expected,
        header=[*lines, "two"] if where.header else [],
        literals=literals,
        template=where.template,
    )


# --------------------------------------------------------------------------
# Single documents
# --------------------------------------------------------------------------


def acks(*items: str) -> str:
    lines = [f"* {indent(item, '  ').strip()}".rstrip() for item in items]
    return ".. acks::\n\n" + indent("\n".join(lines), "   ")


SPECIAL = "\"q\" 'a' \\\\\\\\ # $ é 日本 ~ -- *x*"

OTHER_CASES = [
    Case(
        "note-in-all-terms",
        "BODY see [#two]_\n\n.. glossary::\n\n   one@@ [#one]_\n   two@@ [#one]_\n"
        "   three@@ [#one]_\n      meaning [#one]_\n\n"
        + acks("Ann [#one]_", "Bob")
        + "\n\nagain [#one]_ done\n\n.. [#one] notetext\n.. [#two] secondtext",
        ["BODYsee1", "one@@2", "two@@2", "three@@2", "meaning2", "Ann2,Bob."]
        + ["again2done", "1secondtext", "2notetext"],
        terms=["one@@2", "two@@2", "three@@2"],
        notes={"2notetext": "BODY", "1secondtext": "BODY"},
    ),
    Case(
        "no-definition",
        "BODY\n\n.. glossary::\n\n   one@@\n   two@@ |img|\n   three@@\n\n"
        ".. glossary::\n\n   alone@@\n\nmiddle\n\n.. glossary::\n\n   four@@\n"
        "   five@@\n      meaning\n\n   six@@\n   seven@@\n\nCLOSE :term:`one@@`",
        ["BODY", "one@@", "two@@", "three@@", "alone@@", "middle", "four@@", "five@@"]
        + ["meaning", "six@@", "seven@@", "CLOSE"],
        terms=["one@@", "two@@", "three@@"],
        images={"BODY": 1},
    ),
    Case(
        "definition-left-out-by-an-extension",
        "BODY\n\n.. container:: no-definition\n\n   .. glossary::\n\n      one@@\n"
        "      two@@\n         gone\n\n      three@@\n         gone\n\nCLOSE",
        ["BODY", "one@@", "two@@", "three@@", "CLOSE"],
        terms=["one@@", "two@@", "three@@"],
        absent=["gone"],
    ),
    Case(
        "glossary-in-glossary",
        document(
            ".. glossary::\n\n   one@@\n   two@@\n      open\n\n      .. glossary::\n\n"
            "         in1@@\n         in2@@\n            deep\n\n      close\n\n"
            "   three@@\n   four@@\n      meaning",
            " ".join(f":term:`{n}@@`" for n in ("one", "two", "in1", "in2", "four")),
        ),
        ["BODY", "one@@", "two@@", "open", "in1@@", "in2@@", "deep", "close"]
        + ["three@@", "four@@", "meaning", "REFERS"],
        terms=["one@@", "two@@"],
        refers=["one@@", "two@@", "in1@@", "in2@@", "four@@"],
    ),
    Case(
        "glossary-in-option-list",
        document(
            "-a  open\n\n    .. glossary::\n\n       one@@\n       two@@\n"
            "          meaning\n\n-b  open\n\n    .. glossary::\n\n       three@@\n"
            "          second\n\n-c  last",
            ":term:`one@@` :term:`two@@` :term:`three@@`",
        ),
        [
            "BODY",
            "-a",
            "open",
            "one@@",
            "two@@",
            "meaning",
            "-b",
            "open",
            "three@@",
            "second",
        ]
        + ["-c", "last", "REFERS"],
        terms=["one@@", "two@@"],
        refers=["one@@", "two@@", "three@@"],
    ),
    Case(
        # The note is cited while the lists of the page are open.
        "glossary-in-note-of-term",
        document(
            ".. glossary::\n\n   one@@\n   two@@ [#deep]_\n   three@@\n      meaning"
            "\n\nword : class [#also]_\n   def\n\n"
            + acks("Ann [#third]_", "Bob")
            + "\n\n.. [#deep] open\n\n   .. glossary::\n\n      in1@@ [#one]_\n"
            "      in2@@ :samp:`a{var}`\n         deep\n\n   close\n"
            ".. [#also] open\n\n   .. glossary::\n\n      in3@@\n      in4@@\n         more\n"
            ".. [#third] open\n\n" + indent(acks("Eve |img|", "Joe [#one]_"), "   "),
            " ".join(f":term:`{n}@@`" for n in ("one", "three", "in3", "in4")),
        ),
        ["BODY", "one@@", "two@@1", "three@@", "meaning", "word:class3", "def"]
        + ["Ann4,Bob.", "1open", "in1@@2", "in2@@avar", "deep", "close", "2notetext"]
        + ["3open", "in3@@", "in4@@", "more", "4open", "Eve,Joe2.", "REFERS"],
        terms=["one@@", "two@@1", "three@@"],
        images={"word:class3": 1},
        notes={"2notetext": "one@@"},
        refers=["one@@", "three@@", "in3@@", "in4@@"],
        literals=["a«var»"],
    ),
    Case(
        "definition-list-in-definition",
        "BODY\n\nword : class\n   open\n\n   inner\n      deep\n\n   close\n\n"
        "other\n   text",
        ["BODY", "word:class", "open", "inner", "deep", "close", "other", "text"],
    ),
    Case(
        "definition-lists-side-by-side",
        "BODY\n\n.. glossary::\n\n   one@@\n   two@@\n\nword\n   text\n\n"
        ".. glossary::\n\n   three@@\n   four@@\n      meaning",
        ["BODY", "one@@", "two@@", "word", "text", "three@@", "four@@", "meaning"],
    ),
    Case(
        "acks-empty-items",
        "BODY\n\n"
        + acks("", "Ann", ".. secret", "|html|", "Bob\n\n.. secret", "")
        + "\n\nmiddle\n\n"
        + acks("", ".. secret")
        + "\n\n"
        + acks("", "*Eve*", "|html|")
        + "\n\nCLOSE",
        ["BODYAnn,Bob.middleEve.CLOSE"],
        absent=["secret", "leftout"],
        code='par({text("Ann, Bob.")})\n\n',
    ),
    Case(
        "acks-one-item",
        f"BODY\n\n{acks('Ann')}\n\n{acks('*Bob*')}\n\n{acks('|img|')}\n\nCLOSE",
        ["BODYAnn.Bob..CLOSE"],
        images={"BODY": 1},
    ),
    Case(
        "acks-paragraphs",
        "BODY\n\n"
        + acks("Ann\n\nmore text", "Bob\n\n**bold**\n\nend", "Eve\nJoe *a\nb* c")
        + "\n\nCLOSE",
        ["BODYAnnmoretext,Bobboldend,EveJoeabc.CLOSE"],
        absent=["•"],
        code='text("Ann more text, Bob ")\nstrong({text("bold")})\n'
        'text(" end, Eve Joe ")\nemph({text("a b")})\ntext(" c.")',
    ),
    Case(
        "acks-targets",
        document(
            ".. _list@@:\n\n"
            + acks(
                "Ann\n\n.. _bob@@:",
                "Bob\n\n.. _web@@: https://a.example/",
                "*Eve*\n\n.. _par@@:\n\nmore",
                ".. _joe@@:\n\nJoe",
                "\n\n.. _empty@@:",
                "Zed\n\n.. _end@@:",
            ),
            " ".join(
                f":ref:`go <{name}@@>`"
                for name in ("list", "bob", "par", "joe", "empty")
            ),
        ),
        ["BODY", "Ann,Bob,Evemore,Joe,Zed.", "REFERS"],
        refers=["Ann"] * 5,
    ),
    *(
        Case(
            f"acks-with-{name}",
            document(
                "open\n\n"
                + acks(
                    "Ann [#one]_",
                    "",
                    ".. secret\n\n.. _aim2@@:",
                    f"Bob |img|\n\n{block}",
                    "*Eve* _`spot@@`",
                )
                + "\n\nclose",
                "`go <spot@@_>`__ :ref:`go <aim2@@>`",
            ),
            ["BODY", "open", "•Ann1•Bob", *flow, "•Evespot@@close", "REFERS"],
            images={"open": 1},
            notes={"1notetext": "open"},
            refers=["•Eve", "•Bob"],
            absent=["secret", ",Bob"],
        )
        for name, block, flow in [
            ("nested-list", "* sub *a*\n* sub2", ["suba", "sub2"]),
            ("code", "::\n\n   code", ["code"]),
            ("admonition", ".. note:: in", ["Note", "in"]),
            (
                "glossary",
                ".. glossary::\n\n   g1@@\n   g2@@\n      m",
                ["g1@@", "g2@@"],
            ),
            ("acks", acks("In", "*Out*"), ["In,Out."]),
        ]
    ),
    Case(
        "acks-from-an-extension",
        "BODY\n\n.. container:: acks-of-blocks\n\n   first *a*\n\n   1. second\n\n"
        ".. container:: acks-of-blocks\n\n   * x\n\n   behind\n\n"
        ".. container:: acks-of-text\n\n   only *text*\n\n"
        ".. container:: empty-acks\n\n   gone\n\nCLOSE",
        ["BODY", "firsta", "1.second", "•x", "behind", "onlytext", "CLOSE"],
        absent=["gone"],
    ),
    Case(
        "samp-positions",
        "BODY :samp:`{first} rest` :samp:`rest {last}` :samp:`{whole}` "
        ":samp:`{a}{b}-{c}` :samp:`f(\\\\{x\\\\}, {y})` :samp:`plain` :samp:`\\\\{z\\\\}` "
        ":samp:`:{m}` :samp:`{:n}` CLOSE",
        ["BODYfirstrestrestlastwholeab-cf({x},y)plain{z}:m:nCLOSE"],
        literals=["BODY«first»restrest«lastwholeab»-«c»f({x},«y»)plain{z}:«m:n»CLOSE"],
    ),
    Case(
        "samp-with-markup-of-an-extension",
        "BODY :rich:`site` CLOSE",
        ["BODYasitebboldCLOSE"],
        urls=["https://a.example/"],
    ),
    *(
        Case(
            f"samp-boxes-{template}",
            "BODY :samp:`cp {src}.txt {dst} now` and :file:`/usr/{x}` and ``code`` end",
            ["BODYcpsrc.txtdstnowand/usr/xandcodeend"],
            literals=["cp«src».txt«dst»now", "/usr/«x»"],
            template=template,
        )
        for template in ("typst", "boxes")
    ),
    *(
        Case(
            f"samp-looks-like-code-{name}",
            "BODY\n\n"
            + make(f":samp:`{special.replace('[', '{').replace(']', '}')}`")
            + "\n\nMIDDLE\n\n"
            + make(re.sub(r"[\[\]]", "", f":samp:`{special}`"))
            + "\n\nCLOSE",
            ["BODY", "MIDDLE", "CLOSE"],
            template="rules" if name == "rules" else "typst",
        )
        for name, special, make in [
            ("text", "cp  [src] dst -> x.y_z", lambda text: f"a {text} b"),
            ("rules", "cp  [src] dst [x.y] " * 9 + "end", lambda text: f"a {text} b"),
            ("special", f"{SPECIAL}[{SPECIAL}]{SPECIAL}", lambda text: f"a {text} b"),
            (
                "long",
                "word [vari able] " * 14 + "end",
                lambda text: f"open {text} close",
            ),
            ("no-spaces", "long[er]-/." * 25, lambda text: f"open {text} close"),
            (
                "in-source-lines",
                "one [two\nthree] four",
                lambda text: f"a {text.replace(chr(10), ' ')} b",
            ),
            ("term", "cp [src] dst " * 9 + "end", lambda text: f"a {text}\n   meaning"),
            (
                "rubric",
                "cp [src] dst " * 9 + "end",
                lambda text: f".. rubric:: a {text}",
            ),
            (
                "cell",
                "name.of_a.very_long[er.name_with.parts]_and.more_and.more",
                lambda text: list_table([[text] + ["x y z"] * 5, [text] + ["y"] * 5]),
            ),
        ]
    ),
    Case(
        "samp-over-source-lines",
        "BODY :samp:`one {two\nthree} four\nfive` CLOSE",
        ["BODYonetwothreefourfiveCLOSE"],
        literals=["one«twothree»fourfive"],
        code='raw("one two three four five")',
    ),
]

#: Space above the citing line in points. The page holds about 700.
SWEEP = range(470, 710, 8)


def sweep(make: Callable[[str], str]) -> str:
    """Cite a note closer and closer to the end of a page, once on each page."""
    parts = ["BODY"]
    for height in SWEEP:
        parts.append(
            f"{PAGEBREAK}:typ:`box(height: {height}pt)`\n\n"
            + make(str(height))
            + f"\n\n.. [#n{height}] note{height}text"
        )
    return "".join(parts)


def sweep_marks(name: str) -> list[str]:
    """Return the citing words with their numbers. A note in a note has one too."""
    step = 2 if name.endswith("-in-note") else 1
    return [f"mark{height}{1 + n * step}" for n, height in enumerate(SWEEP)]


def in_note(block: str, n: str) -> str:
    return f"mark{n} [#o{n}]_\n\n.. [#o{n}] outer\n\n{indent(block, '   ')}"


OTHER_CASES += [
    Case(
        f"page-end-{name}",
        sweep(make),
        ["BODY", *sweep_marks(name)],
    )
    for name, make in {
        "term": lambda n: (
            f".. glossary::\n\n   mark{n} [#n{n}]_\n   b{n}@@\n      meaning [#n{n}]_"
        ),
        "acks": lambda n: acks(f"mark{n} [#n{n}]_", f"Bob [#n{n}]_ |img|"),
        "acks-list": lambda n: acks(f"mark{n} [#n{n}]_", "Bob\n\n* sub"),
        "term-in-note": lambda n: in_note(
            f".. glossary::\n\n   a{n}@@ [#n{n}]_\n   b{n}@@\n      meaning", n
        ),
        "acks-in-note": lambda n: in_note(acks(f"Ann [#n{n}]_", "*Bob*"), n),
    }.items()
]

MYST_CASES = [
    Case(
        "myst-acks",
        f"BODY{MYST_BREAK}```{{acks}}\n{{#lst@@}}\n* Ann ![](dot.png){{#im@@}} [^n]\n"
        f"* [Bob]{{#bob@@}} {{samp}}`a{{var}}`\n```{MYST_BREAK}"
        "REFERS [go](#lst@@) [go](#im@@) [go](#bob@@) rest\n\n[^n]: notetext",
        ["BODY", "Ann1,Bobavar.", "REFERS"],
        images={"Ann": 1},
        notes={"1notetext": "Ann"},
        refers=["Ann"] * 3,
        literals=["a«var»"],
        suffix=".md",
    ),
    Case(
        "myst-term-with-ids",
        f"BODY{MYST_BREAK}```{{glossary}}\none@@ [x]{{#x@@}} ![](dot.png){{#im@@}}\n"
        f"two@@ [^n]\n  meaning\n```{MYST_BREAK}"
        "REFERS [go](#x@@) [go](#im@@) rest\n\n[^n]: notetext",
        ["BODY", "one@@x", "two@@1", "meaning", "REFERS"],
        terms=["one@@x", "two@@1"],
        images={"meaning": 1},
        notes={"1notetext": "meaning"},
        refers=["one@@x"] * 2,
        suffix=".md",
    ),
    Case(
        "myst-two-definitions-each",
        "BODY\n\none\n: a1\n: a2\n\ntwo\n: b1\n: b2\n\nthree\n: c1\n\nCLOSE",
        ["BODYonea1a2twob1b2threec1CLOSE"],
        suffix=".md",
    ),
    *(
        Case(
            f"myst-samp-in-{place}",
            f"BODY\n\n{source}\n\nCLOSE",
            ["BODY", "print(name.x,1)"],
            literals=["print(«name».x,1)"],
            urls=["https://a.example/"] if "link" in place else [],
            suffix=".md",
        )
        for place, source in MYST_SAMP_PLACES.items()
    ),
    Case(
        "samp-looks-like-code-in-links",
        "BODY\n\n**x [a {samp}`cp {src} d`](https://a.example/)** "
        "{samp}`a\tb{c\td}\te` CLOSEMIDDLE\n\n"
        "**x [a `cp src d`](https://a.example/)** `a\tbc\td\te` CLOSE",
        ["BODY", "MIDDLE", "CLOSE"],
        urls=["https://a.example/"],
        suffix=".md",
    ),
]

CASES = {
    case.name: case.numbered(number)
    for number, case in enumerate(
        [
            *(term_case(kind) for kind in KINDS),
            *(acks_case(kind) for kind in KINDS),
            *(
                glossary_case(name, myst)
                for myst in (False, True)
                for name in GLOSSARIES
            ),
            *(
                myst_definition_case(name, glossary, in_list)
                for name in MYST_DEFINITIONS
                for glossary, in_list in [(False, False), (True, False), (False, True)]
            ),
            *(samp_case(place, role) for place in SAMP_PLACES for role in ROLES),
            *(place_case(place, block) for place in PLACES for block in BLOCKS),
            *OTHER_CASES,
            *MYST_CASES,
        ]
    )
}


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------


def write_case(folder: Path, case: Case) -> None:
    """Write the document of a case, and the second one if it has one."""
    line = "# Page" if case.suffix == ".md" else "Page\n===="
    text = f"{line}\n\n{case.source}\n"
    if case.other:
        text += f"{PAGEBREAK}.. toctree::\n\n   {case.name}-other\n"
        other = f"Other\n=====\n\n{case.other}\n"
        (folder / f"{case.name}-other.rst").write_text(other, encoding="utf-8")
    (folder / f"{case.name}{case.suffix}").write_text(text, encoding="utf-8")


@pytest.fixture(scope="module")
def builds(tmp_path_factory) -> dict[str, tuple[Path, str]]:
    """Build all documents; map each name to its PDF path and the output of its build."""
    root = tmp_path_factory.mktemp("terms_acks_samp")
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
        (source / "dot.png").write_bytes(png(8, 8))
        (source / "big.png").write_bytes(png(60, 40))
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


@dataclass
class Line:
    page: int
    #: Position of the left end and of the baseline, from the bottom left corner.
    x: float
    y: float
    text: str


def page_lines(page: pypdf.PageObject, number: int) -> list[Line]:
    """Return the lines of a page from top to bottom, without raised text."""
    pieces: list[tuple[float, float, str]] = []

    def visit(text, cm, tm, font, size):
        if text.strip():
            x, y = pypdf.mult(tm, cm)[4:]
            pieces.append((x, y, text))

    page.extract_text(visitor_text=visit)
    lines: list[Line] = []
    for x, y, text in pieces:
        for line in lines:
            if abs(line.y - y) < 5:
                line.text += squeeze(text)
                line.x = min(line.x, x)
                break
        else:
            lines.append(Line(number, x, y, squeeze(text)))
    return sorted(lines, key=lambda line: -line.y)


def linked_lines(reader: pypdf.PdfReader, page: pypdf.PageObject) -> list[str]:
    """Return the text of the line that each link of a page leads to, in order."""
    numbers = {p.indirect_reference.idnum: i for i, p in enumerate(reader.pages)}
    links = []
    for annotation in (a.get_object() for a in page.get("/Annots") or []):
        action = annotation.get("/A", {}).get_object() if "/A" in annotation else {}
        place = annotation.get("/Dest") or action.get("/D")
        if place is None:
            continue
        if isinstance(place, (str, bytes)):
            named = reader.named_destinations[place]
            target, top = named.raw_get("/Page").idnum, float(named.top)
        else:
            place = place.get_object()
            target, top = place[0].idnum, float(place[3])
        left, bottom = (float(value) for value in annotation["/Rect"][:2])
        # Typst leaves a gap of 10 points above the line.
        lines = page_lines(reader.pages[numbers[target]], numbers[target])
        found = next((line.text for line in lines if line.y < top - 5), "")
        links.append((-round(bottom), left, found))
    return [text for *_, text in sorted(links)]


@dataclass
class Character:
    text: str
    font: str
    size: str
    color: tuple[str, ...]


def characters(page: pypdf.PageObject) -> tuple[list[Character], int]:
    """Return the characters of a page, and how many orange areas it has."""
    fonts = {
        name: (font_characters(font.get_object()), font["/BaseFont"].split("+")[-1])
        for name, font in page["/Resources"].get("/Font", {}).items()
    }
    result = []
    table, font, size, color, saved, boxes = {}, "", "", (), [], 0
    for operands, operator in page.get_contents().operations:
        if operator in (b"scn", b"sc", b"rg", b"g", b"k"):
            color = tuple(str(operand) for operand in operands)
        elif operator == b"q":
            saved.append(color)
        elif operator == b"Q":
            color = saved.pop()
        elif operator in (b"f", b"f*"):
            boxes += len(color) == 3 and [round(float(c), 1) for c in color] == [
                1,
                0.5,
                0,
            ]
        elif operator == b"Tf":
            (table, font), size = fonts[operands[0]], str(operands[1])
        elif operator in (b"Tj", b"TJ"):
            for item in operands[0] if operator == b"TJ" else operands:
                if not isinstance(item, (str, bytes)):
                    continue
                data = item if isinstance(item, bytes) else item.original_bytes
                for place in range(0, len(data), 2):
                    glyph = int.from_bytes(data[place : place + 2], "big")
                    # A system can lack a font for some characters.
                    for character in squeeze(table.get(glyph, "?")):
                        result.append(Character(character, font, size, color))
    return result, boxes


def marked(found: list[Character]) -> str:
    """Return text with ``«`` and ``»`` around code in italics."""
    text = ""
    inside = False
    for character in found:
        italic = "Mono" in character.font and "Oblique" in character.font
        if italic != inside:
            text += "«" if italic else "»"
        inside = italic
        text += character.text
    return text + ("»" if inside else "")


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
    # The index repeats the terms.
    index = [i for i, page in enumerate(pages) if page.startswith("Index")]
    text = "".join(pages[body : index[0] if index else None])
    position = 0
    for words in case.flow:
        found = text.find(words, position)
        assert found >= 0, f"{name}: {words!r} is missing or out of order\n{pages}"
        position = found + len(words)
    printed_code = (
        "metadata",
        r"text\(",
        r"emph\[",
        "typsphinx",
        "parbreak",
        r"\|\w+\|",
    )
    for code in (*printed_code, *map(re.escape, case.absent)):
        assert not re.search(code, text), f"{name}: {code!r} printed\n{pages}"
    assert case.code in content(builds, name), f"{name}: no {case.code!r}"

    if case.terms:
        lines = page_lines(reader.pages[page_with(name, pages, case.terms[0])], 0)
        first = next(
            i for i, li in enumerate(lines) if li.text.startswith(case.terms[0])
        )
        found = lines[first : first + len(case.terms)]
        for line, words in zip(found, case.terms, strict=True):
            assert line.text.startswith(words), f"{name}: {words!r}\n{lines}"
            assert line.x == pytest.approx(found[0].x, abs=0.1), f"{name}: {lines}"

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
            assert page_images(reader.pages[index]) == 1, f"{name}: page {index}"

    urls = [url for page in reader.pages[body:] for url in page_links(reader, page)[1]]
    assert sorted(set(urls)) == sorted(case.urls), f"{name}: {urls}"
    if "REFERS" in text:
        page = reader.pages[page_with(name, pages, "REFERS")]
        if case.header:
            targets = {pages[index] for index in page_links(reader, page)[0]}
            assert len(targets) == 1 and "row1" in targets.pop(), f"{name}: {pages}"
        else:
            found = linked_lines(reader, page)
            assert len(found) == len(case.refers), f"{name}: {found}"
            for line, words in zip(found, case.refers, strict=True):
                assert (
                    words in line
                ), f"{name}: a link leads to {line!r}, not {words!r}\n{pages}"

    if case.literals:
        shown = "".join(marked(characters(page)[0]) for page in reader.pages[body:])
        position = 0
        for literal in case.literals:
            found = shown.find(literal, position)
            assert found >= 0, f"{name}: {literal!r} is not in\n{shown}"
            position = found + len(literal)
        # The contents page repeats a heading, and each page the header of a table.
        repeated = range(body) if "-in-heading" in name else []
        repeated = [i for i in repeated if "Contents" in pages[i]][-1:]
        repeated += table_pages if case.header else []
        for index in repeated:
            shown = marked(characters(reader.pages[index])[0])
            assert case.literals[0] in shown, f"{name}: page {index}: {shown}"


@pytest.mark.parametrize("name", [n for n in CASES if n.startswith("page-end-")])
def test_note_at_the_end_of_a_page_is_printed_once(builds, name):
    pages = [squeeze(p.extract_text()) for p in pypdf.PdfReader(builds[name][0]).pages]
    text = "".join(pages)
    for words, height in zip(sweep_marks(name), SWEEP, strict=True):
        assert text.count(f"note{height}text") == 1, f"{name}: at {height}\n{pages}"
        assert words in text, f"{name}: at {height}\n{pages}"
    # The sweep reaches the end of the page.
    assert len(pages) > len(SWEEP) + 5


@pytest.mark.parametrize("name", [n for n in CASES if "looks-like-code" in n])
def test_literal_with_a_variable_part_looks_like_one_without(builds, name):
    """Only the slope of the variable part differs: the lines, the size and color
    are the same, and so is the font outside of it."""
    if name not in builds:
        pytest.skip("needs myst-parser")
    pages = pypdf.PdfReader(builds[name][0]).pages
    page = next(p for p in pages if "MIDDLE" in p.extract_text())
    lines = [line.text for line in page_lines(page, 0)]
    text = "\n".join(lines)
    front, back = text.split("MIDDLE")
    front = front.split("BODY")[1].strip().removesuffix("CLOSE")
    back = back.split("CLOSE")[0].strip()
    assert front == back, f"{name}: other lines\n{text}"

    found, _ = characters(page)
    whole = "".join(character.text for character in found)
    start, middle = whole.index("BODY") + 4, whole.index("MIDDLE")
    marked_part = found[
        start : middle - 5 if whole[:middle].endswith("CLOSE") else middle
    ]
    plain = found[middle + 6 : whole.rindex("CLOSE")]
    assert len(marked_part) == len(plain) > 5, whole
    slanted = 0
    for one, other in zip(marked_part, plain, strict=True):
        assert (one.text, one.size, one.color) == (other.text, other.size, other.color)
        # Other fonts are those of the system, for characters that this one lacks.
        if one.font != other.font and "Mono" in other.font:
            slanted += 1
            assert "Oblique" in one.font, f"{name}: {one} {other}\n{whole}"
            regular = re.sub("-?Oblique", "", one.font)
            assert regular == other.font, f"{name}: {one} {other}\n{whole}"
    assert slanted > 0, f"{name}: no italics"


def test_special_characters_are_in_the_code(builds):
    code = content(builds, "samp-looks-like-code-special")
    text = "\\\"q\\\" 'a' \\\\ # $ é 日本 ~ -- *x*"
    assert f'\ntext("{text}")\nemph({{text("{text}")}})\ntext("{text}")\n' in code
    assert code.count(f'raw("{text * 3}")') == 2, code


def test_a_template_draws_one_box_around_a_literal(builds):
    counts = []
    for template in ("typst", "boxes"):
        pages = pypdf.PdfReader(builds[f"samp-boxes-{template}"][0]).pages
        counts.append(sum(characters(page)[1] for page in pages))
    assert counts == [0, 3]


def test_emitted_code_of_terms(builds):
    code = content(builds, "no-definition")
    unique = re.search(r'text\("one([A-Z]{2})', code)[1]
    label = f"<no-definition:term-{{}}{unique}>"
    assert (
        f'terms(separator: linebreak(), terms.item([#{{text("four{unique}")}} '
        f"{label.format('four')}], {{}}), "
        f'terms.item([#{{text("five{unique}")}} {label.format("five")}], '
        '{par({text("meaning")})}), '
    ) in code, code


def test_emitted_code_of_samp_and_acks(builds):
    code = content(builds, "place-paragraph-level-acks")
    code = re.sub("\n+", "\n", re.sub("(spot|next)[A-Za-z]{2}", r"\1", code))
    label = "[#metadata(none)<place-paragraph-level-acks:{}>]\n"
    assert (
        'text(" end, ")\nemph({text("Bob")})\ntext(" ")\n'
        + label.format("spot")
        + 'text("spot")\ntext(", ")\n'
        + label.format("next")
        + '{\nshow raw.line: _ => {\ntext("a")\nemph({text("var")})\n}\n'
        'raw("avar")\n}\ntext(".")})\n'
    ) in code, code
    assert (
        'par({text("Ann ")\nbox(image("dot.png", alt: "img"))\ntext(" ")\n[#foot'
        in code
    ), code


def test_code_without_markup_does_not_change(builds):
    assert 'raw("plain")' in content(builds, "samp-positions")
    assert 'raw("{z}")' in content(builds, "samp-positions")
    assert content(builds, "samp-positions").count("show raw.line") == 7


def test_other_builders_see_the_same_document_tree(tmp_path):
    source = small_project(
        tmp_path,
        ".. glossary::\n\n   one\n   two\n      :samp:`:a.{b c}`\n\n"
        + acks("Ann\n\n.. _next:", ".. secret", "*Bob*")
        + "\n\n"
        + acks("Eve", "Joe\n\n* sub", "")
        + "\n\n"
        + list_table([["head", ":samp:`{x.y}_z`"], ["a", "b"]])
        + "\n\n:ref:`go <next>` :term:`one`",
    )
    run_sphinx(source, "typst", "-W")
    first = (tmp_path / "typst" / "index.typ").read_text(encoding="utf-8")
    run_sphinx(source, "html", "-W")
    html = (tmp_path / "html" / "index.html").read_text(encoding="utf-8")
    assert '<span class="pre">x.y</span></em><span class="pre">_z</span>' in html, html
    assert html.count("<li>") == 7, html
    run_sphinx(source, "typst", "-W", "-a")
    assert (tmp_path / "typst" / "index.typ").read_text(encoding="utf-8") == first


def test_builds_print_no_warning(builds):
    """Also catch warnings that do not name a document."""
    warnings = [
        line
        for output in {output for _, output in builds.values()}
        for line in output.splitlines()
        if re.search("WARNING|ERROR", line)
    ]
    assert not warnings
