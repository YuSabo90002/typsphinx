# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && ls tests/test_*.py | LC_ALL=C xargs -P 4 -n 25 uv run pytest -q -p no:cacheprovider`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — tests run in parallel, and Windows in two shards

Goal: a CI run takes about seven minutes instead of seventeen and runs the same tests.
Review depth: full

| Task | Title | Deps | Files |
|------|-------|------|-------|
| T001 | Run the tests with four workers and split the Windows jobs | — | .github/workflows/ci.yml, .github/workflows/macos.yml, .github/workflows/release.yml, tox.ini, pyproject.toml, uv.lock, tests/conftest.py, tests/test_ci_matrix_gate.py, tests/test_parallel_tests_gate.py, tests/test_codly2_render_gate.py, CLAUDE.md |

## Surface contract

### GitHub Actions run of ci.yml — T001

Criteria: SC1, SC5
Entry: the run that the orchestrator starts with `gh workflow run ci.yml --ref ci/M009-probe` at the reviewed commit; `gh run view <id>` or its web page
States: empty — not applicable, every trigger starts all jobs; loading — jobs are listed as queued or in progress under their names; error — a failing test makes its job and the run red, and the log names the test; success — 15 green jobs, and a log line with the passed and skipped tests in each test job
Walkthrough:
1. List the jobs of the run: three Ubuntu and six Windows test jobs under the names of SC1, and lint, type check, coverage, build and two integration jobs; all succeeded.
2. Read the last pytest line of each test job; for each Python version the tests of the two Windows shards add up to those of the Ubuntu job.
3. Read the durations of the jobs and write them next to those of run 52048179392, the last one on `main` before this milestone.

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
| E1 | T001 | tests/test_parallel_tests_gate.py |
| E2 | T001 | tests/test_parallel_tests_gate.py |
| E3 | T001 | tests/test_ci_matrix_gate.py |

## Dependency notes

One task: the gates compare the workflows, `tox.ini` and the shard option with each other, so a split would leave a failing state in between.
