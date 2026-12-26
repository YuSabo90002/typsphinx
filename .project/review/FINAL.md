# Final Review — typsphinx

Reviewed HEAD: ae256961f586b0a99c8b4f7e6220d7d3d5d0f1e4
Overall verdict: blocked

## Success criteria

### SC1 — In a `parsed-literal`, each of these is correct in the PDF: an image through a substitution (plain, with a link, with a size, larger than the line), a footnote reference (also cited twice), a citation reference, `:abbr:`, strong, emphasis, literal, subscript, superscript, an external link, `:ref:`, `:doc:`, `:term:`, `:download:`, an inline target with and without a reference to it, math, a raw Typst role and a text substitution. In MyST, so is an image, a span and a literal with an id that is referenced.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -W -E -b typstpdf <source> <output>` on an own page (walkthrough 1) with every construct of the criterion in `parsed-literal` blocks, and an own MyST page; page viewed as PNG, images, notes and links read with pypdf
- **Observed**: Exit 0, no warning. All text is there in source order; all 5 images are drawn (plain, linked, sized, 90 pt high, alone in a block); both notes are printed once, also the one cited twice. Links go to image.example, site.example, the notes, the citation, the section, the document and the glossary entry; the references to the inline targets lead to the lines of their targets. In MyST the image is drawn and the links to the span and to the literal lead to their line. E1: bold, italic, note and literal without a space between them print as `abcd2ef`. E2: the block with one image shows it, the block with only raw LaTeX is an empty code block. E3: quotes, backslash, `#`, `$`, U+E000 and U+100000 are unchanged inside and outside of bold text.
- **Reference**: E1, E2, E3: tests/test_literal_markup_render_gate.py (`neighbours`, `only-an-image`, `test_left_out_content_leaves_an_empty_block`, `special-characters`, `test_private_use_characters_are_kept`), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (3355 passed, 7 skipped, 0 failed); .project/review/wave-1.cycle3.md SC1
- **Finding**: none
- **Fix direction**: none

### SC2 — The markup of criterion 1 is correct in the PDF in the captions of `code-block` and `literalinclude`, also with a user template that prints a list of code blocks. The list shows the caption with its markup, and the note is printed once, not in the list.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -W -E -b typstpdf <source> <output>` on an own page (walkthrough 3) with a `code-block` and a `literalinclude` caption that each hold image, note, bold, link, math, target, `:abbr:`, citation, `:ref:` and raw Typst, with the bundled template and with a user template that prints a list of code blocks; pages viewed as PNG
- **Observed**: Exit 0 both times, no warning. The captions show all markup in order with the image; each note stands once, below the page of its block. The list shows both captions with image, bold text, math and links, and holds no note. The references lead to the captions. E4: with the bundled template, which has no list, the captions show the same markup.
- **Reference**: E4: tests/test_literal_markup_render_gate.py (holders `code-block` and `literalinclude`), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (3355 passed, 7 skipped, 0 failed); .project/review/wave-1.cycle3.md SC2
- **Finding**: none
- **Fix direction**: none

### SC3 — Criteria 1 and 2 hold in each of these places: paragraph level, list item, admonition with and without a title, topic, block quote, definition list, field list, option list, function description, figure legend, table cell, header cell of a table longer than a page, and footnote body.

- **Verdict**: not-met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -W -E -b typstpdf <source> <output>` on an own page (walkthrough 4) with a `parsed-literal` and a captioned `code-block`, both with image, note, bold text and a referenced target, in 14 places: paragraph level, list item, titled admonition, note, topic, block quote, definition list, field list, option list, function, figure legend, table cell, footnote body and the header of a table over three pages; then the footnote body case at 40 positions on the page and the same case in plain Typst
- **Observed**: Exit 0, no warning. In 13 places everything is drawn, each note is printed once, the references lead to their targets, and the header shows both blocks with images and the same note numbers on all three pages. In the footnote body the blocks, images and marks 26 and 27 are drawn, but the notes 26 and 27 are not printed on any page, and the links of these marks lead to the top of page 1. The citing mark stood near the end of its page. E5: blocks in the main text keep each note exactly once at 80 of 80 own positions; blocks in a footnote body lose one or both notes at 3 of 40 positions.
- **Reference**: E5: tests/test_literal_markup_render_gate.py (`note-at-page-end-*`, `test_note_at_the_end_of_a_page_is_printed_once`), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (3355 passed, 7 skipped, 0 failed); these cases have no block in a footnote body, and `PLACES["footnote-body"]` is built at one position only. Emitted form: `visit_footnote_reference` in typsphinx/translator.py writes the inner `#footnote({...})` inside the outer one
- **Finding**: When a footnote body holds a block with a note and the footnote is cited near the end of a page, the notes of the block are missing from the PDF without a warning. The criterion names the footnote body, asks that every note is printed exactly once, and E5 extends this to the end of a page. Reproduction: `.. raw:: typst` with `block(height: 500pt)[f]`, then `holder [#hold]_`, and a note `[#hold]` that holds `holder text`, a `parsed-literal` with an image, `[#p]_`, bold text and a target, and a `code-block` whose caption holds the same with `[#c]_`: neither inner note is printed (at 480pt only one). Origin: Typst 0.15.2 itself drops a footnote inside a footnote there (plain Typst without typsphinx: 12 of 130 positions), and a note cited in a plain paragraph of a footnote body is lost in the same way, at 2ede8b1ba75561c991a9ab34475ba8d4a161055d too. So this milestone did not introduce the defect, and no intent line excepts it
- **Fix direction**: Emit the notes cited in a footnote body behind the outer footnote in the main text, and only refer to them inside: `#footnote[... #footnote(<a>) ...]#place({show footnote: none; [#footnote[...]<a>]})`, the form that captions already use. In plain Typst it lost no note at 130 of 130 positions where the nested form lost 12. Add a gate case with a block in a footnote body at several positions near the end of a page. Alternatively the user can except nested notes at the end of a page through a correction of the intent

### SC4 — A `parsed-literal` with markup looks like a code block of today: background, stripes, border, line numbers, highlighted lines, language badge, syntax colours and the indentation of wrapped lines are the same as for the same text without markup. Markup over several lines keeps the line breaks and the indentation of the source.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -W -E -b typstpdf <source> <output>` on an own page (walkthrough 2) with the same python text as `parsed-literal` without markup, as `parsed-literal` with bold text, bold text over two lines, a link and an abbreviation, and as `code-block`, each with numbers from 7 on, a highlighted line and a wrapped line; page viewed as PNG, colour of each character read with pymupdf
- **Observed**: Exit 0. Background, stripes, border, numbers 7 to 13, highlighted line 8, badge, wrapping and indentation are the same in the three blocks; 0 of 201 characters have another colour than in the block without markup; only the bold weight and the explanation differ. E6: `return text` and `yield None` are bold on both lines and keep their indentation, and a reference to a target over two lines leads to its line. E7: the 90 pt image makes its row higher, and the lines above and below it are free.
- **Reference**: E6, E7: tests/test_literal_markup_render_gate.py (`markup-over-lines`, `test_emitted_code_of_markup_over_lines`, `test_tall_image_covers_no_other_line`), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (3355 passed, 7 skipped, 0 failed); .project/review/wave-1.cycle3.md SC4 (0 of 1120 blocks differ)
- **Finding**: none
- **Fix direction**: none

### SC5 — Code blocks without markup inside and captions of plain text are written to the `.typ` file byte for byte as at commit 2ede8b1ba75561c991a9ab34475ba8d4a161055d. The repository's documentation, `examples/basic` and `examples/advanced` keep their extracted PDF text.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -E -b typstpdf` (walkthrough 6) for `docs/source`, `examples/basic` and `examples/advanced` with the code of `git archive` 2ede8b1ba75561c991a9ab34475ba8d4a161055d and of the reviewed HEAD; pypdf text and `diff -rq` of the output
- **Observed**: All builds exit 0. The extracted text is equal: documentation 163 pages (with a document tree of its own and with a shared one), basic 4, advanced 9. All other output files, `.typ` files included, are identical for both examples and, with the shared tree, for the documentation. The old code was in use: it fails on the own pages of walkthroughs 1, 3 and 4.
- **Reference**: fixture projects: .project/review/wave-1.cycle3.md SC5 (763 `.typ` files, 1 differs, a caption with a citation, which is not plain text); no product file changed since its reviewed HEAD 1731566b0483798aa2df47d82fb8348b863e779b
- **Finding**: none
- **Fix direction**: none

### SC6 — `:download:` prints no "empty URL" warning anywhere in a document; its text is in the PDF as before. Other references without a URL still print the warning.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -W -E -b typstpdf <source> <output>` on an own page (walkthrough 5) with `:download:` in a paragraph and in a `parsed-literal`; the same page with the code of 2ede8b1ba75561c991a9ab34475ba8d4a161055d; and a page with a reference node without a URL next to a `:download:`
- **Observed**: Exit 0 with `-W`, no warning, both texts in the PDF; the old code prints the warning for the download. The other reference still prints `Reference node has empty URL ... source: first`, the download next to it prints none.
- **Reference**: tests/test_literal_markup_render_gate.py (`test_only_downloads_go_without_a_warning`), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (3355 passed, 7 skipped, 0 failed)
- **Finding**: none
- **Fix direction**: none

### SC7 — `CHANGELOG.md` has an entry for criteria 1 to 4 and one for criterion 6 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals. The sentence that excepts `parsed-literal` blocks and code captions is gone, and the "One limit remains" sentence names captioned code blocks too.

- **Verdict**: met
- **Check**: `git diff 2ede8b1ba75561c991a9ab34475ba8d4a161055d HEAD -- CHANGELOG.md`
- **Observed**: Under `## [Unreleased]`, `### Fixed` there is one entry on markup in `parsed-literal` blocks and code captions and one on `:download:`, both in the words of a user. The words that excepted these places are gone, and the sentence now reads "One limit remains: a captioned figure, table or code block in the header row of a table that is longer than a page ...".
- **Reference**: CHANGELOG.md:36, CHANGELOG.md:39, CHANGELOG.md:75, CHANGELOG.md:85
- **Finding**: none
- **Fix direction**: none
