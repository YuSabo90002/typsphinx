# Review — wave 1, cycle 1

Reviewed HEAD: 68a17e7ae410c976066ce93ba6bf4ca76ad4fee6
Review scope: final

Wave verdict: pass
Cycle: 1
Depth: full
Tasks reviewed: 1

Inspection mode: landing e2f94b300169484ea1fc940697d65ce2b51f2d06, whose parent is the recorded base e1ebe9f13a033f7e76bc5eef6b5e380db2799ae2; the reviewed HEAD adds only the verify ledger, so the product files are those of the landing.

## T001 — Print all glossary terms, the markup of acks lists and the variable part of samp and file: pass

- ✅ T001/AC1 — `tests/test_terms_acks_samp_render_gate.py` `term_case`, `glossary_case` and `test_everything_is_in_the_pdf` check left edge, order, images, notes and the target line of each link; recorded isolated Verify in the T001 Log and `.project/build/verify-ledger.jsonl` (exit 0, 1761 passed). Own nested documents agree.
- ✅ T001/AC2 — `myst_definition_case` covers six kinds of definitions, each plain, with the `glossary` class and in a list item; own page with code, table, list, two paragraphs, comment and nested list shows all in order.
- ✅ T001/AC3 — `acks_case` over all `KINDS`, and the `acks-with-` cases for the bullet list; passed in the recorded Verify.
- ✅ T001/AC4 — `samp_case` and `marked()` read the font per character, `test_a_template_draws_one_box_around_a_literal` counts boxes, `test_literal_with_a_variable_part_looks_like_one_without` compares the rest; the Log records the page comparison before and after.
- ✅ T001/AC5 — `place_case` is the product of all `PLACES` (every place of SC5 and more) with glossary, acks and `:samp:`, each with image, note and referenced target.
- ✅ T001/AC6 — the Log records 1003 `.typ` files with one named difference; repeated here over 203 projects with 984 `.typ` files on each side, the same single file differs.
- ✅ T001/AC7 — `CHANGELOG.md` under Unreleased, Fixed: four new entries, no released entry changed.
- ✅ T001/AC8 — E1: case `note-in-all-terms`, passed in the recorded Verify.
- ✅ T001/AC9 — E2: case `no-definition` and `test_emitted_code_of_terms`, passed.
- ✅ T001/AC10 — E3: cases `glossary-in-glossary` and `glossary-in-option-list`, passed.
- ✅ T001/AC11 — E4: case `myst-two-definitions-each`, passed.
- ✅ T001/AC12 — E5: case `acks-empty-items`, passed.
- ✅ T001/AC13 — E6: cases `acks-one-item` and `acks-paragraphs`, passed.
- ✅ T001/AC14 — E7: case `samp-positions`, passed.
- ✅ T001/AC15 — E8: case `samp-looks-like-code-special` and `test_special_characters_are_in_the_code`, passed.
- ✅ T001/AC16 — E9: cases `samp-looks-like-code-long` and `samp-over-source-lines`, passed; the Log records equal line breaks.
- ✅ T001/AC17 — E10: `test_note_at_the_end_of_a_page_is_printed_once` over 30 positions for five shapes, passed; own sweep of 49 positions for four other shapes found no lost or doubled note.
- ✅ T001/AC18 — the Log records 247 of 273 tests of the new gate failing with the base translator.
- ✅ T001/AC19 — black, ruff and mypy ran in the recorded Verify, exit 0.

Warnings (non-blocking):
- A literal of another extension that holds a second literal, or a note whose text has a literal, now aborts the PDF build with `maximum show rule depth exceeded` (`typsphinx/translator.py`, `_add_literal_with_markup`: the local `show raw.line` rule also applies to `raw()` in its own content). The base built the same document, but lost the note. Reproduced with literals made by a small `conf.py` hook. Not a blocker: SC4 is about `:samp:` and `:file:`, whose only markup is emphasis; the docutils, Sphinx and MyST literal creators read here put no such content into a literal; SC6 is read as literals without child markup, as the task Approach says. Possible fix: let the rule print the markup only for its own line, by comparing the text of the line, and return other lines unchanged.
- Inside emphasis (MyST) and in a classifier the variable part is upright and the rest italic. SC4 does not name these places and the part stays distinguishable. In the definition term itself it is italic.
- A template that replaces the literal by `it.text`, or has a rule on `raw.line`, shows no italics or does not reach these literals. SC4 asks for italics with the default template only; text and line breaks stay correct with both.

Contract violations (blocking):
- none: the landing changes only declared files and its task file.

Changed assertions: `TestAcks::test_single_paragraph_sentences` now pins the markup that the source has, and the PDF text assertion next to it is unchanged; the other gates only gained cases. Windows, by reading: explicit utf-8, `Path` joins, a list as command, no locale text, missing glyphs handled; nothing found that would fail there.

## Intent coverage

### SC1 — A glossary entry with several terms is correct in the PDF. Each term stands on its own line at the left edge, in source order, above the one definition. This holds with `:sorted:`, with an index key (`term : key`) and in the MyST `{glossary}` directive. A `:term:` reference to each term leads to that term, and a term may hold a footnote reference, citation, image, link, strong, emphasis, literal and an inline target.: pass
- ✅ E1 `note-in-all-terms`, E2 `no-definition`, E3 `glossary-in-glossary` and `glossary-in-option-list` in `tests/test_terms_acks_samp_render_gate.py` passed (recorded isolated Verify in the T001 Log and `.project/build/verify-ledger.jsonl` (exit 0, 1761 passed)); MyST `{glossary}` directive by the `glossary-*-myst` cases; own pages agree.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -b typstpdf` — Built own pages: three terms with a note, an image and a `:samp:` literal, `:sorted:`, an index key, a citation, an inline target, glossaries inside a definition and inside a footnote cited by a term, and the MyST `glossary` class; read the rendered pages and resolved the links
- **Observed**: Each term is on its own line at the left edge above one definition, in order; 4 of 4 images drawn, each note once with the same number everywhere, `:term:` links lead to the line of their term

### SC2 — In MyST, a term with several definitions shows all of them in order, in a definition list and in one with the `glossary` class.: pass
- ✅ E4 `myst-two-definitions-each` and all `definitions-*` cases in `tests/test_terms_acks_samp_render_gate.py` passed (recorded isolated Verify in the T001 Log and `.project/build/verify-ledger.jsonl` (exit 0, 1761 passed)); own page agrees.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -b typstpdf` — Built an own MyST page: a term with code block, table, list, two paragraphs with an image, a comment and a last paragraph as definitions, a term with a nested definition list, and one term with the `glossary` class
- **Observed**: All definitions printed in order below their term, the nested terms keep theirs, the comment leaves nothing, the note cited in two definitions is printed once

### SC3 — The items of `.. acks::` are correct in the PDF with each of these: footnote reference (also cited twice), citation, strong, emphasis, literal, subscript, superscript, external link, `:ref:`, `:abbr:`, image, math, a raw Typst role, and an inline target with and without a reference to it. The items form one sentence as today ("Ann, Bob."). Only a list with an item that holds more than paragraphs, for example a nested list, is printed as a bullet list.: pass
- ✅ E5 `acks-empty-items`, E6 `acks-one-item` and `acks-paragraphs`, and all `acks-*` cases in `tests/test_terms_acks_samp_render_gate.py` passed (recorded isolated Verify in the T001 Log and `.project/build/verify-ledger.jsonl` (exit 0, 1761 passed)); own pages agree. No path of `visit_acks` found that loses content.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -b typstpdf` — Built own `acks` lists with quotes, emphasis and bold over source lines, math, raw Typst, subscript, superscript, abbreviation, `:ref:` to the list and to an item, an inline target, two paragraphs with the same note, a comment and an image; one with a nested list, one with a block image, one in MyST
- **Observed**: One sentence with its markup and a period; 3 of 3 images, the note once; three references from the text lead to the sentence; only the lists with a nested list or a block image are bullet lists; the empty item is left out

### SC4 — The variable part of `:samp:` and `:file:` is italic in the PDF with the default template: in running text, a heading, a caption, a table cell, link text, a definition term, a `parsed-literal` and MyST. The rest of the literal looks as today, the extracted text is the same as today, and a template that draws a box around inline code draws one box around the whole literal.: pass
- ✅ E7 `samp-positions`, E8 `samp-looks-like-code-special`, E9 `samp-looks-like-code-long` and `samp-over-source-lines` in `tests/test_terms_acks_samp_render_gate.py` passed (recorded isolated Verify in the T001 Log and `.project/build/verify-ledger.jsonl` (exit 0, 1761 passed)), link text by the `myst-samp-in-link` cases; upright text in emphasis and classifiers is a warning, as SC4 does not name them.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -b typstpdf` — Built `:samp:` and `:file:` in 29 places, among them heading, contents page, captions, header and body cells, term and `parsed-literal`, plus MyST; read the font of each character; built one page with the default template and five others, one of which boxes inline code
- **Observed**: The variable part is in the oblique mono font in every place, the rest upright; the box template draws one box per literal, in a narrow cell too, with the same line breaks as a plain literal; text unchanged

### SC5 — Criteria 1, 3 and 4 hold in each of these places: paragraph level, list item, admonition with and without a title, topic, block quote, definition list, field list, option list, function description, figure legend, table cell, header cell of a table longer than a page, and footnote body.: pass
- ✅ E10 `test_note_at_the_end_of_a_page_is_printed_once` and all `place-*` cases in `tests/test_terms_acks_samp_render_gate.py` passed (recorded isolated Verify in the T001 Log and `.project/build/verify-ledger.jsonl` (exit 0, 1761 passed)); own pages agree.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -b typstpdf` — Built one block with a glossary entry of three terms, an `acks` list and `:samp:` literals, with images, one shared note and referenced targets, in 14 places: each of SC5 and a nested one; a header with glossary and `acks` over four pages; sweep of 49 positions near the page end for four shapes
- **Observed**: In every place 2 images (3 in the figure legend), the note once, 3 literals in italics and references to their lines; the header has both images and all text on each page and one note; no note lost or doubled in the sweep

### SC6 — Glossary entries with one term, definition lists with one definition per term, `.. acks::` lists of plain names, and literals without a variable part are written to the `.typ` file byte for byte as at commit 9635b66f73726bc9a4e9357ef40377c90ffc6deb. So are the repository's documentation, `examples/basic` and `examples/advanced`.: pass
- ✅ Byte comparison repeated independently with the result of the Log. The doctree is not changed: `html` and `typstpdf` from one cache give the same files in both orders.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -b typst` — Ran the `typst` builder with commit 9635b66f73726bc9a4e9357ef40377c90ffc6deb and with the reviewed code over `docs/source`, `examples/basic`, `examples/advanced`, the fixture projects, and an own project of one-term glossaries, plain definition lists, `acks` of plain names and plain literals; compared all files
- **Observed**: Documentation and both examples (29 `.typ` files) and the own project are identical; of the 984 `.typ` files of the examples and fixtures only `remaining_nodes_render_gate/acks/index.typ` differs, whose source has emphasis and a literal in an item

### SC7 — `CHANGELOG.md` has one entry for each of criteria 1 to 4 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals.: pass
- ✅ `CHANGELOG.md`, Unreleased, Fixed: one entry each for terms, MyST definitions, `acks` and the variable part, in user words; every statement (sentence form, bullet list for a nested list, raw Typst runs, italics) matches the pages built here.

## Summary for orchestrator

- blocked findings: none
- repeat offenders: none
- warnings worth a human eye: a literal of another extension that contains a literal, directly or in a note, aborts the PDF build (`maximum show rule depth exceeded`)
