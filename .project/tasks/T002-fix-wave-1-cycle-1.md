---
id: T002
title: Fix wave 1 cycle 1 review findings in T001
wave: 2
deps: [T001]
status: pending
agent: null
base: null
worktree: null
task_branch: null
files:
  - CHANGELOG.md
  - README.md
  - pyproject.toml
  - tests/test_release_1_0_0_docs_gate.py
  - tests/test_release_1_0_1_docs_gate.py
  - uv.lock
---

# T002 — Fix wave 1 cycle 1 review findings in T001

## Context

Repair task created from the wave 1 cycle 1 review of T001.
The failed criteria and every reviewer observation are recorded verbatim under Review findings.
The source task contracts are unchanged; read them and .project/intent/INTENT.md before editing.

## Approach

- Fix only what the Review findings name, inside the listed files; do not change the source
  tasks' acceptance criteria or interface contracts.
- Re-run the source tasks' Verify commands after the fix and record the result in the Log.

## Interface contract

- None

## Intent coverage

- None

## Acceptance criteria

1. The text is true for 1.0.0 against 1.0.1: the table header entry says that the footnote text was missing and its mark renumbered; raw Typst starting with `#` in captions, `parsed-literal` and `acks` is named as something that now stops the build, with the remedy; "everywhere" is gone from the inline target entry; the diagram guide has one line under `### Documentation`. Fixed issues #235 to #238 and the known limit #243 are linked.
2. SC4: each corrected statement is true in builds with 1.0.0 and this checkout, recorded in the Log; the links and the documentation line are there.

## Verify

```bash
set -e
(
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_release_1_0_1_docs_gate.py tests/test_release_1_0_0_docs_gate.py tests/test_release_0_10_0_docs_gate.py tests/test_release_0_9_8_docs_gate.py tests/test_changelog_extraction.py tests/test_changelog_page_gate.py tests/test_readme_version_sync.py tests/test_extension.py
)
```

Heavy: no

## Review findings

### sc4
Criterion: The text is true for 1.0.0 against 1.0.1: the table header entry says that the footnote text was missing and its mark renumbered; raw Typst starting with `#` in captions, `parsed-literal` and `acks` is named as something that now stops the build, with the remedy; "everywhere" is gone from the inline target entry; the diagram guide has one line under `### Documentation`. Fixed issues #235 to #238 and the known limit #243 are linked.
- The text is true for 1.0.0 against 1.0.1: the table header entry says that the footnote text was missing and its mark renumbered; raw Typst starting with `#` in captions, `parsed-literal` and `acks` is named as something that now stops the build, with the remedy; "everywhere" is gone from the inline target entry; the diagram guide has one line under `### Documentation`. Fixed issues #235 to #238 and the known limit #243 are linked. — found: the lead at `CHANGELOG.md` 28-30 says "One change can stop a build that worked" and names only raw Typst. More changes do this. Built with `-b typstpdf`, 1.0.0 from PyPI against the 1.0.1 wheel: (a) a valid BMP, TIFF or ICO image used through a substitution in a paragraph or table cell gave a PDF without the image and now aborts with `unknown image format` (6 of 6 builds); (b) a formula with a LaTeX command that mitex does not know (`\mathbbm{1}`, `\qty{1}{m}`) in a code caption or a `parsed-literal` block was printed as source and now aborts with `unknown command` (4 of 4 builds; an unknown command in an `acks` list aborts too). A user of 1.0.0 who relies on this sentence gets an unexpected failed build, and neither the lead nor the entries for images and `parsed-literal` name these cases. fix: in the lead of `CHANGELOG.md` remove the claim that there is only one such change. Say, for example, that content which was ignored or printed as source is now processed, so a mistake in it can stop a build that worked, and name three cases: raw Typst (text and pointer as now), formulas with LaTeX commands that mitex does not know in the same places, and images in running text in a format that Typst cannot read, such as BMP or TIFF. Adapt the fragment `can stop a build that worked: raw Typst` in `test_1_0_1_lead_says_what_can_change` of `tests/test_release_1_0_1_docs_gate.py`. Keep the heading date rule in mind: the date test follows the first commit with this heading, so the date stays 2026-12-27 when the heading is unchanged.

### t001_ac4
Criterion: SC4: each corrected statement is true in builds with 1.0.0 and this checkout, recorded in the Log; the links and the documentation line are there.
- SC4: each corrected statement is true in builds with 1.0.0 and this checkout, recorded in the Log; the links and the documentation line are there. — found: the lead at `CHANGELOG.md` 28-30 says "One change can stop a build that worked" and names only raw Typst. More changes do this. Built with `-b typstpdf`, 1.0.0 from PyPI against the 1.0.1 wheel: (a) a valid BMP, TIFF or ICO image used through a substitution in a paragraph or table cell gave a PDF without the image and now aborts with `unknown image format` (6 of 6 builds); (b) a formula with a LaTeX command that mitex does not know (`\mathbbm{1}`, `\qty{1}{m}`) in a code caption or a `parsed-literal` block was printed as source and now aborts with `unknown command` (4 of 4 builds; an unknown command in an `acks` list aborts too). A user of 1.0.0 who relies on this sentence gets an unexpected failed build, and neither the lead nor the entries for images and `parsed-literal` name these cases. fix: in the lead of `CHANGELOG.md` remove the claim that there is only one such change. Say, for example, that content which was ignored or printed as source is now processed, so a mistake in it can stop a build that worked, and name three cases: raw Typst (text and pointer as now), formulas with LaTeX commands that mitex does not know in the same places, and images in running text in a format that Typst cannot read, such as BMP or TIFF. Adapt the fragment `can stop a build that worked: raw Typst` in `test_1_0_1_lead_says_what_can_change` of `tests/test_release_1_0_1_docs_gate.py`. Keep the heading date rule in mind: the date test follows the first commit with this heading, so the date stays 2026-12-27 when the heading is unchanged.

## Log

- 2026-12-27 — created by dispatch_driver.py fix-tasks from wave 1 cycle 1
