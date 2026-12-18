# Archive — 014-macos-ci-single-lane

Milestone: macos-ci-single-lane
Shipped: 2026-12-19
Final verdict: all criteria met; project verify passed
Waves: 1  Tasks: 1 done / 1 total  Review cycles used: 1
Carried forward: none

## Success criteria at ship

| Criterion | Verdict | Evidence |
|-----------|---------|----------|
| `.github/workflows/ci.yml`'s `test` job expands to exactly 7 test jobs: `Test Python 3.12 on ubuntu-latest`, `Test Python 3.13 on ubuntu-latest`, `Test Python 3.14 on ubuntu-latest`, `Test Python 3.12 on windows-latest`, `Test Python 3.13 on windows-latest`, `Test Python 3.14 on windows-latest`, and exactly one macOS job `Test Python 3.14 on macos-latest` (runner label `macos-latest`), kept inside the existing matrix (macOS 3.12/3.13 removed via the matrix, not a separately named job). | met | .project/review/wave-1.cycle1.md — SC1 |
| `continue-on-error: true` applies to the macOS test job only; no ubuntu or windows test job, and no lint/type-check/coverage/build/integration job, is `continue-on-error`. | met | .project/review/wave-1.cycle1.md — SC2 |
| The required-check job names `Test Python 3.12 on ubuntu-latest`, `Test Python 3.13 on ubuntu-latest`, `Lint and Format Check`, `Type Check`, `Code Coverage`, and `Build Package` are produced by `ci.yml` byte-identically to base d3d7b308. | met | .project/review/wave-1.cycle1.md — SC3 |
| Prose describing the CI matrix in the search space `CLAUDE.md` and `.github/workflows/ci.yml` (comments) states the new shape (ubuntu/windows × py312–py314 plus one non-blocking macOS py3.14 lane); check: `grep -nE 'ubuntu/windows/macos\|macos' CLAUDE.md .github/workflows/ci.yml` shows no line claiming macOS runs all three Python versions; `git diff d3d7b308 -- CHANGELOG.md` is empty. | met | .project/review/wave-1.cycle1.md — SC4 |
| A new gate test under `tests/` parses `ci.yml` and fails if SC1, SC2 or SC3 is violated; it passes on the milestone HEAD under `pytest`. | met | .project/review/wave-1.cycle1.md — SC5 |
| On the GitHub Actions CI run page, a `workflow_dispatch` run of `ci.yml` at the reviewed HEAD (milestone branch or a probe branch pushed during build) shows exactly one macOS test job, all six ubuntu/windows test jobs succeeded, and the run's overall conclusion is `success` — including when the macOS job is cancelled or failed. | met | .project/review/wave-1.cycle1.md — SC6; evidence: run 50328750479: event `workflow_dispatch`, headSha e4d5a38909ed95242164cb24f07803e79f713f05, conclusion `success`, exactly one macOS test job, six ubuntu/windows test jobs `success`. E6 (criterion SC6): the macOS job happened to succeed; the cancelled/failed case is met by job-level `continue-on-error` (`ci.yml:19`), which GitHub excludes from the run conclusion, pinned by the SC2 gate — accepted per ruling C3 3a. |

## Contents

- build/evidence.json
- build/verify-ledger.jsonl
- intent/INTENT.md
- plan/PLAN.md
- research/DOCS-AUDIT.md
- research/SYNTHESIS.md
- research/evidence-codebase.md
- review/FINAL.md
- review/final-gap-1.md
- review/wave-1.cycle1.md
- tasks/T001-single-macos-ci-lane.md

## Notes

- none
