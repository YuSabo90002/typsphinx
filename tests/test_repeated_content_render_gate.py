"""
Render gate for labels and notes in content that Typst lays out more than once.

Typst repeats a heading on the contents page, the header of a long table on each
page, and a caption in a list of figures. A label in such content used to abort the
build as soon as something referred to it, and a note was printed repeatedly. The
gate builds the product of its lists:

* ``MARKUPS`` x ``BODIES``, and ``BLOCKS`` x ``TABLES``, each with and without
  references from the same and from another document
* ``NOTE_CONTENTS`` x ``CITING_PLACES``
* ``MYST_MARKUPS`` x ``MYST_BODIES``

Every combination is a document of its own, so that a failure names it. The checks
read the PDF: the text in order, how often a note is printed and on which page, the
numbers of the marks, and the page that each link leads to.
"""

import base64
import importlib.util
import os
import re
import subprocess
import sys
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
extensions = ["typsphinx", "sphinx.ext.graphviz"] + {extensions!r}
myst_enable_extensions = ["attrs_inline", "colon_fence"]
numfig = True
smartquotes = False
rst_prolog = '''
.. role:: typ(raw)
   :format: typst
'''
suppress_warnings = ["ref.citation"]
typst_documents = {documents!r}
typst_document_templates = {{"lists": {{"template": "_lists/lists.typ"}}}}


def picture(name, rawtext, text, lineno, inliner, options=None, content=None):
    # reStructuredText has no inline markup for an image with an id.
    node = nodes.image(uri="dot.png", alt="dot", names=[text.lower()])
    inliner.document.note_explicit_target(node)
    return [node], []


def setup(app):
    app.add_role("picture", picture)
"""

#: A user template with lists of figures, tables and code blocks. It lets a table with a caption
#: continue on the next page, which the bundled template does not.
LISTS_TEMPLATE = """\
#let project(title: "", authors: (), date: none, body, ..rest) = {
  set heading(numbering: "1.1")
  show figure.where(kind: table): set block(breakable: true)
  title
  pagebreak()
  outline()
  outline(target: figure.where(kind: image), title: "Figures")
  outline(target: figure.where(kind: table), title: "Tables")
  outline(target: figure.where(kind: raw), title: "Code")
  pagebreak()
  body
}
"""

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6"
    "kgAAAABJRU5ErkJggg=="
)

PAGEBREAK = "\n\n.. raw:: typst\n\n   pagebreak()\n\n"


@dataclass
class Case:
    """One document, and what its PDF has to hold. White space does not count.

    ``@@`` stands for two letters of the document, for names that a Sphinx project
    may define only once.
    """

    name: str
    source: str
    #: A second document, included at the end of the first.
    other: str = ""
    #: Text behind the contents page, in order.
    flow: list[str] = field(default_factory=list)
    #: Text of a note -> text on the page that has to show the note.
    notes: dict[str, str] = field(default_factory=dict)
    #: Text in front of the contents page, or in a list of figures.
    listed: list[str] = field(default_factory=list)
    #: Text that each page of the long table shows.
    header: list[str] = field(default_factory=list)
    #: Text on a page -> for each link there, text on the page that it leads to.
    links: dict[str, list[str]] = field(default_factory=dict)
    template: str = "typst"
    suffix: str = ".rst"

    def numbered(self, number: int) -> "Case":
        """Fill in the ``@@``."""
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        unique = letters[number // 26] + letters[number % 26]

        def fill(value):
            if isinstance(value, dict):
                return {fill(key): fill(item) for key, item in value.items()}
            if isinstance(value, list):
                return [fill(item) for item in value]
            return value.replace("@@", unique)

        names = ("source", "other", "flow", "notes", "listed", "header", "links")
        return replace(self, **{name: fill(getattr(self, name)) for name in names})


# --------------------------------------------------------------------------
# Content that Typst repeats
# --------------------------------------------------------------------------


def rows(count: int) -> list[list[str]]:
    """Return table rows of which two fit on a page."""
    return [[f"row{n} :typ:`box(height: 250pt)`", "x"] for n in range(1, count + 1)]


def list_table(cells: list[list[str]], caption: str = "", options: str = "") -> str:
    """Return a ``list-table`` directive with a header row."""
    lines = [f".. list-table:: {caption}".rstrip(), "   :header-rows: 1"]
    lines += [f"   {options}"] if options else []
    lines.append("")
    for row in cells:
        for number, cell in enumerate(row):
            lead = "   * - " if number == 0 else "     - "
            lines.append((lead + indent(cell, " " * 7).strip()).rstrip())
    return "\n".join(lines)


def grid_table(cells: list[list[str]], caption: str = "") -> str:
    """Return a grid table with a header row, in a ``table`` directive."""
    split = [[[*cell.split("\n"), ""] for cell in row] for row in cells]
    widths = [
        max(len(line) for row in split for line in row[column]) + 1
        for column in range(len(split[0]))
    ]
    lines = ["+" + "+".join("-" * (width + 1) for width in widths) + "+"]
    for number, row in enumerate(split):
        for y in range(max(map(len, row))):
            parts = [
                " " + (cell[y] if y < len(cell) else "").ljust(width)
                for cell, width in zip(row, widths, strict=True)
            ]
            lines.append("|" + "|".join(parts) + "|")
        rule = "-" if number else "="
        lines.append("+" + "+".join(rule * (width + 1) for width in widths) + "+")
    return f".. table:: {caption}".rstrip() + "\n\n" + indent("\n".join(lines), "   ")


def heading(text: str, line: str = "-") -> str:
    return f"{text}\n{line * (len(text) + 2)}"


TABLES: dict[str, Callable[[str], str]] = {
    "list-table": lambda cell: list_table([[cell, "two"], *rows(4)]),
    "list-table-caption": lambda cell: list_table([[cell, "two"], *rows(4)], "Capt"),
    "grid": lambda cell: grid_table([[cell, "two"], *rows(4)]),
    "grid-caption": lambda cell: grid_table([[cell, "two"], *rows(4)], "Capt"),
}

CAPTIONS: dict[str, Callable[[str], str]] = {
    "figure-caption": lambda text: f".. figure:: dot.png\n\n   {text}",
    "figure-caption-legend": lambda text: (
        f".. figure:: dot.png\n   :figwidth: 80%\n\n   {text}\n\n   legend\n\n   more"
    ),
    "diagram-caption": lambda text: (
        f".. graphviz::\n   :caption: {text}\n\n   digraph {{ a -> b }}"
    ),
    "code-caption": lambda text: (
        f".. code-block:: python\n   :caption: {text}\n\n   code = 1"
    ),
    "table-caption": lambda text: list_table([["head", "two"], ["one", "x"]], text),
    "table-caption-width": lambda text: list_table(
        [["head", "two"], ["one", "x"]], text, ":width: 60%"
    ),
}

#: Place -> source around the text of a line.
BODIES: dict[str, Callable[[str], str]] = {
    "paragraph": lambda text: text,
    "heading": lambda text: heading(text) + "\n\nunder",
    **TABLES,
    **CAPTIONS,
    "legend": lambda text: f".. figure:: dot.png\n\n   caption\n\n   {text}\n\n   more",
}


@dataclass
class Markup:
    """Something with a label, and references to it."""

    source: str
    #: Its text in order. The first one is also what a link to it has to find.
    text: list[str]
    #: References from the same document, and from another one.
    same: list[str]
    other: list[str]
    #: Definitions at the end of the document.
    definitions: str = ""
    notes: list[str] = field(default_factory=list)
    #: Where the references lead to, if not to ``text``.
    target: str = ""
    #: Whether the definition links back to the place of the markup.
    back: bool = False


MARKUPS: dict[str, Markup] = {
    "target": Markup(
        "left _`spot@@` right",
        ["leftspot@@right"],
        ["`go <spot@@_>`__", ":ref:`go <spot@@>`"],
        [":ref:`go <spot@@>`"],
    ),
    "image": Markup(
        "left@@ :picture:`pic@@` right",
        ["left@@right"],
        ["`go <pic@@_>`__", ":ref:`go <pic@@>`"],
        [":ref:`go <pic@@>`"],
    ),
    "citation": Markup(
        "left [Cit@@]_ right",
        ["left[Cit@@]right"],
        ["[Cit@@]_"],
        ["[Cit@@]_"],
        ".. [Cit@@] source@@",
        target="source@@",
        back=True,
    ),
    # The first note of the document is in front of it, another one behind it.
    "footnote": Markup(
        "left [#one]_ right",
        ["left2right"],
        ["[#one]_"],
        [],
        ".. [#one] notetext",
        ["2notetext"],
        target="notetext",
    ),
    "all": Markup(
        "left _`spot@@`\\ [#one]_\\ [Cit@@]_ [#two]_ right",
        ["leftspot@@2[Cit@@]3right"],
        ["`go <spot@@_>`__"],
        [":ref:`go <spot@@>`"],
        ".. [#one] notetext\n.. [#two] secondtext\n.. [Cit@@] source@@",
        ["2notetext", "3secondtext"],
        back=True,
    ),
}


def labelled_case(
    name: str,
    body: Callable[[str], str],
    markup: Markup,
    refers: bool,
    template: str = "typst",
    **expected,
) -> Case:
    """Put markup in a body on a page of its own, and references on others."""
    target = markup.target or markup.text[0]
    number = 2 + len(markup.notes)
    source = f"BODY start [#pre]_ end{PAGEBREAK}{body(markup.source)}{PAGEBREAK}"
    flow = ["BODYstart1end", *expected.pop("flow", markup.text)]
    links = {}
    if refers:
        source += f"SAMEREFS {' '.join(markup.same)} rest"
        links["SAMEREFS"] = [target] * len(markup.same)
        flow.append("SAMEREFS")
    source += (
        f"{PAGEBREAK}DEFINITIONS [#post]_ end\n\n.. [#pre] prenote\n"
        f".. [#post] postnote\n{markup.definitions}"
    )
    flow.append(f"DEFINITIONS{number}end")
    if markup.back:
        back = [markup.text[0]]
        if refers and "[Cit@@]_" in markup.same:
            back.append("SAMEREFS")
        # The number of the note itself leads back to its mark.
        links["DEFINITIONS"] = ["postnote", *back, "DEFINITIONS"]
    notes = dict.fromkeys(markup.notes, markup.text[0])
    notes |= {"1prenote": "BODYstart", f"{number}postnote": "DEFINITIONS"}
    other = ""
    if refers and markup.other:
        other = f"OTHERREFS {' '.join(markup.other)} rest"
        links["OTHERREFS"] = [target] * len(markup.other)
        flow.append("OTHERREFS")
    return Case(
        name + ("-referred" if refers else ""),
        source,
        other,
        flow,
        notes,
        links=links,
        template=template,
        **expected,
    )


def markup_cases() -> list[Case]:
    cases = []
    for place, body in BODIES.items():
        for name, markup in MARKUPS.items():
            for refers in (False, True):
                if refers and name == "all" and place in TABLES:
                    continue
                expected: dict = {}
                if place == "heading":
                    expected["listed"] = markup.text
                if place in TABLES:
                    expected["header"] = [*markup.text, "two"]
                templates = ["typst"]
                if place in CAPTIONS:
                    templates.append("lists")
                if place.endswith("-caption") and place in TABLES:
                    templates = ["lists"]
                for template in templates:
                    listed = template == "lists" and place in CAPTIONS
                    if listed:
                        expected["listed"] = markup.text
                    cases.append(
                        labelled_case(
                            f"{name}-in-{place}{'-listed' if listed else ''}",
                            body,
                            markup,
                            refers,
                            template,
                            **expected,
                        )
                    )
    return cases


# --------------------------------------------------------------------------
# Blocks with a label in the header of a long table
# --------------------------------------------------------------------------


def named(directive: str, body: str, refers: str = "") -> Markup:
    """Return a directive with a ``:name:`` option."""
    reference = ":ref:`go <name@@>`"
    return Markup(
        f"word@@\n\n.. {directive}\n   :name: name@@\n\n{indent(body, '   ')}",
        ["word@@"],
        [reference, *([refers] if refers else [])],
        [reference, *([refers] if refers else [])],
    )


def targeted(block: str, text: list[str]) -> Markup:
    """Return a block behind an explicit target."""
    reference = ":ref:`go <aim@@>`"
    return Markup(f".. _aim@@:\n\n{block}", text, [reference], [reference])


BLOCKS: dict[str, Markup] = {
    "paragraph": targeted("para@@ text", ["para@@text"]),
    "bullet-list": targeted("* item@@\n* other", ["item@@", "other"]),
    "enumerated-list": targeted("1. item@@\n2. other", ["item@@", "other"]),
    "field-list": targeted(":name@@: value\n:other: x", ["name@@:value", "other:x"]),
    "option-list": targeted("-a  first@@\n-b  other", ["-a", "first@@", "-b", "other"]),
    "admonition": targeted(".. note:: inside@@", ["Note", "inside@@"]),
    "titled-admonition": replace(
        named("admonition:: Title@@", "inside"), text=["word@@", "Title@@", "inside"]
    ),
    "image": named("image:: dot.png", ""),
    "figure": replace(
        named("figure:: dot.png", "caption@@", ":numref:`name@@`"),
        text=["word@@", "caption@@"],
    ),
    "table": replace(
        named(
            "table:: caption@@",
            "====== =====\ninner1 inner2\n====== =====",
            ":numref:`name@@`",
        ),
        text=["word@@", "inner1", "inner2", "caption@@"],
    ),
    "table-with-header": replace(
        named(
            "table:: caption@@",
            "============= =====\n_`inner@@` a  head2\n============= =====\n"
            "cell1         cell2\n============= =====",
            ":ref:`go <inner@@>`",
        ),
        text=["word@@", "inner@@a", "head2", "cell1", "cell2", "caption@@"],
    ),
    "code-block": replace(
        named("code-block:: python", "code = 1"), text=["word@@", "code=1"]
    ),
    "captioned-code-block": replace(
        named("code-block:: python\n   :caption: caption@@", "code = 1"),
        text=["word@@", "code=1", "caption@@"],
    ),
    "diagram": named("graphviz::", "digraph { a -> b }"),
    "math": Markup(
        "word@@\n\n.. math:: x\n   :label: eq@@",
        ["word@@"],
        [":eq:`eq@@`"],
        [":eq:`eq@@`"],
    ),
    "rubric": Markup(
        ".. rubric:: rubric@@\n   :name: name@@\n\ntail",
        ["rubric@@", "tail"],
        [":ref:`go <name@@>`"],
        [":ref:`go <name@@>`"],
    ),
    "definition-list": targeted("term@@\n   meaning", ["term@@", "meaning"]),
    "glossary": Markup(
        ".. glossary::\n\n   word@@\n      meaning\n\n   first@@\n   xword@@\n      other",
        ["word@@", "meaning", "first@@", "xword@@", "other"],
        [":term:`word@@`", ":term:`first@@`", ":term:`xword@@`"],
        [":term:`first@@`", ":term:`xword@@`"],
    ),
    "acks": targeted(".. acks::\n\n   * item@@\n   * *other*", ["item@@,other."]),
    "productionlist": Markup(
        ".. productionlist::\n   token@@: word",
        ["token@@"],
        [":token:`token@@`"],
        [":token:`token@@`"],
    ),
    "citation-definition": Markup(
        ".. [Cit@@] source@@",
        ["[Cit@@", "source@@"],
        ["[Cit@@]_", "[Cit@@]_"],
        ["[Cit@@]_"],
    ),
    "py-function": Markup(
        ".. py:function:: pyfn@@(arg)\n\n   docs",
        ["pyfn@@(arg)", "docs"],
        [":py:func:`pyfn@@`"],
        [":py:func:`pyfn@@`"],
    ),
    "c-function": Markup(
        ".. c:function:: int cfn@@(int arg)\n\n   docs",
        ["intcfn@@(intarg)", "docs"],
        [":c:func:`cfn@@`"],
        [":c:func:`cfn@@`"],
    ),
    "table-with-labels": Markup(
        list_table(
            [
                [
                    "deep _`spot@@` [#one]_ [Cit@@]_",
                    ".. glossary::\n\n   word@@\n      m",
                ],
                ["cell1", "cell2"],
            ],
            "inner _`capspot@@`",
        ),
        ["deepspot@@2[Cit@@]", "word@@", "cell1", "cell2", "innercapspot@@"],
        [":ref:`go <spot@@>`", ":term:`word@@`", ":ref:`go <capspot@@>`"],
        [":ref:`go <spot@@>`", ":term:`word@@`", ":ref:`go <capspot@@>`"],
        ".. [#one] notetext\n.. [Cit@@] source@@",
        ["2notetext"],
        back=True,
    ),
    "figure-with-notes": Markup(
        ".. figure:: dot.png\n   :name: name@@\n\n   caption@@ [#one]_ [Cit@@]_\n\n"
        "   legend [#two]_ _`spot@@`\n\n"
        "   .. table:: inner [#three]_\n\n      ===== =====\n      cell1 cell2\n"
        "      ===== =====",
        # Typst sets the captions below what they belong to.
        ["legend3spot@@", "cell1", "cell2", "inner4", "caption@@2[Cit@@]"],
        [":ref:`go <name@@>`", ":ref:`go <spot@@>`"],
        [":ref:`go <name@@>`", ":ref:`go <spot@@>`"],
        ".. [#one] notetext\n.. [#two] secondtext\n.. [#three] thirdtext\n"
        ".. [Cit@@] source@@",
        ["2notetext", "3secondtext", "4thirdtext"],
        back=True,
    ),
}


def block_cases() -> list[Case]:
    return [
        labelled_case(
            f"{name}-in-{place}",
            table,
            markup,
            refers,
            "lists" if place.endswith("-caption") else "typst",
            header=[*markup.text, "two"],
        )
        for place, table in TABLES.items()
        for name, markup in BLOCKS.items()
        for refers in (False, True)
        # One kind of table is enough for the build without references.
        if refers or place == "list-table"
    ]


# --------------------------------------------------------------------------
# Notes with blocks, cited from places with a buffer of their own
# --------------------------------------------------------------------------

#: Content of a note -> (source, text in order)
NOTE_CONTENTS: dict[str, tuple[str, list[str]]] = {
    "definition-list": (
        "nterm : nclass\n   nmeaning\n\n   deepterm\n      deepmeaning",
        ["nterm:nclass", "nmeaning", "deepterm", "deepmeaning"],
    ),
    "option-list": ("-a  optiona\n-b  optionb", ["-a", "optiona", "-b", "optionb"]),
    "glossary": (
        ".. glossary::\n\n   nword@@\n      nmeaning",
        ["nword@@", "nmeaning"],
    ),
    "titled-admonition": (
        ".. admonition:: Ntitle *slant*\n\n   ninside",
        ["Ntitleslant", "ninside"],
    ),
}

#: Place -> (source around the text of a line, text in order with ``{}`` for it)
CITING_PLACES: dict[str, tuple[Callable[[str], str], list[str]]] = {
    "paragraph": (lambda text: text, ["{}"]),
    "term": (
        lambda text: f"{text}\n   meaning\n\nsecond\n   other",
        ["{}", "meaning", "second", "other"],
    ),
    "nested-term": (
        lambda text: f"first\n   {text}\n      meaning\n\nsecond\n   other",
        ["first", "{}", "meaning", "second", "other"],
    ),
    "classifier": (
        lambda text: f"first : {text}\n   meaning\n\nsecond\n   other",
        ["first:{}", "meaning", "second", "other"],
    ),
    "glossary-term": (
        lambda text: (
            f".. glossary::\n\n   {text} @@\n      meaning\n\n   last@@\n      other"
        ),
        ["{}@@", "meaning", "last@@", "other"],
    ),
    "admonition-title": (
        lambda text: f".. admonition:: {text}\n\n   content",
        ["{}", "content"],
    ),
    "admonition-in-note-title": (
        lambda text: f".. note::\n\n   .. admonition:: {text}\n\n      content\n\n   end",
        ["Note", "{}", "content", "end"],
    ),
    "topic-title": (
        lambda text: f".. topic:: {text}\n\n   content",
        ["{}", "content"],
    ),
    "contents-title": (lambda text: f".. contents:: {text}", ["{}", "Page"]),
    "heading": (lambda text: heading(text) + "\n\nunder", ["{}", "under"]),
    "header-cell": (
        lambda text: list_table([[text, "two"], ["one", "x"]]),
        ["{}", "two", "one"],
    ),
}


def note_cases() -> list[Case]:
    cases = []
    for name, (content, texts) in NOTE_CONTENTS.items():
        note = f"notefirst\n\n{content}\n\nnotelast"
        definition = f".. [#one] {indent(note, '   ').strip()}"
        for place, (make, flow) in CITING_PLACES.items():
            cases.append(
                Case(
                    f"note-with-{name}-in-{place}",
                    f"BODY\n\n{make('cite [#one]_ behind')}\n\nGAP\n\n{definition}",
                    flow=[text.format("cite1behind") for text in flow]
                    + ["GAP", "1notefirst", *texts, "notelast"],
                    notes={"1notefirst": "cite1behind"},
                )
            )
        # From a plain place in another note, and from a term of a list in it.
        for place, outer, outer_flow in [
            ("note", "outer [#one]_ rest", ["1outer2rest"]),
            (
                "term-in-note",
                "outer\n\n   oterm [#one]_ rest\n      omeaning\n\n   last\n      olast",
                ["1outer", "oterm2rest", "omeaning", "last", "olast"],
            ),
            (
                "title-in-note",
                "outer\n\n   .. admonition:: Otitle [#one]_ rest\n\n      ocontent\n\n"
                "   olast",
                ["1outer", "Otitle2rest", "ocontent", "olast"],
            ),
        ]:
            cases.append(
                Case(
                    f"note-with-{name}-in-{place}",
                    f"BODY cite [#out]_ behind\n\nGAP\n\n.. [#out] {outer}\n{definition}",
                    flow=["BODYcite1behind", "GAP", *outer_flow]
                    + ["2notefirst", *texts, "notelast"],
                    notes={"1outer": "BODYcite", "2notefirst": "BODYcite"},
                )
            )
    return cases


# --------------------------------------------------------------------------
# Ids of MyST spans and literals
# --------------------------------------------------------------------------

MYST_MARKUPS = {
    "span": ("left [word]{#mark@@} right", "leftwordright"),
    "span-with-markup": ("left [*word* `x`]{#mark@@} right", "leftwordxright"),
    "literal": ("left `word`{#mark@@} right", "leftwordright"),
}

MYST_BREAK = "\n\n```{raw} typst\npagebreak()\n```\n\n"


def myst_table(cell: str) -> str:
    long = "```{raw} typst\nbox(height: 250pt)\n```"
    lines = ["::::{list-table}", ":header-rows: 1", "", f"* - {cell}", "  - two"]
    for n in range(1, 5):
        lines += [f"* - row{n}", "", indent(long, "    "), "  - x"]
    return "\n".join([*lines, "::::"])


MYST_BODIES: dict[str, Callable[[str], str]] = {
    "paragraph": lambda text: text,
    "heading": lambda text: f"## {text}\n\nunder",
    "heading-and-contents": lambda text: (
        f"## {text}\n\nunder\n\n```{{contents}} Listing\n```"
    ),
    "header-cell": myst_table,
    "caption": lambda text: f":::{{figure}} dot.png\n{text}\n:::",
    "caption-listed": lambda text: f":::{{figure}} dot.png\n{text}\n:::",
    "legend": lambda text: f":::{{figure}} dot.png\ncaption\n\n{text}\n:::",
}


def myst_cases() -> list[Case]:
    return [
        Case(
            f"myst-{name}-in-{place}",
            f"BODY{MYST_BREAK}{body(source)}{MYST_BREAK}"
            "SAMEREFS [go](#mark@@) {ref}`go <mark@@>` rest",
            "OTHERREFS [go](#mark@@) {ref}`go <mark@@>` rest",
            ["BODY", text, "SAMEREFSgogorest", "OTHERREFSgogorest"],
            listed=[text] if place.endswith(("-listed", "contents", "heading")) else [],
            header=[text, "two"] if place == "header-cell" else [],
            links={"SAMEREFS": [text] * 2, "OTHERREFS": [text] * 2},
            template="lists" if place.endswith("-listed") else "typst",
            suffix=".md",
        )
        for name, (source, text) in MYST_MARKUPS.items()
        for place, body in MYST_BODIES.items()
    ]


# --------------------------------------------------------------------------
# Single documents
# --------------------------------------------------------------------------

OTHER_CASES = [
    Case(
        "heading-is-last",
        f"BODY\n\n.. [#one] notetext{PAGEBREAK}{heading('last [#one]_ end')}",
        flow=["BODY", "last1end", "1notetext"],
        notes={"1notetext": "last1end"},
        listed=["last1end"],
    ),
    Case(
        "heading-before-page-break",
        f"BODY{PAGEBREAK}{heading('last [#one]_ _`spot@@`')}{PAGEBREAK}"
        "SAMEREFS `go <spot@@_>`__\n\n.. [#one] notetext",
        flow=["BODY", "last1spot@@", "1notetext", "SAMEREFS"],
        notes={"1notetext": "last1spot@@"},
        listed=["last1spot@@"],
        links={"SAMEREFS": ["last1spot@@"]},
    ),
    *(
        Case(
            f"{place}-is-last",
            f"BODY\n\n.. [#one] notetext{PAGEBREAK}{BODIES[place]('last [#one]_ end')}",
            flow=["BODY", "last1end", "1notetext"],
            notes={"1notetext": "last1end"},
        )
        for place in CAPTIONS
    ),
    Case(
        "two-headings-cite-one-note",
        f"BODY{PAGEBREAK}{heading('first [#one]_ [#two]_ end')}\n\ntext{PAGEBREAK}"
        f"{heading('second [#one]_ [#three]_ end')}\n\nagain [#one]_ done\n\n"
        ".. [#one] notetext\n.. [#two] secondtext\n.. [#three] thirdtext",
        # Two marks next to each other are printed as one number.
        flow=["BODY", "first12end", "text", "1notetext", "2secondtext"]
        + ["second13end", "again1done", "3thirdtext"],
        notes={
            "1notetext": "first12end",
            "2secondtext": "first12end",
            "3thirdtext": "second13end",
        },
        listed=["first12end", "second13end"],
    ),
    Case(
        "note-of-heading-with-everything",
        f"BODY{PAGEBREAK}{heading('head [#one]_ end')}\n\nunder{PAGEBREAK}"
        "SAMEREFS `go <spot@@_>`__ :term:`word@@` [Cit@@]_\n\n"
        ".. [#one] notetext [#two]_ [Cit@@]_\n\n"
        "   .. list-table:: inner _`cap@@` [#three]_\n      :header-rows: 1\n\n"
        "      * - _`spot@@` [#two]_\n        - .. glossary::\n\n"
        "             word@@\n                meaning\n"
        "      * - cell1\n        - cell2\n\n"
        "   notelast\n"
        ".. [#two] secondtext\n.. [#three] thirdtext\n\n"
        f"{PAGEBREAK}DEFINITIONS\n\n.. [Cit@@] source@@",
        flow=["BODY", "head1end", "under", "1notetext2[Cit@@]", "spot@@2"]
        + ["word@@", "meaning", "cell1", "cell2", "Table1.1.1:innercap@@3", "notelast"]
        + ["2secondtext", "3thirdtext", "SAMEREFS", "DEFINITIONS", "source@@"],
        notes=dict.fromkeys(["1notetext", "2secondtext", "3thirdtext"], "head1end"),
        listed=["head1end"],
        links={
            "SAMEREFS": ["head1end", "head1end", "source@@"],
            "DEFINITIONS": ["SAMEREFS", "head1end"],
        },
    ),
    *(
        Case(
            f"table-over-{pages}-pages{'-' if caption else ''}{caption.lower()}",
            f"BODY{PAGEBREAK}"
            + list_table([["head [#one]_ end", "two"], *rows(count)], caption)
            + "\n\nagain [#one]_ [#two]_ done\n\n"
            ".. [#one] notetext\n.. [#two] secondtext",
            flow=["BODY", "head1end", "two", "row1", "again12done", "2secondtext"],
            notes={"1notetext": "row1", "2secondtext": "again12done"},
            header=["head1end", "two"],
            template=template,
        )
        for pages, count in [(1, 1), (3, 6)]
        for caption, template in [
            ("", "typst"),
            ("Caption", "typst" if pages == 1 else "lists"),
        ]
    ),
    Case(
        "legend-with-captioned-table",
        # The caption of the table must not displace the one of the figure.
        "BODY\n\n.. figure:: dot.png\n\n   caption [#one]_ _`spot@@` end\n\n"
        "   .. list-table:: inner [#two]_ end\n      :header-rows: 1\n\n"
        "      * - head [#three]_ end\n      * - cell\n\n"
        "   .. figure:: dot.png\n\n      deep [#four]_ end\n\n"
        f"{PAGEBREAK}SAMEREFS `go <spot@@_>`__\n\n.. [#one] notetext\n"
        ".. [#two] secondtext\n.. [#three] thirdtext\n.. [#four] fourthtext",
        flow=["BODY", "head1end", "cell", "inner2end", "deep3end", "caption4spot@@end"]
        + ["1thirdtext", "2secondtext", "3fourthtext", "4notetext", "SAMEREFS"],
        notes=dict.fromkeys(
            ["1thirdtext", "2secondtext", "3fourthtext", "4notetext"], "BODY"
        ),
        listed=["inner2end", "deep3end", "caption4spot@@end"],
        links={"SAMEREFS": ["BODY"]},
        template="lists",
    ),
    Case(
        "table-of-notes-in-body-cell",
        "BODY\n\n"
        + list_table(
            [
                ["outhead [#one]_", "two"],
                [
                    list_table([["inhead [#two]_ _`spot@@`", "x"], ["cell", "y"]]),
                    "neighbour",
                ],
            ],
        )
        + f"{PAGEBREAK}SAMEREFS `go <spot@@_>`__\n\n"
        ".. [#one] notetext\n.. [#two] secondtext",
        flow=["BODY", "outhead1", "two", "inhead2spot@@", "cell", "neighbour"]
        + ["1notetext", "2secondtext", "SAMEREFS"],
        notes={"1notetext": "BODY", "2secondtext": "BODY"},
        links={"SAMEREFS": ["BODY"]},
    ),
    Case(
        "table-in-list-item",
        "BODY\n\n* item [#pre]_\n\n"
        + indent(
            list_table([["head [#one]_ _`spot@@`", "two"], *rows(4)])
            + "\n\nbehind [#one]_",
            "  ",
        )
        + "\n* next\n\n.. [#pre] prenote\n.. [#one] notetext"
        + f"{PAGEBREAK}SAMEREFS `go <spot@@_>`__",
        flow=["BODY", "item1", "head2spot@@", "behind2", "next", "SAMEREFS"],
        notes={"1prenote": "BODY", "2notetext": "BODY"},
        header=["head2spot@@", "two"],
        links={"SAMEREFS": ["BODY"]},
    ),
    Case(
        "table-with-diagram-in-header",
        "BODY\n\n"
        + list_table(
            [
                [
                    "head [#one]_ _`spot@@`\n\n.. graphviz::\n   :caption: drawn [#two]_"
                    "\n\n   digraph { north }",
                    "two",
                ],
                *rows(4),
            ]
        )
        + f"{PAGEBREAK}SAMEREFS `go <spot@@_>`__\n\n"
        ".. [#one] notetext\n.. [#two] secondtext",
        flow=["BODY", "head1spot@@", "north", "drawn2", "SAMEREFS"],
        notes={"1notetext": "BODY", "2secondtext": "BODY"},
        header=["head1spot@@", "north", "drawn2", "two"],
        links={"SAMEREFS": ["BODY"]},
    ),
    Case(
        "heading-in-included-document",
        "BODY\n\nSAMEREFS :ref:`go <spot@@>`",
        f"{heading('deep _`spot@@` [#one]_ [Cit@@]_', '~')}\n\nunder [#one]_\n\n"
        ".. [#one] notetext\n.. [Cit@@] source@@",
        flow=["BODY", "SAMEREFS", "deepspot@@1[Cit@@]", "under1", "source@@"],
        notes={"1notetext": "deepspot@@1"},
        links={"SAMEREFS": ["deepspot@@1"]},
    ),
    Case(
        "term-is-only-a-note",
        # The label of the term must not take the place of the one of the note.
        "BODY\n\n.. glossary::\n\n   [1]_\n      meaning\n\nagain [1]_ done\n\n"
        ".. [1] notetext",
        flow=["BODY", "1", "meaning", "again1done", "1notetext"],
        notes={"1notetext": "BODY"},
    ),
    Case(
        "image-ids-in-caption-and-legend",
        "BODY\n\n.. figure:: dot.png\n\n   caption :picture:`one@@` end\n\n"
        "   legend :picture:`two@@` end\n\n   .. image:: dot.png\n      :name: three@@\n\n"
        "   .. graphviz::\n      :name: four@@\n\n      digraph { north }\n\n   more"
        f"{PAGEBREAK}SAMEREFS `go <one@@_>`__ `go <two@@_>`__ `go <three@@_>`__ "
        "`go <four@@_>`__",
        "OTHERREFS :ref:`go <one@@>` :ref:`go <two@@>` :ref:`go <three@@>`",
        flow=["BODY", "legendend", "north", "more", "Fig.1.1:captionend"]
        + ["SAMEREFSgogogogo", "OTHERREFSgogogo"],
        links={"SAMEREFS": ["BODY"] * 4, "OTHERREFS": ["BODY"] * 3},
    ),
    Case(
        "nothing-to-collect",
        f"BODY\n\n{heading('plain')}\n\nunder\n\n"
        + "\n\n".join(
            [*(make(f"capt{n}") for n, make in enumerate(CAPTIONS.values()))]
            + [list_table([["head", "two"], *rows(1)])]
        ),
        flow=["BODY", "plain", "under", *(f"capt{n}" for n in range(len(CAPTIONS)))],
    ),
    Case(
        "mark-has-no-space",
        "BODY see [#one]_, next\n\nagain [#one]_, next\n\n.. [#one] notetext",
        flow=["BODYsee1,next", "again1,next"],
        notes={"1notetext": "BODY"},
    ),
]

CASES = {
    case.name: case.numbered(number)
    for number, case in enumerate(
        [*markup_cases(), *block_cases(), *note_cases(), *myst_cases(), *OTHER_CASES]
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
        if markdown:
            text += f"\n```{{toctree}}\n{case.name}-other\n```\n"
            other = f"# Other{MYST_BREAK}{case.other}\n"
        else:
            text += f"\n.. toctree::\n\n   {case.name}-other\n"
            other = f"Other\n====={PAGEBREAK}{case.other}\n"
        path = folder / f"{case.name}-other{case.suffix}"
        path.write_text(other, encoding="utf-8")
    (folder / f"{case.name}{case.suffix}").write_text(text, encoding="utf-8")


@pytest.fixture(scope="module")
def builds(tmp_path_factory) -> dict[str, tuple[Path, str]]:
    """Build all documents; map each name to its PDF path and the output of its build."""
    root = tmp_path_factory.mktemp("repeated_content")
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
        (source / "dot.png").write_bytes(PNG)
        # Sphinx numbers figures only in documents that a toctree lists.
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
    """Drop white space, and the zero-width spaces that let code wrap in a cell."""
    return re.sub(r"[\s\u200b]", "", text)


def link_targets(reader: pypdf.PdfReader, page: pypdf.PageObject) -> list[int]:
    """Return the page index that each internal link of a page leads to, in order."""
    numbers = {p.indirect_reference.idnum: i for i, p in enumerate(reader.pages)}
    targets = []
    for annotation in (a.get_object() for a in page.get("/Annots") or []):
        if annotation.get("/Subtype") != "/Link":
            continue
        action = annotation.get("/A", {}).get_object() if "/A" in annotation else {}
        if action.get("/S") == "/URI":
            continue
        place = annotation.get("/Dest") or action.get("/D")
        if isinstance(place, (str, bytes)):
            targets.append(
                numbers[reader.named_destinations[place].raw_get("/Page").idnum]
            )
        else:
            targets.append(numbers[place.get_object()[0].idnum])
    return targets


def repeated_code(code: str) -> list[str]:
    """Return the Typst code of each heading, table header and caption."""
    pieces = []
    for match in re.finditer(
        r"heading\(|table\.header\(|let typsphinx-header = \(|caption[:=] ?\{"
        r"|let caption = \{",
        code,
    ):
        depth = 0
        in_string = False
        position = match.end() - 1
        while True:
            char = code[position]
            if in_string:
                position += char == "\\"
                in_string = char != '"'
            elif char == '"':
                in_string = True
            else:
                depth += (char in "([{") - (char in ")]}")
            position += 1
            if depth == 0:
                break
        pieces.append(code[match.start() : position])
    return pieces


def page_with(name: str, pages: list[str], words: str) -> int:
    """Return the index of the first page behind the contents page with a text."""
    first = next(i for i, text in enumerate(pages) if "BODY" in text)
    for index in range(first, len(pages)):
        if words in pages[index]:
            return index
    raise AssertionError(f"{name}: {words!r} is on no page\n{pages}")


@pytest.mark.parametrize("name", CASES)
def test_repeated_content(builds, name):
    if name not in builds:
        pytest.skip("needs myst-parser")
    case = CASES[name]
    pdf, output = builds[name]
    problems = [
        line
        for line in output.splitlines()
        if re.search(rf"[\\/]{name}(-other)?(\.rst|\.md|-out\.typ)", line)
        and re.search("WARNING|ERROR", line)
    ]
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
    for words in case.listed:
        assert words in "".join(pages[:body]), f"{name}: {words!r} not listed\n{pages}"
    for code in ("+", "{", "}", "text(", "emph", "metadata", "par("):
        assert code not in text, f"{name}: {code!r} printed\n{pages}"

    for note, words in case.notes.items():
        counts = [page.count(note.lstrip("0123456789")) for page in pages]
        assert sum(counts) == 1, f"{name}: note {note!r} on pages {counts}\n{pages}"
        assert note in text, f"{name}: number of note {note!r}\n{pages}"
        expected = page_with(name, pages, words)
        assert counts[expected] == 1, f"{name}: page of note {note!r}\n{pages}"

    if case.header:
        table_pages = [page for page in pages if re.search(r"row\d", page)]
        for page in table_pages:
            position = 0
            for words in case.header:
                found = page.find(words, position)
                assert found >= 0, f"{name}: header lacks {words!r}\n{page}"
                position = found + len(words)
        if "row4" in text:
            assert len(table_pages) > 1, f"{name}: the table is on one page\n{pages}"

    for words, targets in case.links.items():
        page = page_with(name, pages, words)
        found = link_targets(reader, reader.pages[page])
        expected = [page_with(name, pages, target) for target in targets]
        assert found == expected, f"{name}: links on the page of {words!r}\n{pages}"

    for path in pdf.parent.glob(f"{name}*.typ"):
        for code in repeated_code(path.read_text(encoding="utf-8")):
            # A label is attached to something, and not the argument of a call.
            labels = re.findall(r"(?<!\()<[\w.:-]+>|#label\(", code)
            # Only looked up for a number, never the target of a link.
            labels = [x for x in labels if not x.endswith(":__tsx-number__>")]
            assert not labels, f"{name}: {labels} in repeated content:\n{code}"


def test_contents_page_links_lead_to_the_heading(builds):
    """The entry leads to the heading, and the mark in it to the note there."""
    pdf, _ = builds["footnote-in-heading-referred"]
    reader = pypdf.PdfReader(pdf)
    pages = [squeeze(page.extract_text()) for page in reader.pages]
    contents = next(i for i, text in enumerate(pages) if "left2right" in text)
    heading_page = page_with("contents", pages, "left2right")
    assert contents < heading_page
    targets = link_targets(reader, reader.pages[contents])
    first = page_with("contents", pages, "BODY")
    assert set(targets) == {first, heading_page}, targets


def test_nothing_stands_behind_a_footnote_mark(builds):
    """The first citation of a note is set like the second one."""
    pdf, _ = builds["mark-has-no-space"]
    text = " ".join(page.extract_text() for page in pypdf.PdfReader(pdf).pages)
    assert re.search(r"see\s+1, next", text), text
    assert re.search(r"again\s+1, next", text), text
    code = (pdf.parent / "mark-has-no-space.typ").read_text(encoding="utf-8")
    assert re.search(r'\}\)<[\w.:-]+>\]\ntext\(", next"\)', code), code


@pytest.mark.parametrize("place", CAPTIONS)
def test_captions_keep_their_text_without_a_list_of_figures(builds, place):
    """The bundled template prints a caption once, directly behind its number."""
    pdf, _ = builds[f"all-in-{place}"]
    text = squeeze("".join(page.extract_text() for page in pypdf.PdfReader(pdf).pages))
    caption = re.findall(
        r"(?:Fig\.|Table|Listing)1\.1:leftspot[A-Z]{2}2\[Cit[A-Z]{2}\]3right", text
    )
    assert len(caption) == 1 and text.count("leftspot") == 1, text


def test_nothing_is_written_next_to_content_without_labels(builds):
    """Headings, headers and captions without labels and notes stay as they were."""
    pdf, _ = builds["nothing-to-collect"]
    code = (pdf.parent / "nothing-to-collect.typ").read_text(encoding="utf-8")
    assert "place(" not in code and "show footnote" not in code, code
    assert "{\ntable(" not in code and " + {" not in code, code
    assert '}) <nothing-to-collect:plain>]\n\npar({text("under")})' in code, code


def test_builds_print_no_warning(builds):
    """Also catch warnings that do not name a document."""
    warnings = [
        line
        for output in {output for _, output in builds.values()}
        for line in output.splitlines()
        if re.search("WARNING|ERROR", line)
    ]
    assert not warnings
