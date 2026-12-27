# Final Review — typsphinx

Reviewed HEAD: 9154bfed276b7eaae8840e78d8d96f7f61a03010
Overall verdict: pass

## Success criteria

### SC1 — In a `parsed-literal`, each of these is correct in the PDF: an image through a substitution (plain, with a link, with a size, larger than the line), a footnote reference (also cited twice), a citation reference, `:abbr:`, strong, emphasis, literal, subscript, superscript, an external link, `:ref:`, `:doc:`, `:term:`, `:download:`, an inline target with and without a reference to it, math, a raw Typst role and a text substitution. In MyST, so is an image, a span and a literal with an id that is referenced.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -W -E -b typstpdf <source> <output>` on an own page (walkthrough 1) with every construct of the criterion in `parsed-literal` blocks, and on an own MyST page; page viewed as PNG, images, text and links read with pymupdf and pypdf
- **Observed**: Exit 0, no warning. All text is there in source order. All 5 images are drawn: plain, linked, sized, 70 pt high, and alone in a block. Both notes are printed once, also the one cited twice. The links go to image.example, site.example, the notes, the citation, the section, the document and the glossary entry; the references to both targets lead to their lines. In MyST the image is drawn, and the links to the span and to the literal lead to their line. E1: bold, italic, literal, note and bold without a space between them print as `abcdef2gh`, and bold at the start and italic at the end of a line stand where they were written. E2: the block with one image shows it; the block with only raw LaTeX looks like an empty code block. E3: quotes, backslash, `#`, `$`, U+E000 and U+E001 are unchanged inside and outside of bold text. U+100000 is written unchanged to the `.typ` file; no font has a glyph for it, so the PDF shows the same box and the same extracted character as in a paragraph and as at 2ede8b1ba75561c991a9ab34475ba8d4a161055d.
- **Reference**: E1, E2, E3: tests/test_literal_markup_render_gate.py (`neighbours`, `only-an-image`, `test_left_out_content_leaves_an_empty_block`, `special-characters`, `test_private_use_characters_are_kept`), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (3418 passed, 7 skipped, 0 failed); .project/review/wave-1.cycle3.md SC1
- **Finding**: none
- **Fix direction**: none

### SC2 — The markup of criterion 1 is correct in the PDF in the captions of `code-block` and `literalinclude`, also with a user template that prints a list of code blocks. The list shows the caption with its markup, and the note is printed once, not in the list.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -W -E -b typstpdf <source> <output>` on an own page (walkthrough 3) with a `code-block` and a `literalinclude` caption that each hold image, bold, link, math, target, note, `:abbr:`, citation, `:ref:`, raw Typst and italic, with the bundled template and with a user template that prints a list of code blocks; pages viewed as PNG
- **Observed**: Exit 0 both times, no warning. The captions show all markup in order with the image, and each note stands once, at the foot of the page of its block. The list shows both captions with image, bold, math, raw Typst and italic, and holds no note text. References to the targets lead to the captions, and all other links to their targets, also from the list. E4: with the bundled template, which has no list of code blocks, the captions show the same markup.
- **Reference**: E4: tests/test_literal_markup_render_gate.py (holders `code-block` and `literalinclude` with the bundled template), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (3418 passed, 7 skipped, 0 failed); .project/review/wave-1.cycle3.md SC2
- **Finding**: none
- **Fix direction**: none

### SC3 — Criteria 1 and 2 hold in each of these places: paragraph level, list item, admonition with and without a title, topic, block quote, definition list, field list, option list, function description, figure legend, table cell, header cell of a table longer than a page, and footnote body.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -W -E -b typstpdf <source> <output>` on (a) an own page (walkthrough 4) with a `parsed-literal` and a captioned `code-block`, both with image, bold text, note and a referenced target, in 14 places: paragraph level, list item, titled admonition, note, topic, block quote, definition list, field list, option list, function, figure legend, table cell, header of a table over four pages, footnote body; (b) the reproduction of the previous finding: both blocks in a footnote body, at 48 heights (440 to 675 pt in steps of 5) for each of 13 citing places: paragraph, end of the paragraph, list item, admonition title, note, definition term, field, table header cell, `parsed-literal`, code caption, figure caption, heading, block quote; (c) both blocks in the main text at the same 48 heights; the documents of (b) also with the translator of ae256961f586b0a99c8b4f7e6220d7d3d5d0f1e4; pages viewed as PNG
- **Observed**: Exit 0, no warning. (a) Every block, caption and image is drawn in all 14 places; each of the 28 notes is printed once with the number of its mark; all 28 references lead to their targets; the header shows both blocks with images and the same note numbers on all four pages. (b) At 624 of 624 positions the outer note and both inner notes are printed exactly once; all images are drawn, and all 1248 references lead to the text of their target. The previous translator loses inner notes in the same documents at 26 positions, for example with a paragraph at 535, 540, 560, 565 and 570 pt, so the sweep covers the finding, and it is repaired. Viewed at 560 pt: the outer note with both blocks stands on the page of its mark, and the two inner notes stand on the next page. E5: in (c) each note is printed exactly once at 48 of 48 heights.
- **Reference**: E5: tests/test_literal_markup_render_gate.py (`note-at-page-end-*`, `test_note_at_the_end_of_a_page_is_printed_once`) and tests/test_nested_footnote_render_gate.py (`test_every_note_is_printed_once`), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (3418 passed, 7 skipped, 0 failed); .project/review/wave-4.cycle1.md SC3
- **Finding**: none
- **Fix direction**: none

### SC4 — A `parsed-literal` with markup looks like a code block of today: background, stripes, border, line numbers, highlighted lines, language badge, syntax colours and the indentation of wrapped lines are the same as for the same text without markup. Markup over several lines keeps the line breaks and the indentation of the source.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -W -E -b typstpdf <source> <output>` on an own page (walkthrough 2) with the same python text as `parsed-literal` without markup, as `parsed-literal` with bold text that begins inside a string, bold text over two lines, a link and an abbreviation, and as `code-block`, each with numbers from 7 on, a highlighted line and a wrapped line (numbers and highlighting set on the nodes by a hook in `conf.py`); page viewed as PNG, colour of each character read with pymupdf
- **Observed**: Exit 0. Background, stripes, border, numbers 7 to 12, highlighted line 8, badge, wrapping and the indentation of the wrapped line are the same in the blocks. 0 of 153 code characters have another colour than in the block without markup; only the bold weight and the added explanation differ. E6: the two source lines of the bold text are bold and keep their break and indentation, and the reference to a target over two lines leads to its first line. E7: the 70 pt image makes its row higher, and the lines above and below it are free.
- **Reference**: E6, E7: tests/test_literal_markup_render_gate.py (`markup-over-lines`, `test_emitted_code_of_markup_over_lines`, `test_tall_image_covers_no_other_line`), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (3418 passed, 7 skipped, 0 failed); .project/review/wave-1.cycle3.md SC4 (0 of 1120 blocks differ)
- **Finding**: none
- **Fix direction**: none

### SC5 — Code blocks without markup inside and captions of plain text are written to the `.typ` file byte for byte as at commit 2ede8b1ba75561c991a9ab34475ba8d4a161055d. The repository's documentation, `examples/basic` and `examples/advanced` keep their extracted PDF text.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -b typstpdf` (walkthrough 6) for `docs/source`, `examples/basic` and `examples/advanced` with the code of `git archive` 2ede8b1ba75561c991a9ab34475ba8d4a161055d and of the reviewed HEAD, the imported package checked by path; pypdf text and `diff -rq` of the output
- **Observed**: All builds exit 0. The extracted text is equal: documentation 163 pages, basic 4, advanced 9. All other output files, `.typ` files included, are identical. The documentation was built with both versions from one document tree, because its API page prints the docstrings of the imported package; with a tree of its own the old version prints its old docstrings there, and no other output file differs. The old code was in use: it fails on the own page of walkthrough 1 and on two sweep documents of SC3.
- **Reference**: fixture projects: .project/review/wave-4.cycle1.md T004/AC9 (204 projects, 1003 `.typ` files; only tests/fixtures/citation_caption_dangling_label_gate/index.typ differs, a caption with a citation, which is not plain text); no product file changed since its HEAD 8af80d96c277cd95e81d1b3eb8c4c0e0e9edfb2c
- **Finding**: none
- **Fix direction**: none

### SC6 — `:download:` prints no "empty URL" warning anywhere in a document; its text is in the PDF as before. Other references without a URL still print the warning.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -W -E -b typstpdf <source> <output>` on an own page (walkthrough 5) with `:download:` in a paragraph and in a `parsed-literal`; the same page with the code of 2ede8b1ba75561c991a9ab34475ba8d4a161055d; and, without `-W`, the page with an added reference node without a URL
- **Observed**: Exit 0 with `-W`, no warning, both texts in the PDF. The old code prints the warning for the download. The added reference still prints `Reference node has empty URL ... source: NOURL`, and the downloads next to it print none.
- **Reference**: tests/test_literal_markup_render_gate.py (`test_only_downloads_go_without_a_warning`), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (3418 passed, 7 skipped, 0 failed)
- **Finding**: none
- **Fix direction**: none

### SC7 — `CHANGELOG.md` has an entry for criteria 1 to 4 and one for criterion 6 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals. The sentence that excepts `parsed-literal` blocks and code captions is gone, and the "One limit remains" sentence names captioned code blocks too.

- **Verdict**: met
- **Check**: `git diff 2ede8b1ba75561c991a9ab34475ba8d4a161055d HEAD -- CHANGELOG.md`
- **Observed**: Under `## [Unreleased]`, `### Fixed` there is one entry on markup in `parsed-literal` blocks and code captions, one on `:download:`, and one on footnotes cited inside another footnote, all in the words of a user. The words that excepted these places are gone, and the sentence now reads "One limit remains: a captioned figure, table or code block in the header row of a table that is longer than a page ...". No entry of a released version changed.
- **Reference**: CHANGELOG.md:36, CHANGELOG.md:39, CHANGELOG.md:71, CHANGELOG.md:78, CHANGELOG.md:88
- **Finding**: none
- **Fix direction**: none
