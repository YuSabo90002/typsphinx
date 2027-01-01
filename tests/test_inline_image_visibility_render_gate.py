"""
Render gate for images in running text and for linked standalone images.

Typst treats a bare ``image()`` as a block. Inside ``par()`` it drops the block
with only the warning ``block may not occur inside of a paragraph and was
ignored``, so the PDF build succeeded while the image was missing. Outside
``par()`` the image was drawn, but on its own line. A linked standalone image
followed by another block aborted the compile instead.

A successful build therefore proves nothing here. These tests build the fixture
with ``-b typstpdf``, render the generated Typst files to pixels, and look for
the fixture images, whose magenta occurs nowhere else on the page. Every reST
document is its own master, so one failing document does not hide the others.
"""

import importlib.util
import subprocess
import sys
from collections.abc import Callable
from io import BytesIO
from pathlib import Path
from typing import NamedTuple

import pytest

pytest.importorskip("typst")
pytest.importorskip("PIL")
pytest.importorskip("pypdf")

import pypdf  # noqa: E402
import typst  # noqa: E402
from PIL import Image, ImageChops  # noqa: E402

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "inline_image_visibility_render_gate"

SCALE = 2  # pixels per point
PPI = 72 * SCALE
IMAGE_WIDTH, IMAGE_HEIGHT = 40, 20  # natural size of pic.png and Pixel.svg, in pt
IGNORED_BLOCK_WARNING = "block may not occur inside of a paragraph"

# Container documents and the number of images each one draws.
CONTAINER_IMAGES = {
    "reported": 1,
    "para_first": 1,
    "para_middle": 1,
    "para_last": 1,
    "para_two": 2,
    "para_alone": 1,
    "linked_inline": 1,
    "strong": 1,
    "table_cell": 2,
    "block_quote": 2,
    "admonition": 1,
    "footnote": 1,
    "list_item": 1,
    "heading": 1,
    "caption": 1,
    "field_body": 1,
    "siblings": 10,
    "linked_inline_named": 1,
    # Unlinked images that carry an id, which each document also refers to.
    "field_body_named": 1,
    "field_body_named_last": 1,
    "term_named": 1,
    "para_named": 1,
    "list_item_named": 1,
}

LINKED_STANDALONE_TARGETS = {
    "linked_then_paragraph": ["one"],
    "linked_then_linked": ["one", "two"],
    "linked_then_target": ["one", "two"],
    "linked_in_containers": [
        "list",
        "definition",
        "field-one",
        "field-two",
        "admonition",
        "version",
        "figure",
        "legend-one",
        "legend-two",
        "cell",
    ],
    # Images that carry an id. Each document also refers to those ids, and a
    # reference to a missing label aborts the compile.
    "linked_named_then_paragraph": ["one"],
    "linked_named_then_linked": ["one", "two"],
    "linked_named_internal": ["internal", "two"],
    "linked_named_in_containers": ["list", "field", "legend"],
    "linked_labelled": ["one", "two"],
}


class Page(NamedTuple):
    """One rendered page, split into fixture-image pixels and other ink."""

    image_mask: Image.Image
    ink_mask: Image.Image

    @property
    def image_box(self) -> tuple[float, float, float, float]:
        """Bounding box of all image pixels, in points from the top left."""
        left, top, right, bottom = self.image_mask.getbbox()
        return left / SCALE, top / SCALE, right / SCALE, bottom / SCALE

    @property
    def image_area(self) -> float:
        """Total image area in square points."""
        return self.image_mask.histogram()[255] / SCALE**2

    def has_ink(self, left: float, top: float, right: float, bottom: float) -> bool:
        """Return whether a box given in points contains any non-image ink."""
        box = tuple(round(value * SCALE) for value in (left, top, right, bottom))
        return self.ink_mask.crop(box).getbbox() is not None


class Rendered(NamedTuple):
    pages: list[Page]
    warnings: list[str]
    pdf: Path

    @property
    def image_pages(self) -> list[Page]:
        return [page for page in self.pages if page.image_mask.getbbox()]

    @property
    def body(self) -> Page:
        """The last page with an image; a heading also shows in the outline."""
        assert self.image_pages, f"{self.pdf.stem}: no image is visible"
        return self.image_pages[-1]


def _threshold(channel: Image.Image, keep: Callable[[int], bool]) -> Image.Image:
    return channel.point([255 if keep(value) else 0 for value in range(256)])


def _split_page(png: bytes) -> Page:
    red, green, blue = Image.open(BytesIO(png)).convert("RGB").split()
    image_mask = ImageChops.darker(
        ImageChops.darker(
            _threshold(red, lambda v: v > 200), _threshold(blue, lambda v: v > 200)
        ),
        _threshold(green, lambda v: v < 60),
    )
    # Text is dark in red; magenta and its anti-aliased edges are not.
    return Page(image_mask, _threshold(red, lambda v: v < 128))


def _build(source_dir: Path, build_dir: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "sphinx",
            "-b",
            "typstpdf",
            str(source_dir),
            str(build_dir),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def _render(build_dir: Path, docname: str) -> Rendered:
    pdf = build_dir / f"{docname}-out.pdf"
    assert pdf.exists(), f"{docname}: no PDF was written"
    output, warnings = typst.compile_with_warnings(
        str(build_dir / f"{docname}-out.typ"),
        root=str(build_dir),
        format="png",
        ppi=PPI,
    )
    pngs = output if isinstance(output, list) else [output]
    return Rendered(
        [_split_page(png) for png in pngs],
        [warning.message for warning in warnings],
        pdf,
    )


@pytest.fixture(scope="module")
def build(tmp_path_factory):
    build_dir = tmp_path_factory.mktemp("inline_image_visibility") / "_build"
    return _build(FIXTURE_DIR / "rest", build_dir), build_dir


@pytest.fixture(scope="module")
def render(build):
    """Return a function rendering one document of the shared build, cached."""
    cache: dict[str, Rendered] = {}

    def _get(docname: str) -> Rendered:
        if docname not in cache:
            cache[docname] = _render(build[1], docname)
        return cache[docname]

    return _get


def _assert_on_text_line(page: Page, *, before: bool, after: bool) -> None:
    """Assert there is text beside the image, within the image's own height."""
    left, top, right, bottom = page.image_box
    page_width = page.ink_mask.width / SCALE
    if before:
        assert page.has_ink(0, top, left - 1, bottom), "no text left of the image"
    if after:
        assert page.has_ink(
            right + 1, top, page_width, bottom
        ), "no text right of the image"


def test_build_succeeds(build):
    result, _ = build
    assert result.returncode == 0, f"{result.stdout}\n{result.stderr}"


@pytest.mark.parametrize("docname", CONTAINER_IMAGES)
def test_image_is_visible(render, docname):
    rendered = render(docname)
    expected = CONTAINER_IMAGES[docname] * IMAGE_WIDTH * IMAGE_HEIGHT
    assert rendered.body.image_area == pytest.approx(expected, rel=0.06)


@pytest.mark.parametrize(
    "docname",
    [*CONTAINER_IMAGES, "para_wide", "para_percent", *LINKED_STANDALONE_TARGETS],
)
def test_typst_ignores_no_block(render, docname):
    ignored = [w for w in render(docname).warnings if IGNORED_BLOCK_WARNING in w]
    assert ignored == []


@pytest.mark.parametrize(
    ("docname", "before", "after"),
    [
        ("reported", False, True),
        ("para_first", False, True),
        ("para_middle", True, True),
        ("para_last", True, False),
        ("para_two", True, True),
        ("linked_inline", True, True),
        ("linked_inline_named", True, True),
        ("strong", True, True),
        ("list_item", True, True),
        ("heading", True, True),
        ("caption", True, True),
        ("field_body", True, True),
        ("field_body_named", True, True),
        ("field_body_named_last", True, False),
        ("term_named", True, True),
        ("para_named", True, True),
        ("list_item_named", True, True),
    ],
)
def test_image_shares_the_text_line(render, docname, before, after):
    page = render(docname).body
    _, top, _, bottom = page.image_box
    assert bottom - top == pytest.approx(IMAGE_HEIGHT, abs=1)
    _assert_on_text_line(page, before=before, after=after)


@pytest.mark.skipif(
    importlib.util.find_spec("myst_parser") is None,
    reason="myst_parser is only in the docs extra",
)
def test_reported_myst_source(tmp_path):
    result = _build(FIXTURE_DIR / "myst", tmp_path / "_build")
    assert result.returncode == 0, f"{result.stdout}\n{result.stderr}"

    rendered = _render(tmp_path / "_build", "index")
    assert rendered.body.image_area == pytest.approx(
        IMAGE_WIDTH * IMAGE_HEIGHT, rel=0.06
    )
    assert not [w for w in rendered.warnings if IGNORED_BLOCK_WARNING in w]
    _assert_on_text_line(rendered.body, before=False, after=True)


def _side_margin(page: Page) -> float:
    """Typst's automatic page margin: 2.5/21 of the page's shorter side."""
    return min(page.ink_mask.size) / SCALE * 2.5 / 21


def test_image_alone_in_paragraph_starts_at_left_edge_at_natural_size(render):
    page = render("para_alone").body
    left, top, right, bottom = page.image_box
    assert left == pytest.approx(_side_margin(page), abs=1)
    assert right - left == pytest.approx(IMAGE_WIDTH, abs=1)
    assert bottom - top == pytest.approx(IMAGE_HEIGHT, abs=1)


@pytest.mark.parametrize(
    ("docname", "share"), [("para_wide", 1), ("para_percent", 0.5)]
)
def test_image_is_scaled_relative_to_the_text_width(render, docname, share):
    page = render(docname).body
    left, top, right, bottom = page.image_box
    text_width = page.ink_mask.width / SCALE - 2 * _side_margin(page)
    aspect = {"para_wide": 20, "para_percent": 2}[docname]
    assert right - left == pytest.approx(text_width * share, abs=1)
    assert bottom - top == pytest.approx(text_width * share / aspect, abs=1)


@pytest.mark.parametrize("docname", LINKED_STANDALONE_TARGETS)
def test_linked_standalone_image_is_visible_and_linked(render, docname):
    """Each target has a link annotation that covers a drawn image."""
    rendered = render(docname)
    linked = []
    for page, pdf_page in zip(
        rendered.pages, pypdf.PdfReader(rendered.pdf).pages, strict=True
    ):
        page_height = float(pdf_page.mediabox.height)
        for annotation in pdf_page.get("/Annots") or []:
            annotation = annotation.get_object()
            uri = annotation.get("/A", {}).get("/URI", "internal")
            x0, y0, x1, y1 = (float(value) for value in annotation["/Rect"])
            box = (x0, page_height - y1, x1, page_height - y0)
            crop = page.image_mask.crop(tuple(round(v * SCALE) for v in box))
            area = crop.histogram()[255] / SCALE**2
            if uri == "internal" and area == 0:
                continue  # a text reference
            assert area == pytest.approx(IMAGE_WIDTH * IMAGE_HEIGHT, rel=0.06), uri
            linked.append(uri.removeprefix("https://example.com/"))
    assert sorted(linked) == sorted(LINKED_STANDALONE_TARGETS[docname])


def test_standalone_and_figure_images_are_emitted_unboxed(build):
    """The block form is unchanged, also directly inside a version change."""
    text = (build[1] / "standalone.typ").read_text(encoding="utf-8")
    assert "box(" not in text
    assert '\n\nimage("pic.png")\n\n' in text
    assert text.count('image("pic.png")') == 3
    link = '[#link("https://example.com/figure",   image("pic.png"))<typsphinx-external-link>]'
    assert f"figure(\n{link},\n  numbering: none\n)" in text
