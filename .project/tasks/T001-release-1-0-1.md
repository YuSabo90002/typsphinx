---
id: T001
title: Prepare the 1.0.1 version, changelog section and release gates
wave: 1
deps: []
status: pending
agent: null
base: null
worktree: null
task_branch: null
files:
  - pyproject.toml
  - uv.lock
  - README.md
  - CHANGELOG.md
  - tests/test_release_1_0_0_docs_gate.py
  - tests/test_release_1_0_1_docs_gate.py
---

# T001 — Prepare the 1.0.1 version, changelog section and release gates

## Context

PyPI has 1.0.0. `CHANGELOG.md` holds 27 fixes under `[Unreleased]`, in the order of development. This
section becomes the GitHub release notes through `scripts/extract_changelog_section.py`, and the
documentation includes the file. The codebase evidence in this milestone's research folder lists the files,
the gate assertions to move, the wrong statements, the entries that are hard to read and a grouping; read
it completely. A prototype without the regrouping passed the full suite; it is not reviewed.

## Approach

- `pyproject.toml` line 7, `uv.lock` through `uv lock` alone, the status line in `README.md`.
- `CHANGELOG.md`: `[Unreleased]` keeps only "Planned for Future Releases"; below it `## [1.0.1] - 2026-12-27`. Lead of a few lines, then `### Fixed` with `####` topic groups, then `### Documentation` with one line for the diagram guide. Link block as in earlier releases.
- Move entries as they are; reword only for the corrections of SC4 and to shorten the entries the evidence calls hard to read. Say what was wrong and what works now first, limits and side effects last. Keep the error messages users may search for. Simple words, for readers whose first language is not English. The tone of the older sections stays.
- The closing paragraph about footnote numbers and page breaks goes into the lead and names all causes.
- Raw Typst that starts with `#`: find out with small builds in a caption, a `parsed-literal` block and an `acks` list what happens in 1.0.1 and which spelling works, then describe exactly that. Check every corrected sentence against real builds with 1.0.0 (the PyPI wheel in a scratch environment) and this checkout.
- Link #235 to #238 at their entries and #243 at the sentence about its limit; look up with `gh issue view` what each issue is about.
- `tests/test_release_1_0_1_docs_gate.py`, new, in the style of the 1.0.0 gate: version, position, date, lead, groups, number of entries, link block, extraction, and the raw Typst remedy as one build. The 1.0.0 gate keeps only what concerns 1.0.0.
- The changelog page must build without a new warning, for example for duplicate headings.

## Interface contract

- None

## Intent coverage

- SC1
- SC2
- SC3
- SC4
- SC5
- SC6
- SC7

## Acceptance criteria

1. SC1: a test proves that `pyproject.toml`, `uv.lock` and `README.md` name 1.0.1; `git diff uv.lock` is one line.
2. SC2: a test proves the position, the link block and that `[Unreleased]` holds only the planned items; `git diff CHANGELOG.md` shows no change below `## [1.0.0]` except in the link block.
3. SC3: the lead and the groups are there. The Log holds a table that maps each of the 27 old entries to its new place and says "moved" or what was reworded.
4. SC4: each corrected statement is true in builds with 1.0.0 and this checkout, recorded in the Log; the links and the documentation line are there.
5. SC5: a test proves that the extracted notes are the section. HTML and PDF of the documentation were built from clean folders, without a new warning.
6. SC6: the new gate and the reduced 1.0.0 gate pass, and no assertion about 1.0.0 as history was lost.
7. SC7: `uv build` and `twine check --strict` pass; the wheel in a new environment outside of the checkout reports 1.0.1 and builds a PDF from a project that 1.0.0 cannot build, recorded in the Log.
8. E1: the Log records the date test before a commit, after it, after a merge commit dated a later day, and in a shallow clone, all in scratch clones.
9. E2: a test proves that the described spelling of raw Typst builds in a caption, a `parsed-literal` block and an `acks` list.
10. black, ruff and mypy are clean.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_release_1_0_1_docs_gate.py tests/test_release_1_0_0_docs_gate.py tests/test_release_0_10_0_docs_gate.py tests/test_release_0_9_8_docs_gate.py tests/test_changelog_extraction.py tests/test_changelog_page_gate.py tests/test_readme_version_sync.py tests/test_extension.py
```

Heavy: no

## Log

- 2026-12-27 — planner: created from the approved intent and the codebase evidence; no work done yet.
