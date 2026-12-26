# Intent — typsphinx

Lane: quick   <!-- one deliverable-sized task in one wave, no open questions -->

Review panel: off

Finding skeptics: off

Surfaces: typstpdf PDF output

## Summary

A function with one `:param:` whose description holds a list or another block aborts the
PDF build, and several paragraphs in it are joined without a space (#249). An inline
literal that wraps in the source breaks the line in the PDF (#250). A literal of another
extension that holds a second literal aborts the build since the last milestone. This
milestone repairs all three.

## Problem

- Sphinx puts the blocks of a lone `:param:`, `:returns:` or `:raises:` into one paragraph,
  and typsphinx writes that paragraph as one line of text. Such docstrings are common with
  autodoc, and no PDF is written.
- Several paragraphs in such a description are printed as `OneTwo`, without a warning.
- A line end inside an inline literal is printed as a line break. HTML shows a space.
- A literal inside a literal aborts with `maximum show rule depth exceeded`. The code
  before commit e2f94b300169484ea1fc940697d65ce2b51f2d06 built the same document.

## Users

- Authors who build PDFs of API documentation from docstrings, authors with long lines of
  inline code, and users of extensions that put markup into literals.

## Success criteria

"Correct in the PDF" means: `sphinx-build -b typstpdf` exits 0 without a new warning,
the extracted text holds all text of the construct in source order, every image is
drawn, every note is printed exactly once, and every link and reference leads to its
target.

1. When a function has a single `:param:` (with and without a type), `:keyword:`,
   `:ivar:`, `:returns:`, `:rtype:` or `:raises:`, its description is correct in the PDF
   with each of these after the text: bullet, enumerated, definition, option and field
   list, literal block, `code-block` with and without a caption, doctest, math, image,
   figure, table, admonition with and without a title, version directive, block quote,
   line block, rubric, raw Typst block, glossary and nested function description. This
   holds in reST, in MyST, in the C++, C and JavaScript domains where Sphinx builds the
   field the same way, and for autodoc docstrings with `sphinx.ext.napoleon`.
2. Several paragraphs in such a description are printed as separate paragraphs, with and
   without markup and also behind a list. The name of the parameter and the first
   paragraph stand on the line of the field label, as with one paragraph today; the other
   paragraphs and blocks stand below, at the left edge of the field.
3. A paragraph of another extension that holds blocks is correct in the PDF outside of
   fields as well.
4. A line end in the source of an inline literal is printed as one space. This covers
   literals in every place of a line of text, `:samp:` and `:file:` without a variable
   part, `:code:`, `:kbd:`, `:program:`, `:command:`, `:mimetype:`, a wrapped type in a
   field, and the caption of a code block. A `parsed-literal` and code blocks keep their
   line ends, and several spaces in a literal stay.
5. A literal of another extension that holds a literal, a link with a literal, an image or
   raw Typst with code is correct in the PDF. The inner code has the size of the outer
   one, and a template that draws a box around inline code draws one box.
6. Criteria 1, 2 and 4 hold in each of these places: paragraph level, list item,
   admonition with and without a title, block quote, definition list, field list, option
   list, method in a class, figure legend, table cell, header cell of a table longer than
   a page, and footnote body.
7. These are written to the `.typ` file byte for byte as at commit
   700a17509ee623ea964ef03699f7ba7c86a25071: fields with one paragraph of text,
   descriptions of two or more parameters, literals without a line end, and `:samp:` and
   `:file:` literals. The one exception is an `image` directive or raw Typst block after
   text in the description of one of several parameters, which moves to its own line. In
   the repository's documentation and examples only line ends in literals change, to
   spaces.
8. `CHANGELOG.md` has one entry for criteria 1 to 3 and one for criterion 4 under
   `## [Unreleased]`, `### Fixed`, readable without knowing the internals.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC1 | empty | held-out | A description that begins with a block shows the name on the line of the label and the block below it. A `:returns:` that begins with a block shows the label and the block below it |
| E2 | SC1 | adjacency | held-out | The label of the next field starts on its own line after a block at the end of a description |
| E3 | SC1 | empty | held-out | A comment or raw content for another format in a description prints nothing and leaves no gap; a target in front of a block or a paragraph keeps its link |
| E4 | SC2 | adjacency | held-out | Paragraphs that begin or end with emphasis, literal, strong or a link are separate and keep their markup |
| E5 | SC3 | adjacency | held-out | An inline node of another extension, such as an icon, stays in the line of text and does not split the paragraph |
| E6 | SC4 | boundary | held-out | CR LF, several line ends in one literal and a line end next to other spaces give no line break and lose no word |
| E7 | SC5 | boundary | held-out | The inner literal may have the same text as the outer one, may be the only content, and may hold a further literal; a note cited in a literal may hold a literal |
| E8 | SC6 | boundary | held-out | A note cited in such a description at the end of a page is printed exactly once |
| E9 | SC7 | none | dismissed | Comparison of two fixed versions |
| E10 | SC8 | none | dismissed | Prose in one file |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | all | none | dismissed | Rendering fixes; nobody's data or safety is involved |

## Scope: in

- #249, with the first paragraph beside the label ("1a").
- Joined paragraphs, and paragraphs with blocks from other extensions ("3a").
- #250, with `:program:`, `:command:`, `:mimetype:`, wrapped types and code captions ("4a").
- Literals inside literals (warning of the review of milestone 007).

## Scope: out (vetoes)

- The look of descriptions of two or more parameters, where `x –` stands alone on its line ("2a").
- #252 (rubric or raw Typst block glued to the text in a list item) — issue filed ("5a").
- #243 (figure, table and code block numbers in repeated table headers).
- Changes to the bundled template, to the `@preview` package versions or to the names exported by `deps.typ`.
- A release or a version change.

## Constraints

- A project can replace `deps.typ` through `typst_dependencies` and the template through `typst_template`; emitted files must not need a new export or a changed template.
- Tests run on Linux and Windows in CI with only the `dev` extra, need no `dot` binary and assert no locale-dependent text. A test that needs MyST may skip without `myst-parser`.
- The document tree is shared with other builders and must not change.
- Labels and notes in repeated places follow the rules of M005: a link to a target in a repeated place may lead to the line next to it.
- The inside of a literal (criterion 5) was never released with the defect, so it needs no changelog entry.

## Current state (brownfield only)

- **What exists**: typsphinx 1.0.0; `visit_field_body`, `visit_paragraph`, `visit_literal` and `_add_literal_with_markup` in `typsphinx/translator.py`. 38 of 58 kinds of description abort in a single field. A prototype (101 lines added) builds all of them, changed 6 of 1002 `.typ` files of the repository (9 lines, line ends to spaces) and passed the whole suite.
- **Must not break**: the output named in criterion 7.
- **Doc-vs-code rulings**: none open; the DOCS-AUDIT queue is empty.
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- What counts as a block: `graphviz` is inline by class but prints a block, and icons of extensions can be blocks by class.
- The extracted text does not show the size of an inner literal; a test has to read the font size.
- Documents with several paragraphs in a single field get longer, so page breaks move.

## Open questions

None.

## Corrections
