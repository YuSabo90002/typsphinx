# Final Review — reused full wave

Reviewed HEAD: 8e2e9e4d2cb025655d4dac11ff14a0c59443ffea
Overall verdict: pass
Source review: .project/review/wave-1.cycle1.md
Source commit: e4d5a38909ed95242164cb24f07803e79f713f05

## Success criteria

### SC1 — `.github/workflows/ci.yml`'s `test` job expands to exactly 7 test jobs: `Test Python 3.12 on ubuntu-latest`, `Test Python 3.13 on ubuntu-latest`, `Test Python 3.14 on ubuntu-latest`, `Test Python 3.12 on windows-latest`, `Test Python 3.13 on windows-latest`, `Test Python 3.14 on windows-latest`, and exactly one macOS job `Test Python 3.14 on macos-latest` (runner label `macos-latest`), kept inside the existing matrix (macOS 3.12/3.13 removed via the matrix, not a separately named job).

- **Verdict**: met
- **Check**: none
- **Observed**: `ci.yml:21-37` matrix with `exclude` of macOS 3.12/3.13; gate SC1 test passed on HEAD and fails on base; run 50328750479 listed exactly these 7 `Test Python` jobs. E1 (criterion SC1): exactly one macOS job, Python 3.14, matrix-generated name — held.
- **Reference**: .project/review/wave-1.cycle1.md — SC1
- **Finding**: none
- **Fix direction**: none

### SC2 — `continue-on-error: true` applies to the macOS test job only; no ubuntu or windows test job, and no lint/type-check/coverage/build/integration job, is `continue-on-error`.

- **Verdict**: met
- **Check**: none
- **Observed**: only `continue-on-error` in `ci.yml` is job-level line 19, evaluating true only when `matrix.os == 'macos-latest'`; no other job or step carries it (grep + gate). E2 (criterion SC2): scope is macOS only — held. N1 (judgment): continue-on-error is job-level, so the macOS job keeps its own failed/cancelled status on the run page; no step-level suppression, `|| true`, `if:` skip or job removal was introduced (diff of 78df308e inspected) — not violated.
- **Reference**: .project/review/wave-1.cycle1.md — SC2
- **Finding**: none
- **Fix direction**: none

### SC3 — The required-check job names `Test Python 3.12 on ubuntu-latest`, `Test Python 3.13 on ubuntu-latest`, `Lint and Format Check`, `Type Check`, `Code Coverage`, and `Build Package` are produced by `ci.yml` byte-identically to base d3d7b308.

- **Verdict**: met
- **Check**: none
- **Observed**: name lines diffed against d3d7b308: identical text, only line offsets moved; run 50328750479 produced all six names exactly. E3 (criterion SC3): exact-string comparison — held.
- **Reference**: .project/review/wave-1.cycle1.md — SC3
- **Finding**: none
- **Fix direction**: none

### SC4 — Prose describing the CI matrix in the search space `CLAUDE.md` and `.github/workflows/ci.yml` (comments) states the new shape (ubuntu/windows × py312–py314 plus one non-blocking macOS py3.14 lane); check: `grep -nE 'ubuntu/windows/macos|macos' CLAUDE.md .github/workflows/ci.yml` shows no line claiming macOS runs all three Python versions; `git diff d3d7b308 -- CHANGELOG.md` is empty.

- **Verdict**: met
- **Check**: none
- **Observed**: grep in sidecar returns only `ci.yml:19,23,26,28` (continue-on-error, os axis, two exclude rows) — none claims macOS runs all three Pythons; `CLAUDE.md:88` and `ci.yml` comments state the new shape; `git diff d3d7b308 HEAD -- CHANGELOG.md` empty. E4 (criterion SC4): search space limited to CLAUDE.md and ci.yml per ruling — held.
- **Reference**: .project/review/wave-1.cycle1.md — SC4
- **Finding**: none
- **Fix direction**: none

### SC5 — A new gate test under `tests/` parses `ci.yml` and fails if SC1, SC2 or SC3 is violated; it passes on the milestone HEAD under `pytest`.

- **Verdict**: met
- **Check**: none
- **Observed**: `tests/test_ci_matrix_gate.py` (3 tests: SC1/SC2/SC3) parses `ci.yml` with PyYAML; ledger shows pass on HEAD (`15 passed` incl. readme gate; full suite `1949 passed, 28 skipped`) and `2 failed, 1 passed` against base `ci.yml`. E5 dismissed per INTENT.
- **Reference**: .project/review/wave-1.cycle1.md — SC5
- **Finding**: none
- **Fix direction**: none

### SC6 — On the GitHub Actions CI run page, a `workflow_dispatch` run of `ci.yml` at the reviewed HEAD (milestone branch or a probe branch pushed during build) shows exactly one macOS test job, all six ubuntu/windows test jobs succeeded, and the run's overall conclusion is `success` — including when the macOS job is cancelled or failed.

- **Verdict**: met
- **Check**: `gh workflow run ci.yml --ref ci/M014-probe` (orchestrator, probe at e4d5a389) then `gh run view 50328750479 --json conclusion,headSha,event,jobs` (re-read by reviewer); https://github.com/YuSabo90002/typsphinx/actions/runs/50328750479
- **Observed**: success state — conclusion `success`, 13 jobs all `success`: Test Python 3.12/3.13/3.14 on ubuntu-latest, Test Python 3.12/3.13/3.14 on windows-latest, Test Python 3.14 on macos-latest (only macOS job), Lint and Format Check, Type Check, Code Coverage, Build Package, Integration Test - basic/advanced.
- **Reference**: .project/review/wave-1.cycle1.md — SC6; evidence: run 50328750479: event `workflow_dispatch`, headSha e4d5a38909ed95242164cb24f07803e79f713f05, conclusion `success`, exactly one macOS test job, six ubuntu/windows test jobs `success`. E6 (criterion SC6): the macOS job happened to succeed; the cancelled/failed case is met by job-level `continue-on-error` (`ci.yml:19`), which GitHub excludes from the run conclusion, pinned by the SC2 gate — accepted per ruling C3 3a.
- **Finding**: none
- **Fix direction**: none
- **Surface**: GitHub Actions CI run page for ci.yml
