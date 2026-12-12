---
id: T002
title: Fix the advanced example README toctree note and extend the CHANGELOG Fixed entry
wave: 1
deps: []
status: pending
agent: null
base: null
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
