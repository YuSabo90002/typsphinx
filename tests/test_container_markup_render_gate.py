"""
Render gate for constructs in table cells and inline markup in containers.

Two defect classes are covered (issues #238 and #236): output that bypassed the
buffer of a table cell, and inline markup that was not separated from its
neighbours. Both aborted the compile or lost text without a warning, depending on
the place of the construct, so the gate builds the full product of its lists:

* ``CONSTRUCTS`` x ``CELL_KINDS``
* ``INLINE_MARKUPS`` x ``INLINE_CONTAINERS``, each at the start, in the middle, at
  the end, alone, and directly next to other markup

Every combination is a small document of its own with its own PDF, so that a
failure names the combination. The documents are built with real
``sphinx-build -b typstpdf`` runs, a few at the same time. The checks read the
text of the PDF: a successful compile does not show that text is missing.
"""

import base64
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

CONF = """\
from docutils import nodes

project = "gate"
author = "gate"
language = "en"
extensions = ["typsphinx", "sphinx.ext.graphviz"]
rst_prolog = '''
.. role:: typ(raw)
   :format: typst
'''
suppress_warnings = ["toc.not_included"]
typst_documents = [(name, name + "-out", name, "gate") for name in {names!r}]


def make_topics(app, doctree):
    # The topic directive refuses to run in a table cell; the node can be there.
    for node in list(doctree.findall(nodes.admonition)):
        if "as-topic" in node["classes"]:
            node.replace_self(nodes.topic("", *node.children))


def setup(app):
    app.connect("doctree-read", make_topics)
"""

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6"
    "kgAAAABJRU5ErkJggg=="
)


@dataclass
class Case:
    """One document and the text its PDF has to hold.

    ``@@`` stands for two letters of the document in names that a Sphinx project may
    define only once. ``flow`` is the text in source order, ``notes`` the text of the footnotes, which
    Typst moves to the end of the page. White space does not count. ``links`` is the
    number of links to a place in the document.
    """

    name: str
    source: str
    flow: list[str]
    notes: list[str] = field(default_factory=list)
    links: int = 0

    def numbered(self, number: int) -> "Case":
        """Fill in the ``@@``."""
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        unique = letters[number // 26] + letters[number % 26]
        return replace(
            self,
            source=self.source.replace("@@", unique),
            flow=[words.replace("@@", unique) for words in self.flow],
        )


# --------------------------------------------------------------------------
# Constructs in table cells
# --------------------------------------------------------------------------

#: Construct -> (source, flow, notes) for a number that keeps its words unique.
CONSTRUCTS: dict[str, Callable[[int], tuple[str, list[str], list[str]]]] = {
    "footnote": lambda n: (
        f"cited{n} [#fn{n}]_ behind{n}",
        [f"cited{n}{n}behind{n}"],
        [f"{n}notetext{n}"],
    ),
    "figure-caption": lambda n: (
        f".. figure:: dot.png\n\n   caption{n} *slant{n}* end{n}",
        [f"Figure{n}:caption{n}slant{n}end{n}"],
        [],
    ),
    "figure-legend": lambda n: (
        f".. figure:: dot.png\n\n   caption{n}\n\n   legend{n} **bold{n}**\n\n"
        f"   more{n}",
        # Typst sets the caption below the body, which holds the legend.
        [f"legend{n}bold{n}", f"more{n}", f"Figure{n}:caption{n}"],
        [],
    ),
    "graphviz-caption": lambda n: (
        f".. graphviz::\n   :caption: caption{n} *slant{n}*\n\n   digraph {{ a -> b }}",
        [f"Figure{n}:caption{n}slant{n}"],
        [],
    ),
    "admonition": lambda n: (
        f".. admonition:: title{n} *slant{n}*\n\n   content{n}",
        [f"title{n}slant{n}", f"content{n}"],
        [],
    ),
    "topic": lambda n: (
        f".. admonition:: title{n} *slant{n}*\n   :class: as-topic\n\n   content{n}",
        [f"title{n}slant{n}", f"content{n}"],
        [],
    ),
    "definition-list": lambda n: (
        f"term{n} : class{n}\n   meaning{n}\n\nsecond{n}\n   other{n}",
        [f"term{n}:class{n}", f"meaning{n}", f"second{n}", f"other{n}"],
        [],
    ),
    "option-list": lambda n: (
        f"-a, --opt{n}=ARG{n}  describe{n}\n-b            other{n}",
        [f"-a,--opt{n}=ARG{n}", f"describe{n}", "-b", f"other{n}"],
        [],
    ),
    "glossary": lambda n: (
        f".. glossary::\n\n   word@@{n}\n      meaning{n}\n\n   xword@@{n}\n      other{n}",
        [f"word@@{n}meaning{n}", f"xword@@{n}other{n}"],
        [],
    ),
    "field-list": lambda n: (
        f":name{n}: value{n}\n:key{n}: other{n}\n\n         block{n}",
        [f"name{n}:value{n}", f"key{n}:other{n}", f"block{n}"],
        [],
    ),
    "citation": lambda n: (
        f".. [Cit@@{n}] source{n}",
        [f"[Cit@@{n}]source{n}"],
        [],
    ),
    "py-function": lambda n: (
        f".. py:function:: pyfn@@{n}(arg{n}, kw{n}=1) -> int\n\n   docs{n}",
        [f"pyfn@@{n}(arg{n},kw{n}=1)\u2192int", f"docs{n}"],
        [],
    ),
    "c-function": lambda n: (
        f".. c:function:: int cfn@@{n}(int arg{n}, char kw{n})\n\n   docs{n}",
        [f"intcfn@@{n}(intarg{n},charkw{n})", f"docs{n}"],
        [],
    ),
    "nested-table": lambda n: (
        f".. list-table:: caption{n}\n   :header-rows: 1\n\n"
        f"   * - inhead{n}\n     - x{n}x\n   * - inbody{n}\n     - y{n}y",
        [f"inhead{n}", f"x{n}x", f"inbody{n}", f"y{n}y", f"Table{n}:caption{n}"],
        [],
    ),
    "table-in-list-item": lambda n: (
        f"* item{n}\n\n  .. list-table::\n\n     * - inbody{n}\n       - y{n}y\n\n"
        f"  rest{n}",
        [f"item{n}", f"inbody{n}", f"y{n}y", f"rest{n}"],
        [],
    ),
}


def list_table(rows: list[list[str]], *, header: bool, caption: str = "") -> str:
    """Return a ``list-table`` directive."""
    lines = [f".. list-table:: {caption}".rstrip()]
    lines += ["   :header-rows: 1"] if header else []
    lines.append("")
    for row in rows:
        for number, cell in enumerate(row):
            lead = "   * - " if number == 0 else "     - "
            lines.append((lead + indent(cell, " " * 7).strip()).rstrip())
    return "\n".join(lines)


def grid_table(rows: list[list[str]], *, header: bool) -> str:
    """Return a grid table; a blank line below each cell keeps its last block closed."""
    cells = [[[*cell.split("\n"), ""] for cell in row] for row in rows]
    widths = [
        max(len(line) for row in cells for line in row[column]) + 1
        for column in range(len(rows[0]))
    ]
    lines = ["+" + "+".join("-" * (width + 1) for width in widths) + "+"]
    for number, row in enumerate(cells):
        for y in range(max(map(len, row))):
            parts = [
                " " + (cell[y] if y < len(cell) else "").ljust(width)
                for cell, width in zip(row, widths, strict=True)
            ]
            lines.append("|" + "|".join(parts) + "|")
        rule = "=" if header and number == 0 else "-"
        lines.append("+" + "+".join(rule * (width + 1) for width in widths) + "+")
    return "\n".join(lines)


CELL_KINDS = {
    "list-table-body": (list_table, False),
    "list-table-header": (list_table, True),
    "grid-body": (grid_table, False),
    "grid-header": (grid_table, True),
}


def cell_case(construct: str, kind: str) -> Case:
    """Put a construct alone in a cell, then between two paragraphs in another."""
    make_table, in_header = CELL_KINDS[kind]
    (alone, alone_flow, alone_notes), (mixed, mixed_flow, mixed_notes) = (
        CONSTRUCTS[construct](n) for n in (1, 2)
    )
    mixed = f"before\n\n{mixed}\n\nafter"
    if in_header:
        rows = [[alone, "", mixed], ["one", "two", "three"]]
        flow = [*alone_flow, "before", *mixed_flow, "after", "one", "two", "three"]
    else:
        rows = [["headone", "headtwo"], [alone, "one"], ["", "two"], [mixed, "three"]]
        flow = ["headone", "headtwo", *alone_flow, "one", "two"]
        # The neighbour stands at the top of the row, next to a cell that is longer.
        flow += ["before", *mixed_flow, "after", "three"]
    source = make_table(rows, header=True)
    notes = [*alone_notes, *mixed_notes]
    if construct == "footnote":
        source += "\n\n.. [#fn1] notetext1\n.. [#fn2] notetext2"
    if construct == "citation":
        source = f"see [Cit@@1]_ and [Cit@@2]_ now\n\n{source}"
        flow = ["see[Cit@@1]and[Cit@@2]now", *flow]
    return Case(f"cell-{construct}-{kind}", source, flow, notes)


# --------------------------------------------------------------------------
# Inline markup in containers
# --------------------------------------------------------------------------

#: Markup -> (source, printed text) for a number that keeps its words unique.
INLINE_MARKUPS: dict[str, Callable[[int], tuple[str, str]]] = {
    "sub": lambda n: (f":sub:`low{n}`", f"low{n}"),
    "sup": lambda n: (f":sup:`high{n}`", f"high{n}"),
    # Numbered by hand: Sphinx drops a parameter description without any text, and
    # an automatic number is not known yet at that time.
    "footnote": lambda n: (f"[{n}]_", f"{n}"),
    "target": lambda n: (f"_`spot{n}`", f"spot{n}"),
    "index": lambda n: (f":index:`entry{n}`", f"entry{n}"),
    "envvar": lambda n: (f":envvar:`VAR{n}`", f"VAR{n}"),
    "pep": lambda n: (f":pep:`800{n}`", f"PEP800{n}"),
    "raw-typst": lambda n: (f":typ:`emph[raw{n}]`", f"raw{n}"),
    "samp": lambda n: (f":samp:`run{n} {{file{n}}}.x`", f"run{n}file{n}.x"),
}

#: Only these can be written in a field name without escaping its colon.
FIELD_NAME_MARKUPS: dict[str, Callable[[int], tuple[str, str]]] = {
    "emphasis": lambda n: (f"*slant{n}*", f"slant{n}"),
    "strong": lambda n: (f"**bold{n}**", f"bold{n}"),
    "literal": lambda n: (f"``code{n}``", f"code{n}"),
    "footnote": INLINE_MARKUPS["footnote"],
    "target": INLINE_MARKUPS["target"],
}


def heading(text: str, n: int) -> str:
    return f"{text}\n{'-' * (len(text) + 2)}\n\nunder{n}"


#: Container -> source around the inline text; the number keeps names unique.
INLINE_CONTAINERS: dict[str, Callable[[str, int], str]] = {
    "paragraph": lambda text, n: text,
    "bullet-item": lambda text, n: f"* {text}\n* next{n}",
    "enumerated-item": lambda text, n: f"1. {text}\n2. next{n}",
    "table-cell": lambda text, n: list_table([[text, f"next{n}"]], header=False),
    "table-header-cell": lambda text, n: list_table(
        [[text, f"next{n}"], ["a", "b"]], header=True
    ),
    "term": lambda text, n: f"{text}\n   meaning{n}",
    "classifier": lambda text, n: f"term{n} : {text}\n   meaning{n}",
    "glossary-term": lambda text, n: (
        f".. glossary::\n\n   {text}\n      meaning{n}\n\n   last@@{n}\n      other{n}"
    ),
    "earlier-glossary-term": lambda text, n: (
        f".. glossary::\n\n   {text}\n   last@@{n}\n      meaning{n}"
    ),
    "acks-item": lambda text, n: f".. acks::\n\n   * {text}\n   * next{n}",
    "field-body": lambda text, n: f":name{n}: {text}\n:last@@{n}: next{n}",
    "field-body-in-list-item": lambda text, n: (
        f"* item{n}\n\n  :name{n}: {text}\n  :last@@{n}: next{n}"
    ),
    "param": lambda text, n: f".. py:function:: solo@@{n}(arg)\n\n   :param arg: {text}",
    "params": lambda text, n: (
        f".. py:function:: many@@{n}(arg, other)\n\n"
        f"   :param arg: {text}\n   :param other: next{n}"
    ),
    "param-with-list": lambda text, n: (
        f".. py:function:: solo@@{n}(arg)\n\n   :param arg: {text}\n\n      * item{n}"
    ),
    "later-paragraph-of-param": lambda text, n: (
        f".. py:function:: solo@@{n}(arg)\n\n"
        f"   :param arg: open{n}\n\n      * item{n}\n\n      {text}"
    ),
    "list-item-of-param": lambda text, n: (
        f".. py:function:: solo@@{n}(arg)\n\n   :param arg: open{n}\n\n      * {text}"
    ),
    "attribution": lambda text, n: f"open{n}\n\n   quote{n}\n\n   -- {text}",
    "heading": heading,
    "rubric": lambda text, n: f".. rubric:: {text}\n\nnext{n}",
    "centered": lambda text, n: f".. centered:: {text}\n\nnext{n}",
    "hlist": lambda text, n: f".. hlist::\n   :columns: 2\n\n   * {text}\n   * next{n}",
    "figure-caption": lambda text, n: f".. figure:: dot.png\n\n   {text}",
    "legend": lambda text, n: (
        f".. figure:: dot.png\n\n   caption{n}\n\n   {text}\n\n   next{n}"
    ),
    "code-caption": lambda text, n: (
        f".. code-block:: python\n   :caption: {text}\n\n   code{n}"
    ),
    "parsed-literal": lambda text, n: f".. parsed-literal::\n\n   {text}\n   next{n}",
    "table-caption": lambda text, n: list_table(
        [[f"cell{n}", "x"]], header=False, caption=text
    ),
    "admonition-title": lambda text, n: f".. admonition:: {text}\n\n   content{n}",
    "topic-title": lambda text, n: f".. topic:: {text}\n\n   content{n}",
    "sidebar-title": lambda text, n: f".. sidebar:: {text}\n\n   content{n}",
    "sidebar-subtitle": lambda text, n: (
        f".. sidebar:: title{n}\n   :subtitle: {text}\n\n   content{n}"
    ),
}

FIELD_NAME_CONTAINERS: dict[str, Callable[[str, int], str]] = {
    "field-name": lambda text, n: f":{text}: value{n}\n:last@@{n}: next{n}",
    "field-name-in-list-item": lambda text, n: (
        f"* item{n}\n\n  :{text}: value{n}\n  :last@@{n}: next{n}"
    ),
    "field-name-in-cell": lambda text, n: list_table(
        [[f":{text}: value{n}", f"next{n}"]], header=False
    ),
}


def inline_case(
    markup: str,
    container: str,
    markups: dict[str, Callable[[int], tuple[str, str]]] = INLINE_MARKUPS,
    containers: dict[str, Callable[[str, int], str]] = INLINE_CONTAINERS,
) -> Case:
    """Put a markup in every position of a container, one container after the other."""
    pieces = [markups[markup](n) for n in range(1, 7)]
    # Neighbours without text between them; the third has the markup on both sides.
    left, right = (r"*le*\ ", r"\ **ri**")
    positions = [
        (f"{pieces[0][0]} end1", f"{pieces[0][1]}end1"),
        (f"begin2 {pieces[1][0]} end2", f"begin2{pieces[1][1]}end2"),
        (f"begin3 {pieces[2][0]}", f"begin3{pieces[2][1]}"),
        (pieces[3][0], pieces[3][1]),
        (
            f"begin5 {left}{pieces[4][0]}\\ {pieces[5][0]}{right} end5",
            f"begin5le{pieces[4][1]}{pieces[5][1]}riend5",
        ),
    ]
    blocks = []
    flow = []
    for n, (text, printed) in enumerate(positions, start=1):
        blocks += [containers[container](text, n), f"gap{n}"]
        flow += [printed, f"gap{n}"]
    notes: list[str] = []
    links = 0
    if markup == "target":
        for n in range(1, 7):
            blocks.append(f"`goto{n} <spot{n}_>`__ done{n}")
            flow.append(f"goto{n}done{n}")
        links = 6
    if markup == "footnote":
        for n in range(1, 7):
            blocks.append(f"again{n} [{n}]_ done{n}")
            flow.append(f"again{n}{n}done{n}")
        blocks.append("\n".join(f".. [{n}] notetext{n}" for n in range(1, 7)))
        notes = [f"{pieces[n - 1][1]}notetext{n}" for n in range(1, 7)]
    return Case(f"inline-{markup}-{container}", "\n\n".join(blocks), flow, notes, links)


def chain_case(container: str) -> Case:
    """Put all markups next to each other, in both orders."""
    pieces = [make(n) for n, make in enumerate(INLINE_MARKUPS.values(), start=1)]
    backwards = [make(n) for n, make in enumerate(INLINE_MARKUPS.values(), start=11)]
    # The footnote is the third markup.
    pieces[2] = ("[1]_", "1")
    backwards[2] = ("[2]_", "2")
    blocks = []
    flow = []
    for n, row in enumerate([pieces, backwards[::-1]], start=1):
        text = "\\ ".join(source for source, _ in row)
        blocks += [INLINE_CONTAINERS[container](text, n), f"gap{n}"]
        flow += ["".join(printed for _, printed in row), f"gap{n}"]
    blocks.append(".. [1] notetexta\n.. [2] notetextb")
    notes = ["1notetexta", "2notetextb"]
    return Case(f"chain-{container}", "\n\n".join(blocks), flow, notes)


# --------------------------------------------------------------------------
# Single documents
# --------------------------------------------------------------------------


def nested(*headers: str) -> str:
    """Nest admonition-like directives, with text before and after each one."""
    source = ""
    for depth, header in reversed(list(enumerate(headers, start=1))):
        body = f"open{depth}\n\n{source}\n\nclose{depth}"
        source = f".. {header}\n\n{indent(body, '   ')}"
    return source


OTHER_CASES = [
    Case(
        f"titles-{outer.split(':')[0]}",
        nested(outer, "admonition:: Inner *title*"),
        [title, "open1", "Innertitle", "open2", "close2", "close1"],
    )
    for outer, title in [
        ("admonition:: Outer title", "Outertitle"),
        ("note::", "Note"),
        ("warning::", "Warning"),
        ("topic:: Outer title", "Outertitle"),
    ]
] + [
    Case(
        "titles-three-levels",
        nested("admonition:: First", "admonition:: Second", "admonition:: Third"),
        ["First", "open1", "Second", "open2", "Third", "open3"]
        + ["close3", "close2", "close1"],
    ),
    Case(
        "titles-note-in-admonition",
        nested("admonition:: Outer", "note::"),
        ["Outer", "open1", "Note", "open2", "close2", "close1"],
    ),
    Case(
        "titles-siblings-in-cell",
        list_table(
            [
                [
                    nested(
                        "admonition:: Outer\n   :class: as-topic", "admonition:: Inner"
                    )
                    + "\n\n.. tip::\n\n   last",
                    "neighbour",
                ]
            ],
            header=False,
        ),
        ["Outer", "open1", "Inner", "open2", "close2", "close1", "Tip", "last"],
    ),
    Case(
        "footnote-in-table-caption",
        ".. table:: caption1 [#a]_ end1\n\n   ===== =====\n   cell1 cell2\n   ===== =====\n\n"
        + list_table([["cell3", "cell4"]], header=False, caption="caption2 [#b]_ end2")
        + "\n\nagain [#a]_ done\n\n.. [#a] note *one*\n.. [#b] note two",
        # Typst sets the caption of a figure below it.
        ["cell1", "cell2", "Table1:caption11end1", "cell3", "cell4"]
        + ["Table2:caption22end2", "again1done"],
        ["1noteone", "2notetwo"],
    ),
    Case(
        "footnote-body-is-separate",
        "Term [#a]_ : class [#b]_\n   meaning\n\n"
        "* item [#c]_ rest\n* last\n\n:field: value [#d]_ rest\n\nend\n\n"
        ".. [#a] first ``co.de``\n\n   second\n\n   * point\n\n   third\n"
        ".. [#b] :key: value\n\n   other\n"
        ".. [#c] .. list-table:: inner\n\n        * - cell\n\n     behind\n"
        ".. [#d] fourth\n\n   .. rubric:: heading\n\n   fifth",
        ["Term1:class2", "meaning", "item3rest", "last", "field:value4rest", "end"],
        ["1firstco.de", "second", "point", "third", "2key:value", "other", "3cell"]
        + ["Table1:inner", "behind", "4fourth", "heading", "fifth"],
    ),
    Case(
        "footnote-with-table-in-captioned-table",
        list_table(
            [["headone", "headtwo"], ["apple [#cell]_ rest", "price"]],
            header=True,
            caption="Prices [#cap]_ today",
        )
        + "\n\n.. [#cap] captionnote\n"
        ".. [#cell] cellnote\n\n   .. list-table::\n\n      * - inner\n        - other",
        ["headone", "headtwo", "apple1rest", "price", "Table1:Prices2today"],
        ["1cellnote", "inner", "other", "2captionnote"],
    ),
    Case(
        "footnote-with-table-in-header-cell",
        list_table(
            [["apple [#cell]_ rest", "price"], ["bodyone", "bodytwo"]], header=True
        )
        + "\n\n.. [#cell] cellnote\n\n"
        "   .. list-table::\n\n      * - inner\n      * - other",
        ["apple1rest", "price", "bodyone", "bodytwo"],
        ["1cellnote", "inner", "other"],
    ),
    Case(
        "footnote-with-figure-in-diagram-caption",
        ".. graphviz::\n   :caption: drawn [#fig]_ here\n\n   digraph { north }\n\n"
        ".. [#fig] fignote\n\n   .. figure:: dot.png\n\n      shown",
        ["north", "Figure1:drawn1here"],
        ["1fignote", "Figure2:shown"],
    ),
    Case(
        "empty-targets",
        ".. _block:\n\nstart `link <https://example.org>`_ end\n\n"
        "* .. _item:\n\n  item\n\n:field: :index:`shown` rest\n\n`goto <block_>`__ done",
        ["startlinkend", "item", "field:shownrest", "gotodone"],
        links=1,
    ),
    Case(
        "target-after-link",
        "a `link <https://example.org>`__\\ _`spot` b\n\n`goto <spot_>`__ done",
        ["alinkspotb", "gotodone"],
        links=1,
    ),
    Case(
        "anchors-without-space",
        "un\\ _`broken`\\ word one :index:`two` three\n\n"
        ":field: un\\ _`divided`\\ word four :index:`five` six",
        ["unbrokenword", "onetwothree", "field:undividedword", "fourfivesix"],
    ),
    Case(
        "block-after-nested-list",
        "* * inner\n\n  behind\n* 1. deeper\n\n  last",
        ["inner", "behind", "1.deeper", "last"],
    ),
    Case(
        "raw-block-in-list-item",
        "* before\n\n  .. raw:: typst\n\n     strong[raw]\n\n  after",
        ["before", "raw", "after"],
    ),
    Case(
        "cell-without-output",
        list_table(
            [["* .. comment", "one"], [".. a comment", "two"], ["", "three"]],
            header=False,
        ),
        ["one", "two", "three"],
    ),
]

CASES = {
    case.name: case.numbered(number)
    for number, case in enumerate(
        [
            *(
                cell_case(construct, kind)
                for construct in CONSTRUCTS
                for kind in CELL_KINDS
            ),
            *(
                inline_case(markup, container)
                for container in INLINE_CONTAINERS
                for markup in INLINE_MARKUPS
            ),
            *(
                inline_case(
                    markup, container, FIELD_NAME_MARKUPS, FIELD_NAME_CONTAINERS
                )
                for container in FIELD_NAME_CONTAINERS
                for markup in FIELD_NAME_MARKUPS
            ),
            *(chain_case(container) for container in INLINE_CONTAINERS),
            *OTHER_CASES,
        ]
    )
}


@pytest.fixture(scope="module")
def builds(tmp_path_factory) -> dict[str, tuple[Path, str]]:
    """Build all documents; map each name to its PDF path and the output of its build."""
    root = tmp_path_factory.mktemp("container_markup")
    names = list(CASES)
    running = []
    for number in range(PROJECTS):
        share = names[number::PROJECTS]
        source = root / f"source{number}"
        source.mkdir()
        (source / "conf.py").write_text(CONF.format(names=share), encoding="utf-8")
        (source / "dot.png").write_bytes(PNG)
        (source / "index.rst").write_text("Index\n=====\n", encoding="utf-8")
        for name in share:
            text = f"Page\n====\n\nBODY\n\n{CASES[name].source}\n"
            (source / f"{name}.rst").write_text(text, encoding="utf-8")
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


#: The start of the first page of the index, which repeats words of the text.
INDEX = re.compile(r"Index\n")


def body_pages(pdf: Path) -> list[pypdf.PageObject]:
    """Return the pages between the contents page and the index."""
    pages = list(pypdf.PdfReader(pdf).pages)
    first = next(i for i, page in enumerate(pages) if "BODY" in page.extract_text())
    index = [i for i, page in enumerate(pages) if INDEX.match(page.extract_text())]
    return pages[first : index[0] if index else None]


def squeeze(text: str) -> str:
    """Drop white space, and the zero-width spaces that let code wrap in a cell."""
    return re.sub(r"[\s\u200b]", "", text)


def assert_in_order(name: str, text: str, expected: list[str]) -> None:
    position = 0
    for words in expected:
        found = text.find(words, position)
        assert found >= 0, (
            f"{name}: {words!r} is missing or out of order; expected "
            f"{expected}\ntext: {text}"
        )
        position = found + len(words)
    for words in expected:
        if len(words) > 3:
            count = text.count(words)
            assert count == 1, f"{name}: {words!r} occurs {count} times\ntext: {text}"


@pytest.mark.parametrize("name", CASES)
def test_text_is_complete_and_in_order(builds, name):
    case = CASES[name]
    pdf, output = builds[name]
    problems = [
        line
        for line in output.splitlines()
        if re.search(rf"[\\/]{name}(\.rst|-out\.typ)", line)
        and re.search("WARNING|ERROR", line)
    ]
    assert not problems, f"{name}: {problems}\nsource:\n{case.source}"
    assert pdf.exists(), f"{name}: no PDF\nsource:\n{case.source}\n{output[-2000:]}"

    pages = body_pages(pdf)
    text = squeeze("".join(page.extract_text() for page in pages))
    assert_in_order(name, text, case.flow)
    assert_in_order(name, text, case.notes)
    for code in ("+", "{", "}", "text(", "emph", "metadata", "parbreak"):
        assert code not in text, f"{name}: {code!r} printed\ntext: {text}"

    if case.links:
        internal = [
            annotation
            for page in pages
            for annotation in (a.get_object() for a in page.get("/Annots") or [])
            if annotation.get("/Subtype") == "/Link"
            and annotation.get("/A", {}).get("/S") != "/URI"
        ]
        assert len(internal) == case.links, f"{name}: {len(internal)} internal links"


def test_target_anchor_prints_no_space(builds):
    """The anchor of an inline target must not split a word or widen a gap."""
    pdf, _ = builds["anchors-without-space"]
    text = " ".join(page.extract_text() for page in body_pages(pdf))
    for words in ("unbrokenword one two three", "undividedword four five six"):
        assert words in text, text


def test_footnote_table_has_no_header_of_the_citing_table(builds):
    """Rows of a table in a footnote are not header rows because of the citing cell."""
    pdf, _ = builds["footnote-with-table-in-header-cell"]
    code = (pdf.parent / "footnote-with-table-in-header-cell.typ").read_text(
        encoding="utf-8"
    )
    assert code.count("table(") == 2, code
    assert code.count("table.header(") == 1, code


def test_builds_print_no_warning(builds):
    """Also catch warnings that do not name a document."""
    outputs = {output for _, output in builds.values()}
    warnings = [
        line
        for output in outputs
        for line in output.splitlines()
        if re.search("WARNING|ERROR", line)
    ]
    assert not warnings
