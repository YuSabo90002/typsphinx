"""
Render gate for Graphviz diagrams that do not fit the space they are in.

diagraph draws a diagram at its natural size, so one wider than the text area or
taller than the page used to be cut off although the build succeeded. A diagram
that does not fit is now scaled down, and one that fits is left alone.

A successful build therefore proves nothing here. These tests build the fixture
with ``-b typstpdf``, render the generated Typst files to pixels, and look for
the first node (magenta), the last node (cyan) and a bar as wide as the
container (green), colours that occur nowhere else on the page.
"""

import re
import shutil
import subprocess
import sys
from io import BytesIO
from pathlib import Path
from typing import NamedTuple

import pytest

from typsphinx.typst_deps import DEFAULT_PACKAGES

pytest.importorskip("typst")
pytest.importorskip("PIL")
pytest.importorskip("pypdf")

import pypdf  # noqa: E402
import typst  # noqa: E402
from PIL import Image, ImageChops  # noqa: E402

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "graphviz_fit_render_gate"

SCALE = 3  # pixels per point
PPI = 72 * SCALE

START = (255, 0, 255)
END = (0, 255, 255)
BAR = (0, 255, 0)

WIDE_DOCS = [
    "wide_plain",
    "wide_caption",
    "wide_list",
    "wide_list_caption",
    "wide_list_text",
    "wide_quote",
    "wide_admonition",
    "wide_table",
]
TALL_DOCS = ["tall_plain", "tall_caption", "tall_caption_wraps", "tall_caption_markup"]
# Containers that Typst keeps on one page, or that take height of their own.
TALL_CONTAINER_DOCS = [
    "tall_admonition",
    "tall_admonition_text",
    "tall_admonition_caption",
    "tall_admonition_nested",
    "tall_admonition_blocks",
    "tall_topic",
    "tall_legend",
    "tall_table",
    "tall_table_caption",
    "tall_table_admonition",
    "tall_table_header",
]


class Box(NamedTuple):
    """A bounding box in points from the top left of its page."""

    left: float
    top: float
    right: float
    bottom: float

    @property
    def width(self) -> float:
        return self.right - self.left

    @property
    def height(self) -> float:
        return self.bottom - self.top


class Page(NamedTuple):
    image: Image.Image

    def find(self, colour: tuple[int, int, int]) -> Box | None:
        """Bounding box of all pixels of (nearly) one colour."""
        mask = None
        for channel, wanted in zip(self.image.split(), colour, strict=True):
            near = channel.point([255 * (abs(v - wanted) < 60) for v in range(256)])
            mask = near if mask is None else ImageChops.darker(mask, near)
        box = mask.getbbox()
        return box and Box(*(value / SCALE for value in box))

    @property
    def text_area(self) -> Box:
        width, height = (value / SCALE for value in self.image.size)
        margin = min(width, height) * 2.5 / 21  # Typst's automatic page margin
        return Box(margin, margin, width - margin, height - margin)


class Rendered(NamedTuple):
    pages: list[Page]
    warnings: list[str]
    texts: list[str]

    def diagram(self) -> tuple[int, Box, Box]:
        """Page index, first node and last node of the only diagram."""
        found = [
            (index, page.find(START), page.find(END))
            for index, page in enumerate(self.pages)
            if page.find(START) or page.find(END)
        ]
        assert len(found) == 1, f"diagram is on {len(found)} pages"
        index, start, end = found[0]
        assert start is not None, "the first node is not visible"
        assert end is not None, "the last node is not visible"
        return index, start, end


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


def _compile(main: Path, root: Path, ppi=PPI) -> tuple[list[bytes], list[str]]:
    output, warnings = typst.compile_with_warnings(
        str(main), root=str(root), format="png", ppi=ppi
    )
    pngs = output if isinstance(output, list) else [output]
    return pngs, [warning.message for warning in warnings]


def _page(png: bytes) -> Page:
    return Page(Image.open(BytesIO(png)).convert("RGB"))


def _render(build_dir: Path, docname: str) -> Rendered:
    pdf = build_dir / f"{docname}-out.pdf"
    assert pdf.exists(), f"{docname}: no PDF was written"
    pngs, warnings = _compile(build_dir / f"{docname}-out.typ", build_dir)
    texts = [page.extract_text() for page in pypdf.PdfReader(pdf).pages]
    return Rendered([_page(png) for png in pngs], warnings, texts)


@pytest.fixture(scope="module")
def build(tmp_path_factory):
    build_dir = tmp_path_factory.mktemp("graphviz_fit") / "_build"
    return _build(FIXTURE_DIR, build_dir), build_dir


@pytest.fixture(scope="module")
def build_dir(build):
    """The output directory; a document that fails to compile has no PDF."""
    return build[1]


@pytest.fixture(scope="module")
def render(build_dir):
    """Return a function rendering one document of the shared build, cached."""
    cache: dict[str, Rendered] = {}

    def _get(docname: str) -> Rendered:
        if docname not in cache:
            cache[docname] = _render(build_dir, docname)
        return cache[docname]

    return _get


def test_build_succeeds(build):
    result, _ = build
    assert result.returncode == 0, f"{result.stdout}\n{result.stderr}"


def _render_call(source: Path) -> str:
    """The first ``render("...", ...)`` call in an emitted Typst file."""
    match = re.search(
        r'render\("(?:[^"\\]|\\.)*", math-mode: "text"\)', source.read_text("utf-8")
    )
    assert match, f"no render() call in {source.name}"
    return match[0]


def _natural(build_dir: Path, docname: str) -> tuple[Box, Box]:
    """First and last node of a document's diagram, drawn without a size limit."""
    main = build_dir / f"{docname}-natural.typ"
    main.write_text(
        '#import "/_typsphinx/deps.typ": *\n'
        "#set page(width: auto, height: auto, margin: 0pt)\n"
        "#set text(size: 11pt)\n"
        f"#{_render_call(build_dir / f'{docname}.typ')}\n",
        encoding="utf-8",
    )
    page = _page(_compile(main, build_dir)[0][0])
    return page.find(START), page.find(END)


def _assert_in_proportion(build_dir: Path, docname: str, start: Box, end: Box):
    """Both nodes and the distance between them shrank by one common factor."""
    natural_start, natural_end = _natural(build_dir, docname)
    if docname.startswith("wide"):
        factor = (end.right - start.left) / (natural_end.right - natural_start.left)
    else:
        factor = (end.bottom - start.top) / (natural_end.bottom - natural_start.top)
    assert factor < 0.95, "the diagram of this document has to be too large"
    for node, natural in ((start, natural_start), (end, natural_end)):
        assert node.width == pytest.approx(natural.width * factor, abs=1)
        assert node.height == pytest.approx(natural.height * factor, abs=1)


@pytest.mark.parametrize("docname", WIDE_DOCS)
def test_wide_diagram_is_whole_and_as_wide_as_its_container(render, build_dir, docname):
    rendered = render(docname)
    index, start, end = rendered.diagram()
    page = rendered.pages[index]
    bar = page.find(BAR)
    assert page.text_area.left - 1 <= bar.left
    assert bar.right <= page.text_area.right + 1

    assert start.left >= bar.left - 0.5
    assert end.right <= bar.right + 0.5
    # It is not scaled further down than needed; diagraph pads a diagram by 4pt.
    assert end.right - start.left == pytest.approx(bar.width, abs=5)
    _assert_in_proportion(build_dir, docname, start, end)


@pytest.mark.parametrize("docname", [*TALL_DOCS, *TALL_CONTAINER_DOCS])
def test_tall_diagram_is_whole_on_one_page(render, build_dir, docname):
    rendered = render(docname)
    index, start, end = rendered.diagram()
    area = rendered.pages[index].text_area
    assert start.top >= area.top - 0.5
    assert end.bottom <= area.bottom + 0.5
    _assert_in_proportion(build_dir, docname, start, end)


@pytest.mark.parametrize(
    ("docname", "lines"),
    [("tall_caption", 1), ("tall_caption_wraps", 3), ("tall_caption_markup", None)],
)
def test_caption_of_tall_diagram_is_below_it_in_the_text_area(render, docname, lines):
    rendered = render(docname)
    index, _, end = rendered.diagram()
    page = rendered.pages[index]
    caption = re.search(r"Captionstart.*Captionend", rendered.texts[index], re.DOTALL)
    assert caption, "the caption is not whole on the page of the diagram"
    if lines is not None:  # extraction splits a line with markup
        assert len(caption[0].splitlines()) == lines

    # Rows of ink below the diagram: the caption lines, then the page number.
    below = page.image.convert("L").point([255 * (v < 160) for v in range(256)])
    top = round((end.bottom + 2) * SCALE)
    bottom = round(page.text_area.bottom * SCALE)
    assert below.crop((0, top, below.width, bottom)).getbbox(), "no caption"
    # A baseline on the bottom edge is normal; only descenders go below it.
    margin = below.crop((0, bottom + 4 * SCALE, below.width, bottom + 12 * SCALE))
    assert margin.getbbox() is None, "the caption reaches into the bottom margin"

    # The room left for the caption is what it needs, not a guess.
    caption_top, caption_bottom = (
        value / SCALE + end.bottom + 2
        for value in below.crop((0, top, below.width, bottom)).getbbox()[1::2]
    )
    assert caption_top - end.bottom < 15
    assert page.text_area.bottom - caption_bottom < 5


@pytest.mark.parametrize("docname", TALL_CONTAINER_DOCS)
def test_text_around_a_tall_diagram_in_a_container_is_kept(render, docname):
    """Everything in the container is drawn, once, before or after the diagram."""
    rendered = render(docname)
    text = "\n".join(rendered.texts)
    source = (FIXTURE_DIR / f"{docname}.rst").read_text("utf-8")
    for word in ("Textbefore", "Textafter", "Lastline"):
        assert text.count(word) == source.count(word)


def test_caption_of_tall_diagram_in_an_admonition(render):
    """The whole caption, four lines or more, is under the diagram."""
    rendered = render("tall_admonition_caption")
    index, _, end = rendered.diagram()
    text = rendered.texts[index]
    caption = re.search(r"Captionstart.*Captionend", text, re.DOTALL)
    assert caption, "the caption is not whole on the page of the diagram"
    lines = len(caption[0].splitlines())
    assert lines >= 4
    # The clue clips what does not fit in it, so look at the ink as well.
    page = rendered.pages[index]
    ink = page.image.convert("L").point([255 * (v < 100) for v in range(256)])
    box = tuple(
        round(value * SCALE)
        for value in (
            page.text_area.left + 5,  # right of the stroke of the clue
            end.bottom + 2,
            page.text_area.right - 5,
            page.text_area.bottom,
        )
    )
    height = ink.crop(box).getbbox()[3] / SCALE
    assert height >= 12 * lines
    assert end.bottom + 2 + height < page.text_area.bottom - 5


def test_measuring_an_admonition_registers_nothing_twice(render):
    text = "\n".join(render("tall_admonition_caption").texts)
    assert text.count("Titlefootnote.") == text.count("Bodyfootnote.") == 1
    numbers = {
        name: re.search(rf"Fig\.\s([\d.]+): {name}", text)[1]
        for name in ("Captionstart", "Figureafter")
    }
    assert numbers == {"Captionstart": "1.1", "Figureafter": "1.2"}


@pytest.mark.parametrize("docname", ["tall_table", "tall_table_caption"])
def test_table_header_is_still_repeated(render, docname):
    """The diagram leaves room for the header instead of replacing it."""
    texts = render(docname).texts
    with_header = [text for text in texts if "Headline" in text]
    assert len(with_header) == 2
    assert "Start" in with_header[0] and "Textafter" in with_header[1]


def test_caption_markup_is_not_duplicated(render):
    """The caption is also measured; that must not add a second footnote."""
    text = "\n".join(render("tall_caption_markup").texts)
    assert text.count("Footnotetext.") == 1
    assert text.count("Captionstart") == 1
    assert re.search(r"see Fig\.\s\d+\.", text), "the :numref: is not resolved"


@pytest.mark.parametrize(
    "docname",
    [
        *WIDE_DOCS,
        *TALL_DOCS,
        *TALL_CONTAINER_DOCS,
        "fit",
        "fit_containers",
    ],
)
def test_typst_reports_no_warning(render, docname):
    assert render(docname).warnings == []


def test_diagram_between_text_in_a_list_item(render):
    """Text, diagram and text keep their order, all on one page."""
    rendered = render("wide_list_text")
    index, start, end = rendered.diagram()
    text = rendered.texts[index]
    assert text.index("Textbefore") < text.index("Textafter")
    page = rendered.pages[index]
    ink = page.image.convert("L").point([255 * (v < 100) for v in range(256)])
    line = round(12 * SCALE)
    top, bottom = round(start.top * SCALE), round(end.bottom * SCALE)
    assert ink.crop((0, top - 2 * line, ink.width, top - SCALE)).getbbox()
    assert ink.crop((0, bottom + SCALE, ink.width, bottom + 3 * line)).getbbox()


@pytest.mark.parametrize("docname", ["list_siblings", "legend"])
def test_diagram_beside_other_blocks_compiles(render, docname):
    """Every sibling of the diagrams is drawn, and both diagrams are whole."""
    rendered = render(docname)
    text = "\n".join(rendered.texts)
    assert (
        re.findall(r"Sibling\w+", text)
        == {
            "list_siblings": [
                "Siblingone",
                "Siblingtwo",
                "Siblingthree",
                "Siblingfour",
            ],
            "legend": ["Siblingone", "Siblingtwo"],
        }[docname]
    )
    assert text.count("Start") == text.count("End") == 2
    assert rendered.warnings == []


def _pixels(rendered: Rendered) -> list[bytes]:
    return [page.image.tobytes() for page in rendered.pages]


def _same_page(first: bytes, second: bytes) -> bool:
    """Equal except for two pixels, the rounding noise of a bullet's edge."""
    if first == second:
        return True
    one, other = (_page(png).image for png in (first, second))
    if one.size != other.size:
        return False
    changed = ImageChops.difference(one, other).convert("L")
    return sum(changed.histogram()[1:]) <= 2


def test_diagrams_that_fit_look_like_a_bare_render_call(render):
    """Plain, captioned, and one that fits the page but not the rest of it."""
    fitted, bare = render("fit"), render("fit_bare")
    assert sum(page.find(START) is not None for page in bare.pages) == 2
    assert _pixels(fitted) == _pixels(bare)


def test_containers_whose_diagrams_fit_look_the_same(render):
    """Clues, tables and legends stay as they are without a graphviz node."""
    fitted, bare = render("fit_containers"), render("fit_containers_bare")
    assert sum(page.find(START) is not None for page in bare.pages) >= 4
    # The header of the long table is repeated on its second page.
    assert sum("Headline" in text for text in bare.texts) >= 3
    assert _pixels(fitted) == _pixels(bare)


def _sweep(
    build_dir: Path, docname: str, name: str, rules: str
) -> tuple[list[bytes], list[str]]:
    """Pages of a document at many distances from the end of a small page."""
    main = build_dir / f"{docname}-sweep-{name}.typ"
    main.write_text(
        '#import "/_typsphinx/deps.typ": *\n'
        "#set page(width: 400pt, height: 420pt, margin: 40pt)\n"
        f"#set text(size: 11pt)\n{rules}\n"
        "#for step in range(34) {\n"
        "  pagebreak(weak: true)\n"
        "  v(step * 10pt)\n"
        f'  include "{docname}.typ"\n'
        "}\n",
        encoding="utf-8",
    )
    return _compile(main, build_dir, ppi=72)


@pytest.mark.parametrize(
    ("name", "rules"),
    [
        ("default", ""),
        (
            "spacing",
            "#show figure: set block(above: 40pt, below: 50pt)\n"
            "#show table: set block(spacing: 33pt)\n"
            "#set block(spacing: 22pt)",
        ),
        ("floating", "#set figure(placement: auto)"),
        ("columns", "#set page(columns: 2, width: 600pt)\n#set par(justify: true)"),
    ],
    ids=["default", "spacing", "floating", "columns"],
)
def test_containers_whose_diagrams_fit_break_the_same(build_dir, name, rules):
    """Nothing around a container changes where it and its footnotes are."""
    fitted, warnings = _sweep(build_dir, "footnotes", name, rules)
    bare, bare_warnings = _sweep(build_dir, "footnotes_bare", name, rules)
    # Typst already warns about the footnote in a table cell (#238).
    assert warnings == bare_warnings
    assert len(fitted) == len(bare)
    different = [
        index
        for index, pages in enumerate(zip(fitted, bare, strict=True))
        if not _same_page(*pages)
    ]
    assert different == []


def test_blocks_inside_a_tall_admonition_are_not_split(render):
    """Only the admonition itself continues on the next page."""
    texts = render("tall_admonition_blocks").texts
    counts = [(text.count("Innerstart"), text.count("Innerend")) for text in texts]
    assert sum(start for start, _ in counts) == 12
    assert all(start == end for start, end in counts)
    assert sum(start > 0 for start, _ in counts) >= 2


@pytest.mark.parametrize("change", ["0pt", "-3pt"])
@pytest.mark.parametrize("dimension", ["width", "height"])
def test_diagram_that_fits_exactly_is_not_scaled(build_dir, dimension, change):
    """In a box of its natural size it is untouched; 3pt less is the control."""
    call = _render_call(build_dir / "exact_bare.typ")
    pages = []
    for docname in ("exact", "exact_bare"):
        main = build_dir / f"{docname}-{dimension}{change}.typ"
        main.write_text(
            '#import "/_typsphinx/deps.typ": *\n'
            "#set page(width: 600pt, height: 300pt, margin: 50pt)\n"
            "#context {\n"
            f"  let size = measure({call})\n"
            f"  size.{dimension} += {change}\n"
            f'  block(..size, include "{docname}.typ")\n'
            "}\n",
            encoding="utf-8",
        )
        pngs, _ = _compile(main, build_dir)
        assert _page(pngs[0]).find(END) is not None
        pages.append(pngs)
    assert (pages[0] == pages[1]) is (change == "0pt")


def _build_with_own_deps(tmp_path: Path, docnames: list[str], clues: str) -> Path:
    """Build documents with a dependencies file that has the exports of 1.0.0."""
    source_dir = tmp_path / "source"
    source_dir.mkdir()
    for name in ("conf.py", "index.rst", *(f"{docname}.rst" for docname in docnames)):
        shutil.copy(FIXTURE_DIR / name, source_dir / name)
    with (source_dir / "conf.py").open("a", encoding="utf-8") as conf:
        conf.write('typst_dependencies = "deps.typ"\n')
    spec = {package.name: package.spec for package in DEFAULT_PACKAGES}
    (source_dir / "deps.typ").write_text(
        f'#import "{spec["codly"]}" as codly\n'
        f'#import "{spec["codly-languages"]}": *\n'
        f'#import "{spec["mitex"]}": mi, mitex\n'
        f'#import "{spec["gentle-clues"]}": *\n'
        f'#import "{spec["diagraph"]}": render\n'
        f"#let typsphinx-init(body) = body\n{clues}",
        encoding="utf-8",
    )
    result = _build(source_dir, tmp_path / "_build")
    assert result.returncode == 0, f"{result.stdout}\n{result.stderr}"
    return tmp_path / "_build"


def test_user_supplied_dependencies_file_needs_no_new_export(tmp_path):
    """A ``typst_dependencies`` file with only the exports of 1.0.0 is enough."""
    docnames = ["wide_plain", "tall_caption"]
    build_dir = _build_with_own_deps(tmp_path, docnames, "")
    for docname in docnames:
        _render(build_dir, docname).diagram()


@pytest.mark.parametrize(
    "body",
    [
        "block(breakable: false, clip: true, stroke: red, inset: 8pt)[#title #body]",
        "[#block(breakable: false, inset: 8pt, [#title #body]) <own-label>]",
        "[*#title* #body]",
    ],
    ids=["block", "labelled", "no-block"],
)
def test_user_supplied_clue_needs_only_a_title_and_a_body(tmp_path, body):
    """No other argument is passed, whether or not the diagram fits."""
    docnames = ["tall_admonition", "tall_admonition_nested", "wide_admonition"]
    clues = "".join(
        f"#let {name}(title: none, body) = {body}\n"
        for name in ("info", "tip", "warning")
    )
    build_dir = _build_with_own_deps(tmp_path, docnames, clues)
    for docname in docnames:
        rendered = _render(build_dir, docname)
        index, start, end = rendered.diagram()
        area = rendered.pages[index].text_area
        assert start.top >= area.top - 0.5 and end.bottom <= area.bottom + 0.5
        text = "\n".join(rendered.texts)
        source = (FIXTURE_DIR / f"{docname}.rst").read_text("utf-8")
        for word in ("Textbefore", "Textafter", "Lastline"):
            assert text.count(word) == source.count(word)
