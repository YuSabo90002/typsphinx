# Intent — typsphinx

Lane: quick   <!-- one deliverable-sized task in one wave, no open questions -->

Review panel: off

Finding skeptics: off

Surfaces: typstpdf PDF output

## Summary

Three constructs lose content in the PDF without a warning. A glossary entry with
several terms shows only the last one (#245), the items of `.. acks::` lose their markup
(#246), and the variable part of `:samp:` and `:file:` is not emphasized (#247). This
milestone prints all of it, and also all definitions of a MyST term that has several.

## Problem

- Each term of a glossary entry replaces the one before it. A `:term:` reference to a
  lost term aborts the build with `label ... does not exist`.
- In `.. acks::`, the text of a footnote, images, links and bold text are missing, and a
  reference to a target in an item aborts the build.
- `:samp:` and `:file:` remove the braces around the variable part, and nothing else
  marks it, so the reader cannot see what to replace.
- In MyST, all definitions of a term after the first are missing.
- Sphinx's HTML output shows all of this.

## Users

- Authors who build PDFs from Sphinx projects and use glossaries, lists of
  contributors, `:samp:` or `:file:`, or MyST definition lists.

## Success criteria

"Correct in the PDF" means: `sphinx-build -b typstpdf` exits 0 without a new warning,
the extracted text holds all text of the construct in source order, every image is
drawn, every note is printed exactly once, and every link and reference leads to its
target.

1. A glossary entry with several terms is correct in the PDF. Each term stands on its
   own line at the left edge, in source order, above the one definition. This holds with
   `:sorted:`, with an index key (`term : key`) and in the MyST `{glossary}` directive.
   A `:term:` reference to each term leads to that term, and a term may hold a footnote
   reference, citation, image, link, strong, emphasis, literal and an inline target.
2. In MyST, a term with several definitions shows all of them in order, in a definition
   list and in one with the `glossary` class.
3. The items of `.. acks::` are correct in the PDF with each of these: footnote reference
   (also cited twice), citation, strong, emphasis, literal, subscript, superscript,
   external link, `:ref:`, `:abbr:`, image, math, a raw Typst role, and an inline target
   with and without a reference to it. The items form one sentence as today
   ("Ann, Bob."). Only a list with an item that holds more than paragraphs, for example
   a nested list, is printed as a bullet list.
4. The variable part of `:samp:` and `:file:` is italic in the PDF with the default
   template: in running text, a heading, a caption, a table cell, link text, a
   definition term, a `parsed-literal` and MyST. The rest of the literal looks as today,
   the extracted text is the same as today, and a template that draws a box around
   inline code draws one box around the whole literal.
5. Criteria 1, 3 and 4 hold in each of these places: paragraph level, list item,
   admonition with and without a title, topic, block quote, definition list, field list,
   option list, function description, figure legend, table cell, header cell of a table
   longer than a page, and footnote body.
6. Glossary entries with one term, definition lists with one definition per term,
   `.. acks::` lists of plain names, and literals without a variable part are written to
   the `.typ` file byte for byte as at commit
   9635b66f73726bc9a4e9357ef40377c90ffc6deb. So are the repository's documentation,
   `examples/basic` and `examples/advanced`.
7. `CHANGELOG.md` has one entry for each of criteria 1 to 4 under `## [Unreleased]`,
   `### Fixed`, readable without knowing the internals.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC1 | adjacency | held-out | The same note cited in several terms of an entry and in its definition is printed once, with the same number at each place |
| E2 | SC1 | empty | held-out | An entry with several terms and no definition shows all its terms |
| E3 | SC1 | adjacency | held-out | A glossary in the definition of another glossary's entry, and an option list whose description holds a glossary, keep their own terms and print none twice |
| E4 | SC2 | ordering | held-out | Two terms after each other with two definitions each keep their definitions apart and in source order |
| E5 | SC3 | empty | held-out | An empty item is left out without a stray comma, and a comment in an item is not printed |
| E6 | SC3 | boundary | held-out | A list with one item prints that item and a period; an item with two paragraphs stays in the sentence |
| E7 | SC4 | boundary | held-out | The variable part may be first, last, the whole text or occur several times; escaped braces are printed as braces and are not a variable part |
| E8 | SC4 | encoding | held-out | Quotes, backslashes, `#`, `$` and Japanese text, inside and outside of the variable part, are in the PDF unchanged. A script or a font without italics shows no difference |
| E9 | SC4 | boundary | held-out | A literal with a variable part that is longer than a line, or that wraps in the source, is printed once and wraps like one without a variable part |
| E10 | SC5 | boundary | held-out | A note cited in a glossary term or in an acks item at the end of a page is printed exactly once |
| E11 | SC6 | none | dismissed | Comparison of two fixed versions |
| E12 | SC7 | none | dismissed | Prose in one file |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | all | none | dismissed | Rendering fixes; nobody's data or safety is involved |

## Scope: in

- #245, #246 and #247.
- `.. acks::` stays one sentence and keeps its markup ("1a").
- Italics for the variable part of `:samp:` and `:file:` ("2a").
- MyST terms with several definitions ("3a").

## Scope: out (vetoes)

- #249 (a block in a single `:param:`, `:returns:` or `:raises:` aborts the build) — issue filed, next milestone ("4a").
- #250 (an inline literal that wraps in the source prints a line break) — issue filed ("5a").
- #243 (figure, table and code block numbers in repeated table headers).
- Keeping all terms of an entry, or a term and its definition, on one page.
- Changes to the bundled template, to the `@preview` package versions or to the names exported by `deps.typ`.
- A release or a version change.

## Constraints

- A project can replace `deps.typ` through `typst_dependencies` and the template through `typst_template`; emitted files must not need a new export or a changed template.
- Tests run on Linux and Windows in CI with only the `dev` extra, need no `dot` binary and assert no locale-dependent text. A test that needs MyST may skip without `myst-parser`.
- Raw Typst in an acks item is executed as it is in a paragraph.
- "Function description" in criterion 5 means the body of the description, not a single `:param:` field (#249).
- Labels and notes in repeated places follow the rules of M005: a link to a target in a repeated place may lead to the line next to it.

## Current state (brownfield only)

- **What exists**: typsphinx 1.0.0; `depart_term` keeps one term, `visit_acks` and `visit_literal` in `typsphinx/translator.py` use `astext()`. A prototype (92 lines added) was correct in 61 of 63 container cases, the other 2 abort because of #249, and changed one of 999 `.typ` files of the repository, a test fixture for acks with markup.
- **Must not break**: the output named in criterion 6.
- **Doc-vs-code rulings**: DOCS-AUDIT queue 12 and 13 → fix-code, in scope through criteria 1 and 3; queue 11 → its accept-drift ends with the fix of #245.
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- A test of `:samp:` has to read the font of the variable part, because the text does not change.
- `test_remaining_nodes_render_gate.py` pins one acks sentence without its markup; this assertion has to change.
- Page breaks and footnote numbers change in documents that have images or notes in these places.

## Open questions

None.

## Corrections
