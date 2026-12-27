# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && ls tests/test_*.py | LC_ALL=C xargs -P 4 -n 25 uv run pytest -q -p no:cacheprovider`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — documentation that agrees with the code

Goal: handlers registered with `app.add_node()` run, the known errors in the documentation are gone, and the suite builds the corrected examples.
Review depth: full

| Task | Title | Deps | Files |
|------|-------|------|-------|
| T001 | Run registered node handlers and correct the docstrings | — | see the task |
| T002 | Correct the documentation and build its examples in the suite | T001 | see the task |

## Surface contract

### sphinx-build — T001

Criteria: SC1
Entry: `sphinx-build -b typst <source> <out>` and `sphinx-build -b typstpdf <source> <out>` with a `conf.py` that calls `app.add_node()`
States: empty — without registered handlers the output is as before; loading — not applicable, a command; error — a node without a Typst handler gives the known `unknown node type` warning and keeps its text; success — the output of the handler is in the `.typ` file and the PDF
Walkthrough:
1. Build a project with an own directive and node and a `typst=` handler, with both builders. No warning; the output of the handler is in the `.typ` file and visible in the PDF.
2. Remove the registration and build again: the warning appears and the text of the node stays.

### documentation site — T002

Criteria: SC2, SC3
Entry: `sphinx-build -b html docs/source <out>`, pages opened in a browser
States: empty — not applicable, static pages; loading — not applicable, static pages; error — an example that stops compiling fails the suite; success — pages without the listed errors
Walkthrough:
1. Open the Configuration page, copy the example of "Third-Party Extension Nodes" into a new project and build the PDF: it works as the page says.
2. Copy the math examples of Basic Examples and Advanced Examples into a page and build the PDF: integrals and matrices, no "int0infty".
3. Open Templates, Output Layout, Builders, Installation and Contributing and compare the corrected places with the findings.

## Intent coverage

| Criterion | Task | Acceptance |
|-----------|------|------------|
| SC1 | T001 | AC1 |
| SC2 | T002 | AC1 |
| SC3 | T002 | AC2 |
| SC4 | T001 | AC2 |
| SC5 | T002 | AC3 |
| SC6 | T002 | AC4 |
| SC7 | T001 | AC3 |

## Held-out checks

| Edge | Task | Test |
|------|------|------|
| E1 | T001 | tests/test_custom_node_handlers_gate.py |
| E2 | T001 | tests/test_custom_node_handlers_gate.py |
| E3 | T002 | tests/test_docs_examples_build_gate.py |

## Dependency notes

T002 depends on T001: its example for third-party nodes and the gate that builds it need the handler lookup of T001 in `typsphinx/writer.py`. A reviewer sees it when the example builds without `unknown node type`.
