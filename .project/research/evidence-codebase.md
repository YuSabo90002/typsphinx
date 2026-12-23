# Evidence — codebase

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-19 (Audited HEAD e253c439fe1cb9b95e94daa940dc83ea809a4dac, sidecar `verify/inspect-codebase`)
Checks run (all in the sidecar, after `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev`; venv = uv-managed CPython 3.14, uv 0.13.13):
- `LC_ALL=C uv run pytest -q -p no:cacheprovider` → 1949 passed, 28 skipped, 27 warnings in 194s, exit 0 (1977 collected)
- `LC_ALL=C uv run pytest -q -rs` → skip reasons: 27 "docs extras absent (myst-parser / sphinx-autodoc-typehints / furo)" across test_bibliography_docs_gate.py (4), test_changelog_page_gate.py (4), test_codly2_output_gate.py (10), test_graphviz_docs_gate.py (9), plus 1 env-gated test_corpus_gate.py (TYPSPHINX_CORPUS_REPORT=1)
- `uv run ruff check .` → All checks passed
- `uv run black --check .` → 420 files unchanged
- `uv run mypy typsphinx/` → no issues in 10 source files
- Static: `wc -l typsphinx/*.py`, `git log`, `git tag`, `git ls-remote --tags origin`, greps cited below
- Not run: tox, docs builds (`tox -e docs-*`), typstpdf on docs, linkcheck (network)

## Map

- **Stack**: Python ≥3.12 (classifiers 3.12/3.13/3.14), setuptools build backend; runtime deps `sphinx>=9.1,<10`, `docutils>=0.21,<0.23`, `typst>=0.15.0,<0.16` (typst-py, in-process compiler) — pyproject.toml. Version 1.0.0. Dev extra: pytest, pytest-cov, tox+tox-uv, black 26, ruff, mypy, pypdf, pillow, sphinxcontrib-bibtex (dev-only by design). Docs extra: furo, sphinx-autodoc-typehints, sphinx-intl, myst-parser. uv.lock tracked. Typst side: five `@preview` packages (codly, codly-languages, mitex, gentle-clues, diagraph) specified only in `typsphinx/typst_deps.py`.
- **Entry points**: `sphinx.builders` entry points `typst` and `typstpdf` → `typsphinx` (pyproject.toml); `typsphinx/__init__.py:setup()` registers `TypstBuilder`, `TypstPDFBuilder`, 8 `typst_*` config values and the one event hook `config-inited → removed_config.check_config_at_init`. No CLI of its own; driven by `sphinx-build -b typst|typstpdf`.
- **Architecture**: doctree → `TypstTranslator` (translator.py, 8578 lines, 111 `visit_*`) → `TypstWriter` (writer.py) writes one content `.typ` per docname with the 2-line `deps.typ` preamble and, via `render_wrapper()`, one template-wrapped wrapper per `typst_documents` entry through `TemplateEngine` (template_engine.py) and `template_registry.py`. `TypstBuilder.write()` (builder.py:1700) is overridden to use `env.get_doctree()` (keeps toctree nodes for `#include()`), runs four up-front validators so a bad config leaves zero `.typ` files, then writes serially. `finish()` writes `_typsphinx/deps.typ`, copies used template bundles to `_template/<key>/`, warns on dependency drift; `TypstPDFBuilder.finish()` compiles masters via `pdf.py` (typst-py). Total package: 14,075 lines in 10 modules; builder.py 2858, template_engine.py 832, template_registry.py 550, writer.py 508.
- **Conventions**: Black 88 / ruff (E,F,W,I,N,UP,B,A,C4,T20; N802 ignored for visitor PascalCase); builtin generics; error-class `TypstCompilationError` in pdf.py; config-shape errors raised from Builder methods before any write. Code comments are dense with planning-provenance tags (Phase NN, D-NN, SC#N, CONF-NN, MEMxxx). Tests: ~200 `tests/test_*.py` files (81,648 lines vs 14,075 package lines), dominant style is `*_gate.py` subprocess builds of `tests/fixtures/` (173 fixture dirs) via `sys.executable -m sphinx`, asserting on emitted `.typ`/PDF text; pytest `filterwarnings = error::DeprecationWarning, error::PendingDeprecationWarning`. Commit style: GSD Path subjects (`plan:`, `build:`, `T00N: <imperative sentence>`, `ship: M0NN — <slug>`), Dependabot `chore(deps):`, PR merges into main.
- **Maturity**: Full suite green locally (1949/1977 pass, 0 fail); lint/format/type clean. Released 1.0.0 (CHANGELOG 2026-12-12; tag v1.0.0 local and on origin). Classifier "Production/Stable". CI: ubuntu+windows × 3.12–3.14 plus one non-blocking macOS 3.14 lane, lint, type, cov (Codecov), build with wheel-content check; docs.yml builds HTML+PDF; drift.yml weekly; links.yml; release.yml to PyPI. No obvious scaffolding; one TODO marker only in a docstring reference (translator.py:6723).
- **Recent activity**: 14 GSD Path milestones M001–M014 between ~2026-10-03 and 2026-12-19 (tags `milestone/001..013`, M014 merged as PR #227): 0.9.8 release, externalized `deps.typ`, Windows test portability, codly 2 upgrade, py3.14 housekeeping, 0.10.0 release, README simplification, unhandled-node rendering (M009/M010), config-naming cleanup + 1.0.0 (M012/M013), macOS CI lane reduction (M014). Last package-code commits 2026-12-12 (translator node coverage, config rename/removal). HEAD commit eb9fb050/e253c439 (2026-12-19) deleted the previous `.project/` records (192 files, −14,001 lines). Since 2026-10-01 product changes concentrate in tests/, docs/source/user_guide/, examples/, translator.py, builder.py, typst_deps.py.

## Finding: 27 docs-dependent tests never run in any CI lane

- **Claim**: Tests that build the real `docs/source` tree skip unless the `docs` extra is installed; every pytest-running tox env (`py3xx`, `cov`) uses `extras = dev` only, CI's test job syncs `--extra dev`, and docs.yml (which installs `--extra docs`) runs only `sphinx-build`, not pytest. So test_codly2_output_gate.py (10), test_graphviz_docs_gate.py (9), test_bibliography_docs_gate.py (4) and test_changelog_page_gate.py (4) are skipped in CI.
- **Source**: `pytest -rs` skip reasons in sidecar; tox.ini:41,63 (`extras = dev`), tox.ini:67-90 (docs envs run sphinx-build only); .github/workflows/ci.yml:50; .github/workflows/docs.yml:28-36
- **Confidence**: high
- **Why it matters here**: "all green" in CI does not cover the docs-build gates; a planner relying on those gates as regression protection must run them locally with `--extra dev --extra docs` or add a lane.

## Finding: The write phase is serial despite `parallel_write_safe: True`

- **Claim**: `setup()` declares `parallel_write_safe: True` and `TypstBuilder.allow_parallel = True`, but `TypstBuilder.write()` is overridden with a plain sorted loop calling `write_doc()` and never Sphinx's parallel writer; per-build state (`_used_template_keys`, `_master_include_edges`, registry) is held on the builder instance and relies on that serial loop.
- **Source**: typsphinx/__init__.py:77-80; typsphinx/builder.py:702, 1700-1800, 2180
- **Confidence**: high (static reading)
- **Why it matters here**: Any work that touches write ordering or performance (e.g. `-j`) cannot assume parallel writes happen; switching to Sphinx's parallel write path would break the builder-side accumulators.

## Finding: translator.py is the single 8.6k-line hotspot

- **Claim**: translator.py holds 8578 of 14,075 package lines and 111 `visit_*` methods, including a compile-safe `unknown_visit`/`unknown_departure` fallback that always renders children and warns (suppressible) for unhandled nodes.
- **Source**: `wc -l typsphinx/*.py`; `grep -c "def visit_"`; translator.py:6328-6400
- **Confidence**: high
- **Why it matters here**: Node-support work lands almost entirely in one file; parallel tasks touching translator.py will collide under the plan's file-scope rule.

## Finding: Type checking is clean only because seven mypy error codes are disabled for the package

- **Claim**: `[[tool.mypy.overrides]] module = "typsphinx.*"` disables `var-annotated, arg-type, override, misc, union-attr, attr-defined, list-item`, and global config sets `disallow_untyped_defs = false`, `check_untyped_defs = false`.
- **Source**: pyproject.toml `[tool.mypy]` and override block; `uv run mypy typsphinx/` → no issues
- **Confidence**: high
- **Why it matters here**: "mypy passes" is a weak guarantee; type-related acceptance criteria should not lean on it.

## Finding: 27 PytestWarnings from `@staticmethod` above `@pytest.fixture`

- **Claim**: The green run emits 27 warnings, all "fixture '<name>' is wrapped by @staticmethod above @pytest.fixture" (22 for `build`, others `baseline_text`, `emitted_master_text`, `custom_template_lang_build_dir`, `de_default_build_dir`, …), e.g. tests/test_user_template_relative_asset_gate.py:91.
- **Source**: /tmp/inspect_cb_pytest.log summary (pytest run above)
- **Confidence**: high
- **Why it matters here**: Not failing now (filterwarnings only escalates Deprecation/PendingDeprecation), but a future pytest may promote this; a planner bumping pytest should expect it.

## Finding: Repository carries vendored agent tooling and pipeline runtime files

- **Claim**: 223 tracked files under `.agents/skills/` (third-party skills recorded in skills-lock.json), plus tracked `.gsd-path/runtime.json`, `.gsd-path/status_runtime.py`, AGENTS.md, WORKFLOW.md, flake.nix; black/ruff exclude `.agents`, `.gsd`, `.gsd-path`, `.claude`. Of 1091 tracked files, a large share is non-product.
- **Source**: `git ls-files .agents | wc -l` → 223; `git ls-files .gsd-path AGENTS.md WORKFLOW.md flake.nix`; pyproject.toml `[tool.black] exclude`, `[tool.ruff] extend-exclude`
- **Confidence**: high
- **Why it matters here**: Repo-wide greps/doc audits and "anywhere in the repo" criteria will hit these trees; scope them out explicitly.

## Finding: Local clone lacks the v0.10.0 tag that exists on origin

- **Claim**: `git tag` lists v0.9.8 then v1.0.0 (no v0.10.0) although CHANGELOG has `[0.10.0] - 2026-11-03` with a releases/tag/v0.10.0 link and `git ls-remote --tags origin` shows `refs/tags/v0.10.0`.
- **Source**: `git tag`; CHANGELOG.md:65,1699; `git ls-remote --tags origin`
- **Confidence**: high
- **Why it matters here**: Release/tag-based checks run against local tags will misreport 0.10.0 as missing; fetch tags first.

## Finding: Incremental builds only copy bundles for wrappers rewritten in that build

- **Claim**: `_used_template_keys` is filled only inside the wrapper-writing loop for docnames written in the current `write()` (build ∪ updated), and `_copy_used_template_bundles()` returns early when the set is empty; on an incremental rebuild where no master doc changes, template bundle directories are not recopied (prior copies remain in outdir).
- **Source**: typsphinx/builder.py:1722-1728, 2180, 2406
- **Confidence**: medium (static reading; not exercised)
- **Why it matters here**: Edits to a template bundle alone (not to .rst) may not reach output without `-E`/clean build; relevant if template-iteration UX is in scope.

## Apparent intent

- The project has completed its 1.0.0 stabilization arc (config renames/removals, deprecation removals, SemVer adoption) and now sits in maintenance/hardening: node-coverage completion, CI portability, dependency drift — based on CHANGELOG 1.0.0 entry, M009–M014 subjects, `## [Unreleased] Planned: Index generation, Pre-commit hooks, Additional Typst Universe template integration` (inference).
- The next feature direction is likely one of those three Unreleased "Planned" items; `typst_package` removal is pre-announced for 2.0.0 — based on CHANGELOG.md:8-20 (inference).
- Process-wise, the maintainer runs everything through gated GSD Path milestones with PR integration — based on commit subjects and milestone/* tags.

## Open questions for define

- What is this milestone's goal — one of the CHANGELOG "Planned" items (index generation, pre-commit hooks, more Typst Universe template integration), more node coverage, or something else?
- Should CI gain a lane that runs pytest with both `dev` and `docs` extras so the 27 docs-gated tests are exercised, or is local-only coverage of them accepted?
- Is the record removal at HEAD (eb9fb050) and pipeline pause after M014 now lifted for normal milestone work with PR integration, or should integration mode change?
- Are the `@staticmethod`-above-fixture warnings and the disabled mypy codes in scope for cleanup, or accepted?

## Blocked areas

- tox envs, docs HTML/PDF builds and linkcheck were not run (time/network); docs-build health is unverified here.
- `uv` on PATH in this agent session is `/etc/profiles/per-user/yuta/bin/uv`, not the `typsphinx-fhs-run` shim (`grep -q typsphinx-fhs-run "$(command -v uv)"` failed); the sidecar's uv-managed CPython 3.14 venv nevertheless ran the full suite. Results may differ from the main checkout's interpreter.
- Remote CI state (latest run results on main) not queried.
