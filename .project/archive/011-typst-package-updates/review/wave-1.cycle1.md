# Review — wave 1, cycle 1

Reviewed HEAD: 55e251280acebd3b8133a2e6732d465fa2ad0d3b
Review scope: final

Wave verdict: pass
Cycle: 1
Depth: full
Tasks reviewed: 1

## T001 — Update the Typst packages, add Renovate and fetch packages before the tests: pass

Inspection: reconstructed product. Landing `bdc07626df902844b12115eddd41ff1dd0ecdde3` has the recorded base `e36794e7c4f2ad2956db9b6aee95126f99511bca` as parent; HEAD adds only the Verify ledger.

- ✅ T001/AC1 — page comparison, looked-at PDFs and the norm gate; see SC1.
- ✅ T001/AC2 — real build of broken DOT and checked changelog statements; see SC2.
- ✅ T001/AC3 — full suite with other versions and seven mutations; see SC3.
- ✅ T001/AC4 — own Renovate dry run; see SC4.
- ✅ T001/AC5 — seven mutations of layout and configuration fail the gate; see SC5.
- ✅ T001/AC6 — Linux file lists identical, 13 packages, list in the Log; Windows runs read; see SC6.
- ✅ T001/AC7 — runs under `unshare -rn` and timing, 0.16 s difference; see SC7.
- ✅ T001/AC8 — one entry added, one planned item removed; see SC8.
- ✅ T001/AC9 — `CLAUDE.md` 75 and 83; see SC9.
- ✅ T001/AC10 — E1: `tests/test_math_norm_render_gate.py` covers `left`, `bigl`, fractions and compares `\|` with a mitex 0.2.7 build; passed.
- ✅ T001/AC11 — E2: `test_an_update_changes_one_package`; passed for all five packages in both files.
- ✅ T001/AC12 — E3: `test_each_package_is_fetched_once_before_the_tests`, serial and with workers, with tests that start three builds each; passed.
- ✅ T001/AC13 — E4: `test_a_failed_download_is_tried_again` and `test_other_errors_are_ignored`; passed.
- ✅ T001/AC14 — E5: `test_tests_run_without_a_network`, `test_a_filled_cache_needs_no_network`, `test_collecting_fetches_nothing`; passed, and seen in real runs.
- ✅ T001/AC15 — recorded isolated Verify, exit 0: black, ruff and mypy; the lint and type jobs of run 52109542484 pass.
- ✅ T001/IF1 — the task declares no interface.

Warnings (non-blocking):
- `typsphinx/typst_deps.py` 16: the docstring still says that a version bump happens there and nowhere else; the table in `templates.rst` must change too. The gate catches a forgotten table, and the task allowed only version changes in this file.
- `tests/test_renovate_config_gate.py` reads only `.github/renovate.json`. A second file such as `renovate.json` in the root would take precedence in Renovate and is not noticed.
- `tests/conftest.py`: the fetch does not see a package that a test names only in its own `.py` file. The full runs stored none, so there is none today; a new one could bring the race back unnoticed.

Contract violations (blocking):
- none

## Intent coverage

### SC1 — A default build uses mitex 0.2.8, diagraph 0.3.8 and gentle-clues 1.3.3 with the unchanged codly packages. In the PDF `\lVert` and `\rVert` are one double bar that grows with the formula, and `gather*` works. The documents of the test suite, the documentation and the four examples look as before.: pass
- ✅ `typstpdf` builds with both versions, pages looked at: `\lVert x \rVert` is one double bar, taller with `\bigl`, `\Biggl` and with `\left` around a nested fraction; `\|` and `\left\|` are unchanged. `gather*` and `\textperthousand` stop the old build (`unknown environment: \gather*`) and work in the new one. Own page comparison at 100 ppi, old against new: docs 166 pages, basic 4, advanced 9, charged-ieee 2 and 2, 0 different. Test-suite documents: `evidence-codebase.md`, 3406 documents, 0 different (recorded, not repeated). E1: `tests/test_math_norm_render_gate.py` passes and has 10 failures with mitex 0.2.7.
- **Surface**: typstpdf PDF output
- **Check**: `sphinx-build -b typstpdf <source> <out>` with old and new packages, for a page with norms, scripts, admonitions, code and diagrams, for `gather*`, and for broken DOT; page images compared
- **Observed**: Success: one double bar that grows, `\|` as before, both lines of `gather*`; admonitions, code and diagrams look the same. Error: broken DOT stops the build with exit code 2 and the documented two lines. Empty: no page of the documentation and the examples differs, with or without formulas, diagrams and admonitions. Loading: not applicable.

### SC2 — The documentation names the new versions and quotes the new error text for broken DOT. The changelog says what users notice, among it that `:layout: fdp` can place nodes differently and that a template pinning an old default version gets the drift warning.: pass
- ✅ `templates.rst` table names 0.2.8, 1.3.3 and 0.3.8. The two quoted lines in `diagrams.rst` equal the stderr of my build of `graphviz_malformed_dot_gate`. Each changelog statement was checked: norms, scripts, `gather*`, `\textperthousand` by builds; Graphviz 16.1.0 in the diagraph 0.3.8 README and plugin; a template pinning mitex 0.2.7 gives the drift warning with the new code and none with the old. `fdp`: named; the moved nodes are from `evidence-codebase.md`, my one sample did not move.

### SC3 — A change of the five versions in only `typst_deps.py` and the version table of the user guide passes the whole suite. The gates still fail for a missing or reordered package, a malformed version, a table that differs from the module, and a pin elsewhere.: pass
- ✅ Later versions of all five packages (scratch copies: codly 2.0.11, codly-languages 0.1.12, mitex 0.10.20, gentle-clues 1.4.0, diagraph 0.3.12) set in only the two files: full suite 5456 passed, 7 skipped. Mutations that fail a gate: package missing (module only, and both files), order changed, version `0.2`, table different, pin in `writer.py`, pin in an example. E2: `test_an_update_changes_one_package` passes for each package in each file with 10.20.30.

### SC4 — Renovate, run locally on a copy with the old versions, finds exactly the five packages in both places, proposes exactly the three updates, each as its own pull request, and proposes nothing for Python and GitHub Actions. `dependabot.yml` is unchanged.: pass
- ✅ Renovate 45.55.1 `--platform=local --dry-run=lookup` on a clone with the old versions: manager `regex` only, 2 files, 10 dependencies (five packages in each); updates mitex 0.2.8, gentle-clues 1.3.3, diagraph 0.3.8 on `renovate/mitex-0.x`, `renovate/gentle-clues-1.x`, `renovate/diagraph-0.x`; nothing for codly, Python or Actions. `git diff` from the base shows no change of `.github/dependabot.yml`.

### SC5 — A test without network access fails when the Renovate patterns no longer find the five packages or when another part of Renovate is switched on.: pass
- ✅ `tests/test_renovate_config_gate.py` needs no network (15 passed under `unshare -rn` with an empty cache) and fails for: single quotes, a spec on its own line, another indentation in the table, literal names, `extends`, a further manager, security alerts on.

### SC6 — The test run fetches every Typst package that several tests use before the first test, one after another and with retries. On Windows with an empty cache, a full run stores no further package after that. No package list is kept by hand.: pass
- ✅ Windows, scratch run 52109548437 at a commit whose only parent is the reviewed HEAD: in all four `suite` jobs 13 packages before and after the full shard and `LISTS EQUAL`; both `repeat` jobs passed 25 of 25 rounds with a deleted cache, no download error. The earlier run 52081651553 shows the unpack error without the fetch. Linux, empty cache, four workers, full suite: 5456 passed, list of files, sizes and times identical before and after. The list of specs is read from files; none is kept by hand. E3 and E4: `tests/test_typst_package_fetch_gate.py` (order with workers, serial, tests with several builds, retry, other errors) passes on Linux and Windows and fails when the hook, the retry or the worker check is removed. By hand: a missing package and a missing version next to mitex 0.2.8 do not stop its fetch.
- **Surface**: Windows test jobs of ci.yml
- **Check**: `gh run view 52109542484` and `gh run view 52109548437`, with the job logs
- **Observed**: `ci.yml` at the reviewed HEAD: all 15 jobs pass, among them the six Windows test jobs, with no package error in the logs. Scratch workflow: lists before and after equal in both shards, twice. Error state: tried again, then one warning, shown by the gate and by the runs without a network.

### SC7 — Without a network, tests that need no package still run, after one warning. `pytest <test id>` with a filled cache takes at most one second longer.: pass
- ✅ E5, real runs under `unshare -rn`: empty cache: the tests without packages pass after one warning that names the cause, also with `-n 4 -W error`; the one failing test there builds a PDF. Filled cache: norm and smoke gates pass without a network. `--collect-only` fetches nothing. One test with a filled cache: 0.76 s with the hook, 0.60 s without.

### SC8 — A new changelog entry under `[Unreleased]` fails no test.: pass
- ✅ `test_release_1_0_1_docs_gate.py` and `test_changelog_page_gate.py` pass with a further `### Fixed` entry; removing a planned item fails the first.

### SC9 — `CLAUDE.md` describes the update path, the split between Renovate and Dependabot, and the fetch.: pass
- ✅ `CLAUDE.md` 75 and 83 name the two files, the split, the missing changelog entry and the fetch; the statements agree with the code.

## Summary for orchestrator

- blocked findings: none
- repeat offenders: none
- warnings worth a human eye: the docstring in `typst_deps.py` 16; a second Renovate config file is not noticed; packages named only in test `.py` files are not fetched early
