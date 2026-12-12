# Archive — 013-release-1-0-0

Milestone: release-1-0-0
Shipped: 2026-12-12
Final verdict: all criteria met; project verify passed
Waves: 1  Tasks: 2 done / 2 total  Review cycles used: 1
Carried forward: none

## Success criteria at ship

| Criterion | Verdict | Evidence |
|-----------|---------|----------|
| Version 1.0.0: `pyproject.toml` declares `version = "1.0.0"`, `uv.lock` records typsphinx 1.0.0 (`uv lock --check` passes), README's status line reads `Stable (v1.0.0)`, and `uv run python scripts/extract_changelog_section.py 1.0.0` exits 0 with the 1.0.0 section text. | met | .project/review/wave-1.cycle1.md — SC1 |
| CHANGELOG 1.0.0 section: `CHANGELOG.md` has `## [1.0.0] - <YYYY-MM-DD>` directly below `## [Unreleased]`, opening with a lead paragraph that names the breaking changes (the `typst_template_package` rename with fallback, removal of `typst_use_mitex`, `typst_package_imports` and `compile_typst_to_pdf`) and points to the migration guide; it contains every entry that was under `[Unreleased]` at b9310932 except `### Planned for Future Releases`, plus a `### Removed` entry for `compile_typst_to_pdf`; `[Unreleased]` keeps only `### Planned for Future Releases`; the link block has `[Unreleased]: .../compare/v1.0.0...HEAD` and `[1.0.0]: .../releases/tag/v1.0.0` above `[0.10.0]`; no line of an older release section changes. | met | .project/review/wave-1.cycle1.md — SC2; evidence: Walkthrough below; E2 (ordering: Unreleased → 1.0.0 → 0.10.0, Planned stays under Unreleased) and N1 (no entry rewritten or dropped; older sections untouched) held. |
| Policy, migration and API scope pages: the built `changelog.html` (from `docs/source/changelog.rst`) shows a Deprecation Policy / Versioning section stating SemVer from 1.0.0 (deprecated features kept until the next major version), naming the 1.0.0 removals as the pre-1.0 exception, and stating that the `typst_package` fallback and the function-name-only package form are removed in 2.0.0; a "Migrating from 0.10.x to 1.0.0" guide covering the rename, the three removals and the #194 fixes; `docs/source/api/index.rst` (built `api/index.html`) states the stable API scope (configuration values, the `typst` / `typstpdf` builders, the `/_typsphinx/deps.typ` contract) and that Python modules are internal; `templates.rst` states the function-name-only form is removed in 2.0.0. | met | .project/review/wave-1.cycle1.md — SC3; evidence: Walkthrough below on a clean HTML build of the combined HEAD; E3 (migration guide present although CHANGELOG carries migration lines) held. |
| Warning names the removal version: a project setting only `typst_package` prints exactly one warning that names both `typst_package` and `typst_template_package` and states the old name is removed in v2.0.0; the both-set warning is unchanged in count (one). | met | .project/review/wave-1.cycle1.md — SC4; evidence: Walkthrough below; `test_config_naming_cleanup_gate.py` 14 passed at HEAD; E4 (counts old-only 1, both 1, new-only 0, neither 0) held. |
| `compile_typst_to_pdf` removed: `grep -rn compile_typst_to_pdf typsphinx/ docs/source/` hits nothing except migration or changelog text, and `from typsphinx.pdf import compile_typst_to_pdf` raises ImportError; the remaining `pdf.py` API (`check_typst_available`, `get_typst_version`, the compile path used by `typstpdf`) is unchanged. | met | .project/review/wave-1.cycle1.md — SC5 |
| Example comment: `examples/charged-ieee/approach2/conf.py`'s comment describes what the code does when both `typst_template` and `typst_template_package` are set (a warning, and `typst_template` is used). | met | .project/review/wave-1.cycle1.md — SC6 |
| No regression and gates retargeted: on the final HEAD, `LC_ALL=C uv run pytest tests/` reports 0 failed, including a 1.0.0 release docs gate that checks SC1/SC2, while `tests/test_release_0_10_0_docs_gate.py` no longer pins the current `[Unreleased]` shape or the 0.10.0 version as current (its checks of the historical 0.10.0 section stay); `black --check .`, `ruff check .`, `mypy typsphinx/` are clean and a clean docs PDF build (`rm -rf docs/_build`, `sphinx-build -b typstpdf -E source _build/pdf` in docs/) succeeds. | met | .project/review/wave-1.cycle1.md — SC7 |

## Contents

- build/evidence.json
- build/verify-ledger.jsonl
- intent/INTENT.md
- plan/PLAN.md
- research/DOCS-AUDIT.md
- research/SYNTHESIS.md
- research/evidence-codebase.md
- review/FINAL.md
- review/final-gap-1.md
- review/wave-1.cycle1.md
- tasks/T001-remove-compile-typst-to-pdf.md
- tasks/T002-release-1-0-0-docs.md

## Notes

- none
