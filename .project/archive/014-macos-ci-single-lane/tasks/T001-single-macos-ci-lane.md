---
id: T001
title: Reduce CI macOS to one non-blocking py3.14 lane and pin the matrix with a gate test
wave: 1
deps: []
status: done
agent: build_T001
base: b5a9a70991ddb510e04af9de47e2e0e6ca65ea61
worktree: null
task_branch: null
files:
  - .github/workflows/ci.yml
  - CLAUDE.md
  - tests/test_ci_matrix_gate.py
---

# T001 — Reduce CI macOS to one non-blocking py3.14 lane and pin the matrix with a gate test

## Context

`.github/workflows/ci.yml` job `test` (lines 11-56) uses a matrix `os: [ubuntu-latest, windows-latest, macos-latest]` × `python-version: ['3.12','3.13','3.14']` with `include` entries mapping each python-version to a `tox-env` (py312/py313/py314), `fail-fast: false`, job name `Test Python ${{ matrix.python-version }} on ${{ matrix.os }}`. That yields 9 test jobs. 17 of the last 30 failed CI runs were macOS-only `cancelled` jobs whose hosted arm64 runner was never acquired; macOS never caught a unique defect. The owner ruled (INTENT.md C1–C3): keep exactly one macOS job, `Test Python 3.14 on macos-latest`, inside the existing matrix, make it job-level `continue-on-error: true`, change nothing else about the other jobs. Required checks on `main` are `Test Python 3.12 on ubuntu-latest`, `Test Python 3.13 on ubuntu-latest`, `Lint and Format Check`, `Type Check`, `Code Coverage`, `Build Package` — they must remain byte-identical. No test parses `ci.yml` today except `tests/test_readme_structure_gate.py:74` (README badge). Prose describing the matrix lives in `CLAUDE.md:88` and the FORCE_COLOR comment at `ci.yml:41-44`.

## Approach

- Remove macOS 3.12 and 3.13 through the matrix itself (e.g. `exclude:` entries), keeping the job name template and the `include` python-version → tox-env mapping working for every remaining combination, including macOS 3.14.
- Make `continue-on-error` job-level and true only for the macOS combination (e.g. `continue-on-error: ${{ matrix.os == 'macos-latest' }}`). Judgment prohibition N1: a genuine macOS failure must stay visible as that job's own failed status on the run page — do not use step-level `continue-on-error`, `|| true`, `if:` skipping, or anything else that turns a failing macOS job green or removes it; only the run conclusion is shielded.
- Do not touch the lint, type-check, coverage, build or integration jobs, nor `drift.yml`, `docs.yml`, `links.yml`, `release.yml`. No CHANGELOG change. No dependency change (`pyproject.toml`, `uv.lock` untouched).
- Update the FORCE_COLOR comment in `ci.yml` and the CI bullet in `CLAUDE.md` (~line 88) so they describe ubuntu/windows × py312–py314 plus one non-blocking macOS py3.14 lane; no line in either file may still claim macOS runs all three Python versions. Leave released CHANGELOG entries and `tests/` docstrings alone (E4 search space).
- New `tests/test_ci_matrix_gate.py`: parse `ci.yml` with PyYAML (available in the `dev` env transitively via pybtex; mind that PyYAML parses the `on:` key as `True`), expand the `test` job's matrix (product of `os` × `python-version`, minus `exclude`, applying `include`), render job names from the `name:` template, and assert: (a) exactly the 7 SC1 names; (b) `continue-on-error` evaluates true only for the macOS combination and is absent/false on every other job in the workflow; (c) the six SC3 required-check names are produced exactly (top-level job `name:` values for lint/type/coverage/build). Include vacuous-pass guards (file exists, matrix non-empty) and consequence-focused assertion messages, following `tests/test_toolchain_config_gate.py` style. The test must fail against base d3d7b308's `ci.yml`.
- Python ≥3.12 builtin generics, black 88, ruff clean.

## Interface contract

- None

## Intent coverage

- SC1
- SC2
- SC3
- SC4
- SC5
- SC6

## Acceptance criteria

1. AC1 (SC1, E1): `ci.yml`'s `test` job expands to exactly `Test Python 3.12/3.13/3.14 on ubuntu-latest`, `Test Python 3.12/3.13/3.14 on windows-latest`, and `Test Python 3.14 on macos-latest` (runner `macos-latest`), with every combination still resolving its `tox-env`; no separately named macOS job exists.
2. AC2 (SC2, E2, N1): `continue-on-error` is job-level and true only for the macOS combination; no other job in `ci.yml` carries it; no step-level suppression, `|| true`, or skip is added.
3. AC3 (SC3, E3): the six required-check names are produced byte-identically to base d3d7b308.
4. AC4 (SC4, E4): in `CLAUDE.md` and `.github/workflows/ci.yml` no line claims macOS runs all three Python versions, and both describe the new shape; `CHANGELOG.md` is unchanged.
5. AC5 (SC5): `tests/test_ci_matrix_gate.py` passes on the task HEAD and fails when `ci.yml` is reverted to base d3d7b308.
6. AC6 (SC6): the edited `ci.yml` is valid workflow YAML whose dispatch on a probe branch can yield a run page with exactly one macOS test job and a `success` conclusion even when that job fails or is cancelled (observed by the orchestrator per PLAN.md Surface contract; the local gate proves the configuration that produces it).

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --locked && LC_ALL=C uv run pytest tests/test_ci_matrix_gate.py tests/test_readme_structure_gate.py -q -p no:cacheprovider && cp .github/workflows/ci.yml "${TMPDIR:-/tmp}/t001-new-ci.yml" && git show d3d7b3088db5b8ca8fe99b1869459c3cf5324eb9:.github/workflows/ci.yml > .github/workflows/ci.yml && { LC_ALL=C uv run pytest tests/test_ci_matrix_gate.py -q -p no:cacheprovider; rc=$?; cp "${TMPDIR:-/tmp}/t001-new-ci.yml" .github/workflows/ci.yml; test "$rc" -ne 0; } && test -z "$(git diff d3d7b3088db5b8ca8fe99b1869459c3cf5324eb9 -- CHANGELOG.md pyproject.toml uv.lock)" && ! grep -nE 'ubuntu/windows/macos × py312/py313/py314' CLAUDE.md && LC_ALL=C uv run pytest tests/ -q -p no:cacheprovider && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/
```

Heavy: yes

## Log

- 2026-12-19 — created by planner (quick lane, orchestrator-written)
- 2026-12-19 — build_T001 (coder): ci.yml `test` job gains job-level `continue-on-error: ${{ matrix.os == 'macos-latest' }}` and matrix `exclude` for macos-latest × 3.12/3.13 (name template, include tox-env mapping, other jobs untouched); FORCE_COLOR comment and CLAUDE.md CI bullet now describe ubuntu/windows × py312–py314 plus one non-blocking macOS py3.14 lane; new tests/test_ci_matrix_gate.py (PyYAML matrix expansion; SC1 7 names + tox-env, SC2 job-level macOS-only continue-on-error / no step-level suppression / no `|| true` / no job `if:`, SC3 six required names). Gate: 3 pass on HEAD; 2 fail against d3d7b308 ci.yml. Verify (dispatch_driver.py verify): status pass, exit 0 — 1949 passed, 28 skipped; black/ruff/mypy clean. Result: ready.
- 2026-12-18 — orchestrator Verify (sidecar gsd-path-verify/task-t001-verify): pass, exit 0; output tail:
  ```
   + sphinxcontrib-bibtex==2.7.0
   + sphinxcontrib-devhelp==2.0.0
   + sphinxcontrib-htmlhelp==2.1.0
   + sphinxcontrib-jsmath==1.0.1
   + sphinxcontrib-qthelp==2.0.0
   + sphinxcontrib-serializinghtml==2.0.0
   + tomli-w==1.2.0
   + tox==4.67.19
   + tox-uv==1.37.10
   + tox-uv-bare==1.37.10
   + twine==7.0.0
   + types-docutils==0.23.0.20261122
   + typing-extensions==4.16.0
   + typsphinx==1.0.0 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t001-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  420 files would be left unchanged.
  ```
