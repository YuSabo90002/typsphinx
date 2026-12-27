# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && ls tests/test_*.py | LC_ALL=C xargs -P 4 -n 25 uv run pytest -q -p no:cacheprovider`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — labels and notes exist once, whatever Typst repeats

Goal: headings, headers of long tables, captions and footnote bodies hold any markup, every reference resolves and every note is printed exactly once.
Review depth: full

## Surface contract

### typstpdf PDF output — T001

Criteria: SC1, SC2, SC3, SC4, SC5, SC6, SC7
Entry: `uv run python -m sphinx -b typstpdf <source dir> <output dir>`, then open the PDF named by `typst_documents`
States: empty — a heading, header or caption without labels and notes gives the same output as before; loading — not applicable, the build is a batch command; error — a build that fails exits non-zero and names the Typst error; success — exit 0, no new warning, every note once, every link leads to the page of its target
Walkthrough:
1. Build a project whose headings hold a target, an image with an id, a citation and a footnote, with references from the same and another document; it exits 0, the note is under its heading's page and not on the contents page, and the mark has the same number in both places.
2. Follow the links of that PDF, from the contents page and from the references: each leads to the page of its target.
3. Build a `list-table` and a grid table over three pages whose header cells hold a footnote, a citation, a target, a glossary and a `py:function`, with references to each; render the pages: the header repeats on every page, the note is printed once on the page where the table starts.
4. Build a figure whose caption and legend hold images with ids and references to them; then the same with a user template that prints lists of figures and tables, with a footnote and a citation in captions.
5. Build notes with an option list, a glossary and a titled admonition, cited from a definition term, a glossary term and an admonition title: the citing element and the note are complete.
6. Render ``see [#n]_, next`` and look at the distance between mark and comma; compare with a second citation of the note.
7. Build a MyST page with references to `[text]{#id}` and a literal with an id, in a paragraph and in a heading.
8. Build `docs/source`, `examples/basic` and `examples/advanced` with the code before and after the change; the extracted text is equal.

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
| E1 | T001 | tests/test_repeated_content_render_gate.py |
| E2 | T001 | tests/test_repeated_content_render_gate.py |
| E3 | T001 | tests/test_repeated_content_render_gate.py |
| E4 | T001 | tests/test_repeated_content_render_gate.py |
| E5 | T001 | tests/test_repeated_content_render_gate.py |
| E6 | T001 | tests/test_repeated_content_render_gate.py |

## Dependency notes

One task: every part changes `typsphinx/translator.py`.
