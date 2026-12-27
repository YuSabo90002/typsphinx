---
id: T001
title: Update the Typst packages, add Renovate and fetch packages before the tests
wave: 1
deps: []
status: pending
agent: null
base: null
worktree: null
task_branch: null
files:
  - typsphinx/typst_deps.py
  - docs/source/user_guide/templates.rst
  - docs/source/user_guide/diagrams.rst
  - CHANGELOG.md
  - CLAUDE.md
  - .github/renovate.json
  - tests/conftest.py
  - tests/fixtures/diagraph_escaping_render_gate/conf.py
  - tests/fixtures/diagraph_escaping_render_gate/included.rst
  - tests/fixtures/template_dependency_drift/user_deps.typ
  - tests/fixtures/typst_dependencies_override/conf.py
  - tests/fixtures/typst_dependencies_override/deps/my-deps.typ
  - tests/test_diagraph_escaping_render_gate.py
  - tests/test_graphviz_docs_gate.py
  - tests/test_graphviz_render_gate.py
  - tests/test_math_norm_render_gate.py
  - tests/test_preview_smoke_gate.py
  - tests/test_preview_version_sync.py
  - tests/test_release_1_0_1_docs_gate.py
  - tests/test_renovate_config_gate.py
  - tests/test_template_codly.py
  - tests/test_template_mitex.py
  - tests/test_typst_dependencies_gate.py
  - tests/test_typst_package_fetch_gate.py
---

# T001 — Update the Typst packages, add Renovate and fetch packages before the tests

## Context

`typsphinx/typst_deps.py` holds the versions of the five default Typst packages. Three have updates. Six test
files repeat the versions, so an update pull request would fail. On Windows, builds that download the same
package at once can fail. The codebase evidence in this milestone's research folder describes the places,
the visible changes, the Renovate configuration and the cause on Windows; read it completely.

The prototype `/tmp/m011-inspect/prototype.patch` applies to the base and passed the full suite. It is not
reviewed: start from it, read each line, and improve what is unclear or wrong.

## Approach

- `typsphinx/typst_deps.py` and the table in `templates.rst`: mitex 0.2.8, diagraph 0.3.8, gentle-clues 1.3.3.
- Tests take versions from `DEFAULT_PACKAGES`, but names, order, form of the spec and the import lines stay written out. Fixtures that pin old versions on purpose keep them; only their comments change.
- `.github/renovate.json`: plain JSON, `enabledManagers` with `custom.regex` only, one regex manager per file, datasource `typst`, no `extends`, security alerts off, titles in the style of the Dependabot pull requests. `dependabot.yml` stays as it is.
- `tests/conftest.py`: `pytest_sessionstart` imports each package once in the main process, before pytest-xdist starts workers. The list comes from `typst_deps.py`, the fixtures and the examples. Three attempts for download errors; other errors are ignored; one warning when nothing can be fetched. Not for workers and `--collect-only`.
- `tests/test_math_norm_render_gate.py`, new: real `typstpdf` builds of the norms and `gather*`. The checks must fail with mitex 0.2.7.
- Changelog under `[Unreleased]`, for users, in simple words: what looks different, what works now, `fdp`, the drift warning. No word about CI or Renovate.
- No change in `typsphinx/` besides the versions; no automerge, no `charged-ieee`.

## Interface contract

- None

## Intent coverage

- SC1
- SC2
- SC3
- SC4
- SC5
- SC6
- SC7
- SC8
- SC9

## Acceptance criteria

1. SC1: a default build uses the new versions. A test proves on real PDFs that `\lVert` and `\rVert` give one double bar that grows, and that `gather*` works. The pages of the documentation and the four examples, rendered with old and new versions, are the same; recorded in the Log.
2. SC2: tests prove the version table and the quoted error for broken DOT; the quote equals the text of a real build. The changelog entry names the visible changes, `fdp` and the drift warning.
3. SC3: with other valid versions in only `typst_deps.py` and the table, the suite passes. Each of these makes a gate fail, recorded in the Log: a missing package, a changed order, a malformed version, a table that differs, a pin elsewhere.
4. SC4: a local dry run of Renovate on a copy with the old versions finds the five packages in both files, gives the three updates on three branches and nothing else; recorded in the Log. `git diff` shows no change in `dependabot.yml`.
5. SC5: a test without a network fails when the layout of either file no longer fits its pattern, and when another manager or a preset is added; tried and recorded in the Log.
6. SC6: with an empty cache on Linux, a full run with four workers stores no package after the fetch; recorded in the Log with the list. The Windows runs are made by the orchestrator after the landing.
7. SC7: without a network, tests that need no package pass after one warning. The time of one test with a filled cache with and without the hook is recorded and differs by at most one second.
8. SC8: the gate of 1.0.1 passes with a further entry under `[Unreleased]` and still fails when a planned item is missing.
9. SC9: `CLAUDE.md` names the two files of an update, the split between Renovate and Dependabot, the missing changelog entry of such pull requests, and the fetch.
10. E1: tests cover `\left\lVert`, `\bigl\lVert`, a norm with a fraction, and `\|`, which must look the same with the old and the new version.
11. E2: tests prove that the patterns read versions such as 10.20.30 and that a change of one package leaves the others.
12. E3: tests prove the order "fetch, then tests" with workers and in a serial run; test files that start several builds themselves are covered by the same hook.
13. E4: tests prove that a failed download is tried again and that a package that does not compile stops nothing.
14. E5: tests prove a run without a network with an empty and with a filled cache, and that `--collect-only` fetches nothing.
15. black, ruff and mypy are clean.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider -n 4 --dist loadfile tests/test_math_norm_render_gate.py tests/test_renovate_config_gate.py tests/test_typst_package_fetch_gate.py tests/test_preview_version_sync.py tests/test_preview_smoke_gate.py tests/test_template_codly.py tests/test_template_mitex.py tests/test_typst_dependencies_gate.py tests/test_template_dependency_drift_gate.py tests/test_diagraph_escaping_render_gate.py tests/test_graphviz_render_gate.py tests/test_graphviz_docs_gate.py tests/test_release_1_0_1_docs_gate.py tests/test_changelog_page_gate.py tests/test_ci_matrix_gate.py tests/test_codly2_render_gate.py
```

Heavy: no

## Log

- 2026-12-27 — planner: created from the approved intent, the codebase evidence and Windows run 52081651553; no work done yet.
