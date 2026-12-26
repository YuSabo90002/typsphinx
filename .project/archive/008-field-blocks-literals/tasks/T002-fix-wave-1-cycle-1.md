---
id: T002
title: Fix wave 1 cycle 1 review findings in T001
wave: 2
deps: [T001]
status: done
agent: build_T002
base: 75725374dd3df14d17e3a1627985fbd2a3c032ba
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
- 2026-12-27 — implemented by coder. Uncommitted in the primary worktree.
  - Changed, `typsphinx/translator.py`: the line of the label takes the name with its dash and one real paragraph; the first part that prints anything else closes it.
    - An `image` directive is now a part of its own and not wrapped as a paragraph, so at the start of a description it goes below like the later ones. An image from a substitution stays in its line, also if the only paragraph of the description holds a diagram.
    - The name is recognized by the dash that Sphinx writes (`--`, or `–`/`—` with `smartquotes`), no longer by a trailing space.
    - Review warning fixed as well: `tabularcolumns` and a footnote definition in front of the first paragraph no longer close the line.
  - Changed, `tests/test_field_blocks_literals_render_gate.py` (1571 cases, 49 s). `CHANGELOG.md` and the other gates are not edited; the entry for #249 is true as it stands.
    - The position of every image is read from the PDF. An image without text beside it needs an entry in the flow, and the number of such images must match, in every case of the gate.
    - An entry of a flow must now stand on one line. Before, a first paragraph below `x --` passed as well as one beside it. No older case failed under this check.
    - New: `start-*` (eight kinds of images and seven first paragraphs, for `:param:`, `:returns:` and `:raises:`, in front of a paragraph, a list and a table), `image-and-diagram-*`, the dash under three settings of `smartquotes_action`, and one pinned output.
    - All printed text was compared with the flows. What no entry names is the frame (page numbers, signatures, language labels, second cells of some tables, words of links) or is checked by another field of the case.
  - Fails on the translator before the repair (75725374): 88 of 1571. 63 `start-*` cases with an image, a linked, sized, aligned, two images or a target at the start, or with everything hidden in front; 18 `start-*` cases with `tabularcolumns` or a note in front of the text; `first-param-image`, `-image-link`, `-two-images`; the three dash tests; `test_emitted_code`.
  - Checks on the final code: full suite (LC_ALL=C) 5356 passed, 7 skipped, 0 failed; `black --check .`, `ruff check .`, `mypy typsphinx/` clean.
  - SC7, 204 projects, 1003 `.typ` files: no difference to the code before the repair. Against 700a17509ee623ea964ef03699f7ba7c86a25071 the same six files differ as in the Log of T001; `docs/source` also in `changelog.typ`, by the new changelog entries that it includes.
  - Pages looked at: descriptions that begin with one, a linked, a sized and two images, and with a target, show the name on the line of the label and the images below at the left edge; images in text and paragraphs behind `tabularcolumns` or a note are beside the label.
  - Limits:
    - A `:returns:` that holds only `image` directives, one or more, has the same tree as one with substitutions and stays on the line of the label.
    - If the description has several paragraphs and the first one holds a diagram from a substitution, that paragraph stands below the label, as before the repair. A hidden `toctree` or a container with only a comment in front also closes the line. Nothing is lost.
  - Verify command (dispatch_driver.py verify): pass, exit 0, 3357 passed.
- 2026-12-26 — orchestrator Verify (sidecar gsd-path-verify/task-t002-verify): pass, exit 0; output tail:
  ```
   + sphinxcontrib-devhelp==2.0.0
   + sphinxcontrib-htmlhelp==2.1.0
   + sphinxcontrib-jsmath==1.0.1
   + sphinxcontrib-qthelp==2.0.0
   + sphinxcontrib-serializinghtml==2.0.0
   + sphinxext-opengraph==0.13.0
   + tomli-w==1.2.0
   + tox==4.68.3
   + tox-uv==1.38.0
   + tox-uv-bare==1.38.0
   + twine==7.0.0
   + types-docutils==0.23.0.20261122
   + typing-extensions==4.16.0
   + typsphinx==1.0.0 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t002-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  425 files would be left unchanged.
  ```
