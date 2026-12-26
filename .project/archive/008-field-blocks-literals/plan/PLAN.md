# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && ls tests/test_*.py | LC_ALL=C xargs -P 4 -n 25 uv run pytest -q -p no:cacheprovider`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — single fields hold blocks, and inline literals wrap and nest

Goal: the description of a lone parameter, return value or exception can hold blocks and several paragraphs; a line end in an inline literal is a space; a literal in a literal builds. Everything else is written as today.
Review depth: full

## Surface contract

### typstpdf PDF output — T001

Criteria: SC1, SC2, SC3, SC4, SC5, SC6, SC7
Entry: `uv run python -m sphinx -b typstpdf <source dir> <output dir>`, then open the PDF named by `typst_documents`
States: empty — a description that begins with a block shows its name and the block below; loading — not applicable, the build is a batch command; error — a build that fails exits non-zero and names the Typst error; success — exit 0, no new warning, all text, images and notes printed, every link leads to its target
Walkthrough:
1. Build a function with one `:param:` that holds text, a list, a code block, a table and a second paragraph, followed by `:returns:` with a list; look at the rendered page: the first paragraph stands beside the label, the rest below it, and `Returns:` starts on its own line.
2. Build a module through autodoc with `sphinx.ext.napoleon`, with a Google and a NumPy docstring whose single argument has a list; look at the page.
3. Build one `:param:` with three paragraphs, one with bold text at its end; they are separate paragraphs.
4. Build a paragraph with inline literals that wrap in the source, among them `:program:` and a code caption, next to a `parsed-literal` over two lines; only the `parsed-literal` keeps the line end.
5. Build a document in which a small extension makes a literal with a literal and a link inside, with the default template and with one that draws a box around inline code; there is one box and one text size.
6. Build walkthrough 1 in a list item, a titled admonition, a figure legend, a footnote body and the header of a table over three pages; everything is drawn, and each note is printed once.
7. Build `docs/source`, `examples/basic` and `examples/advanced` with the code before and after the change; only line ends in literals differ in the `.typ` files.

## Wave 2 — fix wave 1 cycle 1 review findings

Goal: Repair the blocking findings of the wave 1 cycle 1 review without changing source task contracts.
Review depth: full

| Task | Title | Deps | Files |
|------|-------|------|-------|
| T002 | Fix wave 1 cycle 1 review findings in T001 | T001 | CHANGELOG.md, tests/test_container_markup_render_gate.py, tests/test_field_blocks_literals_render_gate.py, tests/test_literal_markup_render_gate.py, tests/test_paragraph_soft_newline_render_gate.py, tests/test_terms_acks_samp_render_gate.py, tests/test_translator.py, typsphinx/translator.py |

## Wave 3 — fix wave 1 cycle 2 review findings

Goal: Repair the blocking findings of the wave 1 cycle 2 review without changing source task contracts.
Review depth: full

| Task | Title | Deps | Files |
|------|-------|------|-------|
| T003 | Fix wave 1 cycle 2 review findings in T001 | T001 | CHANGELOG.md, tests/test_container_markup_render_gate.py, tests/test_field_blocks_literals_render_gate.py, tests/test_literal_markup_render_gate.py, tests/test_paragraph_soft_newline_render_gate.py, tests/test_terms_acks_samp_render_gate.py, tests/test_translator.py, typsphinx/translator.py |

## Intent coverage

| Criterion | Task | Acceptance |
|-----------|------|------------|
| SC1 | T001 | AC1 |
| SC2 | T001 | AC2 |
| SC3 | T001 | AC3 |
| SC4 | T001 | AC4 |
| SC5 | T001 | AC5 |
| SC6 | T001 | AC6 |
| SC7 | T001 | AC7 |
| SC8 | T001 | AC8 |

## Held-out checks

| Edge | Task | Test |
|------|------|------|
| E1 | T001 | tests/test_field_blocks_literals_render_gate.py |
| E2 | T001 | tests/test_field_blocks_literals_render_gate.py |
| E3 | T001 | tests/test_field_blocks_literals_render_gate.py |
| E4 | T001 | tests/test_field_blocks_literals_render_gate.py |
| E5 | T001 | tests/test_field_blocks_literals_render_gate.py |
| E6 | T001 | tests/test_field_blocks_literals_render_gate.py |
| E7 | T001 | tests/test_field_blocks_literals_render_gate.py |
| E8 | T001 | tests/test_field_blocks_literals_render_gate.py |

## Dependency notes

One task: every part changes `typsphinx/translator.py`.
