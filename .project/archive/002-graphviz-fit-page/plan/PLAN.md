# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && ls tests/test_*.py | LC_ALL=C xargs -P 4 -n 25 uv run pytest -q -p no:cacheprovider`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — diagrams fit the page

Goal: every Graphviz diagram is whole in the PDF, a diagram that already fits looks the same as before, and a gate that measures rendered pages keeps it that way.
Review depth: full

## Surface contract

### typstpdf PDF output — T001

Criteria: SC1, SC2, SC3, SC4
Entry: `uv run python -m sphinx -b typstpdf <source dir> <output dir>`, then open the PDF named by `typst_documents`
States: empty — a digraph with one node shows that node at natural size; loading — not applicable, the build is a batch command; error — malformed DOT still exits non-zero with diagraph's message; success — exit 0 and every diagram whole inside the text area
Walkthrough:
1. Build a project with a `.. graphviz::` diagram of 12 long-labelled nodes on one rank using `-b typstpdf`; the command exits 0.
2. Render the page to PNG and look at it: all 12 nodes are visible inside the text area.
3. Put the same diagram in a captioned directive, a bullet list item, a block quote, an admonition and a `list-table` cell; render and confirm that each is whole inside its container.
4. Build a chain of 26 nodes with a caption long enough to wrap to three lines; the whole chain and the whole caption are on one page inside the text area.
5. Build a small `a -> b` diagram with the code before and after the change; both pages look identical.

## Wave 2 — fix wave 1 cycle 1 review findings

Goal: Repair the blocking findings of the wave 1 cycle 1 review without changing source task contracts.
Review depth: full

| Task | Title | Deps | Files |
|------|-------|------|-------|
| T002 | Fix wave 1 cycle 1 review findings in T001 | T001 | CHANGELOG.md, CLAUDE.md, docs/source/user_guide/diagrams.rst, tests/fixtures/graphviz_fit_render_gate, tests/test_diagraph_escaping_render_gate.py, tests/test_graphviz_docs_gate.py, tests/test_graphviz_fit_render_gate.py, tests/test_graphviz_malformed_dot_gate.py, tests/test_graphviz_render_gate.py, tests/test_inline_image_visibility_render_gate.py, tests/test_translator.py, typsphinx/templates/README.md, typsphinx/translator.py |

## Wave 3 — fix wave 1 cycle 2 review findings

Goal: Repair the blocking findings of the wave 1 cycle 2 review without changing source task contracts.
Review depth: full

| Task | Title | Deps | Files |
|------|-------|------|-------|
| T003 | Fix wave 1 cycle 2 review findings in T001 | T001, T002 | CHANGELOG.md, CLAUDE.md, docs/source/user_guide/diagrams.rst, tests/fixtures/graphviz_fit_render_gate, tests/test_diagraph_escaping_render_gate.py, tests/test_graphviz_docs_gate.py, tests/test_graphviz_fit_render_gate.py, tests/test_graphviz_malformed_dot_gate.py, tests/test_graphviz_render_gate.py, tests/test_inline_image_visibility_render_gate.py, tests/test_translator.py, typsphinx/templates/README.md, typsphinx/translator.py |

## Intent coverage

| Criterion | Task | Acceptance |
|-----------|------|------------|
| SC1 | T001 | AC1 |
| SC2 | T001 | AC2 |
| SC3 | T001 | AC3 |
| SC4 | T001 | AC4 |
| SC5 | T001 | AC5 |
| SC6 | T001 | AC6 |

## Dependency notes

Single task; no dependencies.
