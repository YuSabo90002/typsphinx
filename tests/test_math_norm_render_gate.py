r"""
Render gate for norms and ``gather*`` in formulas (mitex 0.2.8).

With mitex 0.2.7 ``\lVert`` and ``\rVert`` were two single bars of a fixed height, and
``gather*`` stopped the build. Each test here reads a real ``typstpdf`` build. The text
of the PDF tells one double bar (U+2016) from two single ones. It does not tell the
size, so that is measured on the SVG that Typst draws from the same ``.typ`` file.

``\|`` was right before. It is compared with a build that pins mitex 0.2.7, which
``tests/conftest.py`` fetches because the fixture ``typst_dependencies_override`` pins it
too.
"""

import re
import subprocess
import sys
import unicodedata
from itertools import pairwise
from pathlib import Path
from typing import NamedTuple

import pytest

from typsphinx.typst_deps import render_default_deps

try:
    import typst

    TYPST_AVAILABLE = True
except ImportError:
    TYPST_AVAILABLE = False

try:
    import pypdf

    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False

pytestmark = pytest.mark.skipif(
    not (TYPST_AVAILABLE and PYPDF_AVAILABLE),
    reason="typst and pypdf are required for the norm render gate",
)

DOUBLE_BAR = "\N{DOUBLE VERTICAL LINE}"
# What stands between the letters A and B of a formula, and its letters in the PDF.
FRACTION = r"\frac{\frac{a}{b}}{\frac{c}{d}}"
FORMULAS = {
    "plain": (r"\lVert x \rVert", "x"),
    "plain-fraction": (rf"\lVert {FRACTION} \rVert", "abcd"),
    "left": (r"\left\lVert x \right\rVert", "x"),
    "left-fraction": (rf"\left\lVert {FRACTION} \right\rVert", "abcd"),
    "bigl": (r"\bigl\lVert x \bigr\rVert", "x"),
    "Biggl": (r"\Biggl\lVert x \Biggr\rVert", "x"),
    "pipe": (r"\| x \|", "x"),
    "pipe-left-fraction": (rf"\left\| {FRACTION} \right\|", "abcd"),
}
NORMS = [name for name in FORMULAS if not name.startswith("pipe")]

GATHER = """\
.. math::
   :nowrap:

   \\begin{gather*}
   p = q \\\\
   r + s = t
   \\end{gather*}
"""


class Glyph(NamedTuple):
    """One character of the page: its place in points, and its outline."""

    char: str
    x: float
    y: float
    outline: str

    @property
    def height(self) -> float:
        """The height of the outline, which Typst writes with relative commands."""
        y, start, ys = 0.0, 0.0, []
        for command, numbers in re.findall(r"([a-zA-Z])([^a-zA-Z]*)", self.outline):
            if command == "Z":
                y = start
            elif command in "mlcv":
                y += float(numbers.split()[-1])
                ys.append(y)
                if command == "m":
                    start = y
            else:
                assert command == "h" or f"{command}{numbers}" == "M 0 0", self.outline
        # The first two are the start (0, 0) and the move to the outline.
        return max(ys) - min(ys)


def _build(root: Path, body: str, deps: str | None = None) -> Path:
    """Build a project with one page; return its output directory."""
    root.mkdir()
    conf = (
        'project = "Norms"\n'
        'extensions = ["typsphinx"]\n'
        'typst_documents = [("index", "out.typ", "Norms", "Author")]\n'
    )
    if deps is not None:
        (root / "my-deps.typ").write_text(deps, encoding="utf-8")
        conf += 'typst_dependencies = "my-deps.typ"\n'
    (root / "conf.py").write_text(conf, encoding="utf-8")
    (root / "index.rst").write_text(f"Norms\n=====\n\n{body}", encoding="utf-8")
    out = root / "_build"
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-q", "-b", "typstpdf", str(root), str(out)],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return out


def _text(out: Path) -> str:
    """The last page of the PDF without spaces, with ordinary letters instead of italic ones."""
    text = pypdf.PdfReader(out / "out.pdf").pages[-1].extract_text()
    return "".join(unicodedata.normalize("NFKC", text).split())


def _formulas(out: Path) -> dict[str, list[Glyph]]:
    """The glyphs of each formula, from its A to its B."""
    pages = typst.compile(str(out / "out.typ"), root=str(out), format="svg")
    svg = (pages[-1] if isinstance(pages, list) else pages).decode("utf-8")
    outlines = dict(re.findall(r'<symbol id="(\w+)"[^>]*><path d="([^"]*)"', svg))
    drawn = [
        (float(x) + float(dx), float(y), outlines[key])
        for x, y, uses in re.findall(
            r'<g transform="matrix\(1 0 0 -1 (\S+) (\S+)\)">((?:<use [^>]*/>)+)', svg
        )
        for key, dx in re.findall(r'xlink:href="#(\w+)" x="([^"]+)"', uses)
    ]
    text = _text(out)
    assert len(text) == len(drawn), text
    glyphs = [Glyph(char, *place) for char, place in zip(text, drawn, strict=True)]
    starts = [i for i, glyph in enumerate(glyphs) if glyph.char == "A"]
    ends = [i for i, glyph in enumerate(glyphs) if glyph.char == "B"]
    return {
        name: glyphs[start : end + 1]
        for name, start, end in zip(FORMULAS, starts, ends, strict=True)
    }


NORM_PAGE = "\n".join(f".. math:: A {tex} B\n" for tex, _ in FORMULAS.values())


@pytest.fixture(scope="module")
def formulas(tmp_path_factory) -> dict[str, list[Glyph]]:
    return _formulas(_build(tmp_path_factory.mktemp("norm") / "new", NORM_PAGE))


@pytest.fixture(scope="module")
def old_formulas(tmp_path_factory) -> dict[str, list[Glyph]]:
    deps, count = re.subn(
        r"@preview/mitex:[\d.]+", "@preview/mitex:0.2.7", render_default_deps()
    )
    assert count == 1
    return _formulas(_build(tmp_path_factory.mktemp("norm") / "old", NORM_PAGE, deps))


def _bar_heights(formula: list[Glyph]) -> tuple[float, float]:
    left, right = formula[1], formula[-2]
    assert left.char == right.char == DOUBLE_BAR
    return left.height, right.height


@pytest.mark.parametrize("name", FORMULAS)
def test_a_norm_has_one_double_bar_on_each_side(formulas, name) -> None:
    letters = FORMULAS[name][1]
    text = "".join(glyph.char for glyph in formulas[name])
    assert text == f"A{DOUBLE_BAR}{letters}{DOUBLE_BAR}B"


def test_both_bars_of_a_norm_are_equally_high(formulas) -> None:
    for name in FORMULAS:
        left, right = _bar_heights(formulas[name])
        assert left == right, name


def test_the_bars_grow(formulas) -> None:
    heights = {name: _bar_heights(formulas[name])[0] for name in NORMS}
    steps = [heights[name] for name in ("plain", "bigl", "left-fraction", "Biggl")]
    assert all(low * 1.2 < high for low, high in pairwise(steps)), heights
    # Nothing to enclose, or no \left: the normal size.
    assert heights["left"] == heights["plain-fraction"] == heights["plain"], heights


def test_the_bars_reach_over_a_fraction(formulas) -> None:
    formula = formulas["left-fraction"]
    baselines = [glyph.y for glyph in formula[2:-2]]
    assert _bar_heights(formula)[0] > max(baselines) - min(baselines)


@pytest.mark.parametrize("name", ["pipe", "pipe-left-fraction"])
def test_a_pipe_norm_looks_as_before(formulas, old_formulas, name) -> None:
    def shape(formula: list[Glyph]) -> list[tuple[str, float, float, str]]:
        x, y = formula[0].x, formula[0].y
        return [
            (g.char, round(g.x - x, 3), round(g.y - y, 3), g.outline) for g in formula
        ]

    assert shape(formulas[name]) == shape(old_formulas[name])


def test_gather_star_shows_every_line(tmp_path) -> None:
    assert "Normsp=qr+s=t" in _text(_build(tmp_path / "gather", GATHER))
