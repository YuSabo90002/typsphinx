"""
Tests for the native Typst math path and the mitex default.

The ``typst_use_mitex`` option and its regex-level LaTeX-to-Typst converter
were removed in v1.0.0 (M012): math always renders through mitex, and the
per-node ``typst-native`` class is the only route to native ``$...$`` math.
The native-rendering assertions below therefore drive that class; the
converter-only tests (Greek letters, ``\\frac``, ``\\sum``, the unsupported-
syntax warning) were deleted with the converter.
"""

import pytest
from docutils import nodes
from docutils.parsers.rst import states
from docutils.utils import Reporter


@pytest.fixture
def simple_document():
    """Create a simple document for testing."""
    reporter = Reporter("", 2, 4)
    doc = nodes.document("", reporter=reporter)
    doc.settings = states.Struct()
    doc.settings.env = None
    doc.settings.language_code = "en"
    doc.settings.strict_visitor = False
    return doc


@pytest.fixture
def stale_mitex_off_builder(mock_builder):
    """Mock builder whose config still carries a stale
    ``typst_use_mitex = False`` attribute -- the translator must ignore it."""
    mock_builder.config.typst_use_mitex = False
    return mock_builder


def test_native_inline_math_basic(simple_document, mock_builder):
    """
    Test that inline math with the ``typst-native`` class renders as native
    Typst math.
    """
    from typsphinx.translator import TypstTranslator

    translator = TypstTranslator(simple_document, mock_builder)

    math_node = nodes.math(text="x^2 + y^2", classes=["typst-native"])
    try:
        translator.visit_math(math_node)
    except nodes.SkipNode:
        pass
    translator.depart_math(math_node)

    output = translator.astext()
    # Should generate $x^2 + y^2$ instead of mi(`...`)
    assert (
        "$x^2 + y^2$" in output
    ), "Should use Typst native format for a typst-native node"
    assert "mi(" not in output, "Should not use mitex for a typst-native node"


def test_native_block_math_basic(simple_document, mock_builder):
    """
    Test that block math with the ``typst-native`` class renders as native
    Typst math.
    """
    from typsphinx.translator import TypstTranslator

    translator = TypstTranslator(simple_document, mock_builder)

    math_block = nodes.math_block(text="a + b = c", classes=["typst-native"])
    try:
        translator.visit_math_block(math_block)
    except nodes.SkipNode:
        pass
    translator.depart_math_block(math_block)

    output = translator.astext()
    # Should generate $ a + b = c $ instead of mitex(`...`)
    assert (
        "$ a + b = c $" in output
    ), "Should use Typst native format for a typst-native node"
    assert "mitex(" not in output, "Should not use mitex for a typst-native node"


def test_native_with_label(simple_document, mock_builder):
    """
    Test that labeled equations work on the native path.

    Requirement 5.4: Labeled Typst native equations
    """
    from typsphinx.translator import TypstTranslator

    translator = TypstTranslator(simple_document, mock_builder)

    # Math block with label
    math_block = nodes.math_block(text="E = m c^2", classes=["typst-native"])
    math_block["ids"] = ["einstein"]
    try:
        translator.visit_math_block(math_block)
    except nodes.SkipNode:
        pass
    translator.depart_math_block(math_block)

    output = translator.astext()
    # Should have both Typst native math and label
    assert (
        "$ E = m c^2 $" in output or "$E = m c^2$" in output
    ), "Should use Typst native syntax"
    assert "<einstein>" in output, "Should include label"
    assert "mitex(" not in output, "Should not use mitex"


def test_mitex_enabled_by_default(simple_document, mock_builder):
    """
    Test that math without the ``typst-native`` class renders through mitex.
    """
    from typsphinx.translator import TypstTranslator

    translator = TypstTranslator(simple_document, mock_builder)

    math_node = nodes.math(text=r"\alpha")
    try:
        translator.visit_math(math_node)
    except nodes.SkipNode:
        pass
    translator.depart_math(math_node)

    output = translator.astext()
    # Should use mitex by default
    assert "mi(" in output, "Should use mitex by default"
    assert r"\alpha" in output, "Should preserve LaTeX syntax with mitex"


def test_stale_use_mitex_false_still_renders_mitex(
    simple_document, stale_mitex_off_builder
):
    """
    A leftover ``typst_use_mitex = False`` no longer changes output: inline
    and block math still render through mitex, LaTeX source preserved.
    """
    from typsphinx.translator import TypstTranslator

    translator = TypstTranslator(simple_document, stale_mitex_off_builder)

    math_node = nodes.math(text=r"\frac{a}{b}")
    try:
        translator.visit_math(math_node)
    except nodes.SkipNode:
        pass
    translator.depart_math(math_node)
    math_block = nodes.math_block(text=r"\sum_{i=1}^{n} x_i")
    try:
        translator.visit_math_block(math_block)
    except nodes.SkipNode:
        pass
    translator.depart_math_block(math_block)

    output = translator.astext()
    assert r"mi(`\frac{a}{b}`)" in output
    assert r"mitex(`\sum_{i=1}^{n} x_i`)" in output
