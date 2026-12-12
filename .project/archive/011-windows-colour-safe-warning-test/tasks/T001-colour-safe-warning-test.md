---
id: T001
title: Make the unknown-node warning test colour-safe and force Sphinx colour in CI
wave: 1
deps: []
status: done
agent: build_T001
base: 8ecd437a9c9c562369dcb19885a032a7d2cda880
worktree: null
task_branch: null
files:
  - tests/test_remaining_nodes_render_gate.py
  - .github/workflows/ci.yml
---

# T001 — Make the unknown-node warning test colour-safe and force Sphinx colour in CI

## Context

After M010 (landing 61f81ecf) the three `windows-latest` CI test jobs fail only `tests/test_remaining_nodes_render_gate.py::TestUnknownNodeWarningSuppressible::test_default_prints_typed_located_warning_once_per_node`. On win32 Sphinx 9.1.1 wraps each warning line in ANSI colour codes — observed `\x1b[91mD:\a\...\index.rst:6: WARNING: unknown node type: <warn_block>located-text</warn_block> [typsphinx.unknown_node]\x1b[39;49;00m` — so `line.endswith("[typsphinx.unknown_node]")` (line 394) fails, and the `startswith(f"{source}:6: ...")` / `:10:` and lineless exact-equality checks (lines 395-407) would fail on the leading `\x1b[91m` too. Sphinx colours unless `NO_COLOR`/`NO_COLOUR` or `-N`; off win32 only with `FORCE_COLOR` or `CI=true|1` (sphinx/_cli/util/colour.py:21-42). tox 4 passes `FORCE_COLOR` (not `CI`) to test envs; `tox.ini` has no pass_env/set_env. Linux with colour forced: the full suite fails only this test. Precedent: `tests/test_template_dependency_drift_gate.py:35` `ANSI_SGR_RE = re.compile(r"\x1b\[[0-9;]*m")` (M003). Owner rulings (INTENT.md): 1A strip ANSI in the test, 2A this file only, 3A coloured CI on all platforms, 5A no CHANGELOG, 6A no weakened assertion.

## Approach

- In `tests/test_remaining_nodes_render_gate.py`, strip ANSI SGR sequences (`\x1b\[[0-9;]*m`) from each captured stderr line before it is classified or asserted (e.g. in the `_Build` warning-line accessor such as `unknown_warnings()`), so every existing assertion runs on the plain line. Keep every assertion's text, count (3), order, `:6:` / `:10:` location prefixes and the lineless exact equality unchanged (N1: no weakening). Do not pass `-N`/`--no-color` or set `NO_COLOR` in any Sphinx invocation in this file; do not add a shared helper elsewhere.
- In `.github/workflows/ci.yml`, add `env: FORCE_COLOR: "1"` to the `test` job's `Run tests with tox` step (or the job), so ubuntu/macOS/windows all run with coloured Sphinx output. Do not touch `tox.ini`, `pyproject.toml` or the tox-uv pin (CLAUDE.md toolchain-pin hazard).
- Do not touch `typsphinx/`, CHANGELOG or any other test file.

## Interface contract

- None

## Intent coverage

- SC1
- SC2
- SC3
- SC4

## Acceptance criteria

1. SC1: `LC_ALL=C uv run pytest tests/test_remaining_nodes_render_gate.py` passes with `FORCE_COLOR=1`, with `CI=true`, and with `NO_COLOR=1` (E1); the file contains an ANSI SGR strip and no `-N`, `--no-color` or `NO_COLOR` in its Sphinx invocations.
2. SC2: `git diff 61f81ecf -- tests/test_remaining_nodes_render_gate.py` removes no assertion without an equally strict replacement: still exactly 3 warnings, the `WARNING: unknown node type: <warn_block>` substring, the `[typsphinx.unknown_node]` suffix, the `:6:` / `:10:` prefixes and the lineless exact equality, now on stripped lines (E2, N1).
3. SC3: `.github/workflows/ci.yml`'s test job sets `FORCE_COLOR` for the tox run; `FORCE_COLOR=1 LC_ALL=C uv run pytest tests/` reports 0 failed on Linux.
4. SC4: `git diff 61f81ecf -- typsphinx/` is empty; black/ruff/mypy clean; the clean docs PDF build succeeds (E4).

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs && env -u NO_COLOR FORCE_COLOR=1 LC_ALL=C uv run pytest tests/test_remaining_nodes_render_gate.py -q -p no:cacheprovider && env -u NO_COLOR -u FORCE_COLOR CI=true LC_ALL=C uv run pytest tests/test_remaining_nodes_render_gate.py -q -p no:cacheprovider && NO_COLOR=1 LC_ALL=C uv run pytest tests/test_remaining_nodes_render_gate.py -q -p no:cacheprovider && grep -n 'FORCE_COLOR' .github/workflows/ci.yml && ! grep -nE -- '"-N"|--no-color|NO_COLOR' tests/test_remaining_nodes_render_gate.py && test -z "$(git diff 61f81ecf -- typsphinx/)" && env -u NO_COLOR FORCE_COLOR=1 LC_ALL=C uv run pytest tests/ -q -p no:cacheprovider && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && rm -rf docs/_build && cd docs && LC_ALL=C uv run sphinx-build -b typstpdf -E source _build/pdf
```

Heavy: yes

## Log

- 2026-12-12 — created by plan (quick lane, orchestrator-written)
- 2026-12-12 — build_T001: added `ANSI_SGR_RE = re.compile(r"\x1b\[[0-9;]*m")` and strip it in `_Build.unknown_warnings()` before filtering/asserting (all assertions unchanged); added `env: FORCE_COLOR: "1"` to ci.yml test job's `Run tests with tox` step. Verify exit 0: render gate 25 passed under FORCE_COLOR=1 / CI=true / NO_COLOR=1; full suite with FORCE_COLOR=1 1955 passed, 1 skipped, 0 failed; black/ruff/mypy clean; typsphinx/ diff vs 61f81ecf empty; clean docs typstpdf build succeeded.
- 2026-12-12 — orchestrator Verify (sidecar gsd-path-verify/task-t001-verify): pass, exit 0; output tail:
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
   + typsphinx==0.10.0 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t001-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  416 files would be left unchanged.
  ```
