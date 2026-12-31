"""The cells in the columns of ``:stub-columns:`` are bold in the PDF (#279)."""

import re
import subprocess
import sys
from pathlib import Path

import pypdf
import pytest
from docutils import nodes

from typsphinx.translator import TypstTranslator

FIXTURE = Path(__file__).parent / "fixtures" / "stub_columns_render_gate"


def _build(out: Path, *options: str) -> dict[str, str]:
    """Build the fixture; return the font of each Stub.../Plain... word."""
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "-b", "typstpdf", *options]
        + [str(FIXTURE), str(out)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr

    fonts: dict[str, str] = {}

    def visit(text, _cm, _tm, font, _size):
        for word in re.findall(r"(?:Stub|Plain)[A-Z]\w+", text):
            fonts[word] = str(font["/BaseFont"])

    for page in pypdf.PdfReader(out / "book.pdf").pages:
        page.extract_text(visitor_text=visit)
    return fonts


@pytest.fixture(scope="module")
def default_build(tmp_path_factory):
    out = tmp_path_factory.mktemp("stub") / "out"
    return _build(out), (out / "index.typ").read_text(encoding="utf-8")


def _expected_words() -> set[str]:
    source = (FIXTURE / "index.rst").read_text(encoding="utf-8")
    return set(re.findall(r"(?:Stub|Plain)[A-Z]\w+", source))


def test_only_the_cells_of_stub_columns_are_bold(default_build):
    fonts, _ = default_build
    assert set(fonts) == _expected_words()
    bold = {word for word, font in fonts.items() if "Bold" in font}
    assert bold == {word for word in fonts if word.startswith("Stub")}


def test_a_table_without_stub_columns_is_unchanged(default_build):
    _, typ = default_build
    assert (
        "\n\ntable(\n"
        "  columns: (50fr, 50fr),\n"
        "  table.header(\n"
        '    {par({text("PlainNoStubA")})},\n'
        '    {par({text("PlainNoStubB")})},\n'
        "  ),\n"
        '  {par({text("PlainNoStubC")})},\n'
        '  {par({text("PlainNoStubD")})},\n'
        ")\n"
    ) in typ


def test_a_template_can_change_the_style(tmp_path):
    fonts = _build(
        tmp_path / "out",
        "-D",
        "typst_template=_typst/italic.typ",
        "-D",
        "typst_template_function=project",
    )
    assert set(fonts) == _expected_words()
    assert not [word for word, font in fonts.items() if "Bold" in font]
    # The font for literals has no italic face.
    italic = {word for word, font in fonts.items() if "Italic" in font}
    assert italic == {w for w in fonts if w.startswith("Stub")} - {"StubLiteral"}


def test_the_cells_are_bold_with_a_template_from_typst_universe(tmp_path):
    fonts = _build(
        tmp_path / "out",
        "-D",
        "typst_template_package=@preview/charged-ieee:0.1.4",
        "-D",
        "typst_template_function=ieee",
    )
    bold = {word for word, font in fonts.items() if re.search("Bold|Medi", font)}
    assert bold == {word for word in fonts if word.startswith("Stub")}
    assert len(bold) > 10


def _tgroup(stubs: list[bool], *parts: nodes.Element) -> nodes.tgroup:
    colspecs = [nodes.colspec(colwidth=1, **({"stub": 1} if s else {})) for s in stubs]
    return nodes.tgroup("", *colspecs, *parts, cols=len(stubs))


def _row(*cells: tuple[str, int, int]) -> nodes.row:
    """Build a row from (name, morerows, morecols)."""
    return nodes.row(
        "",
        *(
            nodes.entry("", nodes.paragraph("", name), morerows=rows, morecols=cols)
            for name, rows, cols in cells
        ),
    )


@pytest.mark.parametrize(
    ("stubs", "expected"),
    [
        ([True, False, False], ["head", "tall", "wide", "last"]),
        ([True, True, False], ["head", "h2", "tall", "b", "d", "wide", "last", "l2"]),
        ([False, False, False], []),
    ],
)
def test_spanning_cells_shift_the_columns(stubs, expected):
    group = _tgroup(
        stubs,
        nodes.thead("", _row(("head", 0, 0), ("h2", 0, 1))),
        nodes.tbody(
            "",
            _row(("tall", 1, 0), ("b", 0, 0), ("c", 0, 0)),
            _row(("d", 0, 0), ("e", 0, 0)),
            _row(("wide", 0, 1), ("f", 0, 0)),
            _row(("last", 0, 0), ("l2", 0, 0), ("l3", 0, 0)),
        ),
    )
    found = TypstTranslator._find_stub_entries(group)
    assert [entry.astext() for entry in found] == expected
