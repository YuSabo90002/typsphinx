# Archive — 007-terms-acks-samp

Milestone: terms-acks-samp
Shipped: 2026-12-27
Final verdict: all criteria met; project verify passed
Waves: 1  Tasks: 1 done / 1 total  Review cycles used: 1
Carried forward: none

## Success criteria at ship

| Criterion | Verdict | Evidence |
|-----------|---------|----------|
| A glossary entry with several terms is correct in the PDF. Each term stands on its own line at the left edge, in source order, above the one definition. This holds with `:sorted:`, with an index key (`term : key`) and in the MyST `{glossary}` directive. A `:term:` reference to each term leads to that term, and a term may hold a footnote reference, citation, image, link, strong, emphasis, literal and an inline target. | met | .project/review/wave-1.cycle1.md — SC1; evidence: E1 `note-in-all-terms`, E2 `no-definition`, E3 `glossary-in-glossary` and `glossary-in-option-list` in `tests/test_terms_acks_samp_render_gate.py` passed (recorded isolated Verify in the T001 Log and `.project/build/verify-ledger.jsonl` (exit 0, 1761 passed)); MyST `{glossary}` directive by the `glossary-*-myst` cases; own pages agree. |
| In MyST, a term with several definitions shows all of them in order, in a definition list and in one with the `glossary` class. | met | .project/review/wave-1.cycle1.md — SC2; evidence: E4 `myst-two-definitions-each` and all `definitions-*` cases in `tests/test_terms_acks_samp_render_gate.py` passed (recorded isolated Verify in the T001 Log and `.project/build/verify-ledger.jsonl` (exit 0, 1761 passed)); own page agrees. |
| The items of `.. acks::` are correct in the PDF with each of these: footnote reference (also cited twice), citation, strong, emphasis, literal, subscript, superscript, external link, `:ref:`, `:abbr:`, image, math, a raw Typst role, and an inline target with and without a reference to it. The items form one sentence as today ("Ann, Bob."). Only a list with an item that holds more than paragraphs, for example a nested list, is printed as a bullet list. | met | .project/review/wave-1.cycle1.md — SC3; evidence: E5 `acks-empty-items`, E6 `acks-one-item` and `acks-paragraphs`, and all `acks-*` cases in `tests/test_terms_acks_samp_render_gate.py` passed (recorded isolated Verify in the T001 Log and `.project/build/verify-ledger.jsonl` (exit 0, 1761 passed)); own pages agree. No path of `visit_acks` found that loses content. |
| The variable part of `:samp:` and `:file:` is italic in the PDF with the default template: in running text, a heading, a caption, a table cell, link text, a definition term, a `parsed-literal` and MyST. The rest of the literal looks as today, the extracted text is the same as today, and a template that draws a box around inline code draws one box around the whole literal. | met | .project/review/wave-1.cycle1.md — SC4; evidence: E7 `samp-positions`, E8 `samp-looks-like-code-special`, E9 `samp-looks-like-code-long` and `samp-over-source-lines` in `tests/test_terms_acks_samp_render_gate.py` passed (recorded isolated Verify in the T001 Log and `.project/build/verify-ledger.jsonl` (exit 0, 1761 passed)), link text by the `myst-samp-in-link` cases; upright text in emphasis and classifiers is a warning, as SC4 does not name them. |
| Criteria 1, 3 and 4 hold in each of these places: paragraph level, list item, admonition with and without a title, topic, block quote, definition list, field list, option list, function description, figure legend, table cell, header cell of a table longer than a page, and footnote body. | met | .project/review/wave-1.cycle1.md — SC5; evidence: E10 `test_note_at_the_end_of_a_page_is_printed_once` and all `place-*` cases in `tests/test_terms_acks_samp_render_gate.py` passed (recorded isolated Verify in the T001 Log and `.project/build/verify-ledger.jsonl` (exit 0, 1761 passed)); own pages agree. |
| Glossary entries with one term, definition lists with one definition per term, `.. acks::` lists of plain names, and literals without a variable part are written to the `.typ` file byte for byte as at commit 9635b66f73726bc9a4e9357ef40377c90ffc6deb. So are the repository's documentation, `examples/basic` and `examples/advanced`. | met | .project/review/wave-1.cycle1.md — SC6; evidence: Byte comparison repeated independently with the result of the Log. The doctree is not changed: `html` and `typstpdf` from one cache give the same files in both orders. |
| `CHANGELOG.md` has one entry for each of criteria 1 to 4 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals. | met | .project/review/wave-1.cycle1.md — SC7 |

## Contents

- build/evidence.json
- build/verify-ledger.jsonl
- intent/INTENT.md
- plan/PLAN.md
- research/DOCS-AUDIT.md
- research/SYNTHESIS.md
- research/evidence-codebase.md
- review/FINAL.md
- review/final-gap-1.md
- review/wave-1.cycle1.md
- tasks/T001-terms-acks-samp.md

## Notes

- none
