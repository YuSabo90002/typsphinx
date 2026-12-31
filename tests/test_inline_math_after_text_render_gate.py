"""
Fast, offline, real-``typst.compile()`` regression gate for MATH-01 / backlog
999.1 (Phase 34, GATE-01).

Root cause: ``visit_math`` (and ``visit_math_block``) never participate in
the code-mode inline-concat-context separator protocol
(``_emit_inline_concat_separator`` / ``_mark_inline_concat_content``) or the
list-item separator protocol (``self.in_list_item`` /
``self.list_item_needs_separator``) that every other inline leaf visitor
(``visit_Text``, ``visit_literal``, ...) already implements. ``visit_math``
only calls ``_add_paragraph_separator()``, which is a no-op in these
contexts (``self.in_paragraph`` is deliberately ``False`` there), so an
adjacent expression and the ``mi(...)``/``$...$`` call land with zero
characters between them -- rejected by Typst's parser with "expected comma"
(inside a code-mode concat-context argument like a def-list term or a
collapsed field body) or "expected semicolon or line break" (inside a
``list.item({...})`` content block).

The top-level-paragraph shape (construct A below) already compiled BEFORE
this fix -- ``_add_paragraph_separator()`` alone is sufficient there -- and
is present only as a byte-identical regression guard (RESEARCH.md
Pitfall 1), not a defect reproduction.

This gate deliberately drives ``-b typstpdf`` (never ``-b typst`` alone)
because the fatal only aborts the compile inside
``TypstPDFBuilder.finish()``; a ``-b typst`` build would emit the invalid
``.typ`` but never compile it, proving nothing.
"""

import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

import pytest

try:
    import typst  # noqa: F401

    TYPST_AVAILABLE = True
except ImportError:
    TYPST_AVAILABLE = False

# PDF text-fidelity sentinels (SC#3) -- prose that must survive the compile
# and appear in the extracted PDF text, adjacent to the math it surrounds.
PROSE_BEFORE_SENTINEL = "Text before math"
PROSE_AFTER_SENTINEL = "text after"
BLOCK_PROSE_SENTINEL = "Text before block math."

# Typst source tokens that must never leak into extracted PDF text -- their
# presence would mean the emitted .typ was never typeset (raw source dumped
# as literal text instead).
LEAK_SIGNATURES = ("mi(", "mitex(", "text(", "par({", "list(")

# MATH-02 / D-04: pre-fix pypdf-extracted PDF-text baselines, captured once
# in Task 1 from the UNFIXED translator and never regenerated post-fix. The
# invariance guard (below) asserts the fixed translator's own extracted text
# still equals these exact baselines.
PDF_TEXT_BASELINE_MITEX = (
    Path(__file__).parent / "fixtures" / "inline_math_pdf_text_mitex.golden.txt"
)
PDF_TEXT_BASELINE_NATIVE = (
    Path(__file__).parent / "fixtures" / "inline_math_pdf_text_native.golden.txt"
)


@pytest.fixture
def inline_math_after_text_render_gate_dir():
    """Return the path to the inline_math_after_text_render_gate fixture."""
    return Path(__file__).parent / "fixtures" / "inline_math_after_text_render_gate"


@pytest.fixture
def native_variant_dir(inline_math_after_text_render_gate_dir, tmp_path):
    """
    Return a copy of the fixture whose every math node carries the
    ``typst-native`` class -- the native ``$...$`` emission path.

    The ``typst_use_mitex`` switch that used to select this path from the
    SAME fixture (``-D typst_use_mitex=0``) was removed in v1.0.0; the
    per-node ``typst-native`` class is now the only route to native math.
    The copy is derived from the committed fixture by a mechanical rewrite
    (``:math:`` -> a ``math``-based role carrying the class, and a
    ``:class: typst-native`` option on every ``.. math::`` directive), so
    the two builds can never drift apart in content.
    """
    variant = tmp_path / "native_variant"
    shutil.copytree(
        inline_math_after_text_render_gate_dir,
        variant,
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    index = variant / "index.rst"
    lines = index.read_text(encoding="utf-8").splitlines()
    rewritten = [".. role:: nmath(math)", "   :class: typst-native", ""]
    directive = re.compile(r"^(\s*)\.\. math::")
    for line in lines:
        line = line.replace(":math:`", ":nmath:`")
        rewritten.append(line)
        match = directive.match(line)
        if match:
            rewritten.append(f"{match.group(1)}   :class: typst-native")
    index.write_text("\n".join(rewritten) + "\n", encoding="utf-8")
    return variant


@pytest.fixture
def temp_build_dir(tmp_path):
    """Provide a temporary directory for build output."""
    return tmp_path / "_build"


def _run_sphinx_build_typstpdf(
    source_dir: Path, build_dir: Path, extra_args: tuple = ()
) -> subprocess.CompletedProcess:
    """
    Run ``sphinx-build -b typstpdf`` as a subprocess and return the completed
    process (stdout/stderr captured as text).

    Invoked as ``sys.executable -m sphinx`` (never bare ``sphinx-build`` /
    ``uv run sphinx-build``) so the exact interpreter/venv already running
    this test is reused, sidestepping the documented NixOS-sandbox
    PATH-shadowing hazard (project memory: "NixOS sandbox test env").

    ``extra_args`` is an optional tuple of additional sphinx-build CLI
    arguments spliced into the command list before the source dir.
    """
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "sphinx",
            "-b",
            "typstpdf",
            *extra_args,
            str(source_dir),
            str(build_dir),
        ],
        capture_output=True,
        text=True,
    )


@pytest.mark.skipif(
    not TYPST_AVAILABLE,
    reason="typst-py is required for the inline-math-after-text render gate",
)
class TestInlineMathAfterTextRenderGate:
    """
    Real-compile regression gate proving inline math immediately following
    text -- in a bullet list item, a collapsed confval field body, and a
    definition-list term -- compiles through ``typst.compile()`` on both the
    mitex default path and the native ``$...$`` path, without dropping the
    already-working top-level-paragraph shape.

    Requirements: MATH-01 (Phase 34 scope -- backlog 999.1).
    """

    def test_typstpdf_separates_inline_math_mitex_path(
        self, inline_math_after_text_render_gate_dir, temp_build_dir
    ):
        """Build the fixture with the mitex default and confirm every
        construct compiles, separates correctly, and round-trips through the
        PDF text extraction."""
        result = _run_sphinx_build_typstpdf(
            inline_math_after_text_render_gate_dir, temp_build_dir
        )

        # 1. The build must exit cleanly.
        assert result.returncode == 0, (
            f"sphinx-build -b typstpdf failed:\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )

        # 2. A fatal inside TypstPDFBuilder.finish() is logged (not raised)
        # as an ERROR, so guard against the exact signatures explicitly.
        for signature in (
            "expected semicolon or line break",
            "expected comma",
            "Typst compilation failed",
        ):
            assert signature not in result.stderr, (
                f"typst.compile() rejected the emitted .typ with the fatal "
                f"'{signature}' -- the separator fix is not in effect:\n"
                f"stderr: {result.stderr}"
            )

        # 3. index.typ must exist.
        typ_output = temp_build_dir / "index.typ"
        assert typ_output.exists(), "index.typ was not emitted"
        typ_text = typ_output.read_text(encoding="utf-8")

        # 4. Construct B exact-string positive (bullet list item -- the
        # precision gate: exactly one newline separator, not zero, not two).
        assert (
            'text("Text before math ")\nmi(`E = m c^2`)\ntext(" text after.")'
            in typ_text
        ), (
            "Construct B (bullet list item) did not emit exactly one "
            f"newline separator around the inline math call:\n{typ_text}"
        )

        # 5. Construct C exact-string positive (collapsed confval field
        # body -- exactly one ' + ' between the prose sibling and math).
        assert 'text("The value of ") + mi(`x`)' in typ_text, (
            "Construct C (collapsed :default: field body) did not '+' "
            f"concatenate the prose sibling and the inline math call:\n"
            f"{typ_text}"
        )

        # 6. Construct D exact-string positive (definition-list term).
        assert 'text("Term ") + mi(`E = m c^2`)' in typ_text, (
            "Construct D (definition-list term) did not '+' concatenate "
            f"the term prose and the inline math call:\n{typ_text}"
        )

        # 7. Construct E exact-string positive (visit_math_block, D-01).
        assert 'text("Text before block math.")\nmitex(`E = m c^2`)' in typ_text, (
            "Construct E (display math in a list item) did not newline-"
            f"separate from the preceding paragraph:\n{typ_text}"
        )

        # 8. Construct A byte-identical control (RESEARCH.md Pitfall 1 --
        # the fix must NOT double-separate the already-working path).
        assert (
            'par({text("With space before math: ")\nmi(`E = m c^2`)\ntext(" after.")})'
            in typ_text
        ), (
            "Construct A (top-level paragraph, spaced form) regressed -- "
            f"the plain-paragraph shape must stay byte-identical:\n{typ_text}"
        )
        assert (
            'par({text("No space where")\nmi(`E = m c^2`)\ntext("immediately follows.")})'
            in typ_text
        ), (
            "Construct A (top-level paragraph, backslash-escaped no-space "
            f"form) regressed -- must stay byte-identical:\n{typ_text}"
        )

        # 9. Juxtaposition guards -- no bare abutment of a preceding
        # expression directly against the math call.
        assert ")mi(" not in typ_text, (
            f"A preceding expression is juxtaposed directly against mi( "
            f"with no separator:\n{typ_text}"
        )
        assert ")mitex(" not in typ_text, (
            f"A preceding expression is juxtaposed directly against "
            f"mitex( with no separator:\n{typ_text}"
        )

        # 10. Stray-leading-operator guards (the boundary edge: math as the
        # first expression in a concat context must not emit a leading
        # operator, e.g. the confval :type: field body's sole math).
        assert (
            "{ + " not in typ_text
        ), f"A concat context emitted a stray leading '+' operator:\n{typ_text}"
        assert (
            "( + " not in typ_text
        ), f"A concat context emitted a stray leading '+' operator:\n{typ_text}"

        # 11. master.pdf (the wrapper's compiled output -- R4:
        # TypstPDFBuilder.finish() compiles only wrapper files) must exist
        # and be a real, non-empty PDF.
        pdf_output = temp_build_dir / "master.pdf"
        assert pdf_output.exists(), (
            "master.pdf was not produced -- typst.compile() aborted:\n"
            f"stderr: {result.stderr}"
        )
        assert pdf_output.stat().st_size > 0, "PDF file is empty"
        with open(pdf_output, "rb") as f:
            assert f.read(4) == b"%PDF", "Generated file is not a valid PDF"

        # 12. SC#3 text fidelity via pypdf. NFKC-normalize before comparing
        # the math sentinel: mitex renders math letters as Mathematical
        # Alphanumeric Symbols (U+1D400 block), which are NOT code-point-
        # equal to the authored ASCII source. Prose sentinels are compared
        # as plain code points (they are never re-encoded by mitex).
        import pypdf

        reader = pypdf.PdfReader(str(pdf_output))
        full_text = "\n".join(page.extract_text() for page in reader.pages)
        for sentinel in (
            PROSE_BEFORE_SENTINEL,
            PROSE_AFTER_SENTINEL,
            BLOCK_PROSE_SENTINEL,
        ):
            assert sentinel in full_text, (
                f"Expected prose sentinel {sentinel!r} missing from "
                f"extracted PDF text:\n{full_text}"
            )
        normalized_text = unicodedata.normalize("NFKC", full_text)
        assert "mc" in normalized_text, (
            "Expected the math body's 'mc' substring (NFKC-normalized, "
            "since mitex renders math letters as Mathematical Alphanumeric "
            f"Symbols) in the extracted PDF text:\n{normalized_text}"
        )

        # 13. SC#3 leakage guard -- no raw Typst source token in extracted
        # PDF text.
        for leak in LEAK_SIGNATURES:
            assert leak not in full_text, (
                f"Raw Typst source token {leak!r} leaked into extracted PDF "
                f"text -- the .typ was not typeset:\n{full_text}"
            )

        # 14. Construct G exact-string positive (mitex path, WR-02) -- the
        # id anchor and the mitex(...) call are newline-separated, never
        # juxtaposed on the same line.
        assert (
            "[#metadata(none) <index:equation-construct-g-labeled-eq>]\n\n"
            "mitex(`G = m a" in typ_text
        ), (
            "Construct G (labeled display math in a list item, mitex path) "
            f"did not newline-separate its id anchor from the mitex(...) "
            f"call:\n{typ_text}"
        )
        assert "]mitex(" not in typ_text, (
            "Construct G's id anchor (mitex path) is juxtaposed directly "
            f"against mitex( with no separator:\n{typ_text}"
        )

        # 15. Construct F exact-string positive (WR-03) -- no separator or
        # leading operator precedes the sole math expression in the list
        # item.
        assert "list({\nparbreak()\n\nmi(`a+b`)" in typ_text, (
            "Construct F (list item whose sole content is inline math) "
            f"emitted an unexpected separator or operator before the sole "
            f"math expression:\n{typ_text}"
        )

        # 16. Construct E MATH-02 boundary assertions (mitex path). Exactly
        # one blank line (two newlines) must separate the block math call
        # from the following parbreak() -- not two blank lines (the
        # pre-fix defect) and not zero (which would juxtapose the two).
        assert (
            'text("Text before block math.")\nmitex(`E = m c^2`)\n\nparbreak()'
            in typ_text
        ), (
            "Construct E (mitex path) did not emit exactly one blank line "
            f"after the block math call:\n{typ_text}"
        )
        assert "mitex(`E = m c^2`)\n\n\nparbreak()" not in typ_text, (
            "Construct E (mitex path) still emits the MATH-02 redundant "
            f"second blank line after the block math call:\n{typ_text}"
        )
        assert "mitex(`E = m c^2`)\nparbreak()" not in typ_text, (
            "Construct E (mitex path) emits zero blank lines after the "
            f"block math call -- juxtaposed against the next parbreak():\n"
            f"{typ_text}"
        )

        # 17. Construct G MATH-02 boundary assertions (mitex path) -- the
        # same boundary check for the labeled equation. The payload spans
        # multiple source lines because the directive content's trailing
        # blank lines flow into node.astext(); copied verbatim from the
        # pre-fix build, not retyped from the reST.
        assert "mitex(`G = m a\n\n`)\n\nparbreak()" in typ_text, (
            "Construct G (mitex path) did not emit exactly one blank line "
            f"after the labeled block math call:\n{typ_text}"
        )
        assert "mitex(`G = m a\n\n`)\n\n\nparbreak()" not in typ_text, (
            "Construct G (mitex path) still emits the MATH-02 redundant "
            f"second blank line after the labeled block math call:\n"
            f"{typ_text}"
        )
        assert "mitex(`G = m a\n\n`)\nparbreak()" not in typ_text, (
            "Construct G (mitex path) emits zero blank lines after the "
            f"labeled block math call:\n{typ_text}"
        )

        # 18. Construct H invariance assertion (mitex path, MATH-02
        # single-element edge) -- with no following sibling inside the
        # list item, the trailing separator flag has no consumer, so this
        # emission must be byte-identical before and after the fix.
        assert "list({\nmitex(`H = m g h`)\n\n\n})" in typ_text, (
            "Construct H (mitex path, single-element edge) did not match "
            f"the expected byte-identical emission:\n{typ_text}"
        )

    def test_typstpdf_separates_inline_math_native_path(
        self, native_variant_dir, temp_build_dir
    ):
        """Build the fixture's ``typst-native`` variant (the native
        ``$...$`` math path) and confirm the same separator correctness."""
        result = _run_sphinx_build_typstpdf(native_variant_dir, temp_build_dir)

        # 1. The build must exit cleanly, with the same fatal signatures
        # absent.
        assert result.returncode == 0, (
            f"sphinx-build -b typstpdf (native math) failed:\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        for signature in (
            "expected semicolon or line break",
            "expected comma",
            "Typst compilation failed",
        ):
            assert signature not in result.stderr, (
                f"typst.compile() rejected the emitted .typ (native math) "
                f"with the fatal '{signature}':\n{result.stderr}"
            )

        # 2. index.typ must exist and use the native $...$ form -- proving
        # the typst-native class actually reached the translator.
        typ_output = temp_build_dir / "index.typ"
        assert typ_output.exists(), "index.typ was not emitted"
        typ_text = typ_output.read_text(encoding="utf-8")
        # Each equation is in a block that gives it an alternative text (Issue
        # #309). The separators are around the block, so take its place.
        typ_text, blocks = re.subn(
            r'\{set math\.equation\(alt: "(?:[^"\\]|\\.)*"\); (\$[^$]*\$)\}',
            r"\1",
            typ_text,
        )
        assert blocks == typ_text.count("$") // 2, typ_text
        assert "$E = m c^2$" in typ_text, (
            "Expected the native $...$ math form in the emitted .typ -- "
            f"the typst-native class did not apply:\n{typ_text}"
        )
        assert "mi(`" not in typ_text, (
            "The mitex mi(`...`) form is still present -- the "
            f"typst-native class did not reach the translator:\n"
            f"{typ_text}"
        )

        # 3. Construct B native exact-string positive.
        assert 'text("Text before math ")\n$E = m c^2$' in typ_text, (
            "Construct B (bullet list item, native path) did not emit "
            f"exactly one newline separator:\n{typ_text}"
        )

        # 4. Construct D native exact-string positive.
        assert 'text("Term ") + $E = m c^2$' in typ_text, (
            "Construct D (definition-list term, native path) did not '+' "
            f"concatenate the term prose and the native math span:\n{typ_text}"
        )

        # 5. Juxtaposition guard for the native path.
        assert ")$" not in typ_text, (
            f"A preceding expression is juxtaposed directly against a "
            f"native $...$ span with no separator:\n{typ_text}"
        )

        # 6. master.pdf (the wrapper's compiled output) must exist and be a
        # real, non-empty PDF.
        pdf_output = temp_build_dir / "master.pdf"
        assert pdf_output.exists(), (
            "master.pdf was not produced -- typst.compile() aborted "
            f"(native math path):\nstderr: {result.stderr}"
        )
        assert pdf_output.stat().st_size > 0, "PDF file is empty"
        with open(pdf_output, "rb") as f:
            assert f.read(4) == b"%PDF", "Generated file is not a valid PDF"

        # 7. PDF text fidelity + leakage guard.
        import pypdf

        reader = pypdf.PdfReader(str(pdf_output))
        full_text = "\n".join(page.extract_text() for page in reader.pages)
        for sentinel in (PROSE_BEFORE_SENTINEL, PROSE_AFTER_SENTINEL):
            assert sentinel in full_text, (
                f"Expected prose sentinel {sentinel!r} missing from "
                f"extracted PDF text (native path):\n{full_text}"
            )
        for leak in LEAK_SIGNATURES:
            assert leak not in full_text, (
                f"Raw Typst source token {leak!r} leaked into extracted PDF "
                f"text (native path):\n{full_text}"
            )

        # 8. Construct E native exact-string positive (WR-04) -- the
        # preceding text emission and the native display-math call are
        # newline-separated.
        assert 'text("Text before block math.")\n$ E = m c^2 $' in typ_text, (
            "Construct E (display math in a list item, native path) did "
            f"not newline-separate from the preceding paragraph:\n{typ_text}"
        )

        # 9. Construct G native exact-string positive (WR-02, native half)
        # -- the id anchor and the native $...$ call are newline-separated,
        # never juxtaposed on the same line.
        assert (
            "[#metadata(none) <index:equation-construct-g-labeled-eq>]\n\n"
            "$ G = m a" in typ_text
        ), (
            "Construct G (labeled display math in a list item, native "
            f"path) did not newline-separate its id anchor from the "
            f"native $...$ call:\n{typ_text}"
        )
        assert "]$" not in typ_text, (
            "Construct G's id anchor (native path) is juxtaposed directly "
            f"against a native $...$ span with no separator:\n{typ_text}"
        )

        # 10. Construct E MATH-02 boundary assertions (native path).
        assert (
            'text("Text before block math.")\n$ E = m c^2 $\n\nparbreak()' in typ_text
        ), (
            "Construct E (native path) did not emit exactly one blank "
            f"line after the block math call:\n{typ_text}"
        )
        assert "$ E = m c^2 $\n\n\nparbreak()" not in typ_text, (
            "Construct E (native path) still emits the MATH-02 redundant "
            f"second blank line after the block math call:\n{typ_text}"
        )
        assert "$ E = m c^2 $\nparbreak()" not in typ_text, (
            "Construct E (native path) emits zero blank lines after the "
            f"block math call:\n{typ_text}"
        )

        # 11. Construct G MATH-02 boundary assertions (native path) -- the
        # native span's payload spans multiple source lines the same way
        # the mitex payload does; copied verbatim from the pre-fix build.
        assert "$ G = m a\n\n $\n\nparbreak()" in typ_text, (
            "Construct G (native path) did not emit exactly one blank "
            f"line after the labeled block math call:\n{typ_text}"
        )
        assert "$ G = m a\n\n $\n\n\nparbreak()" not in typ_text, (
            "Construct G (native path) still emits the MATH-02 redundant "
            f"second blank line after the labeled block math call:\n"
            f"{typ_text}"
        )
        assert "$ G = m a\n\n $\nparbreak()" not in typ_text, (
            "Construct G (native path) emits zero blank lines after the "
            f"labeled block math call:\n{typ_text}"
        )

        # 12. Construct H invariance assertion (native path, MATH-02
        # single-element edge) -- byte-identical before and after the fix.
        assert "list({\n$ H = m g h $\n\n\n})" in typ_text, (
            "Construct H (native path, single-element edge) did not match "
            f"the expected byte-identical emission:\n{typ_text}"
        )

    def test_block_math_pdf_text_is_invariant_across_the_math02_fix(
        self, inline_math_after_text_render_gate_dir, native_variant_dir, temp_build_dir
    ):
        """
        D-04: the compiled PDF's pypdf-extracted text must be byte-for-byte
        identical before and after the MATH-02 fix, on both the mitex and
        native emission paths -- turning "this whitespace-only change is
        typographically inert" into a test rather than a claim.

        Compares each freshly-built PDF's extracted text against the
        pre-fix baseline captured once in Task 1
        (``PDF_TEXT_BASELINE_MITEX`` / ``PDF_TEXT_BASELINE_NATIVE``), which
        is never regenerated post-fix. PDF *bytes* are deliberately never
        compared -- Typst embeds a ``CreationDate``/``ModDate`` in every
        compile, so two builds of identical input differ in bytes even
        when their extracted text and page count are identical.
        """
        import difflib

        import pypdf

        for label, source_dir, baseline_path in (
            ("mitex", inline_math_after_text_render_gate_dir, PDF_TEXT_BASELINE_MITEX),
            ("native", native_variant_dir, PDF_TEXT_BASELINE_NATIVE),
        ):
            build_dir = temp_build_dir / label
            result = _run_sphinx_build_typstpdf(source_dir, build_dir)
            assert result.returncode == 0, (
                f"sphinx-build -b typstpdf ({label} path) failed:\n"
                f"stdout: {result.stdout}\nstderr: {result.stderr}"
            )
            # R4: the wrapper's compiled output is master.pdf.
            pdf_output = build_dir / "master.pdf"
            assert pdf_output.exists(), (
                f"master.pdf was not produced ({label} path):\n"
                f"stderr: {result.stderr}"
            )

            reader = pypdf.PdfReader(str(pdf_output))
            # The baseline is older than the index: its page and its line in the
            # contents.
            pages = [page.extract_text() for page in reader.pages]
            assert pages.pop().startswith("Index\n")
            full_text = re.sub(r"\nIndex[ .]+4(?=\n)", "", "\n".join(pages))
            baseline_text = baseline_path.read_text(encoding="utf-8")
            # The historical golden predates #293. Only the default template's
            # duplicate TOC title and shifted heading numbers are intentional
            # changes; keep the original golden and all math/body text intact.
            baseline_text = baseline_text.replace(
                "\n1 Contents\nContents\n2 Inline Math After Text Render Gate ",
                "\nContents\n1 Inline Math After Text Render Gate ",
                1,
            ).replace(
                "\n2 Inline Math After Text Render Gate\n",
                "\n1 Inline Math After Text Render Gate\n",
                1,
            )

            if full_text != baseline_text:
                diff = "\n".join(
                    difflib.unified_diff(
                        baseline_text.splitlines(),
                        full_text.splitlines(),
                        fromfile=f"baseline ({label})",
                        tofile=f"current ({label})",
                        lineterm="",
                    )
                )
                pytest.fail(
                    f"Extracted PDF text ({label} path) differs from the "
                    f"committed pre-fix baseline -- the MATH-02 fix is not "
                    f"typographically inert:\n{diff}"
                )
