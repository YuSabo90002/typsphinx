---
id: T002
title: Prepare the 1.0.0 version, CHANGELOG, policy, migration guide and release gates
wave: 1
deps: []
status: done
agent: build_T002
base: 669c1a35ff5c2f2c59cc0b4ffd732966d8bf2045
worktree: null
task_branch: null
files:
  - pyproject.toml
  - uv.lock
  - README.md
  - CHANGELOG.md
  - docs/source
  - examples/charged-ieee/approach2/conf.py
  - tests/test_release_1_0_0_docs_gate.py
  - tests/test_release_0_10_0_docs_gate.py
  - tests/test_release_0_9_8_docs_gate.py
  - tests/test_bundle_layout_sweep_gate.py
  - tests/test_changelog_extraction.py
  - tests/test_changelog_page_gate.py
  - tests/test_codly2_output_gate.py
  - tests/test_deps_contract_docs_gate.py
  - tests/test_no_stale_github_io_links.py
  - tests/test_readme_structure_gate.py
  - tests/test_state_guard_numref_gate.py
  - tests/test_readme_version_sync.py
  - tests/test_docs_contract_claims_gate.py
---

# T002 — Prepare the 1.0.0 version, CHANGELOG, policy, migration guide and release gates

## Context

typsphinx 1.0.0 release preparation (INTENT.md, owner rulings 1A, 2A, 4A-9A). Base is M012's merge b9310932. Parallel task T001 removes `typsphinx.pdf.compile_typst_to_pdf` and makes the `typst_package` fallback warning say it is removed in v2.0.0; do not edit `typsphinx/` or T001's tests, but document both changes.

- Version literal sites: `pyproject.toml:7` (`version = "0.10.0"`), `uv.lock:1609` (run `uv lock` after the bump), `README.md:163` (`**Status**: Stable (v0.10.0) - Production ready` → `v1.0.0`). Gates: `tests/test_readme_version_sync.py`, `tests/test_extension.py::test_version_matches_pyproject_toml` (reads installed metadata — re-sync after the bump).
- `CHANGELOG.md:8-48` `[Unreleased]` has `### Changed` (typst_package → typst_template_package), `### Removed` (typst_use_mitex, typst_package_imports), `### Fixed` (two #194 entries), `### Documentation` (README simplified), `### Planned for Future Releases`. Link block ends `[Unreleased]: https://github.com/YuSabo90002/typsphinx/compare/v0.10.0...HEAD` then `[0.10.0]: .../releases/tag/v0.10.0` … (`CHANGELOG.md:1683-1709`). The 0.10.0 section opens with a lead paragraph on breaking changes — follow that convention.
- `release.yml` checks tag ↔ pyproject and `scripts/extract_changelog_section.py <ver>` (currently exits 1 for 1.0.0).
- `tests/test_release_0_10_0_docs_gate.py:88-130,229-233` pins `version = "0.10.0"`, `Stable (v0.10.0)`, the exact current `[Unreleased]` subsection list, two `### Fixed` #194 entries under Unreleased, and the v0.10.0...HEAD compare link. Nine other test files read CHANGELOG.md (listed in `files`).
- `docs/source/changelog.rst:422-434` Deprecation Policy (announce → keep one minor (0.x.0) → remove next major); `docs/source/changelog.rst` holds hand-written "Migrating from X to Y" guides (latest 0.8→0.9).
- `docs/source/user_guide/templates.rst:53-63` calls the function-name-only `typst_template_function` form with `typst_template_package` "**deprecated**" without a removal version.
- `docs/source/api/index.rst` runs `automodule` with `:members: :undoc-members:` on `typsphinx.builder`, `.pdf`, `.writer`, `.translator`, `.template_engine`.
- `docs/source/user_guide/configuration.rst:797-800` describes the renamed value and its warning.
- `examples/charged-ieee/approach2/conf.py:21-27` comment claims setting `typst_template_package` too "would switch typsphinx to the package-only route"; the code warns ("Both 'typst_template_package' and 'typst_template' are ... ignored") and keeps `typst_template` (`typsphinx/builder.py:2442-2450`).

## Approach

- Bump the version in `pyproject.toml`, run `uv lock`, update README status line.
- CHANGELOG: insert `## [1.0.0] - <today, YYYY-MM-DD>` under `## [Unreleased]`; lead paragraph naming the breaking changes (rename with fallback until 2.0.0; removal of `typst_use_mitex`, `typst_package_imports`, `compile_typst_to_pdf`) and pointing to the migration guide in the docs changelog page; move the Changed / Removed / Fixed / Documentation entries verbatim into it; add a `### Removed` entry for `typsphinx.pdf.compile_typst_to_pdf` (deprecated since 0.6.2; use the `typstpdf` builder); optionally add a `### Documentation` entry for the policy, migration guide and API scope note. Leave only `### Planned for Future Releases` under `[Unreleased]`. Update links: `[Unreleased]: .../compare/v1.0.0...HEAD`, new `[1.0.0]: https://github.com/YuSabo90002/typsphinx/releases/tag/v1.0.0` above `[0.10.0]`. Change no older section line.
- `docs/source/changelog.rst`: rewrite Deprecation Policy / versioning for SemVer from 1.0.0 (MAJOR breaking, MINOR features, PATCH fixes; deprecated features announced, warned at runtime where possible, kept until the next major version); state the 1.0.0 removals were made before the stable promise; state the `typst_package` fallback and the function-name-only package form are removed in 2.0.0. Add "Migrating from 0.10.x to 1.0.0" (rename, three removals with replacements, #194 fixes, `suppress_warnings = ["typsphinx.unknown_node"]`), placed with the other guides.
- `docs/source/api/index.rst`: add a note that the stable API is the configuration values, the `typst` / `typstpdf` builders and the `/_typsphinx/deps.typ` contract (see templates.rst), and that the Python modules documented below are internal and may change in minor releases. Keep the automodule directives.
- `templates.rst:53-63`: say the function-name-only form is deprecated and removed in 2.0.0. `configuration.rst`: mention the 2.0.0 removal of the old name.
- Fix the approach2 comment to describe the real behaviour.
- Gates: add `tests/test_release_1_0_0_docs_gate.py` (version 1.0.0 in pyproject and README, `## [1.0.0] - YYYY-MM-DD` below Unreleased with the lead paragraph naming the four breaking items, Unreleased holding only Planned for Future Releases, the moved #194 Fixed entries under 1.0.0, both links, extractor exit 0 for 1.0.0). Retarget `test_release_0_10_0_docs_gate.py` to the historical `## [0.10.0]` section and its `[0.10.0]` link only (drop its "current version / current Unreleased" pins, which the 1.0.0 gate now owns) — do not delete its historical checks. Adjust other listed gates only where the fold moves text they locate; never weaken what they check.

## Interface contract

- None

## Intent coverage

- SC1
- SC2
- SC3
- SC6
- SC7

## Acceptance criteria

1. SC1: `pyproject.toml` `version = "1.0.0"`; `uv lock --check` passes; README `Stable (v1.0.0)`; `uv run python scripts/extract_changelog_section.py 1.0.0` exits 0 (E1).
2. SC2: CHANGELOG 1.0.0 section and links as in the Approach; `git diff b9310932 -- CHANGELOG.md` changes no line of a section older than 1.0.0; every entry under Unreleased at b9310932 except the Planned list appears verbatim under 1.0.0 (E2, N1).
3. SC3: built `changelog.html` has the SemVer policy with the pre-1.0 exception and 2.0.0 removals and the 0.10.x → 1.0.0 migration guide; `api/index.html` has the stable-scope note; `templates.html` names 2.0.0 for the function-name-only form (E3).
4. SC6: the approach2 comment states that setting both values warns and keeps `typst_template`.
5. SC7: the new 1.0.0 gate passes; the 0.10.0 gate still checks its historical section and link; full suite 0 failed; black/ruff clean; clean docs PDF build succeeds (E7, N2).

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs && uv lock --check && grep -n '^version = "1.0.0"' pyproject.toml && grep -n 'Stable (v1.0.0)' README.md && uv run python scripts/extract_changelog_section.py 1.0.0 && LC_ALL=C uv run pytest tests/test_release_1_0_0_docs_gate.py tests/test_release_0_10_0_docs_gate.py tests/test_changelog_extraction.py tests/test_changelog_page_gate.py -q -p no:cacheprovider && LC_ALL=C uv run pytest tests/ -q -p no:cacheprovider && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && grep -c "Migrating from 0.10" docs/source/changelog.rst && grep -c "2.0.0" docs/source/user_guide/templates.rst && rm -rf docs/_build && cd docs && LC_ALL=C uv run sphinx-build -b html -E source _build/html && LC_ALL=C uv run sphinx-build -b typstpdf -E source _build/pdf
```

Heavy: yes

## Log

- 2026-12-12 — created by plan (quick lane, orchestrator-written)
- 2026-12-12 — build_T002: version 1.0.0 (pyproject, uv.lock via `uv lock`, README); CHANGELOG [Unreleased] Changed/Removed/Fixed/Documentation moved verbatim into `## [1.0.0] - 2026-12-12` with lead paragraph, added Removed entry for compile_typst_to_pdf and a Documentation entry, links updated; changelog.rst Deprecation Policy/Versioning rewritten (SemVer from 1.0.0, pre-1.0 exception, 2.0.0 removals) and "Migrating from 0.10.x to 1.0.0" guide added; api/index.rst stable-scope note; templates.rst / configuration.rst name 2.0.0; approach2 comment fixed; new tests/test_release_1_0_0_docs_gate.py (15 tests, carries the moved #194 checks); 0.10.0 gate retargeted to historical section/link (current-version/Unreleased pins dropped). Other listed gates needed no change.
- 2026-12-12 — build_T002 Verify: pass (exit 0). uv lock --check ok; extractor 1.0.0 exit 0; focused gates 34 passed; full suite 1973 passed, 1 skipped (LC_ALL=C); black/ruff/mypy clean; grep counts 2 / 3; clean html and typstpdf docs builds succeeded, no warnings.
- 2026-12-12 — orchestrator Verify (isolate gsd-path-task/T002): pass, exit 0; output tail:
  ```
  writing output... [examples/index] done
  writing output... [index] done
  writing output... [installation] done
  writing output... [quickstart] done
  writing output... [user_guide/bibliography] done
  writing output... [user_guide/builders] done
  writing output... [user_guide/configuration] done
  writing output... [user_guide/diagrams] done
  writing output... [user_guide/index] done
  writing output... [user_guide/output_layout] done
  writing output... [user_guide/templates] done
  typst: wrote 1 wrapper file(s) -- compile these: typsphinx.typ
  Compiling 1 master document(s) to PDF...
  Generated PDF: /home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/task/T002/docs/_build/pdf/typsphinx.pdf
  build succeeded.
  Resolved 95 packages in 1ms
  Checked 94 packages in 0.60ms
  Resolved 95 packages in 0.91ms
  All done! ✨ 🍰 ✨
  419 files would be left unchanged.
  ```
