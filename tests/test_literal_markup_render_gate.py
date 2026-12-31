"""
Render gate for inline markup in ``parsed-literal`` blocks and in code captions.

Both used to be printed from their plain text: images, notes, links and the
explanations of abbreviations were missing without a warning, math and raw Typst
were printed as source, and a reference to a target in them aborted the build. The
gate builds the product of its lists:

* ``KINDS`` x ``HOLDERS``
* ``PLACES`` x ``parsed-literal`` and code captions, with several kinds at once
* ``MYST_KINDS`` x ``MYST_HOLDERS``
* ``SNIPPETS`` of several languages x ``COLORED_KINDS``, which compares the colors of
  each character with those of the same block without markup

Every combination is a document of its own, so that a failure names it. The checks
read the PDF: the text in order, the number of images on each page, how often a note
is printed and on which page, and the page or address that each link leads to.
"""

import importlib.util
import os
import re
import struct
import subprocess
import sys
import zlib
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from pathlib import Path
from textwrap import indent

import pytest

typst = pytest.importorskip("typst")
pypdf = pytest.importorskip("pypdf")

#: Number of sphinx-build processes that share the documents.
PROJECTS = 4

HAS_MYST = importlib.util.find_spec("myst_parser") is not None

CONF = """\
from docutils import nodes

project = "gate"
author = "gate"
language = "en"
extensions = ["typsphinx"] + {extensions!r}
myst_enable_extensions = ["attrs_inline", "colon_fence"]
smartquotes = False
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
.. |tall| image:: big.png
   :height: 200px
.. |sub| replace:: some **strong** text
.. |html| raw:: html

   <b>left out</b>
'''
suppress_warnings = ["ref.citation", "ref.footnote"]
typst_documents = {documents!r}
typst_document_templates = {{"lists": {{"template": "_lists/lists.typ"}}}}


def set_options(app, doctree):
    # parsed-literal has no options for these.
    for node in doctree.findall(nodes.literal_block):
        if "python" in node["classes"]:
            node["language"] = "python"
        if "options" in node["classes"]:
            node["language"] = "python"
            node["linenos"] = True
            node["highlight_args"] = {{"hl_lines": [2], "linenostart": 5}}


def setup(app):
    app.connect("doctree-read", set_options)
"""

#: A user template with a list of code blocks. It lets a table with a caption
#: continue on the next page, which the bundled template does not.
LISTS_TEMPLATE = """\
#let project(title: "", authors: (), date: none, body, ..rest) = {
  show figure.where(kind: table): set block(breakable: true)
  title
  pagebreak()
  outline(target: figure.where(kind: raw), title: "Code")
  pagebreak()
  body
}
"""


def png(width: int, height: int) -> bytes:
    """Return a black image."""

    def chunk(kind: bytes, data: bytes) -> bytes:
        checksum = struct.pack(">I", zlib.crc32(kind + data))
        return struct.pack(">I", len(data)) + kind + data + checksum

    header = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    pixels = zlib.compress(b"\0" * (width + 1) * height)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", pixels)
        + chunk(b"IEND", b"")
    )


PAGEBREAK = "\n\n.. raw:: typst\n\n   pagebreak()\n\n"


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
    #: Text on the page of the block -> number of images there.
    images: dict[str, int] = field(default_factory=dict)
    #: Text of a note -> text on the page that has to show the note.
    notes: dict[str, str] = field(default_factory=dict)
    #: Text on a page -> for each link there, text on the page that it leads to.
    links: dict[str, list[str]] = field(default_factory=dict)
    #: Addresses of the links in the document.
    urls: list[str] = field(default_factory=list)
    #: Text in the list of code blocks, and the number of images there.
    listed: list[str] = field(default_factory=list)
    listed_images: int = 0
    #: Text that each page of a long table shows.
    header: list[str] = field(default_factory=list)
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

        names = ("source", "other", "flow", "images", "notes", "links", "listed")
        names += ("header",)
        return replace(self, **{name: fill(getattr(self, name)) for name in names})


# --------------------------------------------------------------------------
# Kinds of markup, in each thing that can hold them
# --------------------------------------------------------------------------


@dataclass
class Markup:
    """A piece of markup, and what the PDF shows for it."""

    source: str
    text: str = ""
    images: int = 0
    #: Text of the notes, with their numbers.
    notes: list[str] = field(default_factory=list)
    #: Text on the pages that its links lead to, and addresses.
    links: list[str] = field(default_factory=list)
    urls: list[str] = field(default_factory=list)
    #: References to it, on a page of their own.
    refers: list[str] = field(default_factory=list)
    #: Whether its definition links back to it.
    back: bool = False
    #: The Typst code for a style that the text does not show.
    code: str = ""


#: The page that the references in a block lead to.
DEFINITIONS = """\
.. _aim@@:

Section aim@@
-------------

DEFINITIONS

.. glossary::

   gterm@@
      meaning

.. [Cit@@] source@@

.. [#one] notetext
.. [#two] secondtext
"""

KINDS: dict[str, Markup] = {
    "image": Markup("|img|", images=1),
    "image-link": Markup("|imglink|", images=1, urls=["https://image.example/"]),
    "image-size": Markup("|imgsize|", images=1),
    "image-big": Markup("|imgbig|", images=1),
    "footnote": Markup("[#one]_", "1", notes=["1notetext"]),
    "footnote-twice": Markup("[#one]_ and [#one]_", "1and1", notes=["1notetext"]),
    "citation": Markup("[Cit@@]_", "[Cit@@]", links=["DEFINITIONS"], back=True),
    "abbreviation": Markup(":abbr:`LIFO (last in)`", "LIFO(lastin)"),
    "strong": Markup("**bold**", "bold", code="strong({"),
    "emphasis": Markup("*slant*", "slant", code="emph({"),
    "literal": Markup("``code``", "code"),
    "samp": Markup(":samp:`cp {src} dst`", "cpsrcdst", code="emph({"),
    "subscript": Markup(":sub:`low`", "low", code="sub("),
    "superscript": Markup(":sup:`high`", "high", code="super("),
    "link": Markup("`site <https://a.example/>`_", "site", urls=["https://a.example/"]),
    "link-anonymous": Markup(
        "`site <https://b.example/>`__", "site", urls=["https://b.example/"]
    ),
    "ref": Markup(":ref:`aim@@`", "Sectionaim@@", links=["DEFINITIONS"]),
    "doc": Markup(":doc:`%%-other`", "Other", links=["OTHERPAGE"]),
    "term": Markup(":term:`gterm@@`", "gterm@@", links=["DEFINITIONS"]),
    "download": Markup(":download:`dot.png`", "dot.png"),
    "target": Markup("_`spot@@`", "spot@@"),
    "target-referred": Markup(
        "_`spot@@`", "spot@@", refers=["`go <spot@@_>`__", ":ref:`go <spot@@>`"]
    ),
    "math": Markup(":math:`x + 7`", "\U0001d465+7"),
    "raw-typst": Markup(":typ:`emph[rawtext]`", "rawtext"),
    "substitution": Markup("|sub|", "somestrongtext", code="strong({"),
    "index": Markup(":index:`entry`", "entry"),
    "command": Markup(":command:`rm`", "rm", code="strong("),
    "expression": Markup(":cpp:expr:`a + 7`", "a+7"),
}

CODE = "code = 1"

#: Holder -> (source around the text of a line, whether it is a caption, template)
HOLDERS: dict[str, tuple[Callable[[str], str], bool, str]] = {
    "parsed-literal": (
        lambda text: f".. parsed-literal::\n\n   {text}\n   next line",
        False,
        "typst",
    ),
    "parsed-literal-python": (
        lambda text: (
            f".. parsed-literal::\n   :class: python\n\n   {text}\n   next line"
        ),
        False,
        "typst",
    ),
    "code-block": (
        lambda text: f".. code-block:: python\n   :caption: {text}\n\n   {CODE}",
        True,
        "typst",
    ),
    "literalinclude": (
        lambda text: f".. literalinclude:: sample.py\n   :caption: {text}",
        True,
        "typst",
    ),
    "code-block-listed": (
        lambda text: f".. code-block:: python\n   :caption: {text}\n\n   {CODE}",
        True,
        "lists",
    ),
    "literalinclude-listed": (
        lambda text: f".. literalinclude:: sample.py\n   :caption: {text}",
        True,
        "lists",
    ),
}


def holder_flow(text: str, caption: bool) -> list[str]:
    return ["code=1", f"Listing1:{text}"] if caption else [text, "nextline"]


def kind_case(kind: str, holder: str) -> Case:
    markup = KINDS[kind]
    make, caption, template = HOLDERS[holder]
    text = f"left{markup.text}right"
    refers = " ".join(markup.refers)
    links = {text: list(markup.links)}
    # A mark leads to its note, and the number of the note back.
    marks = markup.source.count("[#") + len(markup.notes)
    links[text] += [text] * marks
    if refers:
        links["REFERS"] = [text] * len(markup.refers)
    links["DEFINITIONS"] = [text] if markup.back else []
    listed = template == "lists"
    return Case(
        f"{kind}-in-{holder}",
        f"BODY{PAGEBREAK}{make(f'left {markup.source} right')}{PAGEBREAK}"
        f"REFERS {refers} rest{PAGEBREAK}{DEFINITIONS}",
        ["BODY", *holder_flow(text, caption), "REFERS", "DEFINITIONS"],
        other="OTHERPAGE" if kind == "doc" else "",
        images={text: markup.images},
        notes=dict.fromkeys(markup.notes, text),
        links=links,
        urls=markup.urls,
        listed=[text] if listed else [],
        listed_images=markup.images if listed else 0,
        code=markup.code,
        template=template,
    )


# --------------------------------------------------------------------------
# Places
# --------------------------------------------------------------------------


def list_table(cells: list[list[str]], caption: str = "", options: str = "") -> str:
    """Return a ``list-table`` directive with a header row."""
    lines = [f".. list-table:: {caption}".rstrip(), "   :header-rows: 1", ""]
    for row in cells:
        for number, cell in enumerate(row):
            lead = "   * - " if number == 0 else "     - "
            lines.append((lead + indent(cell, " " * 7).strip()).rstrip())
    return "\n".join(lines)


def rows(count: int) -> list[list[str]]:
    """Return table rows of which two fit on a page."""
    return [[f"row{n} :typ:`box(height: 250pt)`", "x"] for n in range(1, count + 1)]


@dataclass
class Place:
    make: Callable[[str], str]
    #: Text in order, with ``None`` for the block.
    flow: list[str | None]
    #: Images that are not in the block.
    images: int = 0
    header: bool = False
    template: str = "typst"


def inside(directive: str) -> Callable[[str], str]:
    return lambda block: f".. {directive}\n\n{indent(f'{block}', '   ')}\n\n   after"


def item(lead: str, spaces: int) -> Callable[[str], str]:
    return lambda block: f"{lead}\n\n{indent(block, ' ' * spaces)}"


PLACES: dict[str, Place] = {
    "paragraph-level": Place(lambda block: f"open\n\n{block}\n\nclose", ["open", None]),
    "list-item": Place(
        lambda block: f"* open\n\n{indent(block, '  ')}\n\n  close\n* next",
        ["open", None, "close", "next"],
    ),
    "list-item-first": Place(
        lambda block: f"* {indent(block, '  ').strip()}\n\n  close\n* next",
        [None, "close", "next"],
    ),
    "nested-list-item": Place(
        lambda block: f"#. open\n\n   * deep\n\n{indent(block, '     ')}\n\n   close",
        ["open", "deep", None, "close"],
    ),
    "note": Place(inside("note::"), ["Note", None, "after"]),
    "titled-admonition": Place(
        inside("admonition:: Title *slant*"), ["Titleslant", None, "after"]
    ),
    "topic": Place(inside("topic:: Title"), ["Title", None, "after"]),
    "sidebar": Place(inside("sidebar:: Title"), ["Title", None, "after"]),
    "version-directive": Place(inside("versionadded:: 2"), [None, "after"]),
    "block-quote": Place(
        lambda block: f"open\n\n{indent(block, '   ')}\n\n   -- someone",
        ["open", None, "someone"],
    ),
    "definition-list": Place(
        lambda block: f"term\n{indent(block, '   ')}\n\nother\n   text",
        ["term", None, "other", "text"],
    ),
    "field-list": Place(
        lambda block: f":name: open\n\n{indent(block, '   ')}\n:other: text",
        ["name:open", None, "other:text"],
    ),
    "field-list-first": Place(
        lambda block: f":name:\n{indent(block, '   ')}\n:other: text",
        ["name:", None, "other:text"],
    ),
    "option-list": Place(
        lambda block: f"-a  open\n\n{indent(block, '    ')}\n-b  text",
        ["-a", "open", None, "-b", "text"],
    ),
    "function": Place(
        lambda block: (
            f".. py:function:: pyfn@@(arg)\n\n{indent(block, '   ')}\n\n   :param arg: text"
        ),
        ["pyfn@@(arg)", None, "text"],
    ),
    "single-param": Place(
        lambda block: (
            f".. py:function:: pyfn@@(z)\n\n   :param z: open\n\n{indent(block, '      ')}"
        ),
        ["pyfn@@(z)", "Parameters:z--open", None],
    ),
    "figure-legend": Place(
        lambda block: (
            f".. figure:: dot.png\n\n   figcaption\n\n   open\n\n{indent(block, '   ')}"
        ),
        ["open", None, "figcaption"],
        images=1,
    ),
    "table-cell": Place(
        lambda block: list_table([["head", "x"], [block, "neighbour"]]),
        ["head", None, "neighbour"],
    ),
    "header-cell": Place(
        lambda block: list_table([[block, "two"], *rows(4)]),
        [None, "two", "row1"],
        header=True,
    ),
    "header-cell-captioned": Place(
        lambda block: list_table([[block, "two"], *rows(4)], "Tabcaption"),
        [None, "two", "row1", "Tabcaption"],
        header=True,
        template="lists",
    ),
    "header-cell-in-list-item": Place(
        lambda block: (
            "* open\n\n"
            + indent(list_table([[block, "two"], *rows(4)]), "  ")
            + "\n\n  close"
        ),
        ["open", None, "two", "row1", "close"],
        header=True,
    ),
    "footnote-body": Place(
        lambda block: (
            f"cite [#deep]_ end\n\n.. [#deep] open\n\n{indent(block, '   ')}\n\n   close"
        ),
        ["cite1end", "1open", None, "close"],
    ),
    "footnote-of-term": Place(
        lambda block: (
            "term [#deep]_ end\n   meaning\n\n"
            f".. [#deep] open\n\n{indent(block, '   ')}\n\n   close"
        ),
        ["term1end", "meaning", "1open", None, "close"],
    ),
    "citation-body": Place(
        lambda block: f".. [Src@@] open\n\n{indent(block, '   ')}",
        ["[Src@@]", "open", None],
    ),
}


def place_case(place: str, holder: str) -> Case:
    """Put an image, a note, a target, strong text and more in a block at a place."""
    where = PLACES[place]
    make, caption, _ = HOLDERS[holder]
    number = 2 if place.startswith("footnote") else 1
    source = (
        "left |img| **bold@@** [#one]_ _`spot@@` ``lit.x`` :abbr:`AB (cd)` "
        ":ref:`go <aim@@>` right"
    )
    text = f"leftbold@@{number}spot@@lit.xAB(cd)goright"
    if place == "field-list-first" and not caption:
        # Text in front, or the field would hold the block in its first line.
        text = f"left{text[4:]}"
    block = holder_flow(text, caption)
    flow = ["BODY"]
    for words in where.flow:
        flow += block if words is None else [words]
    found = "row1" if where.header else text
    return Case(
        f"place-{place}-{holder}",
        f"BODY{PAGEBREAK}{where.make(make(source))}{PAGEBREAK}"
        f"REFERS `go <spot@@_>`__ :ref:`go <spot@@>` rest{PAGEBREAK}{DEFINITIONS}",
        [*flow, "REFERS", "DEFINITIONS"],
        images={found: 1 + where.images},
        notes={f"{number}notetext": found},
        links={"REFERS": [found] * 2},
        header=[text, "two"] if where.header else [],
        template=where.template,
    )


# --------------------------------------------------------------------------
# MyST
# --------------------------------------------------------------------------

MYST_BREAK = "\n\n```{raw} typst\npagebreak()\n```\n\n"

MYST_REFERS = ["[go](#mark@@)", "{ref}`go <mark@@>`"]

MYST_KINDS: dict[str, Markup] = {
    "image": Markup("![](dot.png)", images=1),
    "image-id": Markup("![](dot.png){#mark@@}", images=1, refers=MYST_REFERS),
    "span-id": Markup("[word *slant*]{#mark@@}", "wordslant", refers=MYST_REFERS),
    "literal-id": Markup("`word`{#mark@@}", "word", refers=MYST_REFERS),
    "strong": Markup("**bold**", "bold", code="strong({"),
    "link": Markup("[site](https://a.example/)", "site", urls=["https://a.example/"]),
    "footnote": Markup("[^one]", "1", notes=["1notetext"]),
}

MYST_HOLDERS: dict[str, tuple[Callable[[str], str], bool, str]] = {
    "parsed-literal": (
        lambda text: f"```{{parsed-literal}}\n{text}\nnext line\n```",
        False,
        "typst",
    ),
    "parsed-literal-python": (
        lambda text: (
            f"```{{parsed-literal}}\n:class: python\n\n{text}\nnext line\n```"
        ),
        False,
        "typst",
    ),
    "code-block": (
        lambda text: (
            f"```{{code-block}} python\n---\ncaption: '{text}'\n---\n{CODE}\n```"
        ),
        True,
        "typst",
    ),
    "code-block-listed": (
        lambda text: (
            f"```{{code-block}} python\n---\ncaption: '{text}'\n---\n{CODE}\n```"
        ),
        True,
        "lists",
    ),
}


def myst_case(kind: str, holder: str) -> Case:
    markup = MYST_KINDS[kind]
    make, caption, template = MYST_HOLDERS[holder]
    text = f"left{markup.text}right"
    listed = template == "lists"
    links = {text: [text] * (2 * len(markup.notes))}
    if markup.refers:
        links["REFERS"] = [text] * len(markup.refers)
    return Case(
        f"myst-{kind}-in-{holder}",
        f"BODY{MYST_BREAK}{make(f'left {markup.source} right')}{MYST_BREAK}"
        f"REFERS {' '.join(markup.refers)} rest\n\n[^one]: notetext",
        ["BODY", *holder_flow(text, caption), "REFERS"],
        images={text: markup.images},
        notes=dict.fromkeys(markup.notes, text),
        links=links,
        urls=markup.urls,
        listed=[text] if listed else [],
        listed_images=markup.images if listed else 0,
        code=markup.code,
        template=template,
        suffix=".md",
    )


# --------------------------------------------------------------------------
# Single documents
# --------------------------------------------------------------------------


def parsed(text: str, options: str = "") -> str:
    body = indent(text, "   ")
    return f".. parsed-literal::\n{indent(options, '   ')}\n\n{body}"


#: What the text of a PDF can hold for a private-use character, as a regex class.
PRIVATE_USE = "\0\ue0a0\U00100000-\U0010fffd"

#: Private-use characters: the first ones that hold a place in a line, and one of
#: an icon font.
PRIVATE = "\U00100000\U00100001\ue0a0"

#: Code with inline targets, which print their text without a style of its own.
LOOK = """\
import os
def f(_`first`, other):
    return _`other` + 1  # comment
    long = _`other other other other` + other + _`other other other other other other other other` + x
    pass

text = 'string'
last = _`x`"""

#: Code with ``«`` and ``»`` around the parts that get markup. The parts begin or end
#: in a token, or hold only one end of a string or a comment.
SNIPPETS = {
    "python": """\
«class» Foo(Bar):
    «\"\"\"» doc text
    more
    \"\"\"
    «# note» more words «é漢字»
    x = «"abc» d" + 1; y = f«"{x!r:>10} e\u0301»" + '«s»'
    «def» «f»(self, «*args», k: «int» = «0x1F») -> None:
        return «first(»value, "«\\n» z")  # long «comment that goes on, and on, and» \
on until the line «is too long for the page and wraps»
@«decorator».name
«async def g(): pass»
«print(x, "text"») + «z = y + 1»
«for x in "abc"»: «a = b  # rest»""",
    "html": """\
<«p» class="a">te«xt &amp;» <!«-- com» ment --></p>
<«script»>var «x» = 1; // c«om»</script>""",
    "bash": """\
$ «sudo» apt install "«$HOME»/x" && echo «'a» b' | grep -v «$(»ls)
cat <<«EOF»
text $X
EOF
echo «done»  «#» comment""",
    "json": """\
{«"key"»: [1, «2.5e3», true, "va«lue é»"],
 "o": {«"n"»: null}«}»""",
    # The place of the dash decides on its color. Only images can stand in front of a
    # space, so this one is not for the other kinds.
    "yaml": """\
list: true
« - x»: "s" # c
« - *ref»
key: «2.5»""",
    "c": """\
«/*» open
 comment «*/» int x = «42»;
#include «<stdio.h>»
«static» char *s = «"a» %d b\\n"; // «rest»""",
}


def wrapped(start: str, end: str) -> Callable[[str], str]:
    return lambda text: f"{start}{escaped(text)}{end}"


def escaped(text: str) -> str:
    """Return text without a meaning for docutils."""
    return re.sub(r"([\\*`|_<>])", r"\\\1", text)


COLORED_KINDS: dict[str, Callable[[str], str]] = {
    "strong": wrapped("**", "**"),
    "emphasis": wrapped("*", "*"),
    "literal": lambda text: f"``{text}``",
    "link": wrapped("`", " <https://a.example/>`__"),
    "superscript": wrapped(":sup:`", "`"),
    "target": wrapped("_`", "`"),
    # The code next to an image is not in the markup.
    "between-images": wrapped("|img|\\ ", "\\ |img|"),
    # These print something that is not code, which is ``ADDITION``. The explanation
    # begins at the first parenthesis, so code with one needs other markup.
    "abbreviation": lambda text: (
        f"**{escaped(text)}**" if "(" in text else f":abbr:`{escaped(text)} (§§)`"
    ),
    "strong-footnote": wrapped("**", "**\\ [#one]_"),
    "link-footnote": wrapped("`", " <https://a.example/>`__\\ [#one]_"),
    "strong-raw": wrapped("**", "**\\ :typ:`[§]`"),
    "footnote-strong": wrapped("[#one]_\\ **", "**"),
}

#: Note marks, explanations and raw content in the documents of ``COLORED_KINDS``.
ADDITION = re.compile(r"\(§§\)|§")

#: Color of external links in the default template, Typst's ``blue``.
LINK_COLOR = ("0", "0.45490196", "0.8509804")


def colored_case(language: str, kind: str, options: str = "") -> Case:
    """Put a block without markup and the same one with markup in a document."""
    parts = re.split("[«»]", SNIPPETS[language])
    marked = ""
    for number, part in enumerate(parts):
        if number % 2 == 0:
            marked += escaped(part)
            continue
        marked += rf"\ {COLORED_KINDS[kind](part)}"
        if parts[number + 1][:1] not in ("", "\n"):
            marked += "\\ "
    return Case(
        f"colors-{language}-{kind}{'-numbered' if options else ''}",
        '.. raw:: typst\n\n   set footnote(numbering: _ => "§")\n\n'
        f".. highlight:: {language}\n\nBODY\n\n{parsed(escaped(''.join(parts)), options)}"
        f"\n\nMIDDLE\n\n{parsed(marked, options)}\n\nCLOSE\n\n.. [#one] notetext",
        ["BODY", "MIDDLE", "CLOSE"],
        images={"BODY": 2 * (len(parts) // 2) if kind == "between-images" else 0},
        urls=["https://a.example/"] if kind.startswith("link") else [],
    )


OTHER_CASES = [
    Case(
        "neighbours",
        # Without a space between them, at both ends of a line and in the middle.
        "BODY\n\n"
        + parsed(
            "**bo**\\ *sl*\\ ``co``\\ [#one]_\\ |img|\\ :sub:`lo`\\ _`sp@@` mid "
            "*sl*\\ `li <https://a.example/>`_\\ **bo** end\n"
            "x\\ |img|\\ :abbr:`AB (cd)`\\ [Cit@@]_\\ **bo**\n"
            "**bo**\\ plain\\ *sl*"
        )
        + f"{PAGEBREAK}REFERS `go <sp@@_>`__{PAGEBREAK}{DEFINITIONS}",
        ["BODY", "boslco1losp@@midsllibo", "end", "xAB(cd)[Cit@@]bo", "boplainsl"],
        images={"BODY": 2},
        notes={"1notetext": "BODY"},
        links={"REFERS": ["BODY"]},
        urls=["https://a.example/"],
    ),
    Case(
        "only-an-image",
        f"BODY\n\n{parsed('|img|')}\n\nbetween\n\n.. code-block:: python\n"
        f"   :caption: |img|\n\n   {CODE}",
        ["BODY", "between", "code=1", "Listing1"],
        images={"BODY": 2},
    ),
    Case(
        "only-left-out-content",
        f"BODY\n\n{parsed('|html|')}\n\nbetween\n\n.. code-block:: python\n"
        f"   :caption: |html|\n\n   {CODE}",
        ["BODY", "between", "code=1"],
    ),
    Case(
        "special-characters",
        # The placeholders must not take a character of the author.
        "BODY\n\n"
        + parsed(
            f'{PRIVATE} \\\\ " # $ @ < > ` ~ [ ] {{ }} // é '
            f'**{PRIVATE} \\\\ " # $ @ < > ~ [ ] {{ }} // é** '
            f"``\\u{{100002}} #x``\n"
            ":typ:`[u:\\u{100003}]` *z*"
        )
        + "\n\n.. code-block:: python\n   :caption: "
        + f'{PRIVATE} \\\\ " # $ *{PRIVATE} \\\\ " # $*\n\n   {CODE}',
        ["BODY"]
        + ['\\"#$@<>`~[]{}//é\\"#$@<>~[]{}//é']
        + ["\\u{100002}#x", "u:z", "code=1"]
        + ['Listing1:\\"#$\\"#$'],
    ),
    Case(
        "markup-over-lines",
        "BODY\n\n"
        + parsed(
            "start **bold one\n"
            "    bold two\n\n"
            "  bold three** end\n"
            "_`spot@@\n"
            "   more` `site one\n"
            "   site two <https://a.example/>`_\n"
            ":abbr:`AB\n"
            "  CD (ex\n"
            "  plained)` ``lit\n"
            "  eral`` :math:`x +\n"
            "  7` :typ:`emph[raw\n"
            "  text]` last"
        )
        + f"{PAGEBREAK}REFERS `go <spot@@ more_>`__",
        ["BODY", "startboldoneboldtwoboldthreeendspot@@moresiteonesitetwo"]
        + ["ABCD(explained)literal\U0001d465+7rawtextlast", "REFERS"],
        links={"REFERS": ["BODY"]},
        urls=["https://a.example/"],
    ),
    Case(
        "note-in-block-and-caption",
        "BODY\n\n.. _before@@:\n\n.. code-block:: python\n   :name: name@@\n"
        f"   :caption: capt [#two]_ [#one]_ _`spot@@` end\n\n   {CODE}\n\n"
        + parsed("again [#one]_ and [#two]_ done")
        + f"{PAGEBREAK}REFERS :ref:`go <before@@>` :ref:`go <name@@>` "
        f"`go <spot@@_>`__\n\n.. [#one] notetext\n.. [#two] secondtext",
        ["BODY", "code=1", "Listing1:capt12spot@@end", "again2and1done"]
        + ["1secondtext", "2notetext", "REFERS"],
        notes={"2notetext": "BODY", "1secondtext": "BODY"},
        links={"REFERS": ["BODY"] * 3},
        listed=["capt12spot@@end"],
        template="lists",
    ),
    Case(
        "block-in-note-of-block",
        # Each block has placeholders of its own.
        "BODY\n\n"
        + parsed("*a1* [#one]_ *a2*")
        + "\n\n.. code-block:: python\n   :caption: *b1* [#two]_ *b2*\n\n"
        + f"   {CODE}\n\n"
        + ".. [#one] notetext\n\n"
        + indent(parsed("*c1* |img| *c2* [#two]_"), "   ")
        + "\n\n   .. code-block:: python\n      :caption: *d1* |img|\n\n      inner = 2"
        + "\n\n.. [#two] secondtext\n\n"
        + indent(parsed("*e1* |img| ``e2``"), "   "),
        ["BODY", "a11a2", "code=1", "Listing2:b12b2", "1notetext", "c1c22"]
        + ["inner=2", "Listing1:d1", "2secondtext", "e1e2"],
        images={"BODY": 3},
        notes={"1notetext": "BODY", "2secondtext": "BODY"},
    ),
    Case(
        "same-text",
        "BODY\n\n"
        + parsed("word x\n**word** x\nword x\n**word**\\ [#one]_ x")
        + "\n\n.. [#one] notetext\n\n"
        + indent(parsed("word x\nword x |img|"), "   "),
        ["BODY", "wordx" * 3 + "word1x", "1notetext", "wordx" * 2],
        images={"BODY": 1},
        notes={"1notetext": "BODY"},
    ),
    Case(
        "codly-settings",
        # A project can change these for all blocks. The numbers are not those of the
        # source then, and codly changes the lines before the markup is in them.
        "BODY\n\n.. raw:: typst\n\n"
        "   show: codly.set_(offset: 7, wrap-marker: [>], rainbow: (enabled: true),\n"
        "     highlights: ((line: 9, start: 1, end: 4),))\n"
        "   show raw.line: it => { it.body; [!] }\n\n"
        ".. highlight:: python\n\n"
        + parsed(
            f"def f(**a**): |img| # {'many words ' * 9}**{'many words ' * 9}bold**\n"
            "x = (**y**, |img| [#one]_)"
        )
        + "\n\n.. [#one] notetext",
        ["BODY", "deff(a)", "manywordsbold!", "x=(y,1)!"],
        images={"BODY": 2},
        notes={"1notetext": "BODY"},
    ),
    Case(
        "tabs-and-line-ends",
        # MyST keeps a tab, and Typst ends a line at some other characters.
        "BODY\n\n```{parsed-literal}\n:class: python\n\nif x:\n\ty\tz **bold**\t*x* |\n"
        "a&#x2028;b *c&#x2028;d* ![](dot.png)\n```",
        ["BODY", "ifx:", "yzboldx|", "a", "bc", "d"],
        images={"BODY": 1},
        code="(2, (6, 10, (typsphinx-slice, typsphinx-beside) => {\nstrong(",
        suffix=".md",
    ),
    Case(
        "downloads",
        f"BODY :download:`dot.png` end\n\n{parsed('see :download:`the *file <dot.png>`')}",
        ["BODYdot.pngend", "seethe*file"],
    ),
    *(
        Case(
            name,
            f"BODY\n\n{parsed(text, ':class: options')}\n\n"
            # A target can exist only once.
            + parsed(re.sub(r"first|other|\bx\b(?!:)", lambda m: f"v{m[0]}", text)),
            ["BODY", "12last", "last"],
        )
        for name, text in {
            "look-without-markup": LOOK.replace("_`", "").replace("`", ""),
            "look-with-markup": LOOK,
        }.items()
    ),
    Case(
        "tall-image",
        f"BODY\n\n{parsed('above\nleft |tall| right\nbelow')}",
        ["BODY", "above", "leftright", "below"],
        images={"BODY": 1},
    ),
    Case(
        "linked-image-in-bold-text-over-lines",
        "BODY\n\n```{parsed-literal}\n"
        "left **[![](dot.png)](https://a.example/) one\n  two [^one] [*x*]{#mark@@}** right"
        f"\n```{MYST_BREAK}REFERS [go](#mark@@)\n\n[^one]: notetext",
        ["BODY", "leftonetwo1xright", "1notetext", "REFERS"],
        images={"BODY": 1},
        notes={"1notetext": "BODY"},
        links={"REFERS": ["BODY"]},
        urls=["https://a.example/"],
        suffix=".md",
    ),
    Case(
        "options",
        "BODY\n\n"
        + parsed("def f():  # **bold**\n    |img| return 1\nlast", ":class: options"),
        ["BODY", "5deff():#bold", "6return1", "7last"],
        images={"BODY": 1},
    ),
    *(
        Case(
            f"note-at-page-end-{height}",
            f"BODY\n\n:typ:`box(height: {height}pt)`\n\n"
            + parsed("line [#one]_ |img|\nmore [#two]_ and\n**bold** [#one]_ end")
            + "\n\nbehind\n\n.. [#one] notetext\n.. [#two] secondtext",
            ["BODY", "line1", "more2and", "bold1end"],
        )
        for height in range(480, 640, 15)
    ),
]

CASES = {
    case.name: case.numbered(number)
    for number, case in enumerate(
        [
            *(kind_case(kind, holder) for kind in KINDS for holder in HOLDERS),
            *(
                place_case(place, holder)
                for place in PLACES
                for holder in ("parsed-literal", "parsed-literal-python", "code-block")
            ),
            *(
                myst_case(kind, holder)
                for kind in MYST_KINDS
                for holder in MYST_HOLDERS
            ),
            *(
                colored_case(language, kind)
                for language in SNIPPETS
                if language != "yaml"
                for kind in COLORED_KINDS
            ),
            colored_case("yaml", "between-images"),
            colored_case("python", "strong", ":class: options"),
            colored_case("python", "between-images", ":class: options"),
            *OTHER_CASES,
        ]
    )
}


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------


def write_case(folder: Path, case: Case) -> None:
    """Write the document of a case, and the second one if it has one."""
    markdown = case.suffix == ".md"
    text = (
        f"# Page\n\n{case.source}\n" if markdown else f"Page\n====\n\n{case.source}\n"
    )
    if case.other:
        text += f"{PAGEBREAK}.. toctree::\n\n   {case.name}-other\n"
        other = f"Other\n=====\n\n{case.other}\n"
        (folder / f"{case.name}-other.rst").write_text(other, encoding="utf-8")
    (folder / f"{case.name}{case.suffix}").write_text(text, encoding="utf-8")


@pytest.fixture(scope="module")
def builds(tmp_path_factory) -> dict[str, tuple[Path, str]]:
    """Build all documents; map each name to its PDF path and the output of its build."""
    root = tmp_path_factory.mktemp("literal_markup")
    names = [name for name, case in CASES.items() if HAS_MYST or case.suffix == ".rst"]
    running = []
    for number in range(PROJECTS):
        share = names[number::PROJECTS]
        source = root / f"source{number}"
        (source / "_lists").mkdir(parents=True)
        (source / "_lists" / "lists.typ").write_text(LISTS_TEMPLATE, encoding="utf-8")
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
        (source / "sample.py").write_text(f"{CODE}\n", encoding="utf-8")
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


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------


def squeeze(text: str) -> str:
    """Drop white space, and the zero-width spaces that let code wrap in a cell.

    Private-use characters are dropped too: without a font for them the text of
    the PDF has a null character instead.
    """
    return re.sub(f"[\\s\u200b{PRIVATE_USE}]", "", text)


def count_images(content, resources) -> int:
    """Return how many images a content stream draws, also inside of its forms."""
    count = 0
    for operands, operator in content.operations:
        if operator != b"Do":
            continue
        drawn = resources["/XObject"][operands[0]]
        if drawn["/Subtype"] == "/Image":
            count += 1
        else:
            stream = pypdf.generic.ContentStream(drawn, None)
            count += count_images(stream, drawn.get("/Resources") or resources)
    return count


def page_images(page: pypdf.PageObject) -> int:
    return count_images(page.get_contents(), page["/Resources"])


def page_links(
    reader: pypdf.PdfReader, page: pypdf.PageObject
) -> tuple[list[int], list[str]]:
    """Return the page indexes and the addresses that the links of a page lead to."""
    numbers = {p.indirect_reference.idnum: i for i, p in enumerate(reader.pages)}
    targets, urls = [], []
    for annotation in (a.get_object() for a in page.get("/Annots") or []):
        if annotation.get("/Subtype") != "/Link":
            continue
        action = annotation.get("/A", {}).get_object() if "/A" in annotation else {}
        if action.get("/S") == "/URI":
            urls.append(action["/URI"])
            continue
        place = annotation.get("/Dest") or action.get("/D")
        if isinstance(place, (str, bytes)):
            idnum = reader.named_destinations[place].raw_get("/Page").idnum
        else:
            idnum = place.get_object()[0].idnum
        targets.append(numbers[idnum])
    return targets, urls


def page_with(name: str, pages: list[str], words: str) -> int:
    """Return the index of the first page behind the front pages with a text."""
    first = next(i for i, text in enumerate(pages) if "BODY" in text)
    for index in range(first, len(pages)):
        if words in pages[index]:
            return index
    raise AssertionError(f"{name}: {words!r} is on no page\n{pages}")


def warnings_of(name: str, output: str) -> list[str]:
    """Return the warnings that name the document of a case."""
    return [
        line
        for line in output.splitlines()
        if re.search(rf"[\\/]{name}(-other)?(\.rst|\.md|-out\.typ)", line)
        and re.search("WARNING|ERROR", line)
    ]


def content(builds, name: str) -> str:
    """Return the Typst code of the document of a case."""
    folder = builds[name][0].parent
    return (folder / f"{name}.typ").read_text(encoding="utf-8")


@pytest.mark.parametrize("name", CASES)
def test_markup_is_in_the_pdf(builds, name):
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
    text = "".join(pages[body:])
    position = 0
    for words in case.flow:
        found = text.find(words, position)
        assert found >= 0, f"{name}: {words!r} is missing or out of order\n{pages}"
        position = found + len(words)
    for code in ("metadata", r"text\(", r"emph\[", "markup", "typsphinx", r"\|\w+\|"):
        assert not re.search(code, text), f"{name}: {code!r} printed\n{pages}"

    assert case.code in content(builds, name), f"{name}: no {case.code!r}"

    for words, expected in case.images.items():
        images = page_images(reader.pages[page_with(name, pages, words)])
        assert images == expected, f"{name}: {images} images at {words!r}\n{pages}"

    for note, words in case.notes.items():
        counts = [page.count(note.lstrip("0123456789")) for page in pages]
        assert sum(counts) == 1, f"{name}: note {note!r} on pages {counts}\n{pages}"
        assert note in text, f"{name}: number of note {note!r}\n{pages}"
        assert counts[page_with(name, pages, words)] == 1, f"{name}: {counts}\n{pages}"

    front = "".join(pages[:body])
    for words in case.listed:
        assert words in front, f"{name}: {words!r} not listed\n{pages}"
    if not case.header:
        # A figure in a repeated header is listed once for each page (#243).
        images = sum(page_images(page) for page in reader.pages[:body])
        assert images == case.listed_images, f"{name}: {images} images are listed"

    if case.header:
        table_pages = [i for i, page in enumerate(pages) if re.search(r"row\d", page)]
        assert len(table_pages) > 1, f"{name}: the table is on one page\n{pages}"
        for index in table_pages:
            for words in case.header:
                assert words in pages[index], f"{name}: header lacks {words!r}\n{pages}"
            assert page_images(reader.pages[index]) == 1, f"{name}: page {index}"

    urls = []
    for page in reader.pages[body:]:
        urls += page_links(reader, page)[1]
    assert sorted(set(urls)) == sorted(case.urls), f"{name}: {urls}"
    for words, targets in case.links.items():
        page = page_with(name, pages, words)
        found, _ = page_links(reader, reader.pages[page])
        expected = [page_with(name, pages, target) for target in targets]
        if name.endswith("python"):
            # A link has one area for each color.
            found, expected = sorted(set(found)), sorted(set(expected))
        assert sorted(found) == sorted(expected), f"{name}: links at {words!r}\n{pages}"


@pytest.mark.parametrize("name", [n for n in CASES if n.startswith("note-at-page-end")])
def test_note_at_the_end_of_a_page_is_printed_once(builds, name):
    text = squeeze(
        "".join(p.extract_text() for p in pypdf.PdfReader(builds[name][0]).pages)
    )
    for words in ("notetext", "secondtext"):
        assert text.count(words) == 1, text


def test_emitted_code_of_a_block_with_options(builds):
    code = content(builds, "options")
    assert """
typsphinx-code(raw("def f():  # bold\\n     return 1\\nlast", block: true, \
lang: "python"), (
(1, (12, 16, (typsphinx-slice, typsphinx-beside) => {
strong({typsphinx-slice(0, 4)})
}),),
(2, (4, 4, (typsphinx-slice, typsphinx-beside) => {
box(image("dot.png", alt: "img"))
}),),
), offset: 4, highlighted: (6,))
""" in code, code


def test_only_files_with_markup_in_code_have_the_function(builds):
    definition = "let typsphinx-code("
    assert content(builds, "options").count(definition) == 1
    assert content(builds, "neighbours").count(definition) == 1
    for name in ("look-without-markup", "strong-in-code-block"):
        assert "typsphinx-code" not in content(builds, name)


def test_emitted_code_of_markup_over_lines(builds):
    """One element for each line, the label only once, and the indentation outside."""
    code = content(builds, "markup-over-lines")
    piece = "(typsphinx-slice, typsphinx-beside) => {\n"
    for entry in (
        f"(1, (6, 14, {piece}strong({{typsphinx-slice(0, 8)}})\n}}),),",
        f"(2, (4, 12, {piece}strong({{typsphinx-slice(0, 8)}})\n}}),),",
        f"(4, (2, 12, {piece}strong({{typsphinx-slice(0, 10)}})\n}}),),",
    ):
        assert f"\n{entry}\n" in code, code
    assert re.search(
        rf"\n\(5, \(0, 6, {re.escape(piece)}\[#metadata\(none\)<[\w:.-]+>\]\n"
        r"typsphinx-slice\(0, 6\)\n\}\),\),\n"
        rf"\(6, \(3, 7, {re.escape(piece)}typsphinx-slice\(0, 4\)\n",
        code,
    ), code
    assert re.search(
        r'raw\("start bold one\\n    bold two\\n\\n  bold three end\\n'
        r"spot[A-Z]{2}\\n   more site one\\n   site two\\nAB\\n  CD lit\\n  eral ",
        code,
    ), code


def test_left_out_content_leaves_an_empty_block(builds):
    code = content(builds, "only-left-out-content")
    empty = (
        'codly.new(raw("", block: true), number-enabled: false, skip-last-empty: false)'
    )
    assert f"\n{empty}\n" in code and "typsphinx-code" not in code, code


def png_bytes(data: bytes) -> bytes:
    """Return the colour values of a PNG file with eight bits for each."""
    width, height, _, kind = struct.unpack(">IIBB", data[16:26])
    step = {0: 1, 2: 3, 4: 2, 6: 4}[kind]
    packed = b""
    position = 8
    while position < len(data):
        (length,) = struct.unpack(">I", data[position : position + 4])
        if data[position + 4 : position + 8] == b"IDAT":
            packed += data[position + 8 : position + 8 + length]
        position += length + 12
    stream = zlib.decompress(packed)
    size = width * step
    above = bytearray(size)
    result = bytearray()
    for start in range(0, height * (size + 1), size + 1):
        method = stream[start]
        row = bytearray(stream[start + 1 : start + 1 + size])
        for i in range(size):
            a = row[i - step] if i >= step else 0
            b = above[i]
            c = above[i - step] if i >= step else 0
            if method == 4:
                p = a + b - c
                near = min((abs(p - a), 0, a), (abs(p - b), 1, b), (abs(p - c), 2, c))
                add = near[2]
            else:
                add = (0, a, b, (a + b) // 2)[method]
            row[i] = (row[i] + add) & 255
        result += row
        above = row
    return bytes(result)


def test_block_with_markup_looks_like_one_without(builds, tmp_path):
    """Pages with and without inline targets are equal: numbers, stripes, highlighted
    lines, badge, colours and wrapped lines."""
    pages = []
    for name in ("look-without-markup", "look-with-markup"):
        folder = builds[name][0].parent
        output = str(tmp_path / f"{name}-{{p}}.png")
        source = str(folder / f"{name}-out.typ")
        typst.compile(source, output=output, root=str(folder), ppi=48)
        pages.append(png_bytes((tmp_path / f"{name}-3.png").read_bytes()))
    assert content(builds, "look-with-markup").count("typsphinx-code(raw(") == 2
    assert len(set(pages[0])) > 50, "the page is empty"
    # The position of a letter can differ by a rounding error.
    differences = [abs(a - b) for a, b in zip(*pages, strict=True)]
    assert max(differences) <= 8


def font_characters(font: pypdf.generic.DictionaryObject) -> dict[int, str]:
    """Return the text of each glyph of a font."""
    table = font["/ToUnicode"].get_data().decode("latin-1")
    code = r"<([0-9A-Fa-f]+)>\s*"

    def text(digits: str) -> str:
        return bytes.fromhex(digits).decode("utf-16-be", "replace")

    result = {}
    for block in re.findall("beginbfchar(.*?)endbfchar", table, re.S):
        for glyph, digits in re.findall(code * 2, block):
            result[int(glyph, 16)] = text(digits)
    for block in re.findall("beginbfrange(.*?)endbfrange", table, re.S):
        for first, last, digits in re.findall(code * 3, block):
            for step in range(int(last, 16) - int(first, 16) + 1):
                result[int(first, 16) + step] = chr(ord(text(digits)) + step)
    return result


def styled_text(page: pypdf.PageObject) -> list[tuple[str, tuple[str, ...], bool]]:
    """Return the characters of a page, each with its color and whether it is bold."""
    fonts = {
        name: (font_characters(font.get_object()), "Bold" in font["/BaseFont"])
        for name, font in page["/Resources"]["/Font"].items()
    }
    result = []
    characters, bold, color, saved = {}, False, (), []
    for operands, operator in page.get_contents().operations:
        if operator in (b"scn", b"sc", b"rg", b"g", b"k"):
            color = tuple(str(operand) for operand in operands)
        elif operator == b"q":
            saved.append(color)
        elif operator == b"Q":
            color = saved.pop()
        elif operator == b"Tf":
            characters, bold = fonts[operands[0]]
        elif operator in (b"Tj", b"TJ"):
            for item in operands[0] if operator == b"TJ" else operands:
                if not isinstance(item, (str, bytes)):
                    continue
                data = item if isinstance(item, bytes) else item.original_bytes
                for place in range(0, len(data), 2):
                    glyph = int.from_bytes(data[place : place + 2], "big")
                    # A system can lack a font for some characters.
                    for character in characters.get(glyph, "?"):
                        if not character.isspace():
                            result.append((character, color, bold))
    return result


@pytest.mark.parametrize("name", [n for n in CASES if n.startswith("colors-")])
def test_markup_changes_no_color(builds, name):
    """Neither the markup nor the code around it.

    An exception is a link: the default template makes external links blue. That shows
    in code without a highlighting color, and the other code keeps its color.
    """
    pages = pypdf.PdfReader(builds[name][0]).pages
    characters = [entry[:2] for page in pages for entry in styled_text(page)]
    text = "".join(character for character, _ in characters)
    start, middle, end = (text.index(w) for w in ("BODY", "MIDDLE", "CLOSE"))
    plain = characters[start + len("BODY") : middle]
    kind = name.split("-", 2)[2].removesuffix("-numbered")
    is_link = kind.startswith("link")
    marked = []
    position = middle + len("MIDDLE")
    additions = list(ADDITION.finditer(text, position, end))
    for addition in additions:
        first, last = addition.span()
        marked += characters[position:first]
        position = last
        beside = {characters[first - 1][1], characters[last][1]}
        if kind == "footnote-strong" or is_link:
            # The code in front can be a space, which has no color, or a blue link.
            beside.add(("0",))
        for character, color in characters[first:last]:
            assert color in beside, f"{name}: {character!r} at {first}\n{text}"
    marked += characters[position:end]
    has_additions = "§" in COLORED_KINDS[kind]("") or "[#one]" in COLORED_KINDS[kind](
        ""
    )
    assert bool(additions) == has_additions, f"{name}: {text}"
    assert len({color for _, color in plain}) >= 4, f"{name}: no colors"
    different = [
        (place, one, other)
        for place, (one, other) in enumerate(zip(plain, marked, strict=False))
        if one != other
        and not (is_link and one == (other[0], ("0",)) and other[1] == LINK_COLOR)
    ]
    assert not different and len(plain) == len(marked), f"{name}: {different}\n{text}"
    assert content(builds, name).count("typsphinx-code(raw(") == 1


def test_lines_with_the_same_text_keep_their_own_markup(builds):
    code = content(builds, "same-text")
    assert code.count("strong({typsphinx-slice") == 2
    text = "".join(
        character.upper() if bold else character.lower()
        for page in pypdf.PdfReader(builds["same-text"][0]).pages[2:]
        for character, _, bold in styled_text(page)
    )
    assert "bodywordxWORDxwordxWORD1x1notetextwordxwordx" in text, text


def test_neighbours_have_no_space_between_them(builds):
    pdf, _ = builds["neighbours"]
    text = "".join(page.extract_text() for page in pypdf.PdfReader(pdf).pages)
    assert re.search(r"\nboslco1\s*losp[A-Z]{2} mid sllibo end\n", text)
    assert "\nboplainsl\n" in text, text


@pytest.mark.skipif(not HAS_MYST, reason="needs myst-parser")
def test_no_space_in_front_of_an_image_with_an_id(builds):
    """Typst would print a space between the anchor and its label."""
    code = content(builds, "myst-image-id-in-parsed-literal")
    assert re.search(r"\{\n\[#metadata\(none\)<[\w:.-]+>\]\n+box\(image", code), code


def test_tall_image_covers_no_other_line(builds):
    pdf, _ = builds["tall-image"]
    page = pypdf.PdfReader(pdf).pages[2]
    lines = {}
    images = []

    def text_place(text, cm, tm, font, size):
        if text.strip():
            lines[text.strip()] = pypdf.mult(tm, cm)[5]

    def image_place(operator, operands, cm, tm):
        if operator == b"Do":
            images.append((cm[5], cm[5] + cm[3]))

    page.extract_text(visitor_text=text_place, visitor_operand_before=image_place)
    (bounds,) = images
    bottom, top = sorted(bounds)
    # 200 pixels are 150 points. The text of a line is about 7 points high.
    assert top - bottom == pytest.approx(150, abs=1)
    assert lines["above"] > top and lines["below"] + 7 < bottom, (lines, bounds)


SMALL_CONF = """\
from docutils import nodes

project = "gate"
extensions = ["typsphinx"]
typst_documents = [("index", "out", "gate", "gate")]


def without_url(name, rawtext, text, lineno, inliner, options=None, content=None):
    return [nodes.reference(rawtext, text)], []


def setup(app):
    app.add_role("nourl", without_url)
"""


def run_sphinx(source: Path, builder: str, *options: str) -> str:
    """Run a build that shares the document trees with the other builders."""
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-b", builder, "-d", source.parent / "trees"]
        + [*options, source, source.parent / builder],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        env={**os.environ, "PYTHONIOENCODING": "utf-8", "NO_COLOR": "1"},
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stderr


def small_project(tmp_path: Path, text: str) -> Path:
    source = tmp_path / "source"
    source.mkdir()
    (source / "conf.py").write_text(SMALL_CONF, encoding="utf-8")
    (source / "dot.png").write_bytes(png(8, 8))
    (source / "index.rst").write_text(f"Page\n====\n\n{text}\n", encoding="utf-8")
    return source


def test_only_downloads_go_without_a_warning(tmp_path):
    text = "See :nourl:`first` and :download:`dot.png`.\n\n" + parsed(
        ":nourl:`second` :download:`dot.png`"
    )
    output = run_sphinx(small_project(tmp_path, text), "typst")
    warnings = re.findall(r"Reference node has empty URL.*source: (\S+)", output)
    assert warnings == ["first", "second"], output


def test_other_builders_see_the_same_document_tree(tmp_path):
    source = small_project(
        tmp_path,
        parsed("start **bold one\n  bold two** _`spot\n  more` :abbr:`A\n  B (x)` end")
        + "\n\n`go <spot more_>`__",
    )
    run_sphinx(source, "typst", "-W")
    first = (tmp_path / "typst" / "index.typ").read_text(encoding="utf-8")
    run_sphinx(source, "html", "-W")
    html = (tmp_path / "html" / "index.html").read_text(encoding="utf-8")
    assert "<strong>bold one\n  bold two</strong>" in html, html
    assert html.count('id="spot-more"') == 1, html
    run_sphinx(source, "typst", "-W", "-a")
    assert (tmp_path / "typst" / "index.typ").read_text(encoding="utf-8") == first


def test_private_use_characters_are_kept(builds):
    """Only the one that keeps a line without code from being empty is not printed."""
    pdf, _ = builds["special-characters"]
    code = content(builds, "special-characters")
    assert f'raw("{PRIVATE} ' in code, code
    assert "(2, (0, 0, (" in code, code
    alone = content(builds, "only-an-image")
    assert 'raw("\U00100001"' in alone, alone
    assert "(1, (0, 4, (..) => none), (4, 4, (" in alone, alone
    text = "".join(page.extract_text() for page in pypdf.PdfReader(pdf).pages)
    # Three in each of four places, and one in the raw Typst code.
    assert len(re.findall(f"[{PRIVATE_USE}]", text)) == 13, text


def test_builds_print_no_warning(builds):
    """Also catch warnings that do not name a document."""
    warnings = [
        line
        for output in {output for _, output in builds.values()}
        for line in output.splitlines()
        if re.search("WARNING|ERROR", line)
    ]
    assert not warnings
