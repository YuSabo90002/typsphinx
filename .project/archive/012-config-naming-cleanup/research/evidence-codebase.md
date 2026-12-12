# Evidence — codebase

<!-- Written by the codebase mapper during /gsd-path-inspect. Read by define
     (brownfield mode), researchers (fifth standard dimension), the planner
     (conventions are binding), and reviewers. -->

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-12 (Audited HEAD db1109fe9e70d4354c57b46e277ec7ecd95d695e, verify sidecar at that revision)
Checks run: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs` → ok (uv-managed CPython 3.14.4); `LC_ALL=C uv run pytest -q -p no:cacheprovider -o addopts=""` → 1955 passed, 1 skipped, 27 warnings in 266s; `uv run black --check .` → 416 files unchanged; `uv run ruff check .` → All checks passed; `uv run mypy typsphinx/` → no issues in 10 source files; `uv run python -m sphinx -q -E -j {1,4} -b typst docs/source <tmp>` → both succeed, `diff -r` of the two outdirs empty (19 .typ files, `_template/typst/custom_template.typ` present in both); `gh issue list --state open` → 1 open (#194); `gh release list` → latest v0.10.0 (2026-11-03).

## Map

- **Stack**: Python >=3.12 (CI matrix 3.12/3.13/3.14 × ubuntu/windows/macos); runtime deps `sphinx>=9.1,<10`, `docutils>=0.21,<0.23`, `typst>=0.15.0,<0.16` (typst-py; locked sphinx 9.1.1, docutils 0.22.4, typst 0.15.2). setuptools build; uv + uv.lock; tox 4 with `tox-uv` (`uv-venv-lock-runner`); dev extra includes pytest 9 (locked 9.2.0), black 26, ruff, mypy, pypdf, pillow, sphinxcontrib-bibtex; docs extra furo, myst-parser, sphinx-intl, sphinx-autodoc-typehints. Typst `@preview` packages pinned only in `typsphinx/typst_deps.py:93-97` (codly 2.0.0, codly-languages 0.1.10, mitex 0.2.7, gentle-clues 1.3.1, diagraph 0.3.7). Package version 0.10.0 (`pyproject.toml`).
- **Entry points**: `sphinx.builders` entry points `typst` and `typstpdf` → `typsphinx` (`pyproject.toml`); `typsphinx/__init__.py:setup()` registers `TypstBuilder`/`TypstPDFBuilder`, 10 `typst_*` config values, and one `config-inited` handler (`removed_config.check_config_at_init`); returns parallel_read_safe/parallel_write_safe True.
- **Architecture**: Builder → writer → translator → template engine. `builder.py` (2858 lines; `TypstBuilder` `allow_parallel = True`, `write_doc` at :2192 delegates to `_write_typst_files`, `finish` at :2532 writes `_typsphinx/deps.typ`, copies used template bundles to `_template/<key>/`, warns on dependency drift; `TypstPDFBuilder.finish` :2721 compiles masters via `pdf.py`). `writer.py` (509) writes content files with the deps preamble and renders wrapper files through `template_engine.py` (837). `translator.py` (8704 lines, 111 `visit_*` methods) holds all node → Typst conversion; `unknown_visit` at :6328 warns with `type="typsphinx", subtype="unknown_node"` and keeps children. Leaf helpers: `typst_deps.py`, `pathfmt.py`, `template_registry.py`, `removed_config.py`.
- **Conventions**: black/ruff line 88, ruff rule set E/F/W/I/N/UP/B/A/C4/T20 with N802 ignored; builtin generics; pytest `--strict-markers` and `filterwarnings = error::DeprecationWarning, error::PendingDeprecationWarning`. Tests are mostly subprocess "gate" files (`tests/test_*_gate.py` building fixtures under `tests/fixtures/` via `sys.executable -m sphinx`); 196 test files, 172 fixture dirs, one `tests/roots/test-basic`. Commits: GSD Path subjects (`plan:`, `build:`, `T00N: <imperative>`, `ship: M0NN — <slug>`) landing via PR merges from `gsd-path/M0NN`; dependabot PRs `chore(deps): bump ...`. CHANGELOG in Keep a Changelog form with an `[Unreleased]` section maintained per user-facing change.
- **Maturity**: Full suite green at HEAD (1955 passed, 1 skipped); lint, format, type clean; parallel (-j 4) typst build of the project's docs byte-identical to serial. CI: `ci.yml` (test matrix with `FORCE_COLOR=1`, lint, type, cov→Codecov, wheel-content build check, example integration builds), `docs.yml`, `drift.yml` (weekly `uv lock --upgrade` + `tox -e cov,docs-pdf`), `links.yml`, `release.yml`; dependabot weekly for uv. No scaffolding/unreachable modules found; no TODO/FIXME markers in `typsphinx/` except a historical reference at `translator.py:6849`.
- **Recent activity**: 300-commit window: 95 commits Sep, 34 Oct, 147 Nov, 24 Dec 2026. GSD Path milestones M001–M011 archived in `.project/archive/` (release 0.9.8, externalize deps, Windows test portability, codly 2, Py3.14 housekeeping, release 0.10.0, release notes, README simplify, M009/M010 unhandled-node fixes for #194, M011 colour-safe unknown-node warning test + `FORCE_COLOR` in CI). Product code touched since Sep is concentrated in `translator.py`, `builder.py`, tests, CHANGELOG, uv.lock (dependabot). Tags `milestone/001`…`milestone/011`, `v0.10.0`.

## Finding: The #194 fixes are merged but unreleased and the issue is still open

- **Claim**: CHANGELOG `[Unreleased]` holds two `### Fixed` entries for #194 (option lists, classifiers, productionlist, hlist, sidebar, centered, acks, PEP 695 type params, `typsphinx.unknown_node` suppression) plus a README Documentation entry; the latest release is v0.10.0 (2026-11-03) and GitHub issue #194 is OPEN with 0 comments.
- **Source**: `CHANGELOG.md:8-28`; `gh release list`; `gh issue view 194`; commits `e651abd0`, `1d204686` (M009/M010)
- **Confidence**: high
- **Why it matters here**: PR-mode integration does not close issues; users on PyPI still hit the #194 compile failure. A release (0.10.1/0.11.0) and issue closure are the obvious pending deltas, and per LESSONS.md the release/publish steps must be Constraints, not success criteria.

## Finding: 27 pytest warnings come from `@staticmethod` placed above `@pytest.fixture`

- **Claim**: The 27 warnings in the full run are pytest 9.2's `PytestWarning: fixture '...' is wrapped by @staticmethod above @pytest.fixture`; exactly 27 such sites exist across 9 test files (test_typst_lang_gate.py 10, test_params_exclusivity_gate.py 4, test_package_only_config_gate.py 3, test_typst_elements_pass_through_gate.py 3, test_documented_params_contract_gate.py 2, test_hand_compile_root_gate.py 2, and 1 each in test_bundle_copy_exclusion_manifest_gate.py, test_two_key_selection_gate.py, test_user_template_relative_asset_gate.py).
- **Source**: pytest run output; `grep -B1 "@pytest.fixture" tests/*.py | grep -c "@staticmethod"` → 27
- **Confidence**: high
- **Why it matters here**: Not failing today (filterwarnings escalates only Deprecation/PendingDeprecation), but a future pytest that escalates or removes this pattern would break 9 gate files at once; drift.yml would surface it as a breakage issue.

## Finding: "Planned for Future Releases" items are unbuilt; one is a dead dev dependency

- **Claim**: CHANGELOG lists Index generation, Pre-commit hooks, Additional Typst Universe template integration as planned. `visit_index` raises `SkipNode` ("we don't generate indices"); `pre-commit>=3.0` is in the dev extra but no `.pre-commit-config.yaml` is tracked or has ever existed in git history.
- **Source**: `CHANGELOG.md:24-27`; `typsphinx/translator.py:7088-7094`; `pyproject.toml` dev extra; `git ls-files | grep -i pre-commit` → empty; `git log -- .pre-commit-config.yaml` → empty
- **Confidence**: high
- **Why it matters here**: Candidate milestone goals are already advertised; a planner reading the dev extra would assume pre-commit is configured.

## Finding: The local verify interpreter differs from the main checkout's

- **Claim**: The sidecar's fresh `uv sync` produced a uv-managed CPython 3.14.4 venv; the main checkout historically runs nixpkgs 3.13.x. The suite passed on 3.14.4.
- **Source**: `uv run python -V` → 3.14.4 in sidecar; auto-memory note on fresh worktree venvs
- **Confidence**: medium (main checkout's interpreter not re-measured, per the no-commands-in-source rule)
- **Why it matters here**: Test-count or behaviour comparisons between sidecar and main checkout must compare `.venv/pyvenv.cfg` first.

## Finding: Parallel write builds work despite write-time state accumulation

- **Claim**: `_used_template_keys` is mutated inside `write_doc` (`builder.py:2180`), which Sphinx may run in forked workers when `allow_parallel = True`; yet `-j 4` and `-j 1` typst builds of `docs/source` produced identical output trees including `_template/typst/`.
- **Source**: `typsphinx/builder.py:702,767,2180`; `diff -r` of the two builds → empty
- **Confidence**: medium (verified only for this single-master project; multi-master/multi-template under -j not exercised by any test I found — `tests/test_extension.py:40-61` only asserts the metadata flags)
- **Why it matters here**: A latent risk area if a milestone touches parallel builds or multi-template output; no failing evidence today.

## Apparent intent

- Inference: the project is in a maintenance/hardening phase after 0.10.0 — closing node-coverage gaps (#194) and CI portability (Windows, colour) in small single-wave milestones — based on M007–M011 slugs and sizes in `.project/archive/`.
- Inference: the next natural step is a patch/minor release shipping the Unreleased #194 fixes — based on the non-empty `[Unreleased]` section and the prior release-prep milestone pattern (M001, M006).
- Inference: longer-term feature work would come from the advertised list (index generation, more template integration) — based on CHANGELOG "Planned for Future Releases".

## Open questions for define

- What is the M012 goal: cut a release (0.10.1 vs 0.11.0 — the Unreleased content is Fixed-only plus a suppressible warning subtype) or start feature work?
- Should #194 be closed now (fix on main) or at release time?
- Keep, implement, or drop the "Planned for Future Releases" items (index generation, pre-commit hooks), and should the unused `pre-commit` dev dependency stay?
- Should the 27 `@staticmethod`-above-`@pytest.fixture` sites be fixed proactively?

## Blocked areas

- Main checkout interpreter/venv — not inspected by command (rule forbids running project commands in the source worktree).
- PDF builds (`typstpdf`, `tox -e docs-pdf`) were exercised only through the test suite's render gates, not run standalone.
- External link check (`tox -e linkcheck`) not run (network-dependent, not needed for mapping).
