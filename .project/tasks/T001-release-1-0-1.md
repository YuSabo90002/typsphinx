---
id: T001
title: Prepare the 1.0.1 version, changelog section and release gates
wave: 1
deps: []
status: done
agent: build_T001
base: af7b9cca92e8f3eafdaed6530e08aae77fcd7ade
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
- 2026-12-27 — build_T001: implemented version 1.0.1 (`uv lock` changed one line), the changelog section and the gates. Nothing changed below `## [1.0.0]` except the link block.

  Mapping of the 27 old entries (numbers as in the codebase evidence, "moved" = text unchanged):

  | Old | Subject | New topic | Text |
  |---|---|---|---|
  | 1 | Large diagrams | Images and diagrams | moved |
  | 2 | Diagram after text | Images and diagrams | moved |
  | 3 | Images in running text | Images and diagrams | moved |
  | 4 | Linked standalone image | Images and diagrams | moved |
  | 5 | Image with an id after text | Images and diagrams | added the error `expected comma`, which 1.0.0 gives in a definition term |
  | 6 | Table cells | Tables | shortened; error messages added; comment/raw-only cell and caption footnote named as aborts; #238, and #243 at the limit |
  | 7 | Inline markup anywhere | Inline markup and admonitions | reordered; says where it aborted; third error message added; #236 |
  | 8 | Inline target text | Inline markup and admonitions | "everywhere" replaced by "paragraphs, headings, table cells and most other places" |
  | 9 | Nested admonition titles | Inline markup and admonitions | moved |
  | 10 | List that begins with a list | Lists, terms and fields | moved |
  | 11 | Headings | Footnotes, citations and references | moved, #237 added |
  | 12 | Long table header | Tables | footnote text was missing and its mark renumbered; error message added |
  | 13 | Reference to image in caption/legend | Images and diagrams | moved, #237 added |
  | 14 | Captions in a list of figures | Footnotes, citations and references | moved |
  | 15 | Footnote cited first in a term/title | Footnotes, citations and references | effect first; corrected: the term was missing from the glossary, not the whole entry |
  | 16 | Footnote in a footnote | Footnotes, citations and references | moved |
  | 17 | Space after a mark | Footnotes, citations and references | moved |
  | 18 | MyST span with an id | Footnotes, citations and references | moved |
  | 19 | `parsed-literal`, code captions | Code and literals | shortened; page breaks and footnote numbers now in the lead; raw Typst with `#` and its remedy; #235 |
  | 20 | `:download:` warning | Footnotes, citations and references | moved |
  | 21 | Glossary entry with several terms | Lists, terms and fields | moved |
  | 22 | MyST term, several definitions | Lists, terms and fields | moved |
  | 23 | `acks` | Lists, terms and fields | corrected: links and bold text were printed without effect, not missing; raw Typst points to "Code and literals" |
  | 24 | `:samp:`, `:file:` | Code and literals | moved |
  | 25 | Single `:param:` | Lists, terms and fields | fix first, layout after it; page breaks now in the lead |
  | 26 | Wrapped inline code | Code and literals | moved |
  | 27 | MyST nested bold | Inline markup and admonitions | moved |

  The closing paragraph moved to the lead and names all causes.

- 2026-12-27 — build_T001: builds with `-b typstpdf`, 1.0.0 (PyPI wheel) against this checkout:

  | Statement | 1.0.0 | 1.0.1 |
  |---|---|---|
  | Footnote in a table header over several pages | marks 1, 2 on the pages, no text | mark 1 on each page, text once |
  | Target in such a header, referenced | `label ... occurs multiple times` | PDF |
  | Figure in such a header (#243) | `expected comma` | PDF, Figure 1, 2 on the pages |
  | Things named for table cells | abort, each of them | PDF |
  | Footnote / option list in a cell | text missing / descriptions first | printed / right order |
  | Inline target | missing in paragraph, list, heading, caption, title, cell; aborts in terms and fields; printed in `acks`, `parsed-literal`, code captions | printed |
  | sub, sup, footnote, target, index, envvar, pep, raw x 13 places | abort as described | all 104 PDFs |
  | Footnote with a block, cited in a term or field / title / glossary term | abort / admonition prints Typst code / term missing | PDF, complete |
  | Links, bold, math, images, abbreviations, footnotes in `acks`, `parsed-literal`, captions | as described | shown |
  | Blocks in a single `:param:`, `:returns:`, `:raises:`, also autodoc | `expected semicolon or line break` | PDF |
  | Raw `#text(red)[xx]` in code caption, `parsed-literal`, `acks` | source printed | ``the character `#` is not valid in code`` |
  | Raw `text(red)[xx]` and `[#text(red)[xx]]` there | source printed | runs |
  | Raw `*xx*` / `[*xx* #h(1em) y]` there | source printed | `unexpected star` / runs |

  Role and substitution behave the same. In a paragraph and a figure caption `#` aborts in both versions.
- 2026-12-27 — build_T001: date test in scratch clones: before the commit pass; after a commit dated 2026-12-27 pass; after a merge commit dated 2027-01-03 pass; `--depth 1` clone skipped. A commit dated 2026-12-28 fails, as intended.
- 2026-12-27 — build_T001: package check in a copy outside of the checkout: `uv build` and `twine check --strict` pass for wheel and sdist. The wheel in a new Python 3.12 environment reports 1.0.1. A project with a glossary entry of two terms, a list in a single `:param:`, and a titled admonition with a footnote in a table cell gives a PDF; 1.0.0 aborts with `expected semicolon or line break`.
- 2026-12-27 — build_T001: documentation built from clean folders in HTML and PDF; the warnings are the same as at the base commit (HTML: only the missing `dot` command; PDF: none). The section was read in the PDF as an image, and its headings, code and links were checked in the HTML source.
- 2026-12-27 — orchestrator Verify (sidecar gsd-path-verify/task-t001-verify): pass, exit 0; output tail:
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
   + typsphinx==1.0.1 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t001-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  434 files would be left unchanged.
  ```
