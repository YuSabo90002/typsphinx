---
id: T002
title: Fix wave 1 cycle 1 review findings in T001
wave: 2
deps: [T001]
status: done
agent: build_T002
base: 9d27b5f384496a29261bdc7d5642e0671a196ef5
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
- 2026-12-27 — build_T002: the lead no longer names one change. It says what the cases have in common and lists the known ones without a number; error messages and remedies are in the entries for images in running text and for `parsed-literal`. The `acks` entry points there. The lead test pins the cases, and a new test pins the error messages. The heading line is unchanged.
- 2026-12-27 — build_T002: searched for documents that 1.0.0 (PyPI wheel) builds and this checkout aborts on, with 1,210 small documents in two versions each (`-b typstpdf`). Places: paragraph, list, cell, table header, note, footnote (also cited in a cell, a caption or a footnote), `acks`, `parsed-literal`, code caption, glossary term, single `:param:`, second MyST definition.

  | Content | Where it aborts only in 1.0.1 | Error | Checked remedy |
  |---|---|---|---|
  | Raw Typst with `#`, or markup such as `*b*` | code caption, `parsed-literal`, `acks`; also an earlier glossary term, a footnote cited in a code caption, a second MyST definition | ``the character `#` is not valid in code``, `unexpected star` | without `#`, or in brackets (gate) |
  | `\qty`, `\mathbbm`, `\SI`, `\foo` in a formula | the same places | `unknown command` | `1\,\mathrm{m}`, `\mathbb{1}`: PDF |
  | `\frac{1}` (wrong formula) | the same places | `missing argument` | general sentence |
  | Link to `#nosuch`, or `:ref:` to a target in `only:: html` | the same places; also a footnote first cited in a cell | `label ... does not exist` | link to an existing target: PDF |
  | Missing file, remote image that fails | code caption, `parsed-literal`, `acks` (1.0.0 only warns; elsewhere both abort) | `file not found` | existing file: PDF |
  | Valid BMP, TIFF, ICO | paragraph, cell, footnote, code caption, `parsed-literal`, `acks` (in list items both abort) | `unknown image format` | PNG: PDF |
  | Damaged PNG, JPEG named `.png`, bad `data:` URI | the same places as BMP | `failed to decode image` | BMP converted to PNG: PDF |
  | Damaged SVG or PDF as image | the same places as BMP | `failed to parse SVG`, `failed to load PDF` | general sentence |
  | Wrong DOT source | block in an `acks` item, footnote cited in a cell, second MyST definition | `Diagraph error` | general sentence |
  | `toctree` in an `acks` item | `acks` | `expected semicolon or line break` | general sentence; not a real use |

  No difference: GIF and WebP (shown), image options (sizes, `:align:`, `:alt:`, `:target:` to an existing target), references to sections, figures, tables, equations, code, terms, functions, citations and orphan documents, unknown roles and missing references, abbreviations, downloads, and 34 kinds of blocks in footnotes, cells, `acks` items, single `:param:` and second MyST definitions, apart from the rows above.
- 2026-12-27 — build_T002: documentation built from clean folders in HTML and PDF without a new warning; the section was read in the PDF as an image.
- 2026-12-27 — orchestrator Verify (sidecar gsd-path-verify/task-t002-verify): pass, exit 0; output tail:
  ```
   + sphinxcontrib-devhelp==2.0.0
   + sphinxcontrib-htmlhelp==2.1.0
   + sphinxcontrib-jsmath==1.0.1
   + sphinxcontrib-qthelp==2.0.0
   + sphinxcontrib-serializinghtml==2.0.0
   + sphinxext-opengraph==0.13.0
   + tomli-w==1.2.0
   + tox==4.71.1
   + tox-uv==1.40.1
   + tox-uv-bare==1.40.1
   + twine==7.0.0
   + types-docutils==0.23.0.20261122
   + typing-extensions==4.16.0
   + typsphinx==1.0.1 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t002-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  434 files would be left unchanged.
  ```
