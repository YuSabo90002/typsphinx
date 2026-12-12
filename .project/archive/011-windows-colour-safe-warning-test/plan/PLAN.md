# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs && LC_ALL=C uv run pytest tests/ && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && rm -rf docs/_build && cd docs && LC_ALL=C uv run sphinx-build -b typstpdf -E source _build/pdf`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — colour-safe warning test and coloured CI

Goal: the unknown-node warning test passes on coloured and uncoloured Sphinx stderr with unchanged assertion strictness, and every CI test job runs with Sphinx colour forced so this class fails on all platforms (T001).
Review depth: full

## Intent coverage

| Criterion | Task | Acceptance |
|-----------|------|------------|
| SC1 | T001 | AC1 |
| SC2 | T001 | AC2 |
| SC3 | T001 | AC3 |
| SC4 | T001 | AC4 |

## Dependency notes

- Single task; no dependencies.
- After T001 lands, the orchestrator pushes `gsd-path/M011` and dispatches `gh workflow run ci.yml --ref gsd-path/M011`; the windows-latest jobs are expected green before ship (INTENT.md Constraints, owner ruling 4A).
