# Evidence — codebase

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-27
Checks run: in the assigned sidecar and in scratch clones of `37a5584ef0883bd37c84a8f5a889d78fc3b66288` (called HEAD). Python 3.14.4, pytest 9.2.0, pytest-cov 7.1.0, pytest-xdist 3.9.0. Every suite run was pinned with `taskset` to 2 cores / 4 threads. Up to three runs shared the machine on separate cores, so times are good to a few percent, not exact.

| Run | Result | Wall | CPU (user) |
|---|---|---|---|
| Serial, HEAD | 5201 passed, 185 skipped | 415 s | 653 s |
| `-n 4 --dist loadfile` | 5201 passed, 185 skipped | 233 s; again 237 s | 780 s; 795 s |
| Prototype, shard 1/2 with 4 workers | 3022 passed, 93 skipped | 123 s | not kept |
| Prototype, shard 2/2 with 4 workers | 2180 passed, 92 skipped | 118 s | not kept |
| Both shards of an earlier shard rule, each with an empty Typst package cache | 3226 + 1975 passed | 129 s, 110 s | 469 s, 311 s |
| `uv run tox -e cov -- --cov-report=xml` on the prototype | 5202 passed, 185 skipped | 238 s | not kept |
| Serial with coverage, HEAD | 5201 passed, 185 skipped | 394 s | not kept |

- The 185 skips need the `docs` extra, which CI test jobs do not install either.
- The prototype adds one test, hence 5202. Its whole suite ran through tox in one piece and as two shards. `black --check .` and `ruff check .` pass.
- Not run: Windows, macOS, GitHub runners, Python 3.12 and 3.13, mypy.

Prototype: `/tmp/m009-inspect/prototype.patch` (applies to HEAD; 8 files, 125 added, 16 removed).

## Map

- **Stack**: Python >=3.12, Sphinx 9, docutils, typst-py; uv, tox with tox-uv, pytest, black, ruff, mypy. Package version 1.0.0.
- **Entry points**: `sphinx.builders` entry points `typst` and `typstpdf`; `typsphinx/__init__.py` `setup(app)`.
- **Architecture**: `builder.py` writes files and compiles PDFs, `writer.py` writes one content file per document and one wrapper per `typst_documents` entry, `translator.py` turns nodes into Typst code. This milestone touches none of them.
- **Conventions**: tests are mostly `tests/test_*_gate.py`, which build a project in a subprocess into `tmp_path` and check the output. Workflow and tool settings are themselves pinned by gates. CI calls tox, tox calls pytest.
- **Maturity**: released 1.0.0; 208 test files, 5386 tests.
- **Recent activity**: M001-M008 rendering fixes; since then Dependabot bumps of ruff, tox and tox-uv.

## Finding: Where the test command is stated, and what has to change together

- **Claim**: `tox.ini` is the one place that reaches ci.yml, macos.yml and drift.yml. `release.yml` is the only workflow that calls pytest directly.
- **Source**: files below; the prototype gate run against the old gate file.
- **Confidence**: high

| Place | States | Change |
|---|---|---|
| `tox.ini` 43, 65 | `pytest {posargs:tests/}`, `pytest --cov=... {posargs:tests/}` | add `-n 4 --dist loadfile` before `{posargs}` |
| `pyproject.toml` `dev` | pytest tools | add `pytest-xdist`; `uv.lock` in the same commit, because every job uses `--locked` |
| `ci.yml` 11-57 | 6 test jobs, `uv run tox -e <env>` | shard axis, job name, tox arguments, artifact name |
| `macos.yml` | must equal the rendered ci.yml test steps | same tox arguments |
| `drift.yml` 35 | `uv run tox -e cov,docs-pdf` | nothing |
| `release.yml` 82 | `uv run pytest tests/ -v` | optional: add the options |
| `docs.yml` | builds docs, no tests | nothing |
| `tests/conftest.py` | fixtures only, no hooks | `--shard` option |
| `CLAUDE.md` 14-22, 88 | pytest commands, "ubuntu/windows × py312/py313/py314 matrix" | mention shards and the parallel options |
| `docs/source/contributing.rst` 36-55, 114-132 | `uv run pytest`, tox | one optional line; stays true as it is |
| `flake.nix`, README | shims and badge only | nothing |

Gates in `tests/test_ci_matrix_gate.py`; with the new workflows and the old gate file exactly two tests fail:

| Assertion | Fails because |
|---|---|
| `test_test_matrix_renders_exactly_six_ubuntu_and_windows_lanes` | expects 6 names, now 9 |
| `test_macos_workflow_runs_the_ci_test_steps_on_python_314` | expects the literal command `uv run tox -e py314`, and its `lane` has no value for new matrix keys |

- `test_required_check_names_are_unchanged` passes as it is.
- The gate understands only `${{ matrix.<key> }}`. A condition such as `matrix.shard && ...` in the job name is rejected, so the name suffix must be a matrix value that is empty for Ubuntu.
- `tests/test_toolchain_config_gate.py` needs no change: it checks `extras`, no `deps`, `package = editable`, `tox-uv`. `test_bibtex_dependency_gate.py` and `test_release_1_0_0_docs_gate.py` read the same files and pass.
- No gate checks that tox passes `-n 4 --dist loadfile`. Removing it later would only make CI slow again, silently.
- **Why it matters here**: ci.yml, macos.yml and the gate must land in one commit, and so must pyproject.toml and uv.lock.

## Finding: The suite is safe with parallel workers on Linux

- **Claim**: No test shares a writable path with another file, and no test depends on the order of files.
- **Source**: greps over `tests/*.py`, `git status --ignored` after the runs, seven full or complete-by-shards parallel runs without a failure.
- **Confidence**: high for Linux, unverified for Windows and macOS

| Risk | Finding |
|---|---|
| Writes into the repository tree | only ignored `__pycache__` folders, the same as serial. `docs/_build` and `examples/_build` are not written; docs builds go to `tmp_path` |
| Fixed path outside `tmp_path` | one: `~/.cache/typsphinx-corpus-gate` (`test_corpus_gate.py` 110). Only that file uses it, and `loadfile` keeps the file in one worker |
| Git | the clone, `rev-parse` and a `git worktree add` in the same file. The worktree test runs only with `TYPSPHINX_CORPUS_REPORT=1` |
| `uv` in tests | about 50 calls of `uv run sphinx-build` in `test_examples_basic.py` and `test_integration_*.py`; they passed in parallel, also under tox |
| Typst package cache, empty | 6 rounds with 8 processes that import all five packages at once: 48 of 48 succeeded, all packages complete. Both shards also passed with an empty cache |
| Environment variables | copied into the environment of the subprocess, or `monkeypatch`; each worker is its own process |
| Ports, time limits | no ports; one `timeout=120` for the corpus clone, which skips the test when exceeded |
| Fixtures | 22 session fixtures sit in test files and one in `conftest.py`, which only returns a path; `loadfile` builds each once |
| Tests that import other test files | three files import helpers; no shared state |
| Same collection in every worker | test ids are identical with four values of `PYTHONHASHSEED` |
| Tests that read pytest options or workers | none |

- `loadfile` is needed. With the default distribution, module fixtures that build many projects would be built in several workers.
- **Why it matters here**: no test has to be changed for parallel runs on Linux.

## Finding: Two Windows risks that cannot be checked here

- **Claim**: Several workers downloading the same Typst package, and longer temporary paths, behave differently on Windows.
- **Source**: `typst-kit` 0.15.0 `src/packages.rs` 225-278, read from crates.io; longest path under `--basetemp`.
- **Confidence**: medium

- Typst downloads into its own temporary folder and renames it. If another process was faster, only the error `DirectoryNotEmpty` is accepted; any other error fails the build with `failed to move downloaded package directory`. Linux gives the accepted error. Windows can answer with "access denied" instead, depending on version and file system.
- If this shows up: download the packages once before the tests, for example with a small build step.
- pytest-xdist adds `popen-gw0/`, 10 characters, to each `tmp_path`. The longest path below the base folder grows from 315 to 325 characters here. It is already over 260 in serial runs, which pass on Windows today; whether the longest one also arises there was not checked.
- **Why it matters here**: the orchestrator's runs on GitHub decide both. One green run does not exclude the race.

## Finding: The gain is limited by the processor, not by one long test

- **Claim**: Parallel runs are about 1.75 times as fast on 4 threads, and better ordering does not help.
- **Source**: the table above; start and end time of each file per worker; three variants run side by side.
- **Confidence**: high

| Variant, 4 workers | Wall |
|---|---|
| As proposed | 237 s |
| `RAYON_NUM_THREADS=1`, to limit the threads of Typst | 244 s |
| Files with slow tests first, `--no-loadscope-reorder` | 234 s |

- A serial run already uses 1.7 processors: Typst compiles with several threads, and six large gates start 4 Sphinx processes each (`PROJECTS = 4`, for example `test_field_blocks_literals_render_gate.py` 66).
- With 4 workers this makes up to 24 Python processes at the start. Their memory adds up to 4.7 GB, shared pages counted more than once. The three files with the most tests take three to four and a half times as long as in the serial run.
- The corpus test starts late and runs alone for the last 29 s. Starting it first makes all workers end together but saves only 3 s, because it then competes for the processor.
- No single file bounds the run: the longest takes 152 s of 237 s. In a shard it can become the bound if more workers are added.
- **Why it matters here**: more workers will not help; more machines will. That supports two Windows shards.

Slowest ten entries, serial:

| Seconds | Test file | Part |
|---|---|---|
| 46.7 | `test_corpus_gate.py` | one test: clone and build of the Sphinx manual |
| 40.7 | `test_field_blocks_literals_render_gate.py` | module build |
| 15.9 | `test_literal_markup_render_gate.py` | module build |
| 14.0 | `test_container_markup_render_gate.py` | module build |
| 13.9 | `test_repeated_content_render_gate.py` | module build |
| 8.2 | `test_nested_footnote_render_gate.py` | module build |
| 7.7 | `test_terms_acks_samp_render_gate.py` | module build |
| 4.7 | `test_state_guard_shapes_gate.py` | set-up |
| 3.6 | `test_graphviz_fit_render_gate.py` | set-up; the whole file takes 30.9 s |
| 3.2 | `test_inline_image_visibility_render_gate.py` | set-up |

The corpus was already cloned here; CI also pays for the clone.

## Finding: Shard by a checksum of the file name

- **Claim**: `zlib.crc32(file name) % N` in `tests/conftest.py` meets all conditions and splits the serial time 198 s to 196 s.
- **Source**: per-file durations of the serial run; plugin source of the versions on PyPI; `--collect-only` for both shards.
- **Confidence**: high for completeness, medium for balance on Windows

| | pytest-split 0.11.0 | pytest-shard 0.1.2 | `--shard K/N` in conftest |
|---|---|---|---|
| Unit | single tests | single tests (hash of the test id) | files |
| Module fixtures built once | not guaranteed | no | yes |
| Same on every machine | needs the same duration file | yes | yes |
| File to maintain | `.test_durations` | none | none |
| New test file | runs, with an average duration | runs | runs |
| Upkeep | new dependency | last release 2020 | about 35 lines |

Balance of simple rules, serial seconds:

| Rule | Shard 1 / 2 | Larger share |
|---|---|---|
| **CRC-32 of the name** | 198 / 196 | 50.3% |
| By test count, dealt in turn | 199 / 195 | 50.6% |
| MD5 | 188 / 206 | 52.2% |
| SHA-256 | 223 / 171 | 56.6% |
| Sorted names, in turn | 237 / 157 | 60.1% |
| Next file to the shard with fewer tests | 156 / 237 | 60.3% |

- Test count is a poor guide: 5 corpus tests take as long as 1594 others.
- The even result of CRC-32 is luck, but it stays: a new file never moves another one. The rules that depend on count or order reshuffle. Adding 1 to 12 random files in a simulation gave them a median larger share of 56 to 58% and up to 75%.
- Checked: the two shards hold 3115 and 2272 tests, together exactly the 5387 of the full run, with no file in both. A wrong value such as `0/2` stops with a usage error.
- With contention, the per-file times put 53.5% in shard 1; the measured walls are 123 s and 118 s.
- **Why it matters here**: the rule looks at nothing but the name, so completeness does not depend on both jobs collecting the same tests.

## Finding: `uv.lock` and the plugins fit

- **Claim**: `"pytest-xdist>=3.8,<4"` adds two packages, `pytest-xdist` 3.9.0 and `execnet` 2.1.2, and changes no other version.
- **Source**: `uv lock` and `git diff uv.lock` (25 lines added).
- **Confidence**: high

- The style matches the neighbours, which give a lower bound and the next major version as the limit. `pytest-cov>=4.0` has no upper limit.
- `error::DeprecationWarning` and `error::PendingDeprecationWarning` cause no failure. The 27 warnings of a serial run become 108, because each worker reports them.
- pytest-cov joins the data of the workers without configuration. The report is the same as serial, line by line for every file: 3745 statements, 857 missed, 77%.
- Sharding is not proposed for the coverage job, so nothing has to be merged between jobs.
- **Why it matters here**: Codecov sees no change.

## Finding: The options belong in `tox.ini`

- **Claim**: Options in the two tox commands reach CI, macOS and the drift check, and leave local runs alone.
- **Source**: tox run of the prototype; timings of `tests/test_config.py`.
- **Confidence**: high

| Place | Single test, `-k` | `uv run pytest` | macos.yml, drift.yml | Cost |
|---|---|---|---|---|
| **tox commands** | unchanged | serial, as today | parallel | release.yml separately |
| `addopts` | 0.7 s instead of 0.5 s, no direct output with `-s` | parallel | parallel | pytest fails for anyone without the plugin |
| ci.yml | unchanged | serial | only if repeated there | options in several files |

| Workers | On a runner with 4 processors |
|---|---|
| **`-n 4`** | 4 |
| `-n auto` | 4 now; the number of physical cores, probably 2, if `psutil` is ever installed |
| `-n logical` | 4 |

- `psutil` is not in the lock. `-n auto` and `-n logical` both gave 4 workers when pinned to 4 threads. On the maintainer's machine they would start 16.
- `--pdb` turns the workers off by itself.
- macOS runners have fewer processors and less memory than the others; 4 workers were not tried there.
- `--shard` can be passed through tox: `uv run tox -e py314 -- tests/ --shard 1/2`.
- **Why it matters here**: `-n 4` gives the same number everywhere and does not change when a dependency does.

## Finding: The matrix can grow without touching the required names

- **Claim**: A third axis `shard: [1/1, 1/2, 2/2]` with `exclude` for the unwanted pairs yields 3 Ubuntu jobs with unchanged names and 6 Windows jobs named `Test Python 3.12 on windows-latest (1/2)` and so on.
- **Source**: prototype `ci.yml`, rendered by the gate; not tried on GitHub.
- **Confidence**: medium

- `include` gives each shard value a `shard-label` and an `artifact-suffix`, both empty for `1/1`. Without the suffix two jobs would upload an artifact of the same name, which `upload-artifact` rejects.
- The prototype adds a gate: for each platform and Python version the shards must be `1/N` to `N/N`. Without it, a deleted shard would silently drop half of the Windows tests.
- Missing in the prototype: a test of the shard rule itself, a check of the options in `tox.ini`, and the text in `CLAUDE.md`.
- CI has 15 jobs per run afterwards instead of 12, plus the docs workflow. Several open Dependabot pull requests can then wait for runners.
- **Why it matters here**: names, artifact names and the completeness check are easy to forget.

## Finding: Other points seen

- **Claim**: Three existing facts matter for later work, not for this milestone.
- **Source**: `uv run python -c ...` with `VIRTUAL_ENV` set to a tox environment; `ci.yml`; coverage run.
- **Confidence**: high

- The tests that call `uv run sphinx-build` use the project's `.venv`, not the tox environment. Those about 50 tests can run on another Python version than the job names.
- `ci.yml` has no `concurrency` group, so a new push does not stop the older run of the same pull request.
- `docs/source/contributing.rst` states "90%+ test coverage"; the measured value is 77%, because the many subprocess builds are not measured.
- **Why it matters here**: replacing `uv run` or adding `concurrency` would be separate, small changes.

## Finding: Size

- **Claim**: One task in one wave.
- **Source**: prototype.
- **Confidence**: high
- **Why it matters here**: the files depend on each other through the gates, so a split would leave a failing state in between. A wave review can check everything but the times on GitHub.

## Apparent intent

- Inference: the owner wants short waits on pull requests without less testing — based on the milestone text and on the move of macOS to its own workflow.
- Inference: Dependabot bumps are the common case that waits for CI — based on the recent history.

## Open questions for define

- Should the time on GitHub be a success criterion? Recommended: no. Runner times vary and are only known after a push. Use the job structure and "every test runs in exactly one shard" as criteria, and record the times.
- Should `release.yml` also run in parallel? Recommended: yes, one line. A release then uses the same way of running tests as CI.
- Add a `concurrency` group that stops superseded pull request runs? Recommended: only if wanted; it is outside of the stated plan.

## Blocked areas

- Windows and macOS: not available. The package race, path lengths, balance and memory there are open.
- GitHub's own rendering of the matrix: not tried, by instruction.
