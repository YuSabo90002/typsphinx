"""
Render gate for the styles in the template of ``examples/advanced`` (#306).

The ``show`` and ``set`` rules were at the top level of ``custom.typ``. Typst
does not apply the rules of an imported file to the document that imports it, so
the PDF had none of the styles. The presence of a rule in the template proves
nothing, so the gate reads the sizes, colors and positions from the PDF.

The second test covers every template that users copy: none of them may have a
rule at the top level.
"""

import re
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("typst")
pypdf = pytest.importorskip("pypdf")

REPO_ROOT = Path(__file__).resolve().parents[1]
ADVANCED_DIR = REPO_ROOT / "examples" / "advanced"

TEMPLATES = [
    REPO_ROOT / "typsphinx" / "templates" / "base.typ",
    *sorted((REPO_ROOT / "docs" / "source" / "_typst").rglob("*.typ")),
    *sorted((REPO_ROOT / "examples").glob("**/_typst/**/*.typ")),
]

BLACK = (0.0,)
PRIMARY = (0.0, 0.4, 0.8)  # rgb(0, 102, 204)
PRIMARY_LIGHT = (0.2, 0.52, 0.84)  # primary-color.lighten(20%)

LEFT_MARGIN = 72 / 2.54 * 2.5  # 2.5cm
FONT_SIZE = 11


def _read_runs(page) -> list[tuple[float, tuple[float, ...], float, float]]:
    """Return font size, fill color, x and y of each text run of the page."""
    runs = []
    fill: tuple[float, ...] = BLACK
    size = 0.0
    saved = []

    def visit(operator, operands, cm, tm):
        nonlocal fill, size
        if operator == b"q":
            saved.append((fill, size))
        elif operator == b"Q":
            fill, size = saved.pop()
        elif operator in (b"g", b"rg", b"sc", b"scn"):
            # The operand of a gradient is a name, not a number
            fill = tuple(
                round(float(value), 2) for value in operands if value != str(value)
            )
        elif operator == b"Tf":
            size = float(operands[1])
        elif operator in (b"Tj", b"TJ"):
            x = tm[4] * cm[0] + tm[5] * cm[2] + cm[4]
            y = tm[4] * cm[1] + tm[5] * cm[3] + cm[5]
            runs.append((round(size, 1), fill, x, y))

    page.extract_text(visitor_operand_before=visit)
    return runs


@pytest.fixture(scope="module")
def body_runs(tmp_path_factory):
    """The text runs behind the title page and the table of contents."""
    out = tmp_path_factory.mktemp("advanced")
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-b", "typstpdf", str(ADVANCED_DIR), str(out)],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    pages = pypdf.PdfReader(str(out / "advanced-example.pdf")).pages[2:]
    return [run for page in pages for run in _read_runs(page)]


def test_headings_have_the_size_and_color_of_the_template(body_runs):
    # Nothing else in the body is larger than 13pt
    styles = {(size, fill) for size, fill, _, _ in body_runs if size > 13}
    assert styles == {(20, PRIMARY), (16, PRIMARY_LIGHT), (14, BLACK)}


def test_links_have_the_color_of_the_template(body_runs):
    assert (FONT_SIZE, PRIMARY) in {(size, fill) for size, fill, _, _ in body_runs}


def test_lists_are_indented(body_runs):
    # The first list of the document follows two paragraphs at the left margin
    xs = [x for size, _, x, _ in body_runs if size == FONT_SIZE][:3]
    assert xs == pytest.approx(
        [LEFT_MARGIN, LEFT_MARGIN, LEFT_MARGIN + FONT_SIZE], abs=0.1
    )


@pytest.mark.parametrize(
    "template", TEMPLATES, ids=lambda path: path.relative_to(REPO_ROOT).as_posix()
)
def test_template_has_no_rules_at_the_top_level(template):
    rules = re.findall(
        r"^#(?:show|set)\b.*", template.read_text(encoding="utf-8"), re.MULTILINE
    )
    assert not rules, "These rules have no effect, move them into project()"
