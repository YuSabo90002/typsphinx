# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && ls tests/test_*.py | LC_ALL=C xargs -P 4 -n 25 uv run pytest -q -p no:cacheprovider`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — markup survives its container, macOS leaves the CI run

Goal: every combination of construct and container named in INTENT.md is correct in the PDF, documents that worked keep their text, and a missing macOS runner can no longer fail a CI run.
Review depth: full

## Surface contract

### typstpdf PDF output — T001

Criteria: SC1, SC2, SC3, SC4, SC5
Entry: `uv run python -m sphinx -b typstpdf <source dir> <output dir>`, then open the PDF named by `typst_documents`
States: empty — an empty cell stays empty and the next cell keeps its content; loading — not applicable, the build is a batch command; error — a build that fails exits non-zero and names the Typst error; success — exit 0, no new warning, and all text in the PDF once and in source order
Walkthrough:
1. Build a project with a `list-table` whose cells hold a footnote reference, a captioned figure, a titled admonition, a definition list, an option list, a glossary and a `py:function` signature; the command exits 0.
2. Extract the text and render the pages to PNG: each construct is complete, in order, and inside its cell; the footnote text is at the bottom of the page.
3. Build a project with `H\ :sub:`2`\ O`, a footnote reference, an inline target, `:envvar:`, `:pep:` and a raw Typst role in a list item, a definition term, a `:param:` description, a heading, a figure caption and an admonition title; it exits 0 and every text is in the PDF.
4. In that project, follow a reference to an inline target in a paragraph: the link leads to the target.
5. Build a titled admonition inside a `.. warning::` and inside another titled admonition; every level shows its own title.
6. Build `docs/source` and `examples/basic` with the code before and after the change; the extracted text is equal.

## Wave 2 — fix wave 1 cycle 1 review findings

Goal: Repair the blocking findings of the wave 1 cycle 1 review without changing source task contracts.
Review depth: full

| Task | Title | Deps | Files |
|------|-------|------|-------|
| T003 | Fix wave 1 cycle 1 review findings in T001 | T001 | CHANGELOG.md, tests/fixtures/container_markup_render_gate, tests/test_captioned_table_propagated_target_render_gate.py, tests/test_container_markup_render_gate.py, tests/test_desc_break_marker_buffer_swap_gate.py, tests/test_footnotes.py, tests/test_inline_image_separator_render_gate.py, tests/test_nested_table_render_gate.py, tests/test_table_in_list_item_render_gate.py, tests/test_translator.py, typsphinx/translator.py |

## Intent coverage

| Criterion | Task | Acceptance |
|-----------|------|------------|
| SC1 | T001 | AC1 |
| SC2 | T001 | AC2 |
| SC3 | T001 | AC3 |
| SC4 | T001 | AC4 |
| SC5 | T001 | AC5 |
| SC6 | T002 | AC1 |
| SC7 | T001 | AC6 |

## Held-out checks

| Edge | Task | Test |
|------|------|------|
| E1 | T001 | tests/test_container_markup_render_gate.py |
| E3 | T001 | tests/test_container_markup_render_gate.py |
| E5 | T001 | tests/test_container_markup_render_gate.py |

## Dependency notes

T001 and T002 share no file and exchange nothing; they run in parallel.
