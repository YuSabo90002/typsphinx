# Archive — 006-literal-block-markup

Milestone: literal-block-markup
Shipped: 2026-12-26
Final verdict: all criteria met; project verify passed
Waves: 4  Tasks: 4 done / 4 total  Review cycles used: 3/1
Carried forward: none

## Success criteria at ship

| Criterion | Verdict | Evidence |
|-----------|---------|----------|
| In a `parsed-literal`, each of these is correct in the PDF: an image through a substitution (plain, with a link, with a size, larger than the line), a footnote reference (also cited twice), a citation reference, `:abbr:`, strong, emphasis, literal, subscript, superscript, an external link, `:ref:`, `:doc:`, `:term:`, `:download:`, an inline target with and without a reference to it, math, a raw Typst role and a text substitution. In MyST, so is an image, a span and a literal with an id that is referenced. | met | E1, E2, E3: tests/test_literal_markup_render_gate.py (`neighbours`, `only-an-image`, `test_left_out_content_leaves_an_empty_block`, `special-characters`, `test_private_use_characters_are_kept`), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (3418 passed, 7 skipped, 0 failed); .project/review/wave-1.cycle3.md SC1 |
| The markup of criterion 1 is correct in the PDF in the captions of `code-block` and `literalinclude`, also with a user template that prints a list of code blocks. The list shows the caption with its markup, and the note is printed once, not in the list. | met | E4: tests/test_literal_markup_render_gate.py (holders `code-block` and `literalinclude` with the bundled template), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (3418 passed, 7 skipped, 0 failed); .project/review/wave-1.cycle3.md SC2 |
| Criteria 1 and 2 hold in each of these places: paragraph level, list item, admonition with and without a title, topic, block quote, definition list, field list, option list, function description, figure legend, table cell, header cell of a table longer than a page, and footnote body. | met | E5: tests/test_literal_markup_render_gate.py (`note-at-page-end-*`, `test_note_at_the_end_of_a_page_is_printed_once`) and tests/test_nested_footnote_render_gate.py (`test_every_note_is_printed_once`), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (3418 passed, 7 skipped, 0 failed); .project/review/wave-4.cycle1.md SC3 |
| A `parsed-literal` with markup looks like a code block of today: background, stripes, border, line numbers, highlighted lines, language badge, syntax colours and the indentation of wrapped lines are the same as for the same text without markup. Markup over several lines keeps the line breaks and the indentation of the source. | met | E6, E7: tests/test_literal_markup_render_gate.py (`markup-over-lines`, `test_emitted_code_of_markup_over_lines`, `test_tall_image_covers_no_other_line`), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (3418 passed, 7 skipped, 0 failed); .project/review/wave-1.cycle3.md SC4 (0 of 1120 blocks differ) |
| Code blocks without markup inside and captions of plain text are written to the `.typ` file byte for byte as at commit 2ede8b1ba75561c991a9ab34475ba8d4a161055d. The repository's documentation, `examples/basic` and `examples/advanced` keep their extracted PDF text. | met | fixture projects: .project/review/wave-4.cycle1.md T004/AC9 (204 projects, 1003 `.typ` files; only tests/fixtures/citation_caption_dangling_label_gate/index.typ differs, a caption with a citation, which is not plain text); no product file changed since its HEAD 8af80d96c277cd95e81d1b3eb8c4c0e0e9edfb2c |
| `:download:` prints no "empty URL" warning anywhere in a document; its text is in the PDF as before. Other references without a URL still print the warning. | met | tests/test_literal_markup_render_gate.py (`test_only_downloads_go_without_a_warning`), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (3418 passed, 7 skipped, 0 failed) |
| `CHANGELOG.md` has an entry for criteria 1 to 4 and one for criterion 6 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals. The sentence that excepts `parsed-literal` blocks and code captions is gone, and the "One limit remains" sentence names captioned code blocks too. | met | CHANGELOG.md:36, CHANGELOG.md:39, CHANGELOG.md:71, CHANGELOG.md:78, CHANGELOG.md:88 |

## Contents

- build/evidence.json
- build/verify-ledger.jsonl
- intent/INTENT.md
- plan/PLAN.md
- research/DOCS-AUDIT.md
- research/SYNTHESIS.md
- research/evidence-codebase.md
- review/FINAL.md
- review/PATCH-FINDINGS.md
- review/final-gap-1.md
- review/wave-1.cycle1.md
- review/wave-1.cycle2.md
- review/wave-1.cycle3.md
- review/wave-4.cycle1.md
- tasks/T001-literal-block-markup.md
- tasks/T002-fix-wave-1-cycle-1.md
- tasks/T003-fix-wave-1-cycle-2.md
- tasks/T004-notes-in-footnote-bodies.md

## Notes

- none
