# Final Review — reused full wave

Reviewed HEAD: 6264a7605d2f2118073977ac3b45f6815a71043b
Overall verdict: pass
Source review: .project/review/wave-1.cycle1.md
Source commit: 68a17e7ae410c976066ce93ba6bf4ca76ad4fee6

## Success criteria

### SC1 — A glossary entry with several terms is correct in the PDF. Each term stands on its own line at the left edge, in source order, above the one definition. This holds with `:sorted:`, with an index key (`term : key`) and in the MyST `{glossary}` directive. A `:term:` reference to each term leads to that term, and a term may hold a footnote reference, citation, image, link, strong, emphasis, literal and an inline target.

- **Verdict**: met
- **Check**: `python -m sphinx -b typstpdf` — Built own pages: three terms with a note, an image and a `:samp:` literal, `:sorted:`, an index key, a citation, an inline target, glossaries inside a definition and inside a footnote cited by a term, and the MyST `glossary` class; read the rendered pages and resolved the links
- **Observed**: Each term is on its own line at the left edge above one definition, in order; 4 of 4 images drawn, each note once with the same number everywhere, `:term:` links lead to the line of their term
- **Reference**: .project/review/wave-1.cycle1.md — SC1; evidence: E1 `note-in-all-terms`, E2 `no-definition`, E3 `glossary-in-glossary` and `glossary-in-option-list` in `tests/test_terms_acks_samp_render_gate.py` passed (recorded isolated Verify in the T001 Log and `.project/build/verify-ledger.jsonl` (exit 0, 1761 passed)); MyST `{glossary}` directive by the `glossary-*-myst` cases; own pages agree.
- **Finding**: none
- **Fix direction**: none
- **Surface**: typstpdf PDF output

### SC2 — In MyST, a term with several definitions shows all of them in order, in a definition list and in one with the `glossary` class.

- **Verdict**: met
- **Check**: `python -m sphinx -b typstpdf` — Built an own MyST page: a term with code block, table, list, two paragraphs with an image, a comment and a last paragraph as definitions, a term with a nested definition list, and one term with the `glossary` class
- **Observed**: All definitions printed in order below their term, the nested terms keep theirs, the comment leaves nothing, the note cited in two definitions is printed once
- **Reference**: .project/review/wave-1.cycle1.md — SC2; evidence: E4 `myst-two-definitions-each` and all `definitions-*` cases in `tests/test_terms_acks_samp_render_gate.py` passed (recorded isolated Verify in the T001 Log and `.project/build/verify-ledger.jsonl` (exit 0, 1761 passed)); own page agrees.
- **Finding**: none
- **Fix direction**: none
- **Surface**: typstpdf PDF output

### SC3 — The items of `.. acks::` are correct in the PDF with each of these: footnote reference (also cited twice), citation, strong, emphasis, literal, subscript, superscript, external link, `:ref:`, `:abbr:`, image, math, a raw Typst role, and an inline target with and without a reference to it. The items form one sentence as today ("Ann, Bob."). Only a list with an item that holds more than paragraphs, for example a nested list, is printed as a bullet list.

- **Verdict**: met
- **Check**: `python -m sphinx -b typstpdf` — Built own `acks` lists with quotes, emphasis and bold over source lines, math, raw Typst, subscript, superscript, abbreviation, `:ref:` to the list and to an item, an inline target, two paragraphs with the same note, a comment and an image; one with a nested list, one with a block image, one in MyST
- **Observed**: One sentence with its markup and a period; 3 of 3 images, the note once; three references from the text lead to the sentence; only the lists with a nested list or a block image are bullet lists; the empty item is left out
- **Reference**: .project/review/wave-1.cycle1.md — SC3; evidence: E5 `acks-empty-items`, E6 `acks-one-item` and `acks-paragraphs`, and all `acks-*` cases in `tests/test_terms_acks_samp_render_gate.py` passed (recorded isolated Verify in the T001 Log and `.project/build/verify-ledger.jsonl` (exit 0, 1761 passed)); own pages agree. No path of `visit_acks` found that loses content.
- **Finding**: none
- **Fix direction**: none
- **Surface**: typstpdf PDF output

### SC4 — The variable part of `:samp:` and `:file:` is italic in the PDF with the default template: in running text, a heading, a caption, a table cell, link text, a definition term, a `parsed-literal` and MyST. The rest of the literal looks as today, the extracted text is the same as today, and a template that draws a box around inline code draws one box around the whole literal.

- **Verdict**: met
- **Check**: `python -m sphinx -b typstpdf` — Built `:samp:` and `:file:` in 29 places, among them heading, contents page, captions, header and body cells, term and `parsed-literal`, plus MyST; read the font of each character; built one page with the default template and five others, one of which boxes inline code
- **Observed**: The variable part is in the oblique mono font in every place, the rest upright; the box template draws one box per literal, in a narrow cell too, with the same line breaks as a plain literal; text unchanged
- **Reference**: .project/review/wave-1.cycle1.md — SC4; evidence: E7 `samp-positions`, E8 `samp-looks-like-code-special`, E9 `samp-looks-like-code-long` and `samp-over-source-lines` in `tests/test_terms_acks_samp_render_gate.py` passed (recorded isolated Verify in the T001 Log and `.project/build/verify-ledger.jsonl` (exit 0, 1761 passed)), link text by the `myst-samp-in-link` cases; upright text in emphasis and classifiers is a warning, as SC4 does not name them.
- **Finding**: none
- **Fix direction**: none
- **Surface**: typstpdf PDF output

### SC5 — Criteria 1, 3 and 4 hold in each of these places: paragraph level, list item, admonition with and without a title, topic, block quote, definition list, field list, option list, function description, figure legend, table cell, header cell of a table longer than a page, and footnote body.

- **Verdict**: met
- **Check**: `python -m sphinx -b typstpdf` — Built one block with a glossary entry of three terms, an `acks` list and `:samp:` literals, with images, one shared note and referenced targets, in 14 places: each of SC5 and a nested one; a header with glossary and `acks` over four pages; sweep of 49 positions near the page end for four shapes
- **Observed**: In every place 2 images (3 in the figure legend), the note once, 3 literals in italics and references to their lines; the header has both images and all text on each page and one note; no note lost or doubled in the sweep
- **Reference**: .project/review/wave-1.cycle1.md — SC5; evidence: E10 `test_note_at_the_end_of_a_page_is_printed_once` and all `place-*` cases in `tests/test_terms_acks_samp_render_gate.py` passed (recorded isolated Verify in the T001 Log and `.project/build/verify-ledger.jsonl` (exit 0, 1761 passed)); own pages agree.
- **Finding**: none
- **Fix direction**: none
- **Surface**: typstpdf PDF output

### SC6 — Glossary entries with one term, definition lists with one definition per term, `.. acks::` lists of plain names, and literals without a variable part are written to the `.typ` file byte for byte as at commit 9635b66f73726bc9a4e9357ef40377c90ffc6deb. So are the repository's documentation, `examples/basic` and `examples/advanced`.

- **Verdict**: met
- **Check**: `python -m sphinx -b typst` — Ran the `typst` builder with commit 9635b66f73726bc9a4e9357ef40377c90ffc6deb and with the reviewed code over `docs/source`, `examples/basic`, `examples/advanced`, the fixture projects, and an own project of one-term glossaries, plain definition lists, `acks` of plain names and plain literals; compared all files
- **Observed**: Documentation and both examples (29 `.typ` files) and the own project are identical; of the 984 `.typ` files of the examples and fixtures only `remaining_nodes_render_gate/acks/index.typ` differs, whose source has emphasis and a literal in an item
- **Reference**: .project/review/wave-1.cycle1.md — SC6; evidence: Byte comparison repeated independently with the result of the Log. The doctree is not changed: `html` and `typstpdf` from one cache give the same files in both orders.
- **Finding**: none
- **Fix direction**: none
- **Surface**: typstpdf PDF output

### SC7 — `CHANGELOG.md` has one entry for each of criteria 1 to 4 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals.

- **Verdict**: met
- **Check**: none
- **Observed**: `CHANGELOG.md`, Unreleased, Fixed: one entry each for terms, MyST definitions, `acks` and the variable part, in user words; every statement (sentence form, bullet list for a nested list, raw Typst runs, italics) matches the pages built here.
- **Reference**: .project/review/wave-1.cycle1.md — SC7
- **Finding**: none
- **Fix direction**: none
