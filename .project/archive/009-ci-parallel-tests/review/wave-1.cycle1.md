# Review — wave 1, cycle 1

Reviewed HEAD: 276493b39898566dcd0b3c37b950c754ae4267e9
Review scope: final

Wave verdict: pass
Cycle: 1
Depth: full
Lens:
Tasks reviewed: 1

Inspection mode: immutable patch in the supplied checkout. The parent of a72f6210 is the recorded base f8c09009; the Reviewed HEAD adds only a line to the verify ledger, so every product file equals the landing commit.

## T001 — Run the tests with four workers and split the Windows jobs: pass

- ✅ T001/AC1 — GitHub produced the nine names; the gate compares the full set and the six required names; a changed label fails 2 tests. Other jobs have no diff.
- ✅ T001/AC2 — complete and disjoint for N of 2 and 3 on the real names in the gate, for 1, 3 and 7 on stub files; the new-file case is tested. The Log records both failed tries, and I reproduced them (see SC2).
- ✅ T001/AC3 — gate pins `tox.ini` and `release.yml`; the Log has the counts and coverage; the GitHub logs confirm them independently (see SC3).
- ✅ T001/AC4 — `tests/test_parallel_tests_gate.py` `test_plain_pytest_stays_serial`; Log and my own run of one test id.
- ✅ T001/AC5 — run 52057767127 by `workflow_dispatch` at the Reviewed HEAD succeeded.
- ✅ T001/AC6 — `test_only_runs_of_one_pull_request_cancel_each_other`; three wrong groups or settings fail it.
- ✅ T001/AC7 — `test_macos_workflow_runs_the_ci_test_steps_on_python_314` compares the steps and the literal command.
- ✅ T001/AC8 — 25 added and no removed lines in `uv.lock`.
- ✅ T001/AC9 — text checked in `CLAUDE.md`; commands run by the coder and by me (see SC9); macOS comment corrected.
- ✅ T001/AC10 — parametrized tests for all listed values; passed on Linux and Windows.
- ✅ T001/AC11 — test for a file and a test id, inside and outside of the shard; passed on Linux and Windows.
- ✅ T001/AC12 — the named event pairs are compared in the concurrency test.
- ✅ T001/AC13 — recorded isolated Verify exit 0 (.project/build/verify-ledger.jsonl); the GitHub lint and type jobs are green.
- ✅ T001/IF1 — the interface contract is None; no other task exists.

Warnings (non-blocking):
- Re-running the CI run of an older commit of an open pull request joins the group of that pull request and would cancel a run in progress for the newest commit. The newest run then has to be re-run by hand. No criterion forbids it.
- The option `--shard` is known when pytest starts at the repository root or gets a path under `tests/`; from another folder without a path pytest stops with "unrecognized arguments", so nothing is lost silently. A selection that is empty in a shard ends with exit code 5, which turns a CI job red.
- Not caused by this change and equal in run 52048179392: Codecov answers "Token required" and the step stays green, so the coverage upload does not arrive; and no `test-results-*` artifact is stored, because its only content is the hidden `.pytest_cache` folder. The unique artifact names are thus proven by the gate, not by GitHub.

Contract violations (blocking):
- None. Changed paths are the eleven declared files plus the task file.

## Intent coverage

### SC1 — A run of `ci.yml` has one test job per Python version (3.12, 3.13, 3.14) on Ubuntu with today's name, and two on Windows, named `Test Python 3.12 on windows-latest (1/2)`, `(2/2)` and so on. All other jobs stay. The six required checks of `main` keep their exact names.: pass
- ✅ GitHub rendered exactly the nine test names and the six unchanged other jobs in run 52057767127. The six `checks` contexts returned by the branch protection API equal job names of the run byte for byte. The diff of `ci.yml` touches only the `test` job and the top-level `concurrency` key.
- **Surface**: GitHub Actions run of ci.yml
- **Check**: `gh run view 52057767127 -R YuSabo90002/typsphinx --json jobs,headSha,conclusion` and `gh api repos/YuSabo90002/typsphinx/branches/main/protection/required_status_checks`
- **Observed**: 15 jobs, all `success`: `Test Python 3.12 on ubuntu-latest`, `3.13`, `3.14` likewise; `Test Python 3.12 on windows-latest (1/2)` and `(2/2)`, the same for 3.13 and 3.14; Lint and Format Check, Type Check, Code Coverage, Build Package, Integration Test - basic and - advanced. Loading: during the run the jobs were listed as `in_progress` under the same names. Empty: not applicable. Error: no job failed, so this state was not seen on GitHub.

### SC2 — The shards of a platform and Python version together run every test file exactly once. This also holds for a new test file without any list to maintain, and a test fails if a workflow drops or repeats a shard. A shard value that makes no sense stops pytest with a usage error.: pass
- ✅ Real folder: `--shard 1/2` collects 3134 tests in 114 files, `2/2` 2272 tests in 95 files; sorted together they are identical to the 5406 ids of a run without the option, with no overlap, and the 209 files are all the `test_*.py` files on disk. The same sets came from the GitHub logs. My mutations of a copy: shard dropped from the axis (5 gate failures), one shard excluded for 3.13 only (2), both jobs on shard 1/2 (2), split by test id (7), a rule that loses files (7).
- ✅ E1 held-out: `test_shards_run_every_test_once` (one, three, three-xdist, more-than-files) and `test_wrong_shard_is_a_usage_error` (`0/2`, `3/2`, `1/0`, `a/b`, empty) in `tests/test_parallel_tests_gate.py` passed in the recorded Verify and on GitHub. I also saw `3/2` end with exit code 4, and `1/2/3`, `01/2`, `-1/2`, a trailing blank and full-width digits rejected with the same message.
- ✅ E2 held-out: `test_shard_leaves_out_a_selected_file_of_another_shard` for a file and a test id passed in the same runs. By hand: `test_a.py::test_1` ran in one shard and was deselected in the other.
- ✅ Scratch project with a nested folder, `roots/`, two files of the same name in different folders, a non-ASCII name and a custom YAML item: shards 1/3 to 3/3 ran 5, 2 and 4 of 11 tests; `-k` and `--ignore` also gave complete sums.

### SC3 — The test and coverage environments of tox and the test step of `release.yml` run the tests with four workers and keep each test file in one worker. The tests that pass and skip, and the coverage, are the same as in a serial run.: pass
- ✅ `tox.ini:43,65` and `release.yml:82` pass `-n 4 --dist loadfile`; removing it from either, or using `--dist load`, fails the gate. GitHub logs show `4 workers [5406 items]`. Serial run 52048179392 against parallel run 52057767127, test by test for each Python version on Ubuntu and Windows: every test has the same outcome; the only old id that is gone is the renamed matrix test, and new ids are only in the two gate files. Coverage on GitHub is the same: 3763 statements, 857 missed, 77%, and the same figures for each of the ten modules.

### SC4 — `pytest`, `pytest <file>` and `pytest <test id>` without tox run as today, in one process and without new options.: pass
- ✅ `addopts` is still `-v --strict-markers`; adding `-n4` in a copy fails `test_plain_pytest_stays_serial`. `pytest tests/test_config.py::test_default_typst_documents_config` without tox collected one item and ran it with normal output and no workers.

### SC5 — In a run of `ci.yml` on GitHub with the final code every job succeeds, and for each Python version the tests that ran in the two Windows shards add up to the tests of the Ubuntu job. The durations of the jobs are recorded next to those of today; they are not a pass condition.: pass
- ✅ Run 52057767127 (`workflow_dispatch`) at the Reviewed HEAD: all 15 jobs succeeded. For 3.12, 3.13 and 3.14 alike the shards ran 3134 + 2272 = 5406 tests, the Ubuntu job 5406; the sets of test ids are equal and the shards do not overlap.
- **Surface**: GitHub Actions run of ci.yml
- **Check**: `gh run watch 52057767127`, then `gh run view 52057767127 --json jobs` and `gh run view 52057767127 --log`; the same for 52048179392
- **Observed**: Last pytest lines, equal for the three Python versions: Ubuntu 5218 passed, 188 skipped; Windows 1/2 3035 passed, 99 skipped; Windows 2/2 2178 passed, 94 skipped. Windows skips five tests more than Ubuntu, as it did before (193 against 188). Durations in seconds, new against run 52048179392: whole run 391 against 1032; Ubuntu 3.12 331 against 749, 3.13 336 against 676, 3.14 339 against 645; Windows 3.12 268 and 336 against 634, 3.13 252 and 284 against 803, 3.14 350 and 224 against 1028; coverage 383 against 553; lint 17 against 19, type check 14 against 15, build 16 against 13, integration 12 and 12 against 12 and 11.

### SC6 — A new commit in a pull request cancels the CI run of the older commit. Runs for pushes to `main` and manual runs are never cancelled by another run.: pass
- ✅ `ci.yml:12-14`: the group is `ci-` plus the pull request number, else the run id, with `cancel-in-progress: true`. GitHub documents that a waiting run of the same group is cancelled and that the run id is unique and always defined. Pushes and manual runs therefore each have their own group. A run id has eleven digits, so it cannot equal a pull request number here. No other workflow has a `concurrency` key.
- ✅ E3 held-out: `test_only_runs_of_one_pull_request_cancel_each_other` in `tests/test_ci_matrix_gate.py` compares two pushes to `main`, a push and a pull request, two pull requests and two manual runs; it passed in the recorded Verify and on GitHub. Groups by `github.ref` or `github.head_ref || github.run_id`, and `cancel-in-progress: false`, each fail it.
- ✅ Not observed live: no pull request with two commits exists yet; the behaviour is judged from the expression and GitHub's documentation.

### SC7 — `macos.yml` still runs the whole suite in one job with the steps of the CI test job.: pass
- ✅ `macos.yml:40` runs `uv run tox -e py314 -- tests/ --shard 1/1` in its single job; the gate compares all steps with the rendered CI steps, and `--shard 1/2` there fails it. `1/1` collects all 5406 tests. The workflow was not run on macOS; INTENT.md records that as a risk.

### SC8 — `uv.lock` gains only the packages of the parallel test runner; no other version changes.: pass
- ✅ `git diff f8c09009 HEAD -- uv.lock`: 25 added lines, no removed line: `execnet` 2.1.2, `pytest-xdist` 3.9.0 and the two entries of the `dev` extra. `uv sync --locked` accepted the lock in the sidecar and in every GitHub job.

### SC9 — `CLAUDE.md` describes the parallel runs, the shards and how to run one locally, and the comment in `tests/test_codly2_render_gate.py` no longer says that CI runs macOS.: pass
- ✅ `CLAUDE.md:22-23,32,91` describes the workers, the shards, how to run one directly and through tox, and the cancelling. I ran `pytest tests/ --shard 1/2` as written, in one process: 3134 passed, 2272 deselected in 186 s. The Log records the full tox shard 2/2 and the four-worker run. `tests/test_codly2_render_gate.py:23` now says that a weekly job runs macOS.

## Summary for orchestrator

- blocked findings: none
- repeat offenders: none
- warnings worth a human eye: the re-run of an older pull request run; the Codecov upload that already failed before this milestone
