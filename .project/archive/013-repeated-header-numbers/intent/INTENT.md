# Intent — typsphinx

Lane: quick   <!-- one deliverable-sized task in one wave, no open questions -->

Review panel: off

Finding skeptics: off

Surfaces: sphinx-build

## Summary

Correct two defects in the PDF output. A numbered item in the header row of a table that is
longer than a page keeps its number on every page, so the numbers after the table are right
again and agree with the references (#243). A rubric or a raw Typst block after text starts
on its own line inside every construct, not only as a direct child of a list item (the rest
of #252, after PR #261). The changelog names both, and PR #261.

## Problem

- Typst lays out a table header again on each page and steps its counters each time. The
  header shows Figure 1, 2, 3, and the figure after the table is Figure 4, while
  `:numref:` says Fig. 2. No warning.
- In a list item, `Text.` and a rubric after it in a note, quote, container, definition list
  or table cell are printed as `Text.Heading`. PR #261 corrected only direct children.
  Figure legends and custom nodes without a handler show it outside of lists too.

## Users

- Authors of reference manuals with long tables or with structured list items.

## Success criteria

1. `sphinx-build -b typstpdf` of a project with a table on three or more pages, whose header
   holds a captioned figure, a captioned Graphviz diagram, a captioned code block or a nested
   captioned table: the PDF shows the same number for the item on every page, and the items
   after the table continue from it. All these numbers equal those of `:numref:`. The build
   output and the warnings of the Typst compiler contain no "did not converge".
2. The same holds for equations when the user template numbers them: the number in the header
   is the same on every page, and the next equation has the number that `:eq:` prints.
3. In a user template that prints lists of figures, tables or code blocks, an item in a
   repeated header is listed once, with the page where the table starts.
4. In the PDF, a rubric and a raw Typst block that follow text start on their own line in
   every construct of the table "The defect is in every wrapper" in `evidence-codebase.md`
   that is marked "joined", in a list item and at the top level. A raw role or a raw
   substitution in a line of text stays in that line.
5. A project with neither a numbered item in a table header nor a rubric or raw Typst block
   in such a construct gets the same `.typ` files as before.
6. `[Unreleased]` in `CHANGELOG.md` names, in words for users, the numbers in repeated
   headers (#243) and the rubric and raw blocks (#252, with PR #261 by its author). No
   released section changes.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC1 | boundary | held-out | A table on one page and one on exactly two pages have right numbers too |
| E2 | SC1 | adjacency | held-out | Several long tables in a row, and captioned figures in body rows between two repeats: every number is counted once, in document order |
| E3 | SC1 | ordering | held-out | Two header rows, a header with two figures, a nested table whose own header holds the figure, a long table inside a body cell, and a table with a diagram (the second emission route) |
| E4 | SC1 | idempotency | held-out | Documents joined by toctree, and one document used in two `typst_documents` entries, build with right numbers |
| E5 | SC1 | empty | held-out | A figure without a caption in the header counts once, as it does outside of a table today (#262) |
| E6 | SC1 | encoding | held-out | A project with its own `typst_dependencies` file builds without changing that file |
| E7 | SC2 | empty | held-out | A template that does not number equations prints no number |
| E8 | SC3 | none | dismissed | Same tables as SC1; only the list is looked at in addition |
| E9 | SC4 | adjacency | held-out | Text before the wrapper and the rubric or raw block as its first child also start a new line; a block at the start of an item gets no empty line before it |
| E10 | SC4 | empty | held-out | A target, comment, index entry or raw HTML between the text and the block changes nothing |
| E11 | SC5 | none | dismissed | Compared on the existing fixtures; no new data shape |
| E12 | SC6 | none | dismissed | The diff of the file is the check |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | all | none | dismissed | Numbers and line breaks in generated documents; nobody's data or safety is involved |

## Scope: in

- `typsphinx/translator.py`, and where the Typst code for the counters belongs.
- Tests that read the PDF.
- `CHANGELOG.md`, and other documentation where it states the old limit.

## Scope: out (vetoes)

- Counters and headings that the user writes as raw Typst.
- Figures without a caption being counted by Typst but not by Sphinx (issue #262).
- Captioned long tables that overflow the page with the bundled template.
- The build abort for an inline-derived custom node that holds blocks at the top level.
- New configuration values.
- A release.

## Constraints

- The exported names of `/_typsphinx/deps.typ` are a public contract, and users can replace
  that file: the correction must work without a new name in it.
- Labels, footnotes and references in repeated headers (#237) keep working.
- A template may number figures in its own way (`numbering` function, reset per chapter); the
  correction changes how often an item is counted, not how its number looks.
- A prototype in plain Typst gives right numbers with eight tables on 73 pages in 0.2 s and
  without a warning, by position-based differences. Absolute values restored per page did not
  converge.
- The new tests must not make the CI test jobs noticeably slower.

## Current state (brownfield only)

- **What exists**: green CI on b69e5a1f, one stale documentation claim (the changelog).
- **Must not break**: output of other projects, direct children of list items (PR #261),
  inline raw roles, footnotes in headers.
- **Doc-vs-code rulings**: row 1 of the remediation queue → fix-doc, "全部推奨どおりでOK".
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- Templates that change figures by show rules or reset counters can interact with the correction.
- A second `parbreak()` where split field paragraphs already write one.

## Open questions

None.

## Corrections
