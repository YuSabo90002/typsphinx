# Final Review — reused full wave

Reviewed HEAD: 993136dc771ecfe978ac384dcba0c4ef15c9b231
Overall verdict: pass
Source review: .project/review/wave-1.cycle1.md
Source commit: 252ea1cd263f0ce217204f98f0689602a9f85513

## Success criteria

### SC1 — Version 1.0.0: `pyproject.toml` declares `version = "1.0.0"`, `uv.lock` records typsphinx 1.0.0 (`uv lock --check` passes), README's status line reads `Stable (v1.0.0)`, and `uv run python scripts/extract_changelog_section.py 1.0.0` exits 0 with the 1.0.0 section text.

- **Verdict**: met
- **Check**: none
- **Observed**: At HEAD: pyproject.toml:7 `version = "1.0.0"`; `uv lock --check` rc=0; README.md:163 `Stable (v1.0.0)`; extractor rc=0 printing the 1.0.0 section (lead paragraph first, no Planned list); `test_extension.py` (installed metadata = pyproject) and `test_release_1_0_0_docs_gate.py` passed in the sidecar. E1 (adjacency) held: pyproject, uv.lock, README and installed metadata all 1.0.0.
- **Reference**: .project/review/wave-1.cycle1.md — SC1
- **Finding**: none
- **Fix direction**: none

### SC2 — CHANGELOG 1.0.0 section: `CHANGELOG.md` has `## [1.0.0] - <YYYY-MM-DD>` directly below `## [Unreleased]`, opening with a lead paragraph that names the breaking changes (the `typst_template_package` rename with fallback, removal of `typst_use_mitex`, `typst_package_imports` and `compile_typst_to_pdf`) and points to the migration guide; it contains every entry that was under `[Unreleased]` at b9310932 except `### Planned for Future Releases`, plus a `### Removed` entry for `compile_typst_to_pdf`; `[Unreleased]` keeps only `### Planned for Future Releases`; the link block has `[Unreleased]: .../compare/v1.0.0...HEAD` and `[1.0.0]: .../releases/tag/v1.0.0` above `[0.10.0]`; no line of an older release section changes.

- **Verdict**: met
- **Check**: Read `## [Unreleased]` and `## [1.0.0]` against `git show b9310932:CHANGELOG.md` (ordered line-containment script); `git diff b9310932 -- CHANGELOG.md`; read the link block; `uv run python scripts/extract_changelog_section.py 1.0.0`.
- **Observed**: success state. `## [Unreleased]` holds only `### Planned for Future Releases` (Index generation / Pre-commit hooks / Additional Typst Universe template integration). `## [1.0.0] - 2026-12-12` follows, lead paragraph names the rename with fallback until 2.0.0, removal of `typst_use_mitex`, `typst_package_imports` and `typsphinx.pdf.compile_typst_to_pdf`, and the "Migrating from 0.10.x to 1.0.0" guide; then Changed / Removed (3 entries, third = `compile_typst_to_pdf`) / Fixed (both #194 entries) / Documentation (README bullet + new docs bullet); all old Unreleased lines present verbatim and in order. Link block: `[1.0.0]: .../releases/tag/v1.0.0` immediately above `[0.10.0]:`, `[Unreleased]: .../compare/v1.0.0...HEAD`. Diff from `## [0.10.0]` to EOF: only those two link lines. Extractor rc=0.
- **Reference**: .project/review/wave-1.cycle1.md — SC2; evidence: Walkthrough below; E2 (ordering: Unreleased → 1.0.0 → 0.10.0, Planned stays under Unreleased) and N1 (no entry rewritten or dropped; older sections untouched) held.
- **Finding**: none
- **Fix direction**: none
- **Surface**: CHANGELOG.md (the 1.0.0 section as rendered on GitHub)

### SC3 — Policy, migration and API scope pages: the built `changelog.html` (from `docs/source/changelog.rst`) shows a Deprecation Policy / Versioning section stating SemVer from 1.0.0 (deprecated features kept until the next major version), naming the 1.0.0 removals as the pre-1.0 exception, and stating that the `typst_package` fallback and the function-name-only package form are removed in 2.0.0; a "Migrating from 0.10.x to 1.0.0" guide covering the rename, the three removals and the #194 fixes; `docs/source/api/index.rst` (built `api/index.html`) states the stable API scope (configuration values, the `typst` / `typstpdf` builders, the `/_typsphinx/deps.typ` contract) and that Python modules are internal; `templates.rst` states the function-name-only form is removed in 2.0.0.

- **Verdict**: met
- **Check**: `LC_ALL=C uv run sphinx-build -b html -E source <fresh outdir>` in the sidecar's docs/ (exit 0, no warnings); read the text of `changelog.html`, `api/index.html`, `user_guide/templates.html`.
- **Observed**: success state. changelog.html "Deprecation Policy": "From 1.0.0, typsphinx follows Semantic Versioning for its stable API ..."; deprecated features "Kept working until the next major version, and removed only there"; "The pre-1.0 exception" names `typst_use_mitex`, `typst_package_imports`, `typsphinx.pdf.compile_typst_to_pdf`; "Scheduled for 2.0.0" lists the `typst_package` fallback and the function-name-only package form; "Versioning" says SemVer from 1.0.0. "Migrating from 0.10.x to 1.0.0" (first guide) covers Renamed `typst_package`→`typst_template_package` (removed in 2.0.0), the three removals with replacements, and Fixed (#194) with `suppress_warnings = ["typsphinx.unknown_node"]`. api/index.html note "Stable API scope" lists `typst_*` config values, `typst`/`typstpdf` builders, `/_typsphinx/deps.typ` contract, and says the Python modules are internal; no `compile_typst_to_pdf` on the page. templates.html: function-name-only form "is deprecated and will be removed in typsphinx 2.0.0". All statements agree with the code at HEAD (warning text, ImportError).
- **Reference**: .project/review/wave-1.cycle1.md — SC3; evidence: Walkthrough below on a clean HTML build of the combined HEAD; E3 (migration guide present although CHANGELOG carries migration lines) held.
- **Finding**: none
- **Fix direction**: none
- **Surface**: docs/source/changelog.rst (as built by the docs build)

### SC4 — Warning names the removal version: a project setting only `typst_package` prints exactly one warning that names both `typst_package` and `typst_template_package` and states the old name is removed in v2.0.0; the both-set warning is unchanged in count (one).

- **Verdict**: met
- **Check**: copy `tests/fixtures/config_naming_cleanup_gate/` (index.rst + conf_base.py + case tail) to a scratch dir; `LC_ALL=C uv run python -m sphinx -b typst -E -N <src> <fresh out>` for the old-only, both-set and new-only tails; count `WARNING` lines in stderr.
- **Observed**: old-only exit 0, 1 warning: "'typst_package' was renamed to 'typst_template_package' in v1.0.0. The old name still works in 1.x and will be removed in v2.0.0; rename the setting in conf.py to 'typst_template_package'." Both-set exit 0, 1 warning ("Both 'typst_package' and 'typst_template_package' are set; ..."). New-only exit 0, 0 warnings.
- **Reference**: .project/review/wave-1.cycle1.md — SC4; evidence: Walkthrough below; `test_config_naming_cleanup_gate.py` 14 passed at HEAD; E4 (counts old-only 1, both 1, new-only 0, neither 0) held.
- **Finding**: none
- **Fix direction**: none
- **Surface**: the sphinx-build warning output for a conf.py still setting typst_package

### SC5 — `compile_typst_to_pdf` removed: `grep -rn compile_typst_to_pdf typsphinx/ docs/source/` hits nothing except migration or changelog text, and `from typsphinx.pdf import compile_typst_to_pdf` raises ImportError; the remaining `pdf.py` API (`check_typst_available`, `get_typst_version`, the compile path used by `typstpdf`) is unchanged.

- **Verdict**: met
- **Check**: none
- **Observed**: At HEAD: grep over `typsphinx/ docs/source/` hits only `docs/source/changelog.rst:30` (migration guide) and `:480` (policy pre-1.0 exception); `from typsphinx.pdf import compile_typst_to_pdf` raises ImportError; `check_typst_available, get_typst_version, compile_typst_file_to_pdf, TypstCompilationError` import; `typsphinx/builder.py:24,2839` still uses `compile_typst_file_to_pdf`, whose body is unchanged in 84c39b3a (docstring only); `test_pdf_generation.py` 30 passed at HEAD. E5 (no dangling reference in code or API docs) held: built `api/index.html` has 0 occurrences.
- **Reference**: .project/review/wave-1.cycle1.md — SC5
- **Finding**: none
- **Fix direction**: none

### SC6 — Example comment: `examples/charged-ieee/approach2/conf.py`'s comment describes what the code does when both `typst_template` and `typst_template_package` are set (a warning, and `typst_template` is used).

- **Verdict**: met
- **Check**: none
- **Observed**: `examples/charged-ieee/approach2/conf.py:24-27`: "typsphinx prints one warning ("Both 'typst_template_package' and 'typst_template' are configured ...") and keeps using typst_template, ignoring the package"; matches `typsphinx/builder.py:2443-2450`. E6 dismissed.
- **Reference**: .project/review/wave-1.cycle1.md — SC6
- **Finding**: none
- **Fix direction**: none

### SC7 — No regression and gates retargeted: on the final HEAD, `LC_ALL=C uv run pytest tests/` reports 0 failed, including a 1.0.0 release docs gate that checks SC1/SC2, while `tests/test_release_0_10_0_docs_gate.py` no longer pins the current `[Unreleased]` shape or the 0.10.0 version as current (its checks of the historical 0.10.0 section stay); `black --check .`, `ruff check .`, `mypy typsphinx/` are clean and a clean docs PDF build (`rm -rf docs/_build`, `sphinx-build -b typstpdf -E source _build/pdf` in docs/) succeeds.

- **Verdict**: met
- **Check**: none
- **Observed**: Per-task isolated Verify: T001 full suite 1963 passed / 1 skipped, T002 full suite 1973 passed / 1 skipped plus clean typstpdf docs build "build succeeded" (both exit 0). The two patches have disjoint file sets (identity proof above). Combined-HEAD interaction run in the sidecar (`LC_ALL=C`): release 1.0.0 / 0.10.0 / 0.9.8 gates, changelog extraction/page gates, readme version sync, extension, config naming cleanup, pdf generation, nested master render: 99 passed; every other test file that mentions the changed strings or reads CHANGELOG/docs (preview_smoke, config_template_mapping, deps_contract_docs, preview_version_sync, template_codly, typst_dependencies, bundle_layout_sweep, codly2_output, no_stale_github_io_links, readme_structure, state_guard_numref, docs_contract_claims): 107 passed. `black --check .` 419 unchanged, `ruff check .` clean, `mypy typsphinx/` no issues at HEAD. E7 and N2 held: 0.10.0 gate keeps its historical section/date/lead/entries/link/order/extractor checks and drops only the current-version and current-Unreleased pins, now owned by the 1.0.0 gate. The whole-suite and typstpdf runs on the exact combined HEAD are PLAN.md's project Verify, which runs once at ship.
- **Reference**: .project/review/wave-1.cycle1.md — SC7
- **Finding**: none
- **Fix direction**: none
