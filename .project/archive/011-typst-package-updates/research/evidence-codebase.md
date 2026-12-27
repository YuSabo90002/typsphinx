# Evidence — codebase

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-27
Checks run: in the assigned sidecar and scratch directories at `5767d61f406d8e763498d995d1831d3bf81e8310` (HEAD), Linux, Python 3.14, extras `dev` and `docs`. "Prototype" is `/tmp/m011-inspect/prototype.patch` (23 files, applies to HEAD). "Old" and "new" are the package versions before and after part A.

| Command | Result |
|---|---|
| `pytest -n 4 --dist loadfile tests/` at HEAD, empty package cache | 5407 passed, 7 skipped, 191 s |
| Same with the prototype, empty package cache | 5419 passed, 7 skipped, 132 s |
| Same with the prototype, but the old mitex and diagraph pins and gentle-clues 1.3.2 in the module and the docs table | 5419 passed, 7 skipped |
| `black --check .`, `ruff check .`, `mypy typsphinx/` with the prototype | pass |
| `renovate-config-validator --strict --no-global` (Renovate 45.55.1) | pass |
| `renovate --platform=local --dry-run=lookup` on a clone with the old pins | 5 packages in 2 files, 3 updates, nothing else |

After the first full run of the prototype only the `labels` line was removed from `.github/renovate.json`; its gate and the validator were run again and pass.

Not run: Windows, macOS, the hosted Renovate app, a real Renovate pull request.

## Map

- **Stack**: Python >=3.12, Sphinx 9.1.1, typst-py 0.15.2 (typst-kit 0.15.1), uv, tox, pytest with xdist, black, ruff, mypy. Version 1.0.1.
- **Entry points**: `sphinx.builders` entry points `typst` and `typstpdf`; `typsphinx/__init__.py` `setup(app)`.
- **Architecture**: `builder.py` drives the build, `writer.py` writes files, `translator.py` turns nodes into Typst, `pdf.py` compiles. `typst_deps.py` holds the five default packages and generates `deps.typ`.
- **Conventions**: gates in `tests/test_*_gate.py`; documentation and code are compared by tests; the package specs are full literals (`typst_deps.py` docstring).
- **Maturity**: stable, on PyPI; about 5400 tests.
- **Recent activity**: M009 made the tests parallel, M010 released 1.0.1.

## Finding: Part A changes very little in the output

- **Claim**: No project of the test suite, the docs or the examples looks different. Outside them, a few formulas and the `fdp` layout change.
- **Source**: pages rendered to PNG with old and new packages and compared byte for byte.
- **Confidence**: high

| Set | Compared | Different |
|---|---|---|
| Every document built by the test suite | 3406 documents | 0 |
| Docs PDF and four examples | 165, 9, 4, 2 and 2 pages | 0; same page counts |
| All admonitions in 11 languages, among them `he` and `pl` | 11 documents | 0 |
| Diagrams: own set (shapes, arrows, styles, HTML labels, fonts, clusters, 8 layouts) and the Graphviz gallery | 485 | 42 pictures, all of them `fdp`; one more failed, see "One diagram error is old" |
| Formulas: 5064 forms, all commands of mitex 0.2.7 and a hand-written list | 5064 | 30 look different, 14 now work, none stops working |

The 16 test documents that fail to compile on purpose fail with both versions.

- **Why it matters here**: the update is safe. Scaling of large diagrams is covered by the first row, which includes the documents of the M002 gates.

## Finding: What users can notice

- **Claim**: Three improvements in formulas, moved nodes with `:layout: fdp`, a different error text, and possibly a drift warning.
- **Source**: same comparison; both package sources in `/tmp/tmp.FRCHnBq3Sr/p`.
- **Confidence**: high

| Package | Change |
|---|---|
| mitex | `\lVert x \rVert` is one double bar, closer to the content, and grows with `\left`, `\right` and `\big`. Before, it was two single bars of fixed height |
| mitex | `x_\mathrm{a}^\mathrm{b}` puts both scripts above each other. Before, the second one stood to the right |
| mitex | `gather*`, `center` and `\textperthousand` work; before, they stopped the build |
| mitex | `\title`, `\today`, `\edef` and some more are now ignored without a message; before, they stopped the build |
| mitex | `\newenvironment*` and `\newtheorem`, which have no use in a formula, print slightly different leftovers |
| diagraph | `fdp` places nodes differently. Of the ten pairs looked at, one is worse (`longflat.gv`: an edge label touches a node and loses a sliver at the left edge) and one is better (a cluster title is no longer covered by an arrow). The other 32 pairs were not looked at |
| diagraph | The error for broken DOT has a line break: `Diagraph error:` and then `Error: syntax error in line 2 near ';'` |
| gentle-clues | Titles in Hebrew and Polish. typsphinx passes its own titles, so only templates that call the functions directly can show them |

- `\|`, `\Vert`, ordinary scripts, aligned environments and sizes look the same.
- `\lVert` is the one likely to be seen. A document with many norms can wrap lines differently.
- A template that pins the previous default version now gets the drift warning.
- typsphinx does not use the new `fail-on` parameter of diagraph. Its default keeps the old behaviour.
- **Why it matters here**: the documentation quotes the old error text in `docs/source/user_guide/diagrams.rst` 131, and `test_graphviz_docs_gate.py` 393 checks that quote. No test fails, but the quote becomes wrong. The prototype changes both.

## Finding: One diagram error is old, not new

- **Claim**: Clusters with `sfdp`, and rarely `neato`, can stop with `the result is too large`, depending on the diagrams before them. Both versions do this.
- **Source**: 120 random sequences of 12 diagrams with each version: 2 such failures with each.
- **Confidence**: high that it exists in both; medium on the cause (state kept inside the plugin)

- The affected sequences differ. `clusters` with `dot` followed by the same graph with `sfdp` fails only with 0.3.8, others only with 0.3.7.
- **Why it matters here**: a user can meet it after the update and blame the update. It belongs upstream.

## Finding: Speed and size do not change

- **Claim**: Build time is the same.
- **Source**: medians of 8 fresh processes per version; docs build; `ls` on the packages.
- **Confidence**: high

| | Old | New |
|---|---|---|
| mitex, one formula | 0.078 s | 0.078 s |
| diagraph, one diagram | 0.089 s | 0.089 s |
| gentle-clues, one box | 0.070 s | 0.070 s |
| `mitex.wasm` | 280,797 bytes | 284,150 bytes |
| `diagraph.wasm` | 1,109,221 bytes | 1,109,393 bytes |

- **Why it matters here**: nothing to mention in the notes.

## Finding: A patch version is enough

- **Claim**: 1.0.2 fits the project's policy.
- **Source**: `docs/source/changelog.rst` 465-471.
- **Confidence**: medium; it is a judgement

- The policy protects the configuration values, the builders and the `deps.typ` contract. No exported name changes.
- The visible changes are corrections, except the `fdp` positions, which Graphviz never promised to keep.
- **Why it matters here**: this milestone needs no release of its own. The changelog entry goes under `[Unreleased]`, heading `### Changed`; the prototype has the text.

## Finding: Which places name a version

- **Claim**: Only two files must carry the current versions. Six test files repeat some of them without need.
- **Source**: `git grep`; suite runs with other pins.
- **Confidence**: high

| Place | Action |
|---|---|
| `typsphinx/typst_deps.py` 93-97 | update; Renovate does this from now on |
| `docs/source/user_guide/templates.rst` 155-170 | same |
| `test_preview_version_sync.py`, `test_preview_smoke_gate.py`, `test_template_mitex.py`, `test_template_codly.py`, `test_diagraph_escaping_render_gate.py`, `test_graphviz_render_gate.py` | derive from `DEFAULT_PACKAGES` |
| Comments in the `diagraph_escaping_render_gate` fixture | drop the number |
| Fixtures `typst_dependencies_override` and `template_dependency_drift`, with `test_typst_dependencies_gate.py` and `test_template_dependency_drift_gate.py` | keep the old pins on purpose; only the comments that call 1.3.1 "the default" change |
| `49-SHAPES-RED-EVIDENCE.md`, CHANGELOG history, the codly 2.0.0 migration note | keep, history |
| Comments such as "in gentle-clues 1.3.1's source" in tests and `translator.py` 7886 | keep; they say which version was read |

The gates stay meaningful with derived versions:

- `test_default_packages_are_the_five_in_order` still lists the five names in order and checks the form of each spec.
- `test_built_deps_typ_equals_module_definitions` still has the five import lines written out, with `X` for the version.
- `test_templates_lists_the_default_versions` still compares the docs table with the module.
- The render gates still catch a bad version: with codly-languages 0.1.9 five tests in `test_codly2_render_gate.py` fail.

`test_unreleased_holds_only_planned_items` becomes a test that the three planned items are still there.

- **Why it matters here**: a pull request that changes only the two files is green. That was run.

## Finding: The Renovate config is small and proven locally

- **Claim**: `.github/renovate.json` in the prototype updates the five packages in both files and touches nothing else.
- **Source**: Renovate 45.55.1 run locally; its own `doAutoReplace` and `generateBranchConfig` functions applied to a clone.
- **Confidence**: high for extraction, versions and edits; medium for the hosted app

| Point | Setting or behaviour |
|---|---|
| Managers | `"enabledManagers": ["custom.regex"]`; two regex managers, one per file |
| Lookup | datasource `typst`, package name `preview/<name>` |
| Result with old pins | mitex 0.2.8, gentle-clues 1.3.3, diagraph 0.3.8, each in both files; no update for the codly packages |
| Edited lines | exactly six |
| Branches | one per package, for example `renovate/mitex-0.x` |
| Title | `chore(deps): update typst package mitex to 0.2.8`, the style of the Dependabot pull requests |
| Python and Actions | not extracted |
| Security alerts | turned off, so no Python update can come from there. There are none open now |

Design choices:

- **No `config:recommended`.** Without `enabledManagers` it extracted 69 action and 27 Python dependencies from this repository. It also turns on the dashboard issue. Nothing in it is needed.
- **No dashboard issue.** It is off by default. If the config breaks, Renovate opens an issue by itself.
- **One pull request per package.** A failing package does not hold back the others. The pins are on neighbouring lines, so the others must be rebased after a merge; Renovate does that itself, also because `main` requires up-to-date branches.
- **No schedule, no labels, no automerge.** The five packages had nine releases in 2026.
- **Strict JSON, not JSON5**, so that a test can read it with the standard library.

- **Why it matters here**: Dependabot needs no change. It has no Typst support, and its `typst*` group covers the Python package only.

## Finding: How the app behaves once installed

- **Claim**: With the config on `main` there is no onboarding pull request.
- **Source**: `workers/repository/onboarding/branch/check.js` (a config file in the default branch counts as onboarded); docs.renovatebot.com pages "Installing & Onboarding", "Security and Permissions", "Hosted apps config".
- **Confidence**: medium; read, not tried

- Install the app after the merge, and choose "Only select repositories". With "All repositories" the app stays silent and opens no pull requests.
- It asks to read Dependabot alerts, administration settings and metadata, and to write code, workflows, checks, commit statuses, issues and pull requests.
- Its branches are in this repository, so `pull_request` starts CI as usual, and all six required checks run.
- The app adds small "merge confidence" badges to the description by itself.
- A Renovate pull request has no changelog entry. The owner adds it later, at the latest when preparing a release. After somebody else commits to its branch, Renovate no longer rebases it.
- **Why it matters here**: whether the app works can only be seen after the merge, so it cannot be a success criterion of this milestone.

## Finding: A cheap test guards the config

- **Claim**: `tests/test_renovate_config_gate.py` in the prototype runs in 0.06 s without a network.
- **Source**: prototype.
- **Confidence**: high

It checks that:

- only the regex managers are enabled and nothing is extended;
- Dependabot still has exactly `uv` and `github-actions`;
- each file pattern matches exactly one file;
- both patterns, run by Python on the real files, give the five packages with their versions.

- **Why it matters here**: reformatting `DEFAULT_PACKAGES` or the table would otherwise stop the updates without a sign.

## Finding: Template packages outside the five

- **Claim**: The only one in use is `charged-ieee` 0.1.4, which is the latest version.
- **Source**: `git grep`; packages.typst.org index of today.
- **Confidence**: high

| Place | Files |
|---|---|
| Used by examples | `examples/charged-ieee/approach1/conf.py` 22, `approach2/source/_typst/_template.typ` 5 |
| Named in example texts and comments | both READMEs, `approach2/conf.py` 22, `examples/advanced/conf.py` 92 |
| Named in the docs | `changelog.rst`, `examples/advanced.rst`, `configuration.rst`, `templates.rst` |
| Used by fixtures | `deps_output_gate`, `package_only_config_gate`, `params_exclusivity_gate`, `typst_lang_gate` |

`docs/source/_typst` imports no template package.

- **Why it matters here**: recommended to leave it out. It is spread over more than 20 files, several tests spell it out, and a new version can need changes to the example. Its last release was in August 2025.

## Finding: Root cause of the Windows failure

- **Claim**: Typst does not lock the package cache. On Windows, moving a finished download over an existing directory can fail with an error that Typst does not expect.
- **Source**: typst-kit 0.15.1 `packages.rs`, `obtain` and `store`; Rust `library/std/src/sys/fs/windows.rs` `rename`; log of run 52065959281, attempt 1.
- **Confidence**: high for "Access is denied"; low for the exact trigger of the unpack error

What a build does when a package is missing:

1. It downloads the archive and unpacks it into its own directory `.tmp-<version>-<random>`.
2. It renames that directory to `<version>`.
3. If the target exists and is not empty, it accepts that, but only for the error `DirectoryNotEmpty`.

- On Linux the rename onto a filled directory always gives `DirectoryNotEmpty`. Concurrent downloads are only wasteful.
- On Windows, Rust first gets "access denied" and then tries a second call. It reports `DirectoryNotEmpty` only if that call says so. If a file in either directory is open, for example because the winning process reads it or a virus scanner checks it, "Access is denied" remains, and the build stops.
- The unpack error comes from step 1, inside a directory with a random name. Typst hides the reason. A virus scanner is a plausible cause; a clash of the random names is possible but very unlikely.
- Both errors hit the first builds of two workers. The four failed tests are these two builds, each counted twice.
- The main branch of Typst still has the same code.

- **Why it matters here**: the second error can in principle hit a single download too. A fix should therefore also try again.

## Finding: The race was reproduced with imitated Windows behaviour

- **Claim**: On plain Linux it does not occur. With a rename that refuses existing directories, HEAD fails and the prototype passes.
- **Source**: `/tmp/m011-inspect/race.py` and `shim.c` (an `LD_PRELOAD` library).
- **Confidence**: high for the mechanism; the real Windows timing is not proven

| Case, always with an empty cache | Result |
|---|---|
| 60 rounds of 8 builds at once, plain Linux | 480 of 480 pass |
| 25 rounds of 8 builds at once, imitated Windows | 175 of 200 fail with "failed to move downloaded package directory" |
| Four of the affected test files, 4 workers, imitated, HEAD | builds fail |
| Same, prototype | 1161 passed |

- **Why it matters here**: the imitation is stricter than Windows, which only fails sometimes.

## Finding: The fix is a fetch before the workers start

- **Claim**: A hook in `tests/conftest.py` that imports every package once, one after another, removes concurrent downloads from the suite.
- **Source**: prototype; list of cached packages with change times before and after a full run.
- **Confidence**: high

- `pytest_sessionstart` runs in the main process before pytest-xdist starts its workers.
- After the fetch, a full run stored **no** further package: the 13 directories and their change times were identical.
- The list of packages is not kept by hand. The hook reads the specs from `typst_deps.py`, the `.typ` and `conf.py` files of the fixtures, and `examples/`. All eleven exist, compile, and stay cached.
- Imported packages (`linguify`, `elembic`) come along by themselves.
- A download error is tried three times. Without a network the hook warns once, after about 3 s, and the tests run.
- Cost: about 1.8 s with an empty cache including a small test, 0.2 to 0.8 s with a full one. `--collect-only` skips it.

Packages the suite stores with an empty cache:

| Source | Packages |
|---|---|
| Default | codly 2.0.0, codly-languages 0.1.10, mitex, gentle-clues, diagraph |
| Imported by them | elembic 1.1.1, linguify 0.5.0 |
| Fixtures and examples | charged-ieee 0.1.4, gentle-clues 1.3.0; after part A also mitex 0.2.7 and diagraph 0.3.7 |
| Fetched by the hook but not needed | codly 1.3.0, example 0.1.0 |

`cetz` and `tidy` are not used.

| Alternative | Why not |
|---|---|
| Command in `tox.ini` or a workflow step | misses `release.yml`, which calls pytest directly, or local runs; must be repeated |
| Lock between processes | the download is inside Typst; every build would need the lock |
| `actions/cache` | needs a key, is empty after each change, does not help locally |
| Only trying failed tests again | hides real failures |

Where it applies:

| Place | Covered |
|---|---|
| `ci.yml` tests and coverage, `macos.yml`, `drift.yml`, `release.yml`, local runs | yes, all run this suite |
| Six test files that start several Sphinx processes themselves | yes, also in a serial run |
| Integration jobs | not needed: they use `-b typst`, which downloads nothing |
| `docs-pdf` | not needed: one process |

`TYPST_PACKAGE_CACHE_PATH` has no effect, because typst-py does not read it. On Linux `XDG_CACHE_HOME` moves the cache.

- **Why it matters here**: M009 judged the race by counting. Here the proof does not depend on luck: if no package is stored after the hook, there is nothing left to race.

## Finding: How to prove it on Windows

- **Claim**: Two jobs on `windows-latest`, started by hand on a scratch branch, are enough.
- **Source**: inference from the findings above.
- **Confidence**: medium

1. **Show the defect.** Delete `%LOCALAPPDATA%\typst\packages`, start 8 processes at once that import codly and mitex (`race.py` without the library, with the path adapted), and repeat this 50 times in each of 10 jobs. Expect some "Access is denied". M009 saw none in 240 starts, so use thousands.
2. **Show the fix.** Delete the cache, run one small test, and list the package directories with their times. Run both shards and list again. The lists must be equal.
3. Repeat step 2 with a deleted cache about 20 times with the test file `test_terms_acks_samp_render_gate.py` and `-n 4`.

- **Why it matters here**: step 2 is the real proof. Step 1 only confirms the cause.

## Finding: Users can meet the same defect

- **Claim**: Two PDF builds started at once on Windows with an empty cache can fail in the same way.
- **Source**: same code in typst-kit; `pdf.py` 140 calls `typst.compile` without a retry.
- **Confidence**: medium; not observed

- A second start works, because the package is then cached.
- **Why it matters here**: note only. It is a defect of Typst and could be reported there.

## Finding: Size and order

- **Claim**: Two tasks in one wave are possible; one task is simpler.
- **Source**: prototype: 23 files, of which 17 in `tests/`.
- **Confidence**: high

| Part | Files |
|---|---|
| A and B | `typst_deps.py`, `templates.rst`, `diagrams.rst`, `CHANGELOG.md`, `.github/renovate.json`, new gate, derived tests, fixture comments |
| C | `tests/conftest.py`, new gate `test_typst_package_fetch_gate.py` |
| Both | `CLAUDE.md` |

Risks:

- The hook runs for every local pytest call and adds up to 0.8 s.
- A new fixture that names a package that does not exist would cost a download of the 2.6 MB package index on each run. Such names in test `.py` files are not read.
- A package that a test names only in its own `.py` file is not fetched early. Today there is none that several processes use at once.
- The hosted Renovate app can change its defaults.

- **Why it matters here**: A and B belong together, because B makes the tests independent of the versions that A changes.

## Apparent intent

- Inference: the owner wants routine updates to arrive as pull requests that only need a look — based on the choice of Renovate next to the existing Dependabot setup.

## Open questions for define

- One pull request per package, or one for all? Recommended: one per package.
- Should Renovate also update `charged-ieee`? Recommended: no, for the reasons above.
- Is it fine that Renovate pull requests have no changelog entry until the next release is prepared? Recommended: yes.

## Blocked areas

- Windows and macOS: not available here.
- The hosted Renovate app: can only be tried after installation.
- A full run against a local Git server: the container tool has no image policy on this machine, and none was added. The edits were shown with Renovate's own functions instead.
