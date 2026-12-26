# Intent — typsphinx

Lane: quick   <!-- one deliverable-sized task in one wave, no open questions -->

Review panel: off

Finding skeptics: off

Surfaces: typstpdf PDF output

## Summary

`parsed-literal` blocks and the captions of code blocks are written from plain text.
Images, notes, explanations and links in them are missing from the PDF without a
warning, and a reference to a target in them makes the build fail (#235). This
milestone renders their markup and keeps the look of code blocks as it is today.

## Problem

- An image in a `parsed-literal` is replaced by its substitution name; the text of a
  footnote and the explanation of an abbreviation are missing. There is no warning.
- Math and raw Typst are printed as source.
- A reference to a target in such a place aborts the build with `label ... does not exist`.
- Sphinx's HTML and LaTeX output render all of this.

## Users

- Authors who build PDFs from Sphinx projects and use `parsed-literal` for commands or
  output with images, links, notes or emphasis, or markup in the caption of a code block.

## Success criteria

"Correct in the PDF" means: `sphinx-build -b typstpdf` exits 0 without a new warning,
the extracted text holds all text of the construct in source order, every image is
drawn, every note is printed exactly once, and every link and reference leads to its
target.

1. In a `parsed-literal`, each of these is correct in the PDF: an image through a
   substitution (plain, with a link, with a size, larger than the line), a footnote
   reference (also cited twice), a citation reference, `:abbr:`, strong, emphasis,
   literal, subscript, superscript, an external link, `:ref:`, `:doc:`, `:term:`,
   `:download:`, an inline target with and without a reference to it, math, a raw Typst
   role and a text substitution. In MyST, so is an image, a span and a literal with an
   id that is referenced.
2. The markup of criterion 1 is correct in the PDF in the captions of `code-block` and
   `literalinclude`, also with a user template that prints a list of code blocks. The
   list shows the caption with its markup, and the note is printed once, not in the list.
3. Criteria 1 and 2 hold in each of these places: paragraph level, list item, admonition
   with and without a title, topic, block quote, definition list, field list, option
   list, function description, figure legend, table cell, header cell of a table longer
   than a page, and footnote body.
4. A `parsed-literal` with markup looks like a code block of today: background, stripes,
   border, line numbers, highlighted lines, language badge, syntax colours and the
   indentation of wrapped lines are the same as for the same text without markup.
   Markup over several lines keeps the line breaks and the indentation of the source.
5. Code blocks without markup inside and captions of plain text are written to the
   `.typ` file byte for byte as at commit 2ede8b1ba75561c991a9ab34475ba8d4a161055d. The
   repository's documentation, `examples/basic` and `examples/advanced` keep their
   extracted PDF text.
6. `:download:` prints no "empty URL" warning anywhere in a document; its text is in the
   PDF as before. Other references without a URL still print the warning.
7. `CHANGELOG.md` has an entry for criteria 1 to 4 and one for criterion 6 under
   `## [Unreleased]`, `### Fixed`, readable without knowing the internals. The sentence
   that excepts `parsed-literal` blocks and code captions is gone, and the "One limit
   remains" sentence names captioned code blocks too.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC1 | adjacency | held-out | Two pieces of markup next to each other without a space, and markup at the start and at the end of a line, keep their order and get no extra space |
| E2 | SC1 | empty | held-out | A block that holds only markup, for example one image, is drawn; a block that holds only raw content for another format is drawn like an empty code block |
| E3 | SC1 | encoding | held-out | Private-use characters and quotes, backslashes, `#` and `$` in the author's text, inside and outside of markup, are in the PDF unchanged |
| E4 | SC2 | empty | held-out | With a template without a list of code blocks, captions show the same markup |
| E5 | SC3 | boundary | held-out | A note cited in a block at the end of a page is printed exactly once |
| E6 | SC4 | boundary | held-out | Strong text over two lines is strong on both lines, and a target over two lines has one label |
| E7 | SC4 | boundary | held-out | An image taller than a line makes its row higher and covers no other line |
| E8 | SC5 | none | dismissed | Comparison of two fixed versions |
| E9 | SC6 | none | dismissed | One fixed role; its two sides are in the criterion |
| E10 | SC7 | none | dismissed | Prose in one file |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | all | none | dismissed | Rendering fixes; nobody's data or safety is involved |

## Scope: in

- #235 with its comment: render all markup in `parsed-literal` ("1a") and in code-block captions ("2a").
- No "empty URL" warning for `:download:` in the whole document ("3a").
- A `parsed-literal` with a language set keeps today's highlighting, unlike in Sphinx ("4a").
- `CHANGELOG.md`: captioned code blocks in the "One limit remains" sentence ("6a").

## Scope: out (vetoes)

- `.. acks::` (#246) and the emphasis in `:samp:` and `:file:` (#247) — issues filed ("5a").
- #243 (figure, table and code block numbers in repeated table headers) and #245 (glossary entries with several terms).
- Changes to the bundled template, to the `@preview` package versions or to the names exported by `deps.typ`.
- A release or a version change.

## Constraints

- A project can replace `deps.typ` through `typst_dependencies` and the template through `typst_template`; emitted files must not need a new export or a changed template.
- Tests run on Linux and Windows in CI with only the `dev` extra, need no `dot` binary and assert no locale-dependent text. A test that needs MyST may skip without `myst-parser`.
- Compile time of documents without markup in code blocks stays the same; with it, about 10 % more is acceptable.
- Raw Typst in these places is executed as it is in a paragraph. Raw content written as Typst markup (`#strong[x]`) aborts the build there too.
- Labels and notes of a caption follow the rules of M005: a link to a target in a repeated place may lead to the line next to it.

## Current state (brownfield only)

- **What exists**: typsphinx 1.0.0; `visit_literal_block` and `visit_container` in `typsphinx/translator.py` use `astext()`. A prototype (146 lines) keeps codly, puts one private-use character per run of markup into the `raw()` text and replaces it through one show rule. It was correct on all 50 container pages and all 86 markup pages, and changed one of 989 `.typ` files, a caption with a citation.
- **Must not break**: code blocks without markup (criterion 5).
- **Doc-vs-code rulings**: DOCS-AUDIT queue 8 and 9 → fix-code, in scope through criteria 1, 2 and 7; queue 10 → fix-doc, in scope through criterion 7; queue 11 → accept-drift, tracked in #245.
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- Markup over several lines is split into one piece per line; an id must stay on one piece only.
- The placeholder method depends on Typst applying a text show rule inside codly's lines. Tests must count images, not only read text.
- Page breaks and footnote numbers change in documents that have images or notes in these places.

## Open questions

None.

## Corrections
