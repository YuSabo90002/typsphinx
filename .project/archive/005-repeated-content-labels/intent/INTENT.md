# Intent — typsphinx

Lane: quick   <!-- one deliverable-sized task in one wave, no open questions -->

Review panel: off

Finding skeptics: off

Surfaces: typstpdf PDF output

## Summary

Typst lays out some content more than once: a heading again on the contents page,
the header of a long table again on each page, a caption again in a list of figures.
References, citations and footnotes in such content make the `typstpdf` build fail
or print notes repeatedly (#237). This milestone writes every label and every note
of such content exactly once. It also fixes image ids in captions and legends,
footnote bodies that lose content because of the place that cites them, the ids of
MyST spans and literals, and the stray space after every footnote mark.

## Problem

- A citation in a heading always aborts the build. A reference to a target or an
  image in a heading, or to anything with a label in the header of a table longer
  than a page, aborts it too.
- A footnote in a heading is printed on the contents page and again under the
  heading, which shifts the numbers; a second citation of it aborts the build.
- A reference to the id of an image in a caption or legend aborts the build.
- A footnote that holds an option list and is cited from a glossary term removes the
  term and the note from the PDF without a warning.

## Users

- Authors who build PDFs from Sphinx projects in reStructuredText or MyST, with
  citations, footnotes and long tables in particular.

## Success criteria

"Correct in the PDF" means: `sphinx-build -b typstpdf` exits 0 without a new
warning, the extracted text holds all text of the construct in source order, every
note is printed exactly once, and every reference and back link leads to the page of
its target.

1. In a section heading that the contents page lists, each of these is correct in the
   PDF, with and without references to it from the same and from another document: an
   inline target, an image with an id, a citation reference, and a footnote reference,
   also when the same note is cited again elsewhere. The note is at the bottom of the
   page of the heading, not on the contents page. The mark is on the contents page as
   well, with the same number.
2. In the header row of a table that is longer than one page, the same markup is
   correct in the PDF, and so is each block construct that carries a label: a paragraph
   with a target, a list, an admonition, an image, a captioned figure, a table and a
   code block with `:name:`, a glossary, a citation definition, a `py:function` and a
   `c:function` signature. This holds for `list-table` and grid tables, with and
   without a caption. The header repeats the mark with the same number on each page;
   the note is printed once, where the table starts.
3. A reference to the id of an image in a figure caption or a legend is correct in the
   PDF. With a user template that prints a list of figures and a list of tables, the
   markup of criterion 1 in the captions of figures, tables and diagrams is correct in
   the PDF as well.
4. A footnote body is the same wherever the note is cited first. A definition list, an
   option list, a glossary and a titled admonition in a note are correct in the PDF
   when the note is cited from a definition term, a glossary term, the title of an
   admonition, a topic or a `contents` directive, or from another note, and the citing
   element keeps all its content.
5. No extra space follows a footnote mark: in ``see [#n]_, next`` the comma stands
   directly behind the mark, at the same distance as behind a second citation of the
   same note.
6. A reference to the id of a MyST span `[text]{#id}` and of a MyST literal
   `` `text`{#id} `` is correct in the PDF, in a paragraph and in the containers of
   criteria 1 and 2.
7. Documents that already built correctly keep their extracted PDF text, white space
   aside, compared with commit 2515f8694161bb38daeacd44c0abc84bf398d23d: the
   repository's documentation, `examples/basic`, `examples/advanced` and a probe
   project with the constructs above in places that are not repeated. Notes that were
   printed more than once, and the numbers they shifted, are not "correct" here.
8. `CHANGELOG.md` has entries for criteria 1 to 6 under `## [Unreleased]`,
   `### Fixed`, readable without knowing the internals, and the existing sentences
   "Tables can now hold every kind of content" and "can now stand anywhere in a line
   of text" are true for the constructs that criteria 1 to 6 name, or are narrowed.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC1 | boundary | held-out | The note of a heading is printed exactly once when nothing follows the heading: it is the last thing in the document, or a page break follows it |
| E2 | SC1 | adjacency | held-out | Two footnotes, or a footnote, a citation and a target, stand next to each other in one heading; and the same note is cited in two headings. Each note is printed once and every reference resolves |
| E3 | SC2 | boundary | held-out | A table that fits on one page and a table that runs over three pages both print the note once |
| E4 | SC2 | adjacency | held-out | A table with labels in its own header stands in a header cell of a long table; every label resolves |
| E5 | SC3 | empty | held-out | A template without lists of figures gives the same text for the captions as before |
| E6 | SC4 | ordering | held-out | A note cited in the term of a definition list inside another note keeps the order of both notes |
| E7 | SC5 | none | dismissed | A fixed distance between two characters |
| E8 | SC6 | none | dismissed | Two fixed markups; their places are listed in the criterion |
| E9 | SC7 | none | dismissed | Comparison of two fixed versions |
| E10 | SC8 | none | dismissed | Prose in one file |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | all | none | dismissed | Rendering fixes; nobody's data or safety is involved |

## Scope: in

- #237 with the cases in its comments, for every label kind and not only the reported ones.
- Lists of figures and tables in a user template ("1a").
- The footnote mark stays on the contents page ("2a").
- The stray space after footnote marks, although it moves text slightly in every document with footnotes ("3a").
- Ids of MyST spans and literals ("4a").

## Scope: out (vetoes)

- #243: a figure or table in a repeated table header is counted once per page ("5a": file an issue).
- #235: markup inside `parsed-literal` and code-block captions — next milestone.
- Changes to the bundled template, to the `@preview` package versions or to the names exported by `deps.typ`.
- A release or a version change.

## Constraints

- A project can replace `deps.typ` through `typst_dependencies` and the template through `typst_template`; emitted files must not need a new export or a changed template.
- Tests run on Linux and Windows in CI with only the `dev` extra, need no `dot` binary and assert no locale-dependent text. A test that needs MyST may skip without `myst-parser`.
- Compile time of long documents must not get noticeably worse.
- A link to a target in a repeated table header may lead to the top of the table, and one to a target in a heading or caption to the line next to it.

## Current state (brownfield only)

- **What exists**: typsphinx 1.0.0; `typsphinx/translator.py` writes labels where the markup stands. A prototype that collects the labels of a repeated body and writes them once next to it removed all 584 failures among 2064 probe PDFs and all repeated notes.
- **Must not break**: documents that build correctly today (criterion 7).
- **Doc-vs-code rulings**: DOCS-AUDIT queue 6 and 7 (`CHANGELOG.md`) → fix-code, now in scope through criterion 8.
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- Some forms of the hidden note lose it without an error when nothing follows; tests must count exactly one note, not "at most one".
- Page breaks and note numbers change in documents that have footnotes in headings or in headers of long tables.
- The MyST part has no prototype yet.

## Open questions

None.

## Corrections
