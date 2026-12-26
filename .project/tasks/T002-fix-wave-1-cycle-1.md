---
id: T002
title: Fix wave 1 cycle 1 review findings in T001
wave: 2
deps: [T001]
status: pending
agent: null
base: null
worktree: null
task_branch: null
files:
  - CHANGELOG.md
  - tests/test_container_markup_render_gate.py
  - tests/test_field_blocks_literals_render_gate.py
  - tests/test_literal_markup_render_gate.py
  - tests/test_paragraph_soft_newline_render_gate.py
  - tests/test_terms_acks_samp_render_gate.py
  - tests/test_translator.py
  - typsphinx/translator.py
---

# T002 — Fix wave 1 cycle 1 review findings in T001

## Context

Repair task created from the wave 1 cycle 1 review of T001.
The failed criteria and every reviewer observation are recorded verbatim under Review findings.
The source task contracts are unchanged; read them and .project/intent/INTENT.md before editing.

## Approach

- Fix only what the Review findings name, inside the listed files; do not change the source
  tasks' acceptance criteria or interface contracts.
- Re-run the source tasks' Verify commands after the fix and record the result in the Log.

## Interface contract

- None

## Intent coverage

- None

## Acceptance criteria

1. When a function has a single `:param:` (with and without a type), `:keyword:`, `:ivar:`, `:returns:`, `:rtype:` or `:raises:`, its description is correct in the PDF with each of these after the text: bullet, enumerated, definition, option and field list, literal block, `code-block` with and without a caption, doctest, math, image, figure, table, admonition with and without a title, version directive, block quote, line block, rubric, raw Typst block, glossary and nested function description. This holds in reST, in MyST, in the C++, C and JavaScript domains where Sphinx builds the field the same way, and for autodoc docstrings with `sphinx.ext.napoleon`.
2. E1: a test proves a `:param:` and a `:returns:` that begin with a block.

## Verify

```bash
set -e
(
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check typsphinx tests && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_field_blocks_literals_render_gate.py tests/test_field_body_typography_render_gate.py tests/test_container_markup_render_gate.py tests/test_paragraph_soft_newline_render_gate.py tests/test_terms_acks_samp_render_gate.py tests/test_literal_markup_render_gate.py tests/test_repeated_content_render_gate.py tests/test_nested_footnote_render_gate.py tests/test_inline_literal_overflow_render_gate.py tests/test_translator.py
)
```

Heavy: no

## Review findings

### sc1
Criterion: When a function has a single `:param:` (with and without a type), `:keyword:`, `:ivar:`, `:returns:`, `:rtype:` or `:raises:`, its description is correct in the PDF with each of these after the text: bullet, enumerated, definition, option and field list, literal block, `code-block` with and without a caption, doctest, math, image, figure, table, admonition with and without a title, version directive, block quote, line block, rubric, raw Typst block, glossary and nested function description. This holds in reST, in MyST, in the C++, C and JavaScript domains where Sphinx builds the field the same way, and for autodoc docstrings with `sphinx.ext.napoleon`.
- When a function has a single `:param:` (with and without a type), `:keyword:`, `:ivar:`, `:returns:`, `:rtype:` or `:raises:`, its description is correct in the PDF with each of these after the text: bullet, enumerated, definition, option and field list, literal block, `code-block` with and without a caption, doctest, math, image, figure, table, admonition with and without a title, version directive, block quote, line block, rubric, raw Typst block, glossary and nested function description. This holds in reST, in MyST, in the C++, C and JavaScript domains where Sphinx builds the field the same way, and for autodoc docstrings with `sphinx.ext.napoleon`. — Edge E1 is violated; found: an `image` directive that begins the description stays on the line of the label, and is not below it. Probes: `:param x:` with an `image` directive and the paragraph `After text`; the same under `:returns:`; and two `image` directives and a list. In each the page shows the first image beside `Parameters: x --` or `Returns:`, and the second image stands below, so two equal directives are printed in two ways. The emitted code is `strong(raw("x")) + text(" -- ") + box(image("dot.png"))`. A figure, raw Typst, table, code, math, rubric and container at the start do go below. Cause: `typsphinx/translator.py`, `_paragraph_parts` wraps a lone image in a synthetic paragraph, and `_add_field_parts` takes that paragraph as the first paragraph of the line. The place does tell the cases apart: with anything behind it, an image from a role is inside a paragraph node of its own, and an image from the directive is a direct child (checked with `pseudoxml`). The gate does not see it: the cases `first-param-image`, `first-param-two-images` and `first-returns-image` have no entry for the image position in their flow, and the Log names only a description that holds nothing but an image or raw Typst. fix: in `_add_field_parts` (or by a mark set in `_paragraph_parts`) close the line in front of a paragraph made from a directive image when the description holds more parts, so that it is written by `_add_part` like the later images; an image inside its own paragraph node stays in the line. Add to the gate a check of the image position (below the line of the label, at its left edge) for `:param:` and `:returns:` with an `image`, a linked `image` and two `image` directives in front of a paragraph and of a list. A `:returns:` with only an image has the same tree shape as one with only an image role; it can stay as it is, if the Log says so

### t001_ac9
Criterion: E1: a test proves a `:param:` and a `:returns:` that begin with a block.
- E1: a test proves a `:param:` and a `:returns:` that begin with a block. — found: an `image` directive that begins the description stays on the line of the label, and is not below it. Probes: `:param x:` with an `image` directive and the paragraph `After text`; the same under `:returns:`; and two `image` directives and a list. In each the page shows the first image beside `Parameters: x --` or `Returns:`, and the second image stands below, so two equal directives are printed in two ways. The emitted code is `strong(raw("x")) + text(" -- ") + box(image("dot.png"))`. A figure, raw Typst, table, code, math, rubric and container at the start do go below. Cause: `typsphinx/translator.py`, `_paragraph_parts` wraps a lone image in a synthetic paragraph, and `_add_field_parts` takes that paragraph as the first paragraph of the line. The place does tell the cases apart: with anything behind it, an image from a role is inside a paragraph node of its own, and an image from the directive is a direct child (checked with `pseudoxml`). The gate does not see it: the cases `first-param-image`, `first-param-two-images` and `first-returns-image` have no entry for the image position in their flow, and the Log names only a description that holds nothing but an image or raw Typst. fix: in `_add_field_parts` (or by a mark set in `_paragraph_parts`) close the line in front of a paragraph made from a directive image when the description holds more parts, so that it is written by `_add_part` like the later images; an image inside its own paragraph node stays in the line. Add to the gate a check of the image position (below the line of the label, at its left edge) for `:param:` and `:returns:` with an `image`, a linked `image` and two `image` directives in front of a paragraph and of a list. A `:returns:` with only an image has the same tree shape as one with only an image role; it can stay as it is, if the Log says so

## Log

- 2026-12-26 — created by dispatch_driver.py fix-tasks from wave 1 cycle 1
