# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && ls tests/test_*.py | LC_ALL=C xargs -P 4 -n 25 uv run pytest -q -p no:cacheprovider`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — new Typst packages, updates through Renovate, a stable Windows CI

Goal: builds use the new package versions, later versions arrive as pull requests, and tests no longer download packages at the same time.
Review depth: full

| Task | Title | Deps | Files |
|------|-------|------|-------|
| T001 | Update the Typst packages, add Renovate and fetch packages before the tests | — | see the task |

## Surface contract

### typstpdf PDF output — T001

Criteria: SC1
Entry: `sphinx-build -b typstpdf <source> <out>` with a default `conf.py`
States: empty — a project without formulas, diagrams and admonitions looks as before; loading — not applicable, a command; error — broken DOT stops the build with Graphviz's message, as documented; success — a PDF with the new packages
Walkthrough:
1. Build a page with `\lVert x \rVert`, the same with `\left`, `\right` and a fraction, `\|x\|` and `gather*`. Look at the PDF: one double bar that grows, `\|` as before, all lines of `gather*`.
2. Build a page with diagrams, admonitions and code blocks with the old and the new versions; the pages look the same.

### Windows test jobs of ci.yml — T001

Criteria: SC6
Entry: `ci.yml` started by hand on a `ci/` branch with the final code, and a scratch workflow there that empties the package cache first
States: empty — an empty package cache is filled before the first test; loading — the fetch, a few seconds; error — a failed download is tried again, then one warning; success — all jobs pass
Walkthrough:
1. Open the run of `ci.yml`: all six Windows test jobs pass.
2. Open the run of the scratch workflow: the package lists before and after the tests are equal in both shards.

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
| SC9 | T001 | AC9 |

## Held-out checks

| Edge | Task | Test |
|------|------|------|
| E1 | T001 | tests/test_math_norm_render_gate.py |
| E2 | T001 | tests/test_renovate_config_gate.py |
| E3 | T001 | tests/test_typst_package_fetch_gate.py |
| E4 | T001 | tests/test_typst_package_fetch_gate.py |
| E5 | T001 | tests/test_typst_package_fetch_gate.py |

## Dependency notes

One task: the version-free tests make the Renovate pull requests possible, and all parts share the documentation and the test set-up.
