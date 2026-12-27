# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && ls tests/test_*.py | LC_ALL=C xargs -P 4 -n 25 uv run pytest -q -p no:cacheprovider`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — markup in literal blocks and code captions is rendered

Goal: a `parsed-literal` and the caption of a code block show their images, notes, links and styles in the PDF, and code blocks look as they do today.
Review depth: full

## Surface contract

### typstpdf PDF output — T001

Criteria: SC1, SC2, SC3, SC4, SC5, SC6
Entry: `uv run python -m sphinx -b typstpdf <source dir> <output dir>`, then open the PDF named by `typst_documents`
States: empty — a block without markup gives the same output as before, a block with only left-out content looks like an empty code block; loading — not applicable, the build is a batch command; error — a build that fails exits non-zero and names the Typst error; success — exit 0, no new warning, every image drawn, every note once, every link leads to its target
Walkthrough:
1. Build a page with a `parsed-literal` that holds an image, a footnote, a citation, `:abbr:`, bold, a link, math and a target that is referenced elsewhere; look at the rendered page and follow the links.
2. Build the same text once with and once without markup, with a language, line numbers, a long wrapped line and bold text over two lines; compare the rendered blocks: only the markup differs.
3. Build `code-block` and `literalinclude` captions with the same markup, then again with a user template that prints a list of code blocks; the note is printed once, below the page of the block, and the list shows the markup.
4. Build both in a list item, a titled admonition, a figure legend, a footnote body and the header of a table over three pages; everything is drawn, and the note is printed once.
5. Build a page with `:download:` in a paragraph and in a `parsed-literal` with `-W`; it exits 0 and the text is there.
6. Build `docs/source`, `examples/basic` and `examples/advanced` with the code before and after the change; the extracted text is equal.

## Wave 2 — fix wave 1 cycle 1 review findings

Goal: Repair the blocking findings of the wave 1 cycle 1 review without changing source task contracts.
Review depth: full

| Task | Title | Deps | Files |
|------|-------|------|-------|
| T002 | Fix wave 1 cycle 1 review findings in T001 | T001 | CHANGELOG.md, tests/test_citation_caption_dangling_label_gate.py, tests/test_codly2_output_gate.py, tests/test_container_markup_render_gate.py, tests/test_literal_markup_render_gate.py, tests/test_repeated_content_render_gate.py, tests/test_translator.py, typsphinx/translator.py |

## Wave 3 — fix wave 1 cycle 2 review findings

Goal: Repair the blocking findings of the wave 1 cycle 2 review without changing source task contracts.
Review depth: full

| Task | Title | Deps | Files |
|------|-------|------|-------|
| T003 | Fix wave 1 cycle 2 review findings in T001 | T001, T002 | CHANGELOG.md, tests/test_citation_caption_dangling_label_gate.py, tests/test_codly2_output_gate.py, tests/test_container_markup_render_gate.py, tests/test_literal_markup_render_gate.py, tests/test_repeated_content_render_gate.py, tests/test_translator.py, typsphinx/translator.py |

## Wave 4 — notes in footnote bodies are printed at every place of a page

Goal: a note cited in a footnote body, in a code block, a caption or any other content, is printed exactly once, also near the end of a page (P001 of `.project/review/PATCH-FINDINGS.md`).
Review depth: full

| Task | Title | Deps | Files |
|------|-------|------|-------|
| T004 | Print notes cited in a footnote body at every place of a page | T001, T002, T003 | CHANGELOG.md, tests/test_citation_caption_dangling_label_gate.py, tests/test_codly2_output_gate.py, tests/test_container_markup_render_gate.py, tests/test_footnotes.py, tests/test_literal_markup_render_gate.py, tests/test_nested_footnote_render_gate.py, tests/test_repeated_content_render_gate.py, tests/test_translator.py, typsphinx/translator.py |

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
| SC3 | T004 | AC1 |

## Held-out checks

| Edge | Task | Test |
|------|------|------|
| E1 | T001 | tests/test_literal_markup_render_gate.py |
| E2 | T001 | tests/test_literal_markup_render_gate.py |
| E3 | T001 | tests/test_literal_markup_render_gate.py |
| E4 | T001 | tests/test_literal_markup_render_gate.py |
| E5 | T001 | tests/test_literal_markup_render_gate.py |
| E6 | T001 | tests/test_literal_markup_render_gate.py |
| E7 | T001 | tests/test_literal_markup_render_gate.py |

## Dependency notes

One task: every part changes `typsphinx/translator.py`.
