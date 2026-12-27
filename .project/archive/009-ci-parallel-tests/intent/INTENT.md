# Intent — typsphinx

Lane: quick   <!-- one deliverable-sized task in one wave, no open questions -->

Review panel: off

Finding skeptics: off

Surfaces: GitHub Actions run of ci.yml

## Summary

A CI run takes 15 to 17 minutes, because every job runs about 5400 tests one after
another. This milestone runs them with four workers and splits the Windows jobs into
two shards. The same tests run on the same platforms and Python versions.

## Problem

- The Windows test jobs take 13 to 17 minutes, Ubuntu 7 to 11, coverage 8 to 11. The
  setup of a job takes under 30 seconds, so caching cannot help.
- A required check must be up to date with `main` before a merge, so several pull
  requests in a row each wait for a full run.

## Users

- The maintainer and contributors who wait for the checks of a pull request, and
  Dependabot pull requests that are merged one after another.

## Success criteria

1. A run of `ci.yml` has one test job per Python version (3.12, 3.13, 3.14) on Ubuntu
   with today's name, and two on Windows, named `Test Python 3.12 on windows-latest (1/2)`,
   `(2/2)` and so on. All other jobs stay. The six required checks of `main` keep their
   exact names.
2. The shards of a platform and Python version together run every test file exactly once.
   This also holds for a new test file without any list to maintain, and a test fails if
   a workflow drops or repeats a shard. A shard value that makes no sense stops pytest
   with a usage error.
3. The test and coverage environments of tox and the test step of `release.yml` run the
   tests with four workers and keep each test file in one worker. The tests that pass and
   skip, and the coverage, are the same as in a serial run.
4. `pytest`, `pytest <file>` and `pytest <test id>` without tox run as today, in one
   process and without new options.
5. In a run of `ci.yml` on GitHub with the final code every job succeeds, and for each
   Python version the tests that ran in the two Windows shards add up to the tests of the
   Ubuntu job. The durations of the jobs are recorded next to those of today; they are not
   a pass condition.
6. A new commit in a pull request cancels the CI run of the older commit. Runs for pushes
   to `main` and manual runs are never cancelled by another run.
7. `macos.yml` still runs the whole suite in one job with the steps of the CI test job.
8. `uv.lock` gains only the packages of the parallel test runner; no other version changes.
9. `CLAUDE.md` describes the parallel runs, the shards and how to run one locally, and
   the comment in `tests/test_codly2_render_gate.py` no longer says that CI runs macOS.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC2 | boundary | held-out | `1/1`, `1/3`, more shards than files, and `0/2`, `3/2`, `1/0`, `a/b` and an empty value |
| E2 | SC2 | adjacency | held-out | A single test file or test id together with a shard; a file outside of the shard is left out, not run |
| E3 | SC6 | concurrency | held-out | Two pushes to `main` in a row, a push next to a pull request, and two pull requests do not share a group |
| E4 | SC3 | concurrency | dismissed | Several workers download the same Typst package on Windows at once: 240 starts with an empty cache, no failure (run 52054876031) |
| E5 | SC1 | none | dismissed | A fixed list of job names, compared as a whole |
| E6 | SC4 | none | dismissed | Nothing is added to `addopts`; checked by a run without tox |
| E7 | SC5 | none | dismissed | One recorded run |
| E8 | SC7 | none | dismissed | The gate compares the steps of both workflows |
| E9 | SC8 | none | dismissed | Comparison of two lock files |
| E10 | SC9 | none | dismissed | Prose |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | all | none | dismissed | CI configuration; nobody's data or safety is involved. Fewer tests are ruled out by SC2, SC3 and SC5 |

## Scope: in

- Four workers through tox in all CI test jobs, in the macOS and drift workflows that use
  tox, and in `release.yml` ("1a").
- Two Windows shards by file.
- Cancelling superseded pull request runs of `ci.yml` ("2a").

## Scope: out (vetoes)

- A time limit as a pass condition ("3a").
- Fewer Python versions on Windows, or fewer or faster tests.
- Branch protection settings and the required checks.
- Parallel runs by default for a local `pytest`.
- Sharding on Ubuntu, for coverage or on macOS.
- Changes under `typsphinx/`, a release or a version change.

## Constraints

- `ci.yml`, `macos.yml` and `tests/test_ci_matrix_gate.py` change in one commit, as do
  `pyproject.toml` and `uv.lock`; the jobs install with `--locked`.
- Expressions in the job name stay plain `matrix.<key>` values, so that the gate can
  compute the names.
- The run for criterion 5 is started by hand on a `ci/` branch before the pull request.
  The checks of the pull request, the merge and the tag are watched at shipping; they are
  not criteria.
- No changelog entry: nothing changes for users of the package.

## Current state (brownfield only)

- **What exists**: `ci.yml` with 12 jobs that call tox; the gates of
  `tests/test_ci_matrix_gate.py`. A prototype ran on GitHub in 409 seconds (run
  52054027824): Windows 255 to 353 s per job, Ubuntu 281 to 401 s, coverage 330 s, all
  test jobs green. The last run on `main` before it took 1032 s.
- **Must not break**: the required check names, the weekly macOS and drift workflows, the
  Codecov upload.
- **Doc-vs-code rulings**: none open; the DOCS-AUDIT queue is empty.
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- Runner speed varies: the same job took 257 to 412 seconds.
- A run has 15 jobs instead of 12, so several open pull requests can wait for runners.
- Four workers were not tried on a macOS runner, which has fewer processors and less memory.

## Open questions

None.

## Corrections
