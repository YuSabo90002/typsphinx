"""
Real-compile gate for the remaining issue #194 "Additional Context" constructs.

At c7d31fdd ``hlist``, ``sidebar``, ``centered``, ``acks`` and PEP 695 type
parameters had no Typst visitor: they compiled through ``unknown_visit`` but
logged an unsuppressible ``unknown node type`` warning and rendered wrongly
(a sidebar title became a numbered heading, ``Box[T]`` became ``BoxT``). This
gate builds one small fixture project per construct under
``tests/fixtures/remaining_nodes_render_gate/`` and asserts:

- SC1 hlist renders as an N-column ``grid(...)`` of per-column bullet lists;
- SC2 sidebar renders as a stroked full-width ``block(...)`` whose title is
  bold and subtitle italic, never a ``heading(...)``, leaving the outline and
  section numbering identical to the same document without the sidebars;
- SC3 centered renders as ``align(center, strong(...))``;
- SC4 acks renders as one ``Alice, Bob, Carol.`` sentence;
- SC5 PEP 695 type parameters render as ``name[T, U: int = str]`` in
  signature monospace;
- SC6 the remaining ``unknown node type`` warning carries the
  ``typsphinx.unknown_node`` type and the node's location, so
  ``suppress_warnings`` silences it (``-W`` then exits 0).

Every build runs under ``LC_ALL=C`` because warning text is asserted (CI runs
in English).
"""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

try:
    import typst  # noqa: F401

    TYPST_AVAILABLE = True
except ImportError:
    TYPST_AVAILABLE = False

from pypdf import PdfReader

FIXTURES = Path(__file__).parent / "fixtures" / "remaining_nodes_render_gate"

# Sphinx wraps warning lines in ANSI SGR colour codes (always on win32, and
# elsewhere when colour is forced, e.g. FORCE_COLOR or CI=true); strip them
# so every warning-line assertion runs on the plain text.
ANSI_SGR_RE = re.compile(r"\x1b\[[0-9;]*m")

pytestmark = pytest.mark.skipif(
    not TYPST_AVAILABLE,
    reason="typst-py is required for the remaining-nodes render gate",
)


class _Build:
    """The result of one fixture build."""

    def __init__(self, result: subprocess.CompletedProcess, outdir: Path) -> None:
        self.result = result
        self.outdir = outdir

    @property
    def output(self) -> str:
        return self.result.stdout + self.result.stderr

    @property
    def typ(self) -> str:
        return (self.outdir / "index.typ").read_text(encoding="utf-8")

    @property
    def pdf_path(self) -> Path:
        return self.outdir / "master.pdf"

    def pdf_text(self) -> str:
        reader = PdfReader(self.pdf_path)
        return "\n".join(page.extract_text() for page in reader.pages)

    def outline(self) -> list[tuple[int, str]]:
        """Flatten the PDF outline into ``(depth, title)`` pairs."""

        def walk(items, depth):
            flat = []
            for item in items:
                if isinstance(item, list):
                    flat.extend(walk(item, depth + 1))
                else:
                    flat.append((depth, item.title))
            return flat

        return walk(PdfReader(self.pdf_path).outline, 0)

    def unknown_warnings(self) -> list[str]:
        """Unknown-node warning lines with ANSI SGR colour codes stripped."""
        return [
            line
            for line in (ANSI_SGR_RE.sub("", raw) for raw in self.output.splitlines())
            if "unknown node type" in line
        ]


def _build(name: str, outdir: Path, builder: str = "typstpdf", *extra: str) -> _Build:
    """
    Build fixture ``name`` with ``sys.executable -m sphinx -b <builder> -E``
    under ``LC_ALL=C`` and return the captured result.
    """
    env = dict(os.environ, LC_ALL="C", LANG="C")
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "sphinx",
            "-b",
            builder,
            "-E",
            *extra,
            str(FIXTURES / name),
            str(outdir),
        ],
        capture_output=True,
        text=True,
        env=env,
    )
    return _Build(result, outdir)


def _assert_compiled(build: _Build) -> None:
    assert build.result.returncode == 0, (
        "sphinx-build -b typstpdf failed:\n"
        f"stdout: {build.result.stdout}\nstderr: {build.result.stderr}"
    )
    assert "Typst compilation failed" not in build.output, build.output
    assert build.pdf_path.exists(), f"master.pdf missing:\n{build.output}"
    assert build.pdf_path.read_bytes()[:4] == b"%PDF"


def _assert_pdf_contains(build: _Build, *expected: str) -> None:
    text = build.pdf_text()
    for item in expected:
        assert item in text, f"{item!r} missing from PDF text:\n{text}"


@pytest.fixture(scope="module")
def hlist_build(tmp_path_factory):
    return _build("hlist", tmp_path_factory.mktemp("hlist"))


@pytest.fixture(scope="module")
def sidebar_build(tmp_path_factory):
    return _build("sidebar", tmp_path_factory.mktemp("sidebar"))


@pytest.fixture(scope="module")
def sidebar_control_build(tmp_path_factory):
    return _build("sidebar_control", tmp_path_factory.mktemp("sidebar_control"))


@pytest.fixture(scope="module")
def centered_build(tmp_path_factory):
    return _build("centered", tmp_path_factory.mktemp("centered"))


@pytest.fixture(scope="module")
def acks_build(tmp_path_factory):
    return _build("acks", tmp_path_factory.mktemp("acks"))


@pytest.fixture(scope="module")
def pep695_build(tmp_path_factory):
    return _build("pep695", tmp_path_factory.mktemp("pep695"))


@pytest.fixture(scope="module")
def warning_build(tmp_path_factory):
    return _build("warning", tmp_path_factory.mktemp("warn_default"), "typst")


def _items(*names: str) -> str:
    """The bullet-list items the list visitors emit for plain-text items."""
    return ", ".join("{\nparbreak()\n\n" + f'text("{name}")' + "\n}" for name in names)


class TestHlist:
    """SC1 (E1-E3): hlist renders as an N-column grid of bullet lists."""

    def test_compiles_without_unknown_node_warning(self, hlist_build):
        _assert_compiled(hlist_build)
        assert hlist_build.unknown_warnings() == []

    def test_three_column_grid_in_hlistcol_order(self, hlist_build):
        # Sphinx splits 7 items over 3 columns as 3 / 2 / 2.
        assert (
            "grid(columns: (1fr,) * 3, column-gutter: 12pt, "
            f"list({_items('alpha', 'beta', 'gamma')}), "
            f"list({_items('delta', 'epsilon')}), "
            f"list({_items('zeta', 'eta')}))\n\n"
        ) in hlist_build.typ

    def test_fewer_items_than_columns_keeps_three_columns(self, hlist_build):
        assert (
            "grid(columns: (1fr,) * 3, column-gutter: 12pt, "
            f"list({_items('first-of-two')}), "
            f"list({_items('second-of-two')}), list())"
        ) in hlist_build.typ

    def test_inline_markup_kept(self, hlist_build):
        assert (
            'text("item with ")\nemph({text("emphasis")})\n'
            'text(" and ")\nraw("literal")'
        ) in hlist_build.typ

    def test_nested_in_list_item(self, hlist_build):
        typ = hlist_build.typ
        assert (
            'text("Outer list item before the nested hlist.")\n'
            "grid(columns: (1fr,) * 2, column-gutter: 12pt, "
            f"list({_items('nested-one', 'nested-two')}), "
            f"list({_items('nested-three')}))\n"
            "parbreak()\n"
        ) in typ

    def test_pdf_text(self, hlist_build):
        _assert_pdf_contains(
            hlist_build,
            *"alpha beta gamma delta epsilon zeta eta".split(),
            "first-of-two",
            "second-of-two",
            "plain-item",
            "item with emphasis and literal",
            "nested-one",
            "nested-two",
            "nested-three",
            "Outer list item paragraph after the nested hlist.",
        )


class TestSidebar:
    """SC2 (E4, E5, N2): sidebar renders as a bordered block, not a heading."""

    BLOCK = "block(width: 100%, stroke: 0.5pt, inset: 8pt, radius: 2pt, {\n"

    def test_compiles_without_unknown_node_warning(self, sidebar_build):
        _assert_compiled(sidebar_build)
        assert sidebar_build.unknown_warnings() == []

    def test_titled_sidebar_block(self, sidebar_build):
        assert (
            self.BLOCK + 'block(strong({text("Side Title")}))\n'
            'block(emph({text("Sub")}))\n'
            'par({text("Sidebar body has several distinct words.")})\n\n'
            'par({text("Second sidebar paragraph here.")})\n\n'
            "})\n\n"
        ) in sidebar_build.typ

    def test_untitled_sidebars(self, sidebar_build):
        typ = sidebar_build.typ
        # Before the first section.
        assert (
            "[#metadata(none) <index:__tsx-doc__>]\n"
            + self.BLOCK
            + 'par({text("Untitled before-section body words.")})\n\n})\n\n'
        ) in typ
        assert (
            self.BLOCK + 'par({text("Untitled sidebar body only.")})\n\n})\n\n'
        ) in typ
        assert typ.count(self.BLOCK) == 3

    def test_title_is_not_a_heading(self, sidebar_build):
        typ = sidebar_build.typ
        assert "Side Title" not in "".join(
            line for line in typ.splitlines() if "heading(" in line
        )
        assert all("Side Title" not in title for _, title in sidebar_build.outline())

    def test_outline_and_numbering_match_document_without_sidebars(
        self, sidebar_build, sidebar_control_build
    ):
        _assert_compiled(sidebar_control_build)
        outline = sidebar_build.outline()
        assert outline == sidebar_control_build.outline()
        # The default outline title no longer takes a section number (#293).
        assert (1, "2.1 Subsection") in outline, outline

    def test_pdf_text(self, sidebar_build):
        _assert_pdf_contains(
            sidebar_build,
            "Side Title",
            "Sub",
            "Sidebar body has several distinct words.",
            "Second sidebar paragraph here.",
            "Untitled before-section body words.",
            "Untitled sidebar body only.",
        )


class TestCentered:
    """SC3 (E6): centered renders as centered bold text."""

    def test_compiles_without_unknown_node_warning(self, centered_build):
        _assert_compiled(centered_build)
        assert centered_build.unknown_warnings() == []

    def test_align_center_strong(self, centered_build):
        typ = centered_build.typ
        assert 'align(center, strong({text("Plain centered line")}))\n\n' in typ
        assert (
            'align(center, strong({text("Centered with ")\n'
            'emph({text("emphasis")})\ntext(" and ")\nraw("literal")\n'
            'text(" inside")}))\n\n'
        ) in typ
        assert (
            'align(center, strong({text("Specials \\"quoted\\" back\\\\slash '
            'and #hash")}))\n\n'
        ) in typ

    def test_pdf_text(self, centered_build):
        _assert_pdf_contains(
            centered_build,
            "Plain centered line",
            "Centered with emphasis and literal inside",
            'Specials "quoted" back\\slash and #hash',
        )


class TestAcks:
    """SC4 (E7-E9, N1): acks renders as one comma-joined sentence."""

    def test_compiles_without_unknown_node_warning(self, acks_build):
        _assert_compiled(acks_build)
        assert acks_build.unknown_warnings() == []

    def test_single_paragraph_sentences(self, acks_build):
        typ = acks_build.typ
        assert 'par({text("Alice, Bob, Carol.")})\n\n' in typ
        assert 'par({text("Alice.")})\n\n' in typ
        assert (
            'par({emph({text("Dave")})\ntext(" Smith, ")\nraw("Eve")\ntext(".")})\n\n'
        ) in typ
        assert "list(" not in typ

    def test_pdf_text(self, acks_build):
        text = acks_build.pdf_text()
        assert re.search(r"^Alice, Bob, Carol\.$", text, re.M), text
        assert re.search(r"^Alice\.$", text, re.M), text
        assert re.search(r"^Dave Smith, Eve\.$", text, re.M), text


class TestPep695TypeParameters:
    """SC5 (E10, E11): type parameters render as ``name[...]`` in monospace."""

    def test_compiles_without_unknown_node_warning(self, pep695_build):
        _assert_compiled(pep695_build)
        assert pep695_build.unknown_warnings() == []

    def test_type_parameter_lists(self, pep695_build):
        typ = pep695_build.typ
        assert (
            'strong(raw("func"))\n'
            'raw("[") + raw("T") + raw(", ") + raw("U") + raw(":") + raw(" ") + '
            'raw("int") + raw(" ") + raw("=") + raw(" ") + raw("str") + raw("]")\n'
            'raw("(") + emph(raw("x")) + raw(":") + raw(" ") + raw("T") + raw(")")\n'
        ) in typ
        assert 'strong(raw("Box"))\nraw("[") + raw("T") + raw("]")}))' in typ
        assert 'strong(raw("Alias"))\nraw("[") + raw("T") + raw("]")}))' in typ
        assert (
            'strong(raw("f"))\nraw("[") + raw("T") + raw("]")\n'
            'raw("(") + raw(")")}))'
        ) in typ
        assert (
            'strong(raw("g"))\nraw("[") + raw("*") + raw("Ts") + raw(", ") + '
            'raw("**") + raw("P") + raw("]")\n'
        ) in typ
        assert (
            'raw("[") + raw("T") + raw(":") + raw(" ") + raw("int") + raw("]")'
        ) in typ
        assert (
            'raw("[") + raw("T") + raw(" ") + raw("=") + raw(" ") + raw("str") + '
            'raw("]")'
        ) in typ

    def test_pdf_text(self, pep695_build):
        _assert_pdf_contains(
            pep695_build,
            "func[T, U: int = str](x: T)",
            "Box[T]",
            "Alias[T]",
            "f[T]()",
            "g[*Ts, **P]",
            "bound_only[T: int](x: T)",
            "default_only[T = str](x: T)",
        )


class TestUnknownNodeWarningSuppressible:
    """SC6 (E12, E13, N3): the unknown-node warning is typed and located."""

    def test_default_prints_typed_located_warning_once_per_node(self, warning_build):
        assert warning_build.result.returncode == 0, warning_build.output
        warnings = warning_build.unknown_warnings()
        assert len(warnings) == 3, warnings
        source = str(FIXTURES / "warning" / "index.rst")
        for line in warnings:
            assert "WARNING: unknown node type: <warn_block>" in line, line
            assert line.endswith("[typsphinx.unknown_node]"), line
        assert any(
            w.startswith(f"{source}:6: WARNING: unknown node type: ") for w in warnings
        ), warnings
        assert any(
            w.startswith(f"{source}:10: WARNING: unknown node type: ") for w in warnings
        ), warnings
        # A node with no line (and no source on any ancestor) logs with the
        # file only and the build does not crash.
        lineless = [w for w in warnings if "unlocated-text" in w]
        assert lineless == [
            f"{source}: WARNING: unknown node type: "
            "<warn_block>unlocated-text</warn_block> [typsphinx.unknown_node]"
        ], warnings
        # The node's text is still emitted.
        typ = warning_build.typ
        for word in ("located-text", "again-text", "unlocated-text"):
            assert f'text("{word}")' in typ

    @pytest.mark.parametrize("suppress", ["typsphinx.unknown_node", "typsphinx"])
    def test_suppress_warnings_silences_and_w_passes(self, suppress, tmp_path):
        build = _build(
            "warning", tmp_path, "typst", "-W", "-D", f"suppress_warnings={suppress}"
        )
        assert build.result.returncode == 0, build.output
        assert build.unknown_warnings() == [], build.output

    def test_unsuppressed_w_fails(self, tmp_path):
        build = _build("warning", tmp_path, "typst", "-W")
        assert build.result.returncode != 0, build.output
        assert "unknown node type: " in build.output, build.output
