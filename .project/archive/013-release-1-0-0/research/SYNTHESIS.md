# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Scope — version 1.0.0 (no rc), CHANGELOG fold with lead paragraph, Planned list kept under Unreleased, SemVer deprecation policy with 2.0.0 removals, `typst_package` warning names v2.0.0, `compile_typst_to_pdf` removed, stable-API scope note, 0.10→1.0 migration guide, approach2 comment fix; tag/publish/#194 closure post-merge (INTENT.md Scope; owner rulings 1-9).
- Version sites — `pyproject.toml:7`, `uv.lock:1609`, `README.md:163`; docs conf and `__version__` derive it; gates `tests/test_readme_version_sync.py`, `tests/test_extension.py::test_version_matches_pyproject_toml` (evidence-codebase.md Finding 1).
- CHANGELOG readers — ten test files (test_bundle_layout_sweep_gate, test_changelog_extraction, test_changelog_page_gate, test_codly2_output_gate, test_deps_contract_docs_gate, test_no_stale_github_io_links, test_readme_structure_gate, test_release_0_10_0_docs_gate, test_release_0_9_8_docs_gate, test_state_guard_numref_gate); `test_release_0_10_0_docs_gate.py:88-130,229-233` pins the current Unreleased shape (evidence-codebase.md Finding 2).
- `release.yml` validates tag ↔ pyproject and `scripts/extract_changelog_section.py <ver>` (evidence-codebase.md Finding 8).
- `compile_typst_to_pdf` — `typsphinx/pdf.py:155-207`, referenced by `pdf.py:114` docstring, tests `tests/test_pdf_generation.py:171-256`, comments in `tests/test_nested_master_render_gate.py:7` and `tests/fixtures/nested_master_render_gate/conf.py:11`; `typstpdf` uses `compile_typst_file_to_pdf` (plan measurement).
- `typst_package` warning text — `typsphinx/removed_config.py:153-156`; asserted by `tests/test_config_naming_cleanup_gate.py` (plan measurement).
- Policy text — `docs/source/changelog.rst:422-434`; function-name-only form — `docs/source/user_guide/templates.rst:53-63`; API reference — `docs/source/api/index.rst` (evidence-codebase.md Findings 5, 6, 11).
- Approach2 comment — `examples/charged-ieee/approach2/conf.py:21-27` vs `builder.py:2442-2450` (DOCS-AUDIT.md note).

## For the planner

- **Wave-1 blockers**: none.
- **Walking skeleton**: T001 (code: removal + warning text) and T002 (release: version, CHANGELOG, docs, gates) touch disjoint files and run in parallel.
- **Pitfalls → tasks**: T002 must own every CHANGELOG-reading test (LESSONS 004); retarget, never delete, the 0.10.0 gate; warning assertions colour-safe under `LC_ALL=C`; no literal triple-backtick in Verify.
