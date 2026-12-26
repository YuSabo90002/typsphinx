# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && ls tests/test_*.py | LC_ALL=C xargs -P 4 -n 25 uv run pytest -q -p no:cacheprovider`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — glossary terms, acks lists and variable parts are complete in the PDF

Goal: a glossary entry shows all its terms, `.. acks::` keeps its markup, and the variable part of `:samp:` and `:file:` is italic; everything else is written as today.
Review depth: full

## Surface contract

### typstpdf PDF output — T001

Criteria: SC1, SC2, SC3, SC4, SC5, SC6
Entry: `uv run python -m sphinx -b typstpdf <source dir> <output dir>`, then open the PDF named by `typst_documents`
States: empty — an entry without a definition shows its terms, an empty acks item is left out; loading — not applicable, the build is a batch command; error — a build that fails exits non-zero and names the Typst error; success — exit 0, no new warning, all terms, definitions, images and notes printed, every link leads to its target
Walkthrough:
1. Build a page with a glossary entry of three terms, one with a footnote and one with an image, and a `:term:` reference to each; look at the rendered page and follow the links. Repeat with `:sorted:` and in MyST.
2. Build a MyST page with a term that has three definitions, in a plain definition list and in one with the `glossary` class; all definitions are there in order.
3. Build an `.. acks::` list with a footnote, a citation, bold text, a link, an image, math and a target that is referenced elsewhere; it is one sentence with its markup. Add a nested list to an item and build again; it is a bullet list.
4. Build `:samp:` and `:file:` in running text, a heading, a caption, a table cell, a definition term and a `parsed-literal`, with the default template and with one that draws a box around inline code; the variable part is italic and there is one box per literal.
5. Build all three in a list item, a titled admonition, a figure legend, a footnote body and the header of a table over three pages; everything is drawn, and each note is printed once.
6. Build `docs/source`, `examples/basic` and `examples/advanced` with the code before and after the change; the `.typ` files are identical.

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

## Held-out checks

| Edge | Task | Test |
|------|------|------|
| E1 | T001 | tests/test_terms_acks_samp_render_gate.py |
| E2 | T001 | tests/test_terms_acks_samp_render_gate.py |
| E3 | T001 | tests/test_terms_acks_samp_render_gate.py |
| E4 | T001 | tests/test_terms_acks_samp_render_gate.py |
| E5 | T001 | tests/test_terms_acks_samp_render_gate.py |
| E6 | T001 | tests/test_terms_acks_samp_render_gate.py |
| E7 | T001 | tests/test_terms_acks_samp_render_gate.py |
| E8 | T001 | tests/test_terms_acks_samp_render_gate.py |
| E9 | T001 | tests/test_terms_acks_samp_render_gate.py |
| E10 | T001 | tests/test_terms_acks_samp_render_gate.py |

## Dependency notes

One task: every part changes `typsphinx/translator.py`.
