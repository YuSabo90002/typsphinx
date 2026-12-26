# Review — wave 4, cycle 1

Wave verdict: pass
Cycle: 1
Depth: full
Tasks reviewed: 1

Inspection mode: immutable patch. T004: landing acf232875e6d82b9b2f43cc95bef3434f9098c5c, whose parent equals the recorded base 0b8b31a0b935e24911c4f3f7241f40527c2b382a. The checkout at 8af80d96c277cd95e81d1b3eb8c4c0e0e9edfb2c differs from the landing only in `.project/build/verify-ledger.jsonl`, so its product files are those of the landing. Recorded orchestrator Verify of T004 (ledger, commit acf23287): exit 0, 1451 passed. "Base" below is the translator of the task base, loaded from a scratch copy.

## T004 — Print notes cited in a footnote body at every place of a page: pass

- ✅ T004/AC1 — `test_every_note_is_printed_once` for `parsed-literal`, `code-block`, `literalinclude` and `two-blocks` checks count, numbers, links and drawn images at 32 heights (tests/test_nested_footnote_render_gate.py), passed in the recorded Verify. Own sweeps with the same content agree, see SC3.
- ✅ T004/AC2 — bodies `paragraph`, `list`, `table` (header and body cell), `captioned-table` and `three-levels` of the same test, passed in the recorded Verify. Own sweeps with five levels, and with a table with a header and 13 rows in the note: nothing lost.
- ✅ T004/AC3 — reproduced: a copy of the gate run against the translator of the base gives 57 failed, 6 passed; heights with a lost note are paragraph 3, parsed-literal 2, code caption 3, literalinclude caption 3, table 5, three levels 9, as the Log says. The Log records before and after per case.
- ✅ T004/AC4 — the gate compares each mark with its note, in the order of `Body.order`, and all link pages. Own page: outer 1, inner 2, the note in it 3, the next inner ones 4 and 5, next note of the text 6. In 214 own PDFs a script matched 15881 of 15930 inner marks with a note of the same number and a link to its page. It could not judge the other 49: 21 stand in documents with two columns, where the extracted samples show the number at the end of one column and the text in the next, and 28 in one MyST document, where the pattern cannot separate the mark from the text behind it.
- ✅ T004/AC5 — `PLACES` x three bodies with a template that lists headings, figures, tables and code; header of a table with 40 rows; `test_builds_print_no_warning`. All passed in the recorded Verify.
- ✅ T004/AC6 — `test_a_note_cited_twice_has_one_definition` with four documents pins numbers, order and the count of definitions; passed in the recorded Verify.
- ✅ T004/AC7 — `test_citing_line_breaks_like_one_with_a_plain_note` compares the picture at 40 widths and 9 following texts, `test_nothing_stands_behind_the_mark` the text, `test_nothing_is_lost_at_the_end_of_the_document` 14 heights. Own page viewed: comma and period stand directly behind the marks.
- ✅ T004/AC8 — `test_emitted_code` pins the nested and the plain form, `test_labels_stay_in_the_body` the labels of targets, image and citation; both passed in the recorded Verify.
- ✅ T004/AC9 — reproduced: 204 projects, 1003 `.typ` files built with this translator, the base and 2ede8b1b. Identical to the base with equal exit codes; against 2ede8b1b only `tests/fixtures/citation_caption_dangling_label_gate/index.typ` differs.
- ✅ T004/AC10 — `CHANGELOG.md:71-73`, under `## [Unreleased]`, `### Fixed`, in user words; no entry of a released version is changed.
- ✅ T004/AC11 — black, ruff, mypy and all named gates ran in the recorded Verify and in the regression Verify of T001, T002 and T003, exit 0. The Log gives 9 s for the new gate; its copy took 19 s here next to other builds.
- ✅ T004/IF1 — the interface contract is `None`.

Warnings (non-blocking):
- Near the end of a page or column the number of a note can stand at the end and its text on the next page or column. Origin: before this change, the base does it at the same heights; the Log names it. No text is missing.
- The number in front of an inner note now links to the mark of the outermost note, not to the mark inside the outer note. Origin: this change; no criterion covers this back link, and the Log and the gate state it.

Contract violations (blocking):
- none; the landing changes `CHANGELOG.md`, `tests/test_nested_footnote_render_gate.py`, `typsphinx/translator.py` and the task file

## Intent coverage

### SC3 — Criteria 1 and 2 hold in each of these places: paragraph level, list item, admonition with and without a title, topic, block quote, definition list, field list, option list, function description, figure legend, table cell, header cell of a table longer than a page, and footnote body.: pass
- ✅ The defect P001 is repaired. Own documents with bodies and places that neither task nor gate names (bodies: titled admonition, definition and field lists, glossary, function description, `parsed-literal` in a table header, blocks in inner notes, five levels, ten notes; places: option list, function description, legend, block quote, attribution, rubric, line block, topic title, sidebar, glossary term, nested and spanned table cells, seealso, a long paragraph, MyST, manual numbers and symbols; templates with two columns, small justified pages, changed footnote numbering and show rules), each at 30 or 31 heights: 0 of 5515 positions lose or repeat a note. The base loses notes in the same documents, 126 of 2046 positions in the first set and 134 of 2880 in the set with templates. A master document that holds one set together prints 558 outer and 837 inner notes, as expected. Viewed page with an image, bold text, a target, a citation and a note in a `parsed-literal` and in a caption inside a note, built with `-W`: everything is drawn at each of four heights. Held-out E5: the sweeps of the new gate near the end of a page and `note-at-page-end-*` in tests/test_literal_markup_render_gate.py passed in the recorded Verify. The other places of the criterion are unchanged: the emitted code of all 204 projects equals the base, and the gates of T001 to T003 passed again.

## Summary for orchestrator

- blocked findings: none
- repeat offenders: none
- warnings worth a human eye: none; both warnings are cosmetic
