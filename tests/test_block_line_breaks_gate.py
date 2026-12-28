"""
Gate for the line on which a rubric or raw Typst begins.

Both are inline content for Typst. In a list item, a figure legend and an unknown node,
paragraphs are inline content as well, so a rubric or raw block after text used to
continue its line. The gate puts ``BODIES`` into every one of ``WRAPPERS``, at the top
level and in a list item, and reads the lines from the PDF. Each combination has a tag
of its own in all its words.
"""

import base64
import re
import subprocess
import sys
from collections import defaultdict
from textwrap import indent

import pytest

pytest.importorskip("typst")
pypdf = pytest.importorskip("pypdf")

CONF = """\
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

project = "gate"
author = "gate"
language = "en"
extensions = ["typsphinx", "gate_nodes"]
suppress_warnings = ["typsphinx.unknown_node"]
typst_documents = [("index", "gate", "Gate", "gate")]
typst_template = "_template/wide.typ"
rst_prolog = '''
.. role:: typ(raw)
   :format: typst

.. |sub| raw:: typst

   [SUB]
'''
"""

GATE_NODES = """\
from docutils import nodes
from sphinx.util.docutils import SphinxDirective


class unknown(nodes.General, nodes.Element):
    pass


class registered(nodes.General, nodes.Element):
    pass


class inline_block(nodes.inline):
    pass


def directive(node_class):
    class Directive(SphinxDirective):
        has_content = True

        def run(self):
            node = node_class()
            node += self.parse_content_to_nodes()
            return [node]

    return Directive


def icon(name, rawtext, text, lineno, inliner, options=None, content=None):
    # Icons often have the base classes of a block.
    return [unknown("", nodes.raw("", f"[{text}]", format="typst"))], []


def setup(app):
    app.add_node(registered, typst=(lambda self, node: None, lambda self, node: None))
    for node_class in (unknown, registered, inline_block):
        app.add_directive(node_class.__name__, directive(node_class))
    app.add_role("icon", icon)
"""

WIDE = """\
#let project(title: "", authors: (), date: none, body, ..rest) = {
  set page(width: 30cm)
  body
}
"""

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6"
    "kgAAAABJRU5ErkJggg=="
)


def directive(name: str, body: str, options: str = "") -> str:
    return f".. {name}::\n{options}\n{indent(body, '   ')}"


def cells(first: str, second: str, options: str = "") -> str:
    rows = [indent(cell, "       ").lstrip() for cell in (first, second)]
    table = f"   * - {rows[0]}\n     - {rows[1]}\n   * - x\n     - y\n"
    return f".. list-table::\n{options}\n{table}"


#: ``@@`` stands for the tag, for names that a project may define only once.
WRAPPERS = {
    "direct": lambda body: body,
    "container": lambda body: directive("container", body),
    "containers": lambda body: directive("container", directive("container", body)),
    "compound": lambda body: directive("compound", body),
    "only": lambda body: directive("only", body).replace("::", ":: not draft", 1),
    "rst-class": lambda body: directive("rst-class", body).replace("::", ":: k", 1),
    "function": lambda body: directive("py:function", body, "   :no-index:\n").replace(
        "::", ":: f()", 1
    ),
    "param": lambda body: directive(
        "py:function", f":param x: PAR\n\n{indent(body, '   ')}", "   :no-index:\n"
    ).replace("::", ":: f(x)", 1),
    "quote": lambda body: f"..\n\n{indent(body, '   ')}",
    "epigraph": lambda body: directive("epigraph", body),
    "note": lambda body: directive("note", body),
    "admonition": lambda body: directive("admonition", body).replace("::", ":: T", 1),
    "versionadded": lambda body: directive("versionadded", body).replace(
        "::", ":: 1", 1
    ),
    "definition": lambda body: f"term\n{indent(body, '   ')}",
    "field": lambda body: f":field:\n{indent(body, '   ')}",
    "option": lambda body: f"-a  {indent(body, '    ').lstrip()}",
    "glossary": lambda body: directive("glossary", f"t@@\n{indent(body, '   ')}"),
    "cell": lambda body: cells(body, "x"),
    "second-cell": lambda body: cells("x", body),
    "header-cell": lambda body: cells(body, "x", "   :header-rows: 1\n"),
    "legend": lambda body: directive("figure", f"Caption\n\n{body}").replace(
        "::", ":: dot.png", 1
    ),
    "list": lambda body: f"* {indent(body, '  ').lstrip()}",
    "footnote": lambda body: f"See [#n@@]_.\n\n.. [#n@@] {indent(body, '   ').lstrip()}",
    "unknown": lambda body: directive("unknown", body),
    "registered": lambda body: directive("registered", body),
    "inline-block": lambda body: directive("inline_block", body),
}

#: The PDF build of blocks in an inline node aborts there.
NOT_AT_TOP_LEVEL = {"inline-block"}

#: Wrappers in which the first block stands behind a mark or a name on its line.
BEHIND_A_MARK = {"list", "footnote", "field"}

RUBRIC = ".. rubric:: HEAD@@\n\n"
RAW = ".. raw:: typst\n\n   [RAWX@@]\n\n"
IN_LINE = "End@@ :typ:`[ROLE]` |sub| :icon:`ICON` tail.\n"


def with_gap(gap: str) -> str:
    """Put something that prints nothing in front of both blocks."""
    second = gap.replace("one", "two")
    return f"Text@@.\n\n{gap}\n\n{RUBRIC}More@@.\n\n{second}\n\n{RAW}{IN_LINE}"


BODIES = {
    "after-text": with_gap(""),
    "rubric-first": f"{RUBRIC}More@@.\n\n{RAW}{IN_LINE}",
    "raw-first": f"{RAW}More@@.\n\n{RUBRIC}{IN_LINE}",
    "target": with_gap(".. _one@@:"),
    "comment": with_gap(".. one"),
    "index": with_gap(".. index:: one"),
    "html": with_gap(".. raw:: html\n\n   <hr>"),
}

#: The parts of such a field are joined with ``+``, where a break is an error.
FIELD_LINE = """\
* Before.

  .. confval:: name

     First.

     :type: Field :typ:`[ROLE]` :icon:`ICON` |sub| tail.
"""

CASES = {
    (wrapper, body, place): f"Q{number:03}Z"
    for number, (wrapper, body, place) in enumerate(
        (wrapper, body, place)
        for wrapper in WRAPPERS
        for body in BODIES
        for place in ("top", "item")
        if place == "item" or wrapper not in NOT_AT_TOP_LEVEL
    )
}


def source(case: tuple[str, str, str]) -> str:
    wrapper, body, place = case
    block = f"Before@@.\n\n{WRAPPERS[wrapper](BODIES[body])}"
    if place == "item":
        block = f"* {indent(block, '  ').lstrip()}"
    return f"{block}\n\nBetween@@.\n\n".replace("@@", CASES[case])


@pytest.fixture(scope="module")
def project(tmp_path_factory):
    path = tmp_path_factory.mktemp("breaks")
    files = {
        "conf.py": CONF,
        "gate_nodes.py": GATE_NODES,
        "_template/wide.typ": WIDE,
        "index.rst": "Gate\n====\n\n" + "".join(map(source, CASES)) + FIELD_LINE,
    }
    (path / "_template").mkdir()
    for name, text in files.items():
        (path / name).write_text(text, encoding="utf-8")
    (path / "dot.png").write_bytes(PNG)
    out = path / "_out"
    command = [sys.executable, "-m", "sphinx", "-b", "typstpdf", path, out]
    result = subprocess.run(command, capture_output=True, text=True, timeout=300)
    assert result.returncode == 0, result.stdout + result.stderr
    return out


@pytest.fixture(scope="module")
def lines(project) -> dict[str, list[str]]:
    """Return the lines of each case, from top to bottom, without white space."""
    found = defaultdict(list)
    for page in pypdf.PdfReader(project / "gate.pdf").pages:
        at_height = defaultdict(str)

        def visit(text, cm, tm, *_, at_height=at_height):
            at_height[round(tm[5] + cm[5], 1)] += "".join(text.split())

        page.extract_text(visitor_text=visit)
        for line in at_height.values():
            for tag in set(re.findall(r"Q\d{3}Z", line)):
                found[tag].append(line.replace(tag, ""))
    return found


@pytest.mark.parametrize("wrapper", WRAPPERS)
def test_blocks_start_a_line(lines, wrapper):
    wrong = {}
    for (name, body, place), tag in CASES.items():
        if name != wrapper:
            continue
        for block in ("HEAD", "RAWX"):
            first = {"HEAD": "rubric-first", "RAWX": "raw-first"}[block]
            (line,) = (line for line in lines[tag] if block in line)
            behind_a_mark = body == first and wrapper in BEHIND_A_MARK
            # An "x" is the other cell of the row.
            if line.strip("x") != block and not behind_a_mark:
                wrong[body, place, block] = line
        if not any("End" in line and "ROLESUBICONtail." in line for line in lines[tag]):
            wrong[body, place] = lines[tag]
    assert not wrong


def test_first_block_stands_beside_the_mark(lines):
    """A block at the start of a list item has no space above it."""
    for block, body in (("HEAD", "rubric-first"), ("RAWX", "raw-first")):
        for place in ("top", "item"):
            tag = CASES["list", body, place]
            (line,) = (line for line in lines[tag] if block in line)
            assert re.fullmatch(rf"\W{block}", line)


def test_field_line_stays_together(project):
    text = pypdf.PdfReader(project / "gate.pdf").pages[-1].extract_text()
    assert "FieldROLEICONSUBtail." in "".join(text.split())


def test_no_break_is_written_twice_or_first(project):
    code = (project / "index.typ").read_text(encoding="utf-8")
    assert not re.search(r"parbreak\(\)\s*parbreak\(\)", code)
    assert not re.search(r"\{\s*parbreak\(\)\s*(strong|\[RAWX)", code)
