"""
Gate for the numbers of figures, tables, code blocks and equations in a table header.

Typst lays the header of a long table out again on each page and used to count what
stands in it each time. The gate reads the PDF: an item in a header has one number on
all pages, the items after the table continue from it, and all numbers are those that
Sphinx prints for ``:numref:`` and ``:eq:``. A figure without a caption has no number.
"""

import base64
import re
import subprocess
import sys
from collections import defaultdict
from functools import partial
from pathlib import Path
from textwrap import indent

import pytest

typst = pytest.importorskip("typst")
pypdf = pytest.importorskip("pypdf")

CONF = """\
project = "gate"
author = "gate"
language = "en"
extensions = ["typsphinx", "sphinx.ext.graphviz"]
numfig = True
smartquotes = False
exclude_patterns = ["_*"]
typst_document_templates = {{
    name: {{"template": f"_{{name}}/{{name}}.typ"}} for name in ("lists", "own")
}}
typst_documents = {documents!r}
"""

#: Numbers equations, prints the lists, and lets a table with a caption continue on the
#: next page, which the bundled template does not.
LISTS = """\
#let project(title: "", authors: (), date: none, body, ..rest) = {
  set page(width: 14cm, height: 12cm)
  set math.equation(numbering: "(1)")
  show figure.where(kind: table): set block(breakable: true)
  outline(target: figure.where(kind: image), title: "Figures")
  outline(target: figure.where(kind: table), title: "Tables")
  outline(target: figure.where(kind: raw), title: "Code")
  pagebreak()
  counter(page).update(1)
  body
}
"""

#: Numbers figures per chapter, with a function, and changes them by a show rule.
OWN = """\
#let project(title: "", authors: (), date: none, body, ..rest) = {
  set page(width: 14cm, height: 12cm)
  set heading(numbering: "1.")
  set figure(numbering: n => numbering("1-1", counter(heading).get().first(), n))
  show heading.where(level: 1): it => {
    counter(figure.where(kind: image)).update(0)
    it
  }
  show figure: it => block(stroke: 1pt, inset: 2pt, it)
  show figure: set block(breakable: true)
  body
}
"""

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6"
    "kgAAAABJRU5ErkJggg=="
)


def figure(name: str) -> str:
    return f".. figure:: dot.png\n   :name: {name}\n   :height: 5\n\n   {name}\n"


def diagram(name: str) -> str:
    return f".. digraph:: d\n   :caption: {name}\n   :name: {name}\n\n   a;\n"


def code(name: str) -> str:
    return f".. code-block:: c\n   :caption: {name}\n   :name: {name}\n\n   x;\n"


def equation(name: str) -> str:
    return f".. math:: a = b\n   :label: {name}\n"


def table(rows: list[list[str]], headers: int = 1, name: str = "") -> str:
    lines = [f".. list-table:: {name}".rstrip(), f"   :header-rows: {headers}"]
    lines += [f"   :name: {name}", ""] if name else [""]
    for row in rows:
        for column, cell in enumerate(row):
            text = indent(cell.strip(), "       ").lstrip()
            lines.append(f"   {' ' if column else '*'} - {text}")
    return "\n".join(lines) + "\n"


def long_table(
    header: list[str], rows: int, body: dict[int, str] | None = None, name: str = ""
) -> str:
    cells = [
        [f"row{row}", (body or {}).get(row, "x")] + ["x"] * (len(header) - 2)
        for row in range(rows)
    ]
    return table([header, *cells], name=name)


#: Joined by a toctree in this order. ``Xn`` in a name is what follows the table.
CASES = {
    "onepage": [
        figure("Aa"),
        long_table([figure("Ab"), code("Ac")], 2),
        figure("Ad"),
        code("Ae"),
    ],
    "threepages": [
        long_table(
            [
                figure("Ba"),
                diagram("Bb"),
                code("Bc"),
                table([["h"], ["x"]], name="Bd"),
                equation("Be"),
            ],
            45,
        ),
        figure("Bf"),
        code("Bg"),
        table([["h"], ["x"]], name="Bh"),
        equation("Bi"),
    ],
    "row": [
        long_table([figure("Ca"), "two"], 30, {5: figure("Cb"), 20: figure("Cc")}),
        long_table([figure("Cd"), "two"], 30, {25: figure("Ce"), 28: figure("Cf")}),
        long_table([figure("Cg"), "two"], 14),
        figure("Ch"),
    ],
    "headers": [
        table(
            [
                [figure("Da") + "\n" + figure("Db"), "two"],
                ["one", figure("Dc")],
                *[["x", "y"]] * 30,
            ],
            headers=2,
        ),
        figure("Dd"),
        # A table in a header whose own header has the figure.
        long_table([table([[figure("De")], [figure("Df")]], name="Dg"), "two"], 40),
        figure("Dh"),
        table([["h"], ["x"]], name="Di"),
    ],
    "nested": [
        long_table(
            [figure("Ea"), "two"],
            6,
            {
                1: long_table([figure("Eb"), "in"], 40, {30: figure("Ec")}),
                3: figure("Ed"),
                4: long_table([code("Ee"), figure("Ef")], 30),
            },
        ),
        figure("Eg"),
        code("Eh"),
    ],
    "diagrams": [
        long_table(
            [figure("Fa"), equation("Fb")],
            40,
            {5: diagram("Fc"), 30: ".. digraph:: d\n\n   a;\n"},
        ),
        figure("Fd"),
        equation("Fe"),
    ],
    "captioned": [
        long_table([figure("Ga"), table([["h"], ["x"]], name="Gb")], 40, name="Gc"),
        table([["h"], ["x"]], name="Gd"),
        figure("Ge"),
    ],
}

#: Items in headers, by the least number of pages that show them.
PAGES = {
    "Ab": 1, "Ac": 1, "Ba": 3, "Bb": 3, "Bc": 3, "Bd": 3, "Ca": 3, "Cd": 3, "Cg": 2,
    "Da": 3, "Db": 3, "Dc": 3, "De": 3, "Df": 3, "Dg": 3, "Ea": 5, "Eb": 3, "Ee": 3,
    "Ef": 3, "Fa": 3, "Ga": 3, "Gb": 3,
}  # fmt: skip

KINDS = {"Figure": "Fig.", "Table": "Table", "Listing": "Listing"}


def document(title: str, blocks: list[str]) -> str:
    source = "\n".join([title, "=" * len(title), "", *blocks])
    numbered = re.findall(r":name: (\w+)", source)
    equations = re.findall(r":label: (\w+)", source)
    lines = [f"| see {name} is :numref:`{name}` end" for name in numbered]
    lines += [f"| see {name} is :eq:`{name}` end" for name in equations]
    return f"{source}\n\n.. raw:: typst\n\n   pagebreak()\n\n" + "\n".join(lines) + "\n"


@pytest.fixture(scope="module")
def build(tmp_path_factory):
    """Write a project, build it with ``typstpdf`` and return the output directory."""

    def run(documents: dict[str, str], entries: list[tuple], deps: str = "") -> Path:
        source = tmp_path_factory.mktemp("numbers")
        for name, text in documents.items():
            (source / f"{name}.rst").write_text(text, encoding="utf-8")
        for name, text in {"lists": LISTS, "own": OWN}.items():
            (source / f"_{name}").mkdir()
            (source / f"_{name}/{name}.typ").write_text(text, encoding="utf-8")
        (source / "dot.png").write_bytes(PNG)
        conf = CONF.format(documents=entries)
        if deps:
            (source / "_deps.typ").write_text(deps, encoding="utf-8")
            conf += 'typst_dependencies = "_deps.typ"\n'
        (source / "conf.py").write_text(conf, encoding="utf-8")
        out = source / "_out"
        command = [sys.executable, "-m", "sphinx", "-b", "typstpdf", source, out]
        result = subprocess.run(command, capture_output=True, text=True, timeout=300)
        output = result.stdout + result.stderr
        assert result.returncode == 0, output
        assert "converge" not in output
        return out

    return run


def compiler_warnings(out: Path, name: str) -> list[str]:
    """Return what the compiler warns about, which typsphinx does not print."""
    _, warnings = typst.compile_with_warnings(str(out / f"{name}.typ"), root=str(out))
    return [str(warning) for warning in warnings]


def pages(out: Path, name: str) -> list[str]:
    reader = pypdf.PdfReader(out / f"{name}.pdf")
    return [" ".join(page.extract_text().split()) for page in reader.pages]


def captions(texts: list[str], number: str = r"\d+") -> dict[str, list[str]]:
    """Return for each caption its kind and number on every page that shows it."""
    found = defaultdict(list)
    for text in texts:
        for label, name in re.findall(
            rf"((?:Figure|Table|Listing) {number}): ([A-Z][a-z])\b", text
        ):
            found[name].append(label)
    return dict(found)


@pytest.fixture(scope="module")
def joined(build):
    """All cases in one PDF, and the first ones once more by themselves."""
    documents = {name: document(name, blocks) for name, blocks in CASES.items()}
    toctree = "".join(f"   {name}\n" for name in CASES)
    documents["index"] = f"Gate\n====\n\n.. toctree::\n\n{toctree}"
    entries = [
        ("index", "all", "All", "gate", "lists"),
        ("onepage", "again", "Again", "gate", "lists"),
    ]
    return build(documents, entries)


def test_numbers_are_those_of_sphinx(joined):
    """Every number stays the same on all pages and equals its reference."""
    texts = pages(joined, "all")
    body = next(i for i, text in enumerate(texts) if "row0" in text)
    printed = captions(texts[body:])
    joined_text = " ".join(texts)
    references = dict(re.findall(r"see (\w+) is (\w+\.? \d+) end", joined_text))
    assert len(references) == sum(
        len(re.findall(":name:", "\n".join(blocks))) for blocks in CASES.values()
    )
    assert printed.keys() == references.keys()
    for name, reference in references.items():
        (label,) = set(printed[name])
        kind, number = label.split()
        assert f"{KINDS[kind]} {number}" == reference, name
        assert len(printed[name]) >= PAGES.get(name, 1), name
        if name not in PAGES or PAGES[name] < 3:
            # Also a table on exactly one or two pages.
            assert len(printed[name]) == PAGES.get(name, 1), name


def test_equation_numbers(joined):
    texts = pages(joined, "all")
    references = dict(re.findall(r"see (\w+) is \((\d+)\) end", " ".join(texts)))
    assert references == {"Be": "1", "Bi": "2", "Fb": "3", "Fe": "4"}
    printed = [
        number
        for text in texts
        if "see " not in text
        for number in re.findall(r"\((\d+)\)", text)
    ]
    assert sorted(set(printed)) == ["1", "2", "3", "4"]
    assert printed == sorted(printed)
    assert min(printed.count("1"), printed.count("3")) >= 3
    assert printed.count("2") == printed.count("4") == 1


def test_lists_show_each_item_once(joined):
    """The page in the list is the one on which the table starts."""
    texts = pages(joined, "all")
    body = next(i for i, text in enumerate(texts) if "row0" in text)
    listed = re.findall(
        r"((?:Figure|Table|Listing) \d+) ([A-Z][a-z])[ .]+(\d+)", " ".join(texts[:body])
    )
    printed = captions(texts[body:])
    assert sorted(name for _, name, _ in listed) == sorted(printed)
    for label, name, page in listed:
        assert label == printed[name][0]
        if name not in PAGES:
            continue
        assert f"{label}: {name}" in texts[body + int(page) - 1]
        assert f"{label}: {name}" not in " ".join(texts[body : body + int(page) - 1])


def test_compiler_has_no_warnings(joined):
    assert compiler_warnings(joined, "all") == []


def test_document_in_a_second_entry(joined):
    printed = captions(pages(joined, "again"))
    assert set(printed["Ad"]) == {"Figure 3"}
    assert set(printed["Ae"]) == {"Listing 2"}


@pytest.mark.parametrize("name", ["plain", "own"])
def test_other_templates(others, name):
    """The bundled template, and one with its own numbers, show rules and resets."""
    assert compiler_warnings(others, name) == []
    texts = pages(others, name)
    # The copies of the header are what changes; a figure without a caption does not count.
    chapter = {"plain": "", "own": "1-"}[name]
    printed = captions(texts, r"(?:\d-)?\d+")
    assert set(printed["Ha"]) == {f"Figure {chapter}1"}
    assert len(printed["Ha"]) >= 2
    assert printed["Hb"] == [f"Figure {chapter}2"]
    second = {"plain": 3, "own": "2-1"}[name]
    assert set(printed["Hc"]) == {f"Figure {second}"}
    assert len(printed["Hc"]) >= 2
    assert not any("(1)" in text for text in texts if "see " not in text)


@pytest.fixture(scope="module")
def others(build):
    blocks = [
        long_table([figure("Ha"), ".. figure:: dot.png\n", equation("Hx")], 90),
        figure("Hb"),
        "Second\n======\n",
        long_table([figure("Hc"), "two"], 90),
    ]
    entries = [
        ("index", "plain", "Plain", "gate"),
        ("index", "own", "Own", "gate", "own"),
    ]
    return build({"index": document("First", blocks)}, entries)


def test_own_dependencies_file(build, others):
    """The numbers need nothing from the file, which a project can replace."""
    default = (others / "_typsphinx/deps.typ").read_text(encoding="utf-8")
    source = f"// mine\n{default}"
    blocks = [long_table([figure("Ia"), "two"], 90), figure("Ib")]
    out = build({"index": document("T", blocks)}, [("index", "pdf", "T", "g")], source)
    assert (out / "_typsphinx/deps.typ").read_text(encoding="utf-8") == source
    printed = captions(pages(out, "pdf"))
    assert set(printed["Ia"]) == {"Figure 1"}
    assert len(printed["Ia"]) >= 3
    assert printed["Ib"] == ["Figure 2"]


def test_starts_anywhere_on_the_page(build):
    """Also where the header moves to the next page because no row fits below it."""
    blocks = []
    for number in range(24):
        letter = "KLMNOPQRSTUVWXYZABCDEFGH"[number]
        lead = f".. raw:: typst\n\n   {{pagebreak(weak: true)\n   v({number * 4}mm)}}\n"
        blocks += [lead, long_table([figure(f"{letter}a"), "two"], 14)]
    blocks.append(figure("Ja"))
    entries = [("index", "pdf", "T", "g", "lists")]
    out = build({"index": document("T", blocks)}, entries)
    assert compiler_warnings(out, "pdf") == []
    texts = pages(out, "pdf")
    body = next(i for i, text in enumerate(texts) if "row0" in text)
    printed = captions(texts[body:])
    numbers = [set(labels) for labels in printed.values()]
    assert numbers == [{f"Figure {n}"} for n in range(1, 26)]


def test_header_keeps_its_height(build):
    """What counts the numbers takes no space and makes no paragraph."""
    blocks = [
        long_table([figure("La"), equation("Lx")], 60),
        figure("Lb"),
        grid(
            [
                [figure("Lc"), figure("Ld")],
                ["", "row60"],
                ["text\n\n" + figure("Le"), figure("Lf") + "\ntext"],
                ["", "row61"],
                ["x", "row62"],
            ],
            {(0, 0): 2, (2, 0): 2},
            2,
        ),
    ]
    out = build({"index": document("T", blocks)}, [("index", "pdf", "T", "g")])
    content = out / "index.typ"
    code = content.read_text(encoding="utf-8")

    def rows() -> list[tuple[int, float]]:
        found = []

        def visit(page, text, cm, tm, *_):
            if re.fullmatch(r"row\d+", text.strip()):
                found.append((page, round(tm[5] + cm[5], 2)))

        pdf = out / "rows.pdf"
        typst.compile(str(out / "pdf.typ"), output=str(pdf), root=str(out))
        for page, content_page in enumerate(pypdf.PdfReader(pdf).pages):
            content_page.extract_text(visitor_text=partial(visit, page))
        return found

    before = rows()
    plain, count = re.subn(r'typsphinx-repeated\("[^"]*", ', "((it) => it)(", code)
    assert count == 4
    plain, count = re.subn(r'typsphinx-ordered\("[^"]*", \d+, ', "((it) => it)(", plain)
    assert count == 4
    content.write_text(plain, encoding="utf-8")
    assert len(before) == 63
    assert before == rows()


def test_other_tables_are_unchanged(build):
    """Nothing is written where the header holds nothing that has a number."""
    blocks = [
        long_table(["head", ".. image:: dot.png\n"], 2, {1: figure("Ma")}),
        long_table(["head", ":math:`x`"], 2, name="Mb"),
        long_table([".. code-block:: c\n\n   x;\n", "two"], 2),
    ]
    out = build({"index": document("T", blocks)}, [("index", "pdf", "T", "g")])
    assert "typsphinx-repeated" not in (out / "index.typ").read_text(encoding="utf-8")


def grid(rows: list[list[str]], spans: dict[tuple[int, int], int], headers: int) -> str:
    """Return a grid table; ``spans`` has the rows that a cell takes by its place."""
    width = 40
    columns = len(rows[0])
    covered = {
        (row + more, column)
        for (row, column), span in spans.items()
        for more in range(1, span)
    }
    height = max(len(cell.splitlines()) for row in rows for cell in row) + 1
    lines = ["+" + ("-" * width + "+") * columns]
    for index, row in enumerate(rows):
        cells = [cell.splitlines() for cell in row]
        for line in range(height):
            texts = [cell[line] if line < len(cell) else "" for cell in cells]
            lines.append("|" + "".join(f" {text:<{width - 1}}|" for text in texts))
        rule = "=" if index == headers - 1 else "-"
        line_below = "".join(
            (" " if (index + 1, column) in covered else rule) * width + "+"
            for column in range(columns)
        )
        edge = "|" if (index + 1, 0) in covered else "+"
        lines.append(edge + line_below)
    return "\n".join(lines) + "\n"


def test_cells_that_span_rows(build):
    """Typst counts a cell that spans rows after others that follow it."""
    header = {(0, 0): 2}
    rest = [["x", "y"]] * 30
    nested = grid([[figure("Pa"), figure("Pb")], ["", "t"], ["x", "y"]], header, 2)
    blocks = [
        # The example of the issue, on one page and on several.
        grid([[figure("Na"), figure("Nb")], ["", "t"], ["x", "y"]], header, 2),
        grid(
            [
                [figure("Nc") + "\n" + code("Nd"), code("Ne")],
                ["", figure("Nf") + "\n" + equation("Nx")],
                [figure("Ng"), "y"],
                *rest,
                [figure("Nh"), "y"],
            ],
            header,
            2,
        ),
        # In the body, with spans of different length that start and end anywhere.
        grid(
            [
                ["head", "head", "head"],
                [figure("Oa"), figure("Ob"), figure("Oc")],
                ["", "", figure("Od")],
                ["", figure("Oe"), equation("Ox")],
                [figure("Of"), figure("Og"), "x"],
                ["", figure("Oh"), "x"],
            ],
            {(1, 0): 3, (1, 1): 2, (4, 0): 2},
            1,
        ),
        # A table in a repeated header, and one in a cell that spans rows.
        long_table([nested, figure("Pc")], 40),
        table([[figure("Pd"), "two"], [nested.replace("P", "Q"), figure("Pe")]]),
        # The cells with a diagram are laid out in a function.
        grid([[diagram("Ra"), figure("Rb")], ["", diagram("Rc")], *rest], header, 2),
        figure("Rd"),
        equation("Ry"),
    ]
    entries = [("index", "pdf", "T", "g", "lists")]
    out = build({"index": document("T", blocks)}, entries)
    assert compiler_warnings(out, "pdf") == []
    # The node of a diagram can follow a caption without a space.
    texts = [
        text.replace("\N{MATHEMATICAL ITALIC SMALL A}", " ")
        for text in pages(out, "pdf")
    ]
    body = next(i for i, text in enumerate(texts) if "Figure 1: Na" in text)
    printed = captions(texts[body:])
    joined_text = " ".join(texts)
    references = dict(re.findall(r"see (\w+) is (\w+\.? \d+) end", joined_text))
    assert len(references) == 27
    assert printed.keys() == references.keys()
    for name, reference in references.items():
        (label,) = set(printed[name])
        kind, number = label.split()
        assert f"{KINDS[kind]} {number}" == reference, name
    for name in ("Nc", "Nd", "Ne", "Nf", "Pa", "Pb", "Pc", "Ra", "Rb", "Rc"):
        assert len(printed[name]) >= 2, name
    equations = re.findall(r"see (\w+) is \((\d+)\) end", joined_text)
    assert equations == [("Nx", "1"), ("Ox", "2"), ("Ry", "3")]


def test_span_without_other_numbers_is_unchanged(build):
    """A cell that spans rows needs nothing if no other cell has a number."""
    blocks = [grid([["h", "h"], [figure("Sa"), "x"], ["", "y"]], {(1, 0): 2}, 1)]
    out = build({"index": document("T", blocks)}, [("index", "pdf", "T", "g")])
    assert "typsphinx-ordered" not in (out / "index.typ").read_text(encoding="utf-8")


#: Figures that Sphinx does not number, because their captions are missing or no text.
UNNUMBERED = {
    "plain": ".. figure:: dot.png\n",
    "target": ".. _plain:\n\n.. figure:: dot.png\n",
    "width": ".. figure:: dot.png\n   :figwidth: 50%\n",
    "target-width": ".. _plain:\n\n.. figure:: dot.png\n   :figwidth: 50%\n",
    "legend": ".. figure:: dot.png\n\n   ..\n\n   The legend\n",
    "image": ".. |dot| image:: dot.png\n\n.. figure:: dot.png\n\n   |dot|\n",
}


def test_figure_without_a_caption_is_not_counted(build):
    blocks = {
        name: [figure("Ma"), block, figure("Mb")] for name, block in UNNUMBERED.items()
    }
    # A figure with a caption in the legend of one without still counts.
    nested = ".. figure:: dot.png\n\n   ..\n\n" + indent(figure("Mb"), "   ")
    blocks["nested"] = [figure("Ma"), nested]
    documents = {name: document("T", parts) for name, parts in blocks.items()}
    documents["index"] = "Gate\n====\n"
    out = build(
        documents, [(name, f"{name}-pdf", "T", "g", "lists") for name in blocks]
    )
    for name in blocks:
        assert compiler_warnings(out, f"{name}-pdf") == [], name
        texts = pages(out, f"{name}-pdf")
        assert captions(texts) == {"Ma": ["Figure 1"], "Mb": ["Figure 2"]}, name
        # Also in the list of figures, which has an entry only for these two.
        assert re.findall(r"Figure (\d+)", texts[0]) == ["1", "2"], name
        body = " ".join(texts[1:])
        assert len(re.findall(r"Figure \d+", body)) == 2, name
