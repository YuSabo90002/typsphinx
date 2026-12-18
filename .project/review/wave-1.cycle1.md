# Review — wave 1, cycle 1

Reviewed HEAD: e4d5a38909ed95242164cb24f07803e79f713f05
Review scope: final

Wave verdict: pass
Cycle: 1
Depth: full
Tasks reviewed: 1

Inspection mode: reconstructed product — verify sidecar at review base e4d5a38909ed95242164cb24f07803e79f713f05, whose product files are byte-identical to landing commit 78df308e0cadcedd540392b1ab17bc7a9ee82fa0 (`git diff 78df308e e4d5a389 --stat` touches only `.project/build/verify-ledger.jsonl`). Landing parent `78df308e^` = b5a9a70991ddb510e04af9de47e2e0e6ca65ea61 = task `base`. Verify evidence: task Log "orchestrator Verify (sidecar gsd-path-verify/task-t001-verify): pass, exit 0" and `.project/build/verify-ledger.jsonl` (commit 78df308e, exit_code 0). Task Verify and project Verify were not re-run.

## T001 — Reduce CI macOS to one non-blocking py3.14 lane and pin the matrix with a gate test: pass

- ✅ T001/AC1 — `ci.yml:21-37` keeps `os: [ubuntu-latest, windows-latest, macos-latest]` × `['3.12','3.13','3.14']`, adds `exclude` for macos-latest × 3.12 and × 3.13, leaves the `include` python-version → tox-env mapping and name template `Test Python ${{ matrix.python-version }} on ${{ matrix.os }}` (`ci.yml:12`) unchanged; no separately named macOS job (`grep` of job `name:` lines shows only test/lint/type-check/coverage/build/integration). Gate `test_test_matrix_renders_exactly_seven_lanes_with_one_macos` asserts the 7 names and tox-env per combo; ledger shows the gate run `15 passed` on HEAD.
- ✅ T001/AC2 — `ci.yml:19` `continue-on-error: ${{ matrix.os == 'macos-latest' }}` is at job level of `test`; diff of `continue-on-error`/`if:` lines vs d3d7b308 shows the only addition is line 19 (the `if: always()` at `ci.yml:63` is pre-existing, was line 51 at base); no step-level suppression, `|| true`, or job `if:` added (diff inspected; gate `test_continue_on_error_is_job_level_and_macos_only` asserts all three).
- ✅ T001/AC3 — top-level `name:` values `Lint and Format Check`, `Type Check`, `Code Coverage`, `Build Package` and the test name template are textually identical to d3d7b308 (only line numbers shift); gate `test_required_check_names_are_unchanged` passed.
- ✅ T001/AC4 — `CLAUDE.md:88` now reads "ubuntu/windows × py312/py313/py314 matrix plus one non-blocking macOS py3.14 lane"; `ci.yml:14-18` and `ci.yml:53-56` comments describe the single macOS py3.14 lane; `git diff d3d7b308 HEAD -- CHANGELOG.md` empty (sidecar).
- ✅ T001/AC5 — ledger stdout: gate+readme run `15 passed`; gate against d3d7b308 `ci.yml` `2 failed, 1 passed` (Verify requires rc != 0; overall exit 0).
- ✅ T001/AC6 — GitHub accepted and ran the edited workflow: workflow_dispatch run 50328750479 at headSha e4d5a389 concluded `success` with exactly one macOS test job; cancelled/failed macOS case is carried by the job-level `continue-on-error` at `ci.yml:19` pinned by the gate.
- ✅ Changed paths — commit 78df308e touches only `.github/workflows/ci.yml`, `CLAUDE.md`, `tests/test_ci_matrix_gate.py` (declared `files`) and the task file; task-file changes are limited to `status`, `agent`, `base` and append-only Log entries.

Warnings (non-blocking):
- The gate's `|| true` check is a literal substring match on `run:`; other suppression spellings (e.g. `|| exit 0`) would pass it. Does not defeat AC2 — diff inspection confirms none was added.
- Orchestrator Verify Log entry is dated 2026-12-18 while the coder entry is 2026-12-19 (UTC vs JST); cosmetic.

Contract violations (blocking):
- none

## Intent coverage

### SC1 — `.github/workflows/ci.yml`'s `test` job expands to exactly 7 test jobs: `Test Python 3.12 on ubuntu-latest`, `Test Python 3.13 on ubuntu-latest`, `Test Python 3.14 on ubuntu-latest`, `Test Python 3.12 on windows-latest`, `Test Python 3.13 on windows-latest`, `Test Python 3.14 on windows-latest`, and exactly one macOS job `Test Python 3.14 on macos-latest` (runner label `macos-latest`), kept inside the existing matrix (macOS 3.12/3.13 removed via the matrix, not a separately named job).: pass
- ✅ `ci.yml:21-37` matrix with `exclude` of macOS 3.12/3.13; gate SC1 test passed on HEAD and fails on base; run 50328750479 listed exactly these 7 `Test Python` jobs. E1 (criterion SC1): exactly one macOS job, Python 3.14, matrix-generated name — held.

### SC2 — `continue-on-error: true` applies to the macOS test job only; no ubuntu or windows test job, and no lint/type-check/coverage/build/integration job, is `continue-on-error`.: pass
- ✅ only `continue-on-error` in `ci.yml` is job-level line 19, evaluating true only when `matrix.os == 'macos-latest'`; no other job or step carries it (grep + gate). E2 (criterion SC2): scope is macOS only — held. N1 (judgment): continue-on-error is job-level, so the macOS job keeps its own failed/cancelled status on the run page; no step-level suppression, `|| true`, `if:` skip or job removal was introduced (diff of 78df308e inspected) — not violated.

### SC3 — The required-check job names `Test Python 3.12 on ubuntu-latest`, `Test Python 3.13 on ubuntu-latest`, `Lint and Format Check`, `Type Check`, `Code Coverage`, and `Build Package` are produced by `ci.yml` byte-identically to base d3d7b308.: pass
- ✅ name lines diffed against d3d7b308: identical text, only line offsets moved; run 50328750479 produced all six names exactly. E3 (criterion SC3): exact-string comparison — held.

### SC4 — Prose describing the CI matrix in the search space `CLAUDE.md` and `.github/workflows/ci.yml` (comments) states the new shape (ubuntu/windows × py312–py314 plus one non-blocking macOS py3.14 lane); check: `grep -nE 'ubuntu/windows/macos|macos' CLAUDE.md .github/workflows/ci.yml` shows no line claiming macOS runs all three Python versions; `git diff d3d7b308 -- CHANGELOG.md` is empty.: pass
- ✅ grep in sidecar returns only `ci.yml:19,23,26,28` (continue-on-error, os axis, two exclude rows) — none claims macOS runs all three Pythons; `CLAUDE.md:88` and `ci.yml` comments state the new shape; `git diff d3d7b308 HEAD -- CHANGELOG.md` empty. E4 (criterion SC4): search space limited to CLAUDE.md and ci.yml per ruling — held.

### SC5 — A new gate test under `tests/` parses `ci.yml` and fails if SC1, SC2 or SC3 is violated; it passes on the milestone HEAD under `pytest`.: pass
- ✅ `tests/test_ci_matrix_gate.py` (3 tests: SC1/SC2/SC3) parses `ci.yml` with PyYAML; ledger shows pass on HEAD (`15 passed` incl. readme gate; full suite `1949 passed, 28 skipped`) and `2 failed, 1 passed` against base `ci.yml`. E5 dismissed per INTENT.

### SC6 — On the GitHub Actions CI run page, a `workflow_dispatch` run of `ci.yml` at the reviewed HEAD (milestone branch or a probe branch pushed during build) shows exactly one macOS test job, all six ubuntu/windows test jobs succeeded, and the run's overall conclusion is `success` — including when the macOS job is cancelled or failed.: pass
- ✅ run 50328750479: event `workflow_dispatch`, headSha e4d5a38909ed95242164cb24f07803e79f713f05, conclusion `success`, exactly one macOS test job, six ubuntu/windows test jobs `success`. E6 (criterion SC6): the macOS job happened to succeed; the cancelled/failed case is met by job-level `continue-on-error` (`ci.yml:19`), which GitHub excludes from the run conclusion, pinned by the SC2 gate — accepted per ruling C3 3a.
- **Surface**: GitHub Actions CI run page for ci.yml
- **Check**: `gh workflow run ci.yml --ref ci/M014-probe` (orchestrator, probe at e4d5a389) then `gh run view 50328750479 --json conclusion,headSha,event,jobs` (re-read by reviewer); https://github.com/YuSabo90002/typsphinx/actions/runs/50328750479
- **Observed**: success state — conclusion `success`, 13 jobs all `success`: Test Python 3.12/3.13/3.14 on ubuntu-latest, Test Python 3.12/3.13/3.14 on windows-latest, Test Python 3.14 on macos-latest (only macOS job), Lint and Format Check, Type Check, Code Coverage, Build Package, Integration Test - basic/advanced.

## Summary for orchestrator

- blocked findings: none
- repeat offenders: none
- warnings worth a human eye: gate's `|| true` check is literal-substring only (non-blocking)
