---
id: T002
title: Move the macOS tests into their own weekly workflow
wave: 1
deps: []
status: done
agent: build_T002
base: 88798083714009a9778f99375a544eac6851197d
worktree: null
task_branch: null
files:
  - .github/workflows/ci.yml
  - .github/workflows/macos.yml
  - tests/test_ci_matrix_gate.py
  - CLAUDE.md
---

# T002 — Move the macOS tests into their own weekly workflow

## Context

The macOS job in `.github/workflows/ci.yml` is job-level `continue-on-error`, but a run still ends as
`failure` when GitHub never assigns a runner to it (#239). No setting inside the workflow covers that
case. The owner ruled that macOS leaves the CI matrix and runs once a week and on manual dispatch in
its own workflow. The macOS job is not a required check on `main`; the required ones must keep their
exact names.

## Approach

- `.github/workflows/ci.yml`: remove macOS from the matrix with its `exclude` entries, `continue-on-error` and the comments about it. The other jobs and all job names stay as they are. The comment at the tox step also names the macOS lane.
- `.github/workflows/macos.yml`: triggers `schedule` (weekly) and `workflow_dispatch`, nothing else. One job on `macos-latest` with Python 3.14 and the same steps as the CI test job, `FORCE_COLOR` and the result upload included, under the least permissions. Do not run it at the same minute as `.github/workflows/drift.yml`. No `continue-on-error`: its own run may be red.
- `tests/test_ci_matrix_gate.py`: the matrix is ubuntu and windows with Python 3.12 to 3.14, six lanes; no job of `ci.yml` runs on macOS or is `continue-on-error`; the required names are unchanged. Add checks on the new file: exactly the two triggers, one macOS job, Python 3.14, the matching tox environment. PyYAML reads the bare `on:` key as boolean True. Drop code that only the macOS expression needed. Rewrite the docstring to the new arrangement and its reason.
- `CLAUDE.md`: correct the sentence about the CI matrix in "Conventions & gotchas"; name the new workflow and when it runs.
- Search the repository for other statements about a macOS CI lane and correct them only in the declared files; report others in the Log.
- The workflow cannot run before it is on `main`; do not claim that it did.

## Interface contract

- None

## Intent coverage

- SC6

## Acceptance criteria

1. SC6: `ci.yml` has no macOS job; `macos.yml` runs the test suite on macOS with Python 3.14 weekly and on dispatch, and on no other event; `CLAUDE.md`, the comments of both workflows and the docstring of `tests/test_ci_matrix_gate.py` describe that; the gate test pins both files.
2. The gate fails when macOS is put back into the CI matrix, when a `push` trigger is added to `macos.yml`, and when `macos.yml` is missing; the Log records that each was seen.
3. The six required check names are still produced by `ci.yml`.
4. Both workflow files parse as YAML and pass `actionlint` if it can be run without installing it into the repository; otherwise the Log says that it was not run.
5. black, ruff and mypy are clean.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --locked && uv run black --check tests/test_ci_matrix_gate.py && uv run ruff check tests/test_ci_matrix_gate.py && test -f .github/workflows/macos.yml && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_ci_matrix_gate.py
```

Heavy: no

## Log

- 2026-12-26 — created by planner (quick lane)
- 2026-12-26 — build_T002: macOS left the `ci.yml` matrix (with `exclude`, `continue-on-error` and their comments); new `macos.yml` runs the CI test steps on `macos-latest`, Python 3.14, Wednesdays 03:17 UTC and on dispatch, `contents: read`. The gate test pins both files, including that the macOS steps equal the CI test steps; `CLAUDE.md` corrected.
  - Checks: gate test 6 passed; `black --check .`, `ruff check .`, `mypy typsphinx/` clean; `actionlint` 1.7.12 (through `nix run`) clean on both workflows. `macos.yml` has not run: it must be on `main` first.
  - Seen failures, in a scratch copy (unchanged copy: 6 passed): macOS back in the CI matrix → 2 failed (six lanes, no macOS job); `push` added to `macos.yml` → 1 failed (triggers); `macos.yml` missing → 2 failed (file missing); extra: tox env py313 in `macos.yml` → 1 failed (steps).
  - Other macOS CI statements, not changed: `tests/test_codly2_render_gate.py:23` ("CI runs ubuntu/windows/macos", imprecise now); `CHANGELOG.md:125` and `:380` (entries of released versions).
- 2026-12-25 — orchestrator Verify (sidecar gsd-path-verify/task-t002-verify): pass, exit 0; output tail:
  ```
   + sphinxcontrib-bibtex==2.7.0
   + sphinxcontrib-devhelp==2.0.0
   + sphinxcontrib-htmlhelp==2.1.0
   + sphinxcontrib-jsmath==1.0.1
   + sphinxcontrib-qthelp==2.0.0
   + sphinxcontrib-serializinghtml==2.0.0
   + tomli-w==1.2.0
   + tox==4.68.3
   + tox-uv==1.38.0
   + tox-uv-bare==1.38.0
   + twine==7.0.0
   + types-docutils==0.23.0.20261122
   + typing-extensions==4.16.0
   + typsphinx==1.0.0 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t002-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  1 file would be left unchanged.
  ```
