# Intent — typsphinx

Lane: quick   <!-- one deliverable-sized task in one wave (T001: colour-safe unknown-node warning test + CI colour on Linux/macOS test jobs); every scope and mechanism choice ruled by the owner (rulings 1A–6A), no RESEARCH or NEEDS-USER items, no cross-wave risk -->

Review panel: off

Finding skeptics: off

Surfaces: none

## Summary

After M010 merged (PR #218, landing 61f81ecf), the three `windows-latest` CI test jobs fail one test, `tests/test_remaining_nodes_render_gate.py::TestUnknownNodeWarningSuppressible::test_default_prints_typed_located_warning_once_per_node`, because Sphinx 9.1.1 wraps every warning line in ANSI colour codes on win32 (`\x1b[91m` … `\x1b[39;49;00m`) and the test compares raw stderr lines with `endswith` / `startswith` / exact equality. The product output is correct; only the test is not colour-safe. M011 strips ANSI SGR sequences from the captured warning lines in that test (the M003 precedent) while keeping every assertion's text, count, order and location exactly as strict, and makes the Linux and macOS CI test jobs run with coloured Sphinx output so this defect class fails on every platform, not only Windows. Windows CI is dispatched on the milestone branch during build and must be green before ship. No CHANGELOG entry.

## Problem

- PR #218 CI run 48963901793 and main CI run 48964889911: `Test Python 3.12/3.13/3.14 on windows-latest` fail exactly this one test (1 failed, 1920 passed each); ubuntu/macOS pass (evidence-codebase.md).
- The failing assertion is `line.endswith("[typsphinx.unknown_node]")` (test file line 394); the `startswith(f"{source}:6: ...")` / `:10:` checks and the lineless exact-equality check (lines 395-407) would also fail on the leading `\x1b[91m`.
- Sphinx 9.1.1 colours on win32 unless `NO_COLOR`/`NO_COLOUR` or `-N`; elsewhere only with `FORCE_COLOR` or `CI=true|1` (sphinx/_cli/util/colour.py:21-42). tox 4 passes `FORCE_COLOR`/`NO_COLOR` but not `CI`, so ubuntu/macOS CI never see coloured output and could not catch this (M003 and M010 both shipped Windows-only colour failures).
- With colour forced on Linux the full suite has exactly this one failure (1 failed, 1954 passed, 1 skipped).

## Users

typsphinx maintainers and contributors who rely on CI being green on every platform; Windows users whose regressions are currently hidden behind a red Windows job.

## Success criteria

1. Colour-safe test: on Linux, `LC_ALL=C uv run pytest tests/test_remaining_nodes_render_gate.py` passes both with colour forced (`FORCE_COLOR=1`, and separately `CI=true`, with `NO_COLOR` unset) and with colour off (`NO_COLOR=1`). The test strips ANSI SGR sequences (`\x1b[…m`) from each captured warning line before asserting, and no Sphinx invocation in that file passes `-N`/`--no-color` or sets `NO_COLOR`.
2. Assertions not weakened: after the change, `test_default_prints_typed_located_warning_once_per_node` still asserts exactly 3 unknown-node warnings, each containing `WARNING: unknown node type: <warn_block>` and ending with `[typsphinx.unknown_node]`, one starting with `<source>:6: WARNING: unknown node type: `, one with `<source>:10: WARNING: unknown node type: `, and the lineless entry equal to exactly `<source>: WARNING: unknown node type: <warn_block>unlocated-text</warn_block> [typsphinx.unknown_node]` (search space: `git diff 61f81ecf -- tests/test_remaining_nodes_render_gate.py`; check: no removed assertion line lacks an equally strict replacement on the stripped line; absent result: only colour stripping is added).
3. Coloured CI on every platform: `.github/workflows/ci.yml`'s test job runs the tox test environments with Sphinx colour forced on (e.g. `FORCE_COLOR` set in that job's environment, which tox passes through), so ubuntu and macOS jobs see the same coloured warning lines as Windows; on Linux the full suite run with that same environment (`FORCE_COLOR=1 LC_ALL=C uv run pytest tests/`) reports 0 failed.
4. No regression: on the final HEAD, `LC_ALL=C uv run pytest tests/` reports 0 failed, `black --check .`, `ruff check .`, `mypy typsphinx/` are clean, and a clean docs PDF build (`rm -rf docs/_build` first, `sphinx-build -b typstpdf -E source _build/pdf` in docs/) succeeds; `git diff 61f81ecf -- typsphinx/` is empty.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC1 | adjacency | criterion SC1 | the same assertions pass on coloured (`FORCE_COLOR=1`, `CI=true`) and uncoloured (`NO_COLOR=1`) stderr (owner rulings 1A, 6A) |
| E2 | SC2 | boundary | criterion SC2 | leading `\x1b[91m` as well as trailing `\x1b[39;49;00m` removed before `startswith` / exact-equality checks; lineless entry still compared for exact equality (owner ruling 6A) |
| E3 | SC3 | none | dismissed | CI configuration switch; no data shape |
| E4 | SC4 | boundary | criterion SC4 | product code untouched (`git diff 61f81ecf -- typsphinx/` empty); full suite, lint, type and docs PDF must pass |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | SC2 | weaken or delete the unknown-node warning assertions to make Windows pass | criterion SC2 | owner ruling 6A: text, count, order and location checks stay exactly as strict; only colour handling changes |
| N2 | SC1 | none | dismissed | test-harness change; no person-facing stake beyond N1 |
| N3 | SC3 | none | dismissed | CI configuration; no values, safety, privacy, fairness or transparency stake |
| N4 | SC4 | none | dismissed | regression checks |

## Scope: in

- ANSI SGR stripping in `tests/test_remaining_nodes_render_gate.py`'s warning-line handling (owner rulings 1A, 2A, 6A).
- Coloured Sphinx output in the CI test job for all platforms (owner ruling 3A; exact mechanism settled at plan).

## Scope: out (vetoes)

- A shared colour helper, conftest convention or suite-wide guard — owner ruling 2A (this test file only).
- Disabling colour in the test (`-N`, `NO_COLOR`) — owner ruling 1A.
- Any change to `typsphinx/` product code — the product behaves correctly.
- CHANGELOG entry — owner ruling 5A (test-only change).
- Release / version bump; closing #194.

## Constraints

- Python 3.12+, builtin generics, black line length 88 (CLAUDE.md).
- Tests asserting warning text run under `LC_ALL=C`.
- Worktree executions provision with `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev` and run via `uv run` (CLAUDE.md).
- Toolchain-pin sync hazard (CLAUDE.md): do not touch the `tox-uv` pin or its restated rationale.
- Windows proof (owner ruling 4A): during build, after the task lands, push the bound branch and dispatch `gh workflow run ci.yml --ref gsd-path/M011`; the windows-latest (and all other) test jobs are expected green before ship. That run and the PR checks are observed outside final review, not judged as criteria (LESSONS 001).
- Integration is pull-request; PR checks and merge are not success criteria (LESSONS 001).

## Current state (brownfield only)

- **What exists**: typsphinx at 61f81ecf (M010 merged): unknown-node warning typed `typsphinx.unknown_node` with location; `tests/test_remaining_nodes_render_gate.py` (25 tests) compares raw stderr lines; `tests/test_template_dependency_drift_gate.py` already strips colour with `ANSI_SGR_RE = re.compile(r"\x1b\[[0-9;]*m")` (M003). Linux suite 1955 passed / 1 skipped; windows-latest 1 failed / 1920 passed.
- **Must not break**: every existing assertion's strictness (ruling 6A); product output (no `typsphinx/` change).
- **Doc-vs-code rulings**: none (DOCS-AUDIT: 60 verified, empty queue).
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- Forcing colour in CI could expose another colour-sensitive check on a path the local forced-colour run did not cover (e.g. coverage job); the Windows/branch CI dispatch during build observes it.

## Open questions

- none

## Corrections

<!-- Verbatim user corrections from playback and later phases. Append-only. -->
