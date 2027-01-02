"""
Render gate for the ``:align:`` option of images, figures, tables and diagrams (#274).

The option used to have no effect, without a warning, so a successful build proves
nothing. These tests render the generated Typst files and look at where the blue
images, the nodes and the tables are. Each case in the fixture has its own page.
"""

import subprocess
import sys
from io import BytesIO
from pathlib import Path

import pytest

pytest.importorskip("typst")
pytest.importorskip("PIL")

import typst  # noqa: E402
from PIL import Image, ImageChops  # noqa: E402

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "align_option_render_gate"

SCALE = 4  # pixels per point
MARGIN = 20
WIDTH = 300
LEFT, CENTER, RIGHT = MARGIN, WIDTH / 2, WIDTH - MARGIN

# The pages of the block_*.rst documents.
IMAGE, LINKED, FIGURE, FIGWIDTH, DIAGRAM, CAPTIONED_DIAGRAM = range(6)
TABLE, CAPTIONED_TABLE, WIDTH_TABLE, WIDTHS_TABLE = range(6, 10)


@pytest.fixture(scope="module")
def build_dir(tmp_path_factory):
    """Build the fixture with the ``typst`` builder."""
    out = tmp_path_factory.mktemp("align_option")
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-b", "typst", str(FIXTURE_DIR), str(out)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    assert result.returncode == 0, result.stderr
    assert "WARNING" not in result.stderr, result.stderr
    return out


@pytest.fixture(scope="module")
def render(build_dir):
    """Return a function that renders a document to one image per page."""
    cache = {}

    def _render(docname):
        if docname not in cache:
            main = build_dir / f"main_{docname}.typ"
            main.write_text(
                f"#set page(width: {WIDTH}pt, height: 200pt, margin: {MARGIN}pt)\n"
                f'#include "{docname}.typ"\n',
                encoding="utf-8",
            )
            pages = typst.compile(
                str(main), root=str(build_dir), format="png", ppi=72 * SCALE
            )
            pages = pages if isinstance(pages, list) else [pages]
            cache[docname] = [Image.open(BytesIO(p)).convert("RGB") for p in pages]
        return cache[docname]

    return _render


def _box(mask):
    """Return the bounding box of a mask in points."""
    box = mask.getbbox()
    assert box is not None, "nothing was drawn"
    return tuple(value / SCALE for value in box)


def _blue_mask(page):
    red, _, blue = page.split()
    return ImageChops.subtract(blue, red).point(lambda v: 255 if v > 100 else 0)


def _blue(page):
    """Return the box of the image or of the node of a diagram."""
    return _box(_blue_mask(page))


def _ink(page):
    """Return the box of everything dark: text and the lines of tables."""
    return _box(page.convert("L").point(lambda v: 255 if v < 128 else 0))


def _check_side(box, side, slack=1.0):
    left, _, right, _ = box
    if side == "left":
        assert left == pytest.approx(LEFT, abs=slack)
        assert right < CENTER
    elif side == "right":
        assert right == pytest.approx(RIGHT, abs=slack)
        assert left > CENTER
    else:
        assert (left + right) / 2 == pytest.approx(CENTER, abs=slack)
        assert left > LEFT + 10


@pytest.mark.parametrize("side", ["left", "center", "right"])
class TestBlocks:
    @pytest.mark.parametrize("page", [IMAGE, LINKED, FIGURE])
    def test_image_moves(self, render, side, page):
        _check_side(_blue(render(f"block_{side}")[page]), side)

    @pytest.mark.parametrize("page", [DIAGRAM, CAPTIONED_DIAGRAM])
    def test_diagram_moves(self, render, side, page):
        # Graphviz leaves a margin of 4pt around the drawing.
        _check_side(_blue(render(f"block_{side}")[page]), side, slack=6)

    def test_figure_caption_moves_with_the_figure(self, render, side):
        _check_side(_ink(render(f"block_{side}")[FIGURE]), side)

    def test_figwidth_moves_as_a_block(self, render, side):
        """The content stays centred in the block, which is half a line wide."""
        left, _, right, _ = _blue(render(f"block_{side}")[FIGWIDTH])
        middle = {"left": 85, "center": 150, "right": 215}[side]
        assert (left + right) / 2 == pytest.approx(middle, abs=1)

    def test_table_moves_and_fits_its_content(self, render, side):
        box = _ink(render(f"block_{side}")[TABLE])
        _check_side(box, side)
        assert box[2] - box[0] < 60

    def test_captioned_table_moves_without_its_caption(self, render, side):
        page = render(f"block_{side}")[CAPTIONED_TABLE]
        bottom = _ink(render(f"block_{side}")[TABLE])[3]
        split = int((bottom + 2) * SCALE)
        _check_side(_ink(page.crop((0, 0, page.width, split))), side)
        caption = _ink(page.crop((0, split, page.width, page.height)))
        assert (caption[0] + caption[2]) / 2 == pytest.approx(CENTER, abs=1)

    def test_table_with_a_width_keeps_it(self, render, side):
        left, _, right, _ = _ink(render(f"block_{side}")[WIDTH_TABLE])
        assert right - left == pytest.approx(130, abs=2)
        middle = {"left": 85, "center": 150, "right": 215}[side]
        assert (left + right) / 2 == pytest.approx(middle, abs=1)

    def test_text_in_cells_does_not_move(self, render, side):
        """The cell is the same as without the option, apart from its place."""
        aligned = render(f"block_{side}")[WIDTH_TABLE]
        plain = render("block_none")[WIDTH_TABLE]
        cells = []
        for page in (aligned, plain):
            left, top, _, _ = _ink(page)
            x, y = round(left * SCALE), round(top * SCALE)
            # The inside of the first cell, without the lines.
            inner = page.crop((x + 8, y + 8, x + 60 * SCALE, y + 15 * SCALE))
            cells.append(_ink(inner)[0])
        assert cells[0] == pytest.approx(cells[1], abs=0.5)

    def test_table_with_column_widths_fills_the_line(self, render, side):
        left, _, right, _ = _ink(render(f"block_{side}")[WIDTHS_TABLE])
        assert (left, right) == pytest.approx((LEFT, RIGHT), abs=1)


def test_no_option_writes_no_alignment(build_dir):
    text = (build_dir / "block_none.typ").read_text(encoding="utf-8")
    assert "align" not in text


@pytest.mark.parametrize("size", ["small", "large"])
class TestInlineImages:
    """The boxes of the letter "x" give the baseline and the x-height."""

    @staticmethod
    def _boxes(render, value, size):
        index = ["none", "top", "middle", "bottom"].index(value) * 2
        page = render("inline")[index + (size == "large")]
        # The edges of the image are blended with the page, so leave them out.
        return _blue(page), _ink(page)

    def test_default_stands_on_the_baseline(self, render, size):
        image, letter = self._boxes(render, "none", size)
        assert image[3] == pytest.approx(letter[3], abs=0.6)

    def test_top(self, render, size):
        image, letter = self._boxes(render, "top", size)
        # From the x-height up to the ascender.
        assert 2 < letter[1] - image[1] < 8

    def test_middle(self, render, size):
        image, letter = self._boxes(render, "middle", size)
        middle = (letter[1] + letter[3]) / 2
        assert (image[1] + image[3]) / 2 == pytest.approx(middle, abs=0.6)

    def test_bottom(self, render, size):
        image, letter = self._boxes(render, "bottom", size)
        # From the baseline down to the descender.
        assert 1 < image[3] - letter[3] < 5


def test_top_and_bottom_do_not_depend_on_the_image_size(render):
    for value, edge in (("top", 1), ("bottom", 3)):
        offsets = []
        for size in ("small", "large"):
            image, letter = TestInlineImages._boxes(render, value, size)
            offsets.append(image[edge] - letter[edge])
        assert offsets[0] == pytest.approx(offsets[1], abs=0.6)


def test_nested_and_inline_contexts_compile(render):
    """Lists, cells, legends, field bodies and links accept the aligned forms."""
    assert render("nested")


def test_aligned_table_breaks_across_pages(render):
    pages = render("long_table")
    assert len(pages) > 1
    for page in pages:
        assert _ink(page)[2] == pytest.approx(RIGHT, abs=1)
