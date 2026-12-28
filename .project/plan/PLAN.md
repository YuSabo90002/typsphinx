# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && ls tests/test_*.py | LC_ALL=C xargs -P 4 -n 25 uv run pytest -q -p no:cacheprovider`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — right numbers and line breaks in the PDF

Goal: items in a repeated table header keep their number, and rubrics and raw Typst blocks start on their own line in every construct.
Review depth: full

| Task | Title | Deps | Files |
|------|-------|------|-------|
| T001 | Keep numbers in repeated headers and break lines before rubric and raw blocks | — | see the task |

## Surface contract

### sphinx-build — T001

Criteria: SC1, SC2, SC3, SC4
Entry: `sphinx-build -b typstpdf <source> <out>`
States: empty — a table without a numbered item in its header is written as before; loading — not applicable, a command; error — no new message, and a build that worked before still works; success — right numbers and line breaks in the PDF, without a warning
Walkthrough:
1. Build a project with `numfig = True` and a table over three or more pages, with a captioned figure, code block, nested table and Graphviz diagram in the header, and one of each after the table, each with a `:numref:`. The PDF shows the same number on every page, and the numbers after the table equal the references.
2. Add a user template that numbers equations and prints the lists of figures, tables and code blocks. The equation keeps its number, and each header item is listed once.
3. Build a page with a rubric and a raw Typst block after text in a note, block quote, container, definition list and table cell in a list item, and in a figure legend at the top level. Each starts on its own line; a raw role stays in its line.

## Intent coverage

| Criterion | Task | Acceptance |
|-----------|------|------------|
| SC1 | T001 | AC1 |
| SC2 | T001 | AC2 |
| SC3 | T001 | AC3 |
| SC4 | T001 | AC4 |
| SC5 | T001 | AC5 |
| SC6 | T001 | AC6 |

## Held-out checks

| Edge | Task | Test |
|------|------|------|
| E1 | T001 | tests/test_repeated_header_numbers_gate.py |
| E2 | T001 | tests/test_repeated_header_numbers_gate.py |
| E3 | T001 | tests/test_repeated_header_numbers_gate.py |
| E4 | T001 | tests/test_repeated_header_numbers_gate.py |
| E5 | T001 | tests/test_repeated_header_numbers_gate.py |
| E6 | T001 | tests/test_repeated_header_numbers_gate.py |
| E7 | T001 | tests/test_repeated_header_numbers_gate.py |
| E9 | T001 | tests/test_block_line_breaks_gate.py |
| E10 | T001 | tests/test_block_line_breaks_gate.py |

## Dependency notes

One task: both corrections change `typsphinx/translator.py`.
