---
id: T002
title: Fix the advanced example README toctree note and extend the CHANGELOG Fixed entry
wave: 1
deps: []
status: done
agent: build_T002
base: e89e62d3f85ac15fde2c1d792f9e5e52495a9eba
worktree: null
task_branch: null
files:
  - examples/advanced/README.md
  - CHANGELOG.md
  - tests/test_release_0_9_8_docs_gate.py
  - tests/test_release_0_10_0_docs_gate.py
---

# T002 — Fix the advanced example README toctree note and extend the CHANGELOG Fixed entry

## Context

DOCS-AUDIT queue #1 (owner ruling `fix-doc`, "5: A"): examples/advanced/README.md:270-273, Troubleshooting "### toctree Not Generating #include()", says "The Typst builder preserves toctree nodes for conversion to `#include()`." The same README's lines 116-124 correctly describe the guarded code-mode `include("chapter1.typ")` the builder emits (built `index.typ` lines 40-41). M010's T001 renders hlist, sidebar, centered, acks and PEP 695 type parameters (issue #194), stops the sidebar title from becoming a numbered heading, and makes the `unknown node type` warning suppressible via `suppress_warnings = ["typsphinx.unknown_node"]`; that needs an entry in the existing CHANGELOG `## [Unreleased]` `### Fixed` section (owner ruling 13A; LESSONS 006). `tests/test_release_0_10_0_docs_gate.py` pins the `[Unreleased]` subsection set and `test_unreleased_fixed_records_issue_194`; `tests/test_release_0_9_8_docs_gate.py` holds ADVANCED_README audit checks.

## Approach

- examples/advanced/README.md: rewrite only the toctree Troubleshooting entry (heading and sentence, lines 270-273) so it describes the guarded code-mode `include(...)` consistently with lines 116-124 and no longer claims `#include()`; no other line changes (SC8).
- CHANGELOG `## [Unreleased]` `### Fixed`: add one entry (after the existing #194 entry) stating that hlist, sidebar, centered, acks and PEP 695 type parameters now render in Typst/PDF output (#194), that a sidebar title no longer becomes a numbered heading, and that the `unknown node type` warning can be silenced with `suppress_warnings = ["typsphinx.unknown_node"]`; every existing line unchanged (SC9).
- Add assertions: in `tests/test_release_0_9_8_docs_gate.py`, the advanced README no longer contains "conversion to `#include()`" and its Troubleshooting toctree entry mentions `include(`; in `tests/test_release_0_10_0_docs_gate.py`, the `### Fixed` section names `hlist`, `sidebar`, `centered`, `acks`, `PEP 695` and `typsphinx.unknown_node`. Keep the existing subsection-set assertion as is.
- Do not touch `typsphinx/` or any T001 path. No version bump (veto).

## Interface contract

- None

## Intent coverage

- SC8
- SC9

## Acceptance criteria

1. SC8: examples/advanced/README.md's Troubleshooting toctree entry describes the guarded `include(...)` and contains no "conversion to `#include()`"; `git diff c7d31fdd -- examples/advanced/README.md` changes only that entry; the release 0.9.8 docs gate asserts it.
2. SC9: CHANGELOG `## [Unreleased]` `### Fixed` gains an entry naming hlist, sidebar, centered, acks, PEP 695 type parameters, #194, the sidebar-heading fix and `typsphinx.unknown_node`; `git diff c7d31fdd -- CHANGELOG.md` shows only added lines; the release 0.10.0 docs gate asserts it and still passes its subsection-set check.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev && LC_ALL=C uv run pytest tests/test_release_0_9_8_docs_gate.py tests/test_release_0_10_0_docs_gate.py tests/test_examples_typstpdf_gate.py tests/test_changelog_extraction.py tests/test_deps_contract_docs_gate.py -v && ! grep -F 'conversion to `#include()`' examples/advanced/README.md && grep -F 'typsphinx.unknown_node' CHANGELOG.md && uv run black --check tests/ && uv run ruff check tests/
```

Heavy: no

## Log

- 2026-12-12 — created by plan (quick lane, orchestrator-written)
- 2026-12-12 — build_T002: rewrote examples/advanced/README.md toctree Troubleshooting entry (heading + sentence) to describe guarded code-mode `include(...)` linking the Multi-Document Organization section; appended a second `[Unreleased]` `### Fixed` entry to CHANGELOG.md (hlist, sidebar, centered, acks, PEP 695, #194, sidebar-heading fix, `typsphinx.unknown_node`); added `test_audit_m010_advanced_readme_toctree_entry_describes_guarded_include` (0.9.8 gate) and `test_unreleased_fixed_records_m010_constructs` (0.10.0 gate); relaxed the M009 Fixed-entry count from 1 to 2 (subsection-set assertion unchanged). Verify: exit 0, pytest 57 passed, black/ruff clean.
- 2026-12-12 — orchestrator Verify (isolate gsd-path-task/T002): pass, exit 0; output tail:
  ```
  tests/test_deps_contract_docs_gate.py::test_templates_codly_row_exports_the_module_not_codly_init PASSED [ 80%]
  tests/test_deps_contract_docs_gate.py::test_templates_carries_the_codly_1_3_migration_note PASSED [ 82%]
  tests/test_deps_contract_docs_gate.py::test_templates_tells_authors_to_import_rather_than_pin PASSED [ 84%]
  tests/test_deps_contract_docs_gate.py::test_templates_documents_the_drift_warning_as_best_effort PASSED [ 85%]
  tests/test_deps_contract_docs_gate.py::test_templates_states_a_replaced_file_is_not_guaranteed PASSED [ 87%]
  tests/test_deps_contract_docs_gate.py::test_deps_sections_make_no_compatibility_promise PASSED [ 89%]
  tests/test_deps_contract_docs_gate.py::test_output_layout_names_the_reserved_directory_and_compile_root PASSED [ 91%]
  tests/test_deps_contract_docs_gate.py::test_changelog_unreleased_keeps_planned_for_future_releases PASSED [ 92%]
  tests/test_deps_contract_docs_gate.py::test_changelog_0_10_0_records_the_change PASSED [ 94%]
  tests/test_deps_contract_docs_gate.py::test_changelog_0_10_0_records_the_codly_2_breaking_change PASSED [ 96%]
  tests/test_deps_contract_docs_gate.py::test_claude_md_preview_section_describes_the_single_source PASSED [ 98%]
  tests/test_deps_contract_docs_gate.py::test_claude_md_architecture_bullets_match_the_preamble PASSED [100%]
  
  ============================== 57 passed in 2.61s ==============================
    silenced with `suppress_warnings = ["typsphinx.unknown_node"]`.
  All checks passed!
  Resolved 95 packages in 0.82ms
  Checked 85 packages in 0.75ms
  All done! ✨ 🍰 ✨
  390 files would be left unchanged.
  ```
