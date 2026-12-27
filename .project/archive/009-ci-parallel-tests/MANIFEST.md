# Archive — 009-ci-parallel-tests

Milestone: ci-parallel-tests
Shipped: 2026-12-27
Final verdict: all criteria met; project verify passed
Waves: 1  Tasks: 1 done / 1 total  Review cycles used: 1
Carried forward: none

## Success criteria at ship

| Criterion | Verdict | Evidence |
|-----------|---------|----------|
| A run of `ci.yml` has one test job per Python version (3.12, 3.13, 3.14) on Ubuntu with today's name, and two on Windows, named `Test Python 3.12 on windows-latest (1/2)`, `(2/2)` and so on. All other jobs stay. The six required checks of `main` keep their exact names. | met | .project/review/wave-1.cycle1.md — SC1; evidence: GitHub rendered exactly the nine test names and the six unchanged other jobs in run 52057767127. The six `checks` contexts returned by the branch protection API equal job names of the run byte for byte. The diff of `ci.yml` touches only the `test` job and the top-level `concurrency` key. |
| The shards of a platform and Python version together run every test file exactly once. This also holds for a new test file without any list to maintain, and a test fails if a workflow drops or repeats a shard. A shard value that makes no sense stops pytest with a usage error. | met | .project/review/wave-1.cycle1.md — SC2 |
| The test and coverage environments of tox and the test step of `release.yml` run the tests with four workers and keep each test file in one worker. The tests that pass and skip, and the coverage, are the same as in a serial run. | met | .project/review/wave-1.cycle1.md — SC3 |
| `pytest`, `pytest <file>` and `pytest <test id>` without tox run as today, in one process and without new options. | met | .project/review/wave-1.cycle1.md — SC4 |
| In a run of `ci.yml` on GitHub with the final code every job succeeds, and for each Python version the tests that ran in the two Windows shards add up to the tests of the Ubuntu job. The durations of the jobs are recorded next to those of today; they are not a pass condition. | met | .project/review/wave-1.cycle1.md — SC5; evidence: Run 52057767127 (`workflow_dispatch`) at the Reviewed HEAD: all 15 jobs succeeded. For 3.12, 3.13 and 3.14 alike the shards ran 3134 + 2272 = 5406 tests, the Ubuntu job 5406; the sets of test ids are equal and the shards do not overlap. |
| A new commit in a pull request cancels the CI run of the older commit. Runs for pushes to `main` and manual runs are never cancelled by another run. | met | .project/review/wave-1.cycle1.md — SC6 |
| `macos.yml` still runs the whole suite in one job with the steps of the CI test job. | met | .project/review/wave-1.cycle1.md — SC7 |
| `uv.lock` gains only the packages of the parallel test runner; no other version changes. | met | .project/review/wave-1.cycle1.md — SC8 |
| `CLAUDE.md` describes the parallel runs, the shards and how to run one locally, and the comment in `tests/test_codly2_render_gate.py` no longer says that CI runs macOS. | met | .project/review/wave-1.cycle1.md — SC9 |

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
- tasks/T001-ci-parallel-tests.md

## Notes

- none
