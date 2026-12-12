# Evidence — codebase

<!-- Written by the codebase mapper during /gsd-path-inspect. Read by define
     (brownfield mode), researchers (fifth standard dimension), the planner
     (conventions are binding), and reviewers. -->

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-12 (audited HEAD b931093225d074b5a0a1d687435120f1561b3f73, verify sidecar at that revision)
Checks run: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs` → ok; `LC_ALL=C uv run pytest -q -p no:cacheprovider -o addopts=""` → 1963 passed, 1 skipped, 27 warnings in 266s (uv-managed CPython 3.14.4); `uv run black --check .` → 418 files unchanged; `uv run ruff check .` → All checks passed; `uv run mypy typsphinx/` → no issues in 10 source files; `uv build -o <scratch>` → sdist + wheel `typsphinx-0.10.0` built (sdist holds only LICENSE, PKG-INFO, README.md, pyproject.toml, setup.cfg, tests/, typsphinx/, egg-info — no `.agents/`); `uv run python scripts/extract_changelog_section.py 1.0.0` → exit 1 "No '## [1.0.0]' section found"; `... Unreleased` → exit 0, prints the Unreleased body; `gh issue list --state open` → 1 open (#194); `gh pr list --state open` → none; `gh release list` → latest v0.10.0 (2026-11-03).

## Map

- **Stack**: Python >=3.12 (CI 3.12/3.13/3.14 × ubuntu/windows/macos); runtime deps `sphinx>=9.1,<10`, `docutils>=0.21,<0.23`, `typst>=0.15.0,<0.16` (`pyproject.toml:28-32`). setuptools build backend, packages `typsphinx*` plus `templates/**/*` package data; uv + `uv.lock` (typsphinx entry `version = "0.10.0"`, `uv.lock:1608-1609`); tox 4 + `tox-uv`. Five Typst `@preview` packages pinned only in `typsphinx/typst_deps.py`. Package version `0.10.0` (`pyproject.toml:7`); classifier already `Development Status :: 5 - Production/Stable` (`pyproject.toml:17`). `typsphinx.__version__` comes from `importlib.metadata` (`typsphinx/__init__.py:20`), not a literal.
- **Entry points**: `sphinx.builders` entry points `typst`/`typstpdf`; `typsphinx/__init__.py:setup()` registers both builders, the `typst_*` config values (now including `typst_template_package`, `typst_dependencies`, `typst_document_templates`) and the `config-inited` handler `removed_config.check_config_at_init`.
- **Architecture**: builder → writer → translator → template engine, unchanged since M011 (see archived M012 evidence). M012 touched `__init__.py`, `removed_config.py` (rename map + removed list), `template_engine.py`, `template_registry.py`, `translator.py`, `writer.py`, `builder.py`.
- **Conventions**: black/ruff 88, builtin generics, pytest `--strict-markers` with Deprecation/PendingDeprecation escalated to errors. Release prep convention (M001 0.9.8, M006 0.10.0): one task bumps `pyproject.toml` + `uv.lock` + README `**Status**: Stable (vX.Y.Z)` line, folds `[Unreleased]` into a dated `## [X.Y.Z] - YYYY-MM-DD` section with a lead paragraph naming breaking changes, updates the link block (`[Unreleased]: .../compare/vX.Y.Z...HEAD` + `[X.Y.Z]: .../releases/tag/vX.Y.Z`), adds a `tests/test_release_<ver>_docs_gate.py`, and retargets the previous release gate and other CHANGELOG-reading gates (commit `b85cc016` touched CHANGELOG.md, README.md, pyproject.toml, uv.lock, tests/test_deps_contract_docs_gate.py, tests/test_release_0_10_0_docs_gate.py (new), tests/test_release_0_9_8_docs_gate.py). Commits: GSD Path subjects (`T00N: ...`, `build: ...`, `ship: M0NN — <slug>`), integrated by PR merge.
- **Maturity**: Full suite green at HEAD (1963 passed, 1 skipped; the 27 warnings are the pre-existing pytest `@staticmethod`-above-`@pytest.fixture` PytestWarnings); lint, format, type clean; `uv build` produces a clean sdist/wheel. CI: `ci.yml` (OS × Python matrix, lint, type, cov, wheel-content check, example builds), `docs.yml`, `drift.yml`, `links.yml`, `release.yml`. No scaffolding modules; the only stale-by-its-own-text code is `pdf.compile_typst_to_pdf` (see finding). `pre-commit>=3.0` is still in the dev extra (`pyproject.toml:43`) with no tracked `.pre-commit-config.yaml`.
- **Recent activity**: Since v0.10.0 (2026-11-03): M007–M012 in `.project/archive/` — release notes, README simplify, #194 node fixes (M009/M010), colour-safe warning test (M011), config renames/removals (M012, PR #220, HEAD). 20 dependabot-style `bump` commits since 2026-11-04. Product code changes since 0.10.0 are in `translator.py` (3 commits) and one commit each in `__init__.py`, `builder.py`, `removed_config.py`, `template_engine.py`, `template_registry.py`, `writer.py`.

## Finding: Version is 0.10.0 everywhere it is literal; the bump touches three files plus tests

- **Claim**: The release version is literal in exactly `pyproject.toml:7`, `uv.lock:1609` and README.md:163 (`**Status**: Stable (v0.10.0) - Production ready`). `docs/source/conf.py:21-30` reads the version from pyproject.toml; `typsphinx/__init__.py:20` reads it from package metadata; no badge carries a literal version (badge.fury/shields read PyPI).
- **Source**: `grep -n version pyproject.toml`; `uv.lock:1608-1609`; `README.md:157-164`; `docs/source/conf.py:21-30`; `tests/test_readme_version_sync.py` (README ↔ pyproject lockstep gate)
- **Confidence**: high
- **Why it matters here**: The bump is small and gated; `test_readme_version_sync.py` fails if README and pyproject diverge, and `test_extension.py::test_version_matches_pyproject_toml` checks installed metadata, so `uv.lock`/re-sync must move with it.

## Finding: The 0.10.0 release gate hard-codes the current Unreleased shape and will fail on any 1.0.0 fold

- **Claim**: `tests/test_release_0_10_0_docs_gate.py` asserts `version = "0.10.0"` in pyproject, `Stable (v0.10.0)` in README, that `## [Unreleased]` has exactly the subsections `Changed, Removed, Fixed, Documentation, Planned for Future Releases`, two #194 `### Fixed` entries, and `[Unreleased]: .../compare/v0.10.0...HEAD`. `tests/test_release_0_9_8_docs_gate.py` and `tests/test_deps_contract_docs_gate.py` also read CHANGELOG sections; ten test files read CHANGELOG.md in total (test_bundle_layout_sweep_gate, test_changelog_extraction, test_changelog_page_gate, test_codly2_output_gate, test_deps_contract_docs_gate, test_no_stale_github_io_links, test_readme_structure_gate, test_release_0_10_0_docs_gate, test_release_0_9_8_docs_gate, test_state_guard_numref_gate).
- **Source**: `tests/test_release_0_10_0_docs_gate.py:88-130,229-233`; `grep -ln CHANGELOG tests/*.py`
- **Confidence**: high
- **Why it matters here**: The 1.0.0 release task must declare these test files in `files` (LESSONS 004: enumerate every test asserting the changed output) or its Verify will fail on gates it did not own.

## Finding: CHANGELOG [Unreleased] holds three breaking changes, the #194 fixes, a docs line, and the planning scratch list

- **Claim**: `[Unreleased]` contains `### Changed` (typst_package → typst_template_package with fallback warning), `### Removed` (typst_use_mitex, typst_package_imports, each with migration text), `### Fixed` (two #194 entries), `### Documentation` (README simplified), and `### Planned for Future Releases` (Index generation, Pre-commit hooks, Additional Typst Universe template integration). There is no lead paragraph. The link block ends with `[Unreleased]: https://github.com/YuSabo90002/typsphinx/compare/v0.10.0...HEAD` and lists every release tag newest-first starting `[0.10.0]: .../releases/tag/v0.10.0`.
- **Source**: `CHANGELOG.md:8-48,1683-1709`
- **Confidence**: high
- **Why it matters here**: The 1.0.0 section needs the release-prep fold, a breaking-change lead (prior convention), and a decision on whether "Planned for Future Releases" stays under Unreleased (0.10.0 kept it there; `scripts/extract_changelog_section.py` documents it as a scratch area). Per LESSONS 006, every user-facing change since 0.10.0 should have an entry — M007 (release notes) and M011 (CI-only) changes have none; whether they need one is a define call.

## Finding: The source and docs already name the release "v1.0.0"

- **Claim**: Runtime warnings and docs state "removed in v1.0.0" / "renamed ... in v1.0.0" before the version exists: `typsphinx/removed_config.py:24,27,73,79,87,149,154`, `docs/source/user_guide/configuration.rst:223-227,475,785,789,798-800`, `examples/advanced/README.md:279`, plus 30 `1.0.0` mentions across 5 test files (test_math_fallback, test_config_naming_cleanup_gate, test_docs_contract_claims_gate, test_inline_math_after_text_render_gate, test_removed_config_deprecation_gate).
- **Source**: `grep -rn 'v1\.0\.0'` over typsphinx/, docs/source, examples, tests
- **Confidence**: high
- **Why it matters here**: The version number is effectively locked to 1.0.0 by shipped text; choosing any other number (e.g. 0.11.0 or 1.0.0rc1) would require rewording these messages and their gates.

## Finding: The documented deprecation policy is contradicted by M012's removals and by a lingering deprecated function

- **Claim**: `docs/source/changelog.rst:422-434` promises deprecated features are "1. Announced in the release notes 2. Kept for at least one minor version 3. Removed in the next major version", and describes minor versions as "(0.x.0)". `typst_use_mitex` and `typst_package_imports` are removed outright in the same release that announces them (no 0.x release deprecated them; `CHANGELOG.md` 0.10.0 section has no deprecation entry for either). `typst_package`'s fallback warning says the old name "will be removed" with no version (`typsphinx/removed_config.py:154-156`); under the policy it would have to survive until 2.0.0. `typsphinx/pdf.py:159-163` `compile_typst_to_pdf` is marked "deprecated ... scheduled for removal in v0.7" yet still exists, is published by `docs/source/api/index.rst` (`automodule typsphinx.pdf :members: :undoc-members:`), and is called only by `tests/test_pdf_generation.py:171-256`.
- **Source**: files/lines cited; `grep -rn compile_typst_to_pdf`
- **Confidence**: high
- **Why it matters here**: A 1.0.0 stability promise inherits this policy text; the define session needs a ruling on whether to rewrite the policy for post-1.0 SemVer, when `typst_package` is removed, and whether to drop `compile_typst_to_pdf` before 1.0 (after 1.0 its removal is a major-version change).

## Finding: The API reference publishes every module member as public surface

- **Claim**: `docs/source/api/index.rst` runs `automodule` with `:members:` and `:undoc-members:` on `typsphinx.builder`, `typsphinx.pdf`, `typsphinx.writer`, `typsphinx.translator` (8700+ lines, 111+ `visit_*`) and `typsphinx.template_engine`. No document defines which Python names are the stable API versus internal; the only explicitly declared public contracts are the config values and `/_typsphinx/deps.typ` exports (CLAUDE.md, `docs/source/user_guide/templates.rst`).
- **Source**: `docs/source/api/index.rst:1-40`
- **Confidence**: high
- **Why it matters here**: "1.0.0" under SemVer makes whatever is documented the compatibility surface; without a scope statement every translator method rename after 1.0 is arguably breaking.

## Finding: No 0.10.x → 1.0.0 migration guide exists

- **Claim**: `docs/source/changelog.rst` (475 lines) includes CHANGELOG.md and then hand-written "Migrating from X to Y" guides for 0.8→0.9, 0.7→0.8, 0.7.0→0.7.1, 0.6→0.7, 0.5→0.6; none for 0.10 → 1.0. Migration text for the three M012 changes currently lives only in the CHANGELOG entries and `configuration.rst` notes.
- **Source**: `grep -n '^Migrating' docs/source/changelog.rst`
- **Confidence**: high
- **Why it matters here**: Prior breaking releases (0.9.0) added a guide; whether 1.0.0 needs one is a scope decision for define.

## Finding: release.yml validates tag ↔ pyproject and requires a CHANGELOG section; publish waits on the `pypi` environment

- **Claim**: `release.yml` triggers on `v*` tag push or `workflow_dispatch(tag)`; `validate` checks tag version == `pyproject.toml` version and that `scripts/extract_changelog_section.py <ver>` succeeds, then runs pytest, black, ruff, mypy on Python 3.12 only; `build` runs `uv build` + `twine check`; `publish-pypi` uses trusted publishing behind environment `pypi` (docs say manual approval); `create-release` uses the extracted section as the GitHub Release body. `prerelease` is set when the tag contains `a`, `b` or `rc` (so `v1.0.0` is a full release); TestPyPI only for alpha/beta/rc. For 1.0.0 today the extractor exits 1 ("No '## [1.0.0]' section").
- **Source**: `.github/workflows/release.yml`; `docs/source/changelog.rst:450-466`; extractor run above
- **Confidence**: high
- **Why it matters here**: Tag push, publish and GitHub Release are post-integration and must be Constraints, not success criteria (LESSONS 001). The in-repo observable is: extractor exits 0 for `1.0.0` and version files agree.

## Finding: Issue #194 is still open although its fixes are merged

- **Claim**: The only open issue is #194 (OPEN, created 2026-11-04, `closedAt: null`); its fixes are in `[Unreleased] ### Fixed` and have not been released (latest release v0.10.0). No open PRs.
- **Source**: `gh issue list --state open`; `gh issue view 194`; `gh pr list --state open`
- **Confidence**: high
- **Why it matters here**: 1.0.0 is the release that ships the #194 fixes; closing the issue happens after publication (a Constraint/manual step, not an SC).

## Finding: Runtime dependency upper bounds pin 0.x upstreams to a single minor

- **Claim**: `typst>=0.15.0,<0.16` and `docutils>=0.21,<0.23`, `sphinx>=9.1,<10`; README footer says `**Typst**: 0.15+` (`README.md:164`) while the pin excludes 0.16. Typst `@preview` package versions are fixed in `typsphinx/typst_deps.py`.
- **Source**: `pyproject.toml:28-32`; `README.md:164`
- **Confidence**: high
- **Why it matters here**: Under a 1.0 promise, each typst-py minor bump forces a typsphinx release; the README "0.15+" wording reads as open-ended. Possibly a define question, not necessarily a change.

## Finding: The deprecated "function-name-only" package form remains documented as deprecated

- **Claim**: `docs/source/user_guide/templates.rst:53-63` calls the plain-string / no-`params` `typst_template_function` form with `typst_template_package` "**deprecated**", but does not name a removal version.
- **Source**: `docs/source/user_guide/templates.rst:53-63`
- **Confidence**: medium (did not trace whether the code warns at runtime)
- **Why it matters here**: Another deprecation carried across the 1.0 boundary without a stated removal plan.

## Apparent intent

- Inference: the owner is converging on a 1.0.0 with M012's renames as the last pre-1.0 breaking cleanup — based on source/docs already saying "v1.0.0" and the brief.
- Inference: 1.0.0 also ships the #194 fixes (first release since 0.10.0) — based on `[Unreleased] ### Fixed`.
- Inference: the release milestone follows the M001/M006 release-prep shape (one prep task + retargeted gates, publish outside SCs) — based on `b85cc016` and LESSONS.md.

## Open questions for define

- Is the version exactly `1.0.0` (source already says so), or a `1.0.0rc1` first (release.yml would mark it prerelease and push to TestPyPI)?
- Rewrite the Deprecation Policy / Versioning text in `docs/source/changelog.rst` for post-1.0 SemVer, and state when `typst_package`'s fallback is removed (2.0.0 per the current policy)?
- Remove `compile_typst_to_pdf` (deprecated since 0.6.2, "removal in v0.7") before 1.0, or keep it?
- Define the stable Python API scope (config values + `deps.typ` only?) and narrow `docs/source/api/index.rst` accordingly, or leave it?
- Add a "Migrating from 0.10.x to 1.0.0" guide to `docs/source/changelog.rst`?
- What happens to `### Planned for Future Releases` (keep under Unreleased as 0.10.0 did, prune "Pre-commit hooks" since `pre-commit` is an unused dev dep: `pyproject.toml:43`, no tracked `.pre-commit-config.yaml`)?
- Does the 1.0.0 section need a lead paragraph naming the three breaking changes (0.10.0 convention)?

## Blocked areas

- PyPI trusted-publisher configuration and the `pypi` environment's approval rule — GitHub/PyPI settings, not inspectable from the repo.
- Main checkout interpreter/venv — not inspected by command (rule forbids project commands in the source worktree).
- `tox -e docs-pdf` / `linkcheck` not run standalone (render gates in the suite only; linkcheck needs network).
