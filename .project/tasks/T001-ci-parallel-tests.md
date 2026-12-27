---
id: T001
title: Run the tests with four workers and split the Windows jobs
wave: 1
deps: []
status: pending
agent: null
base: null
worktree: null
task_branch: null
files:
  - .github/workflows/ci.yml
  - .github/workflows/macos.yml
  - .github/workflows/release.yml
  - tox.ini
  - pyproject.toml
  - uv.lock
  - tests/conftest.py
  - tests/test_ci_matrix_gate.py
  - tests/test_parallel_tests_gate.py
  - tests/test_codly2_render_gate.py
  - CLAUDE.md
---

# T001 — Run the tests with four workers and split the Windows jobs

## Context

Every CI job runs about 5400 tests in one process; Windows needs up to 17 minutes. The codebase evidence
in this milestone's research folder holds the measurements, the parallel-safety check, the comparison of
shard rules, and which gates have to change together; read it completely. A prototype of the workflows,
`tox.ini`, the lock file and `--shard` is described there and ran green on GitHub in 409 seconds. It is a
starting point and not reviewed code.

## Approach

- `pyproject.toml`: `pytest-xdist>=3.8,<4` in the `dev` extra; `uv.lock` updated with `uv lock` alone, so that no other version moves.
- `tox.ini`: `-n 4 --dist loadfile` in the two pytest commands. `release.yml`: the same options in its own pytest call. Nothing in `addopts`.
- `tests/conftest.py`: option `--shard K/N`, default `1/1`, which keeps a test file when `zlib.crc32` of its name modulo N is K-1. A file is never split. A value that makes no sense is a usage error. It must work in xdist workers.
- `ci.yml`: a `shard` axis with excludes, one job per Python version on Ubuntu with its present name and two on Windows with ` (1/2)` and ` (2/2)`; separate artifact names; `tox -e <env> -- tests/ --shard <shard>`. Job names use only `matrix.<key>`.
- `ci.yml`: a `concurrency` group at the top level that contains the number of the pull request, or a value unique to the run for every other event, with `cancel-in-progress`. A group shared by pushes to `main` is wrong even without cancelling, because GitHub drops the waiting run.
- `macos.yml`: the same steps with shard `1/1`; one job as today.
- `tests/test_ci_matrix_gate.py`: the nine names; the shards of each platform and Python version are exactly `1/N` to `N/N`; different artifact names; the concurrency group. Keep all other assertions. If the gate evaluates the group, do it for the events by a small explicit function, not by a guess.
- `tests/test_parallel_tests_gate.py`, new: the shard rule through real pytest runs in a subprocess on a few small files in `tmp_path` that load the option from the repository's `conftest.py`, with and without xdist; the complete split of the real `tests/` folder by file names; the options in `tox.ini` and `release.yml`; no parallel or shard option in `addopts`. Keep it to a few seconds.
- `CLAUDE.md`: the commands section and the CI paragraph: parallel through tox, `--shard`, the two Windows shards, how to run a shard and how to run in parallel by hand. Short, in the style of the file.
- `tests/test_codly2_render_gate.py`: only the comment that says CI runs macOS.
- No changelog entry, no change under `typsphinx/`.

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

1. SC1: the gate computes exactly the nine test job names and proves the six required names; every other job of `ci.yml` is unchanged.
2. SC2: tests prove that the shards 1/N to N/N of the real test files are complete and disjoint for several N, that a new file belongs to exactly one shard without another change, and that a removed or repeated shard in the workflow fails the gate. The Log records that both failures were tried.
3. SC3: a test pins the options in `tox.ini` and `release.yml`. The Log records the passed and skipped counts of a serial run, a run through tox, and both shards, and the coverage of a serial and a parallel run.
4. SC4: a test proves that `addopts` holds no parallel or shard option; the Log records `pytest <test id>` without tox in one process.
5. SC5: the workflow is ready to run by `workflow_dispatch`; the orchestrator runs it on GitHub at the reviewed commit and gives the run to the reviewer.
6. SC6: the gate proves that the group differs between pull requests and between runs of any other event, and that a pull request run cancels the older one of the same pull request.
7. SC7: the gate proves that `macos.yml` has the steps of the CI test job and runs all files in one job.
8. SC8: `git diff uv.lock` adds only `pytest-xdist` and `execnet` and changes no version.
9. SC9: `CLAUDE.md` states the commands and the shards; the commands in it were run. The macOS comment is corrected.
10. E1: a test proves `1/1`, `1/3`, more shards than files, and a usage error for `0/2`, `3/2`, `1/0`, `a/b` and an empty value.
11. E2: a test proves that a file or test id outside of the shard is left out, and one inside is run.
12. E3: a test proves that two pushes to `main`, a push and a pull request, and two pull requests do not share a group.
13. black, ruff and mypy are clean.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_ci_matrix_gate.py tests/test_parallel_tests_gate.py tests/test_toolchain_config_gate.py tests/test_bibtex_dependency_gate.py tests/test_release_1_0_0_docs_gate.py && LC_ALL=C uv run pytest -q -p no:cacheprovider -n 4 --dist loadfile tests/
```

Heavy: no

## Log

- 2026-12-27 — created by plan (quick lane)
