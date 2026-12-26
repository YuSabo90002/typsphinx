# Archive — 005-repeated-content-labels

Milestone: repeated-content-labels
Shipped: 2026-12-26
Final verdict: all criteria met; project verify passed
Waves: 1  Tasks: 1 done / 1 total  Review cycles used: 1
Carried forward: none

## Success criteria at ship

| Criterion | Verdict | Evidence |
|-----------|---------|----------|
| In a section heading that the contents page lists, each of these is correct in the PDF, with and without references to it from the same and from another document: an inline target, an image with an id, a citation reference, and a footnote reference, also when the same note is cited again elsewhere. The note is at the bottom of the page of the heading, not on the contents page. The mark is on the contents page as well, with the same number. | met | .project/review/wave-1.cycle1.md — SC1; evidence: own nested heading probes and `tests/test_repeated_content_render_gate.py` (E1 `heading-is-last`, `heading-before-page-break`; E2 `all-in-heading`, `two-headings-cite-one-note`), recorded isolated Verify (task Log and `.project/build/verify-ledger.jsonl`, landing c2f3459a, exit 0, 909 passed). |
| In the header row of a table that is longer than one page, the same markup is correct in the PDF, and so is each block construct that carries a label: a paragraph with a target, a list, an admonition, an image, a captioned figure, a table and a code block with `:name:`, a glossary, a citation definition, a `py:function` and a `c:function` signature. This holds for `list-table` and grid tables, with and without a caption. The header repeats the mark with the same number on each page; the note is printed once, where the table starts. | met | .project/review/wave-1.cycle1.md — SC2; evidence: own header probes and `tests/test_repeated_content_render_gate.py` (E3 `table-over-1-pages`, `table-over-3-pages`; E4 `table-with-labels-in-*`), recorded isolated Verify (task Log and `.project/build/verify-ledger.jsonl`, landing c2f3459a, exit 0, 909 passed). |
| A reference to the id of an image in a figure caption or a legend is correct in the PDF. With a user template that prints a list of figures and a list of tables, the markup of criterion 1 in the captions of figures, tables and diagrams is correct in the PDF as well. | met | .project/review/wave-1.cycle1.md — SC3; evidence: own caption probes and `tests/test_repeated_content_render_gate.py` (E5 `test_captions_keep_their_text_without_a_list_of_figures`), recorded isolated Verify (task Log and `.project/build/verify-ledger.jsonl`, landing c2f3459a, exit 0, 909 passed). |
| A footnote body is the same wherever the note is cited first. A definition list, an option list, a glossary and a titled admonition in a note are correct in the PDF when the note is cited from a definition term, a glossary term, the title of an admonition, a topic or a `contents` directive, or from another note, and the citing element keeps all its content. | met | .project/review/wave-1.cycle1.md — SC4; evidence: own note probes and `tests/test_repeated_content_render_gate.py` (`note_cases`; E6 `note-with-*-in-term-in-note`), recorded isolated Verify (task Log and `.project/build/verify-ledger.jsonl`, landing c2f3459a, exit 0, 909 passed). |
| No extra space follows a footnote mark: in ``see [#n]_, next`` the comma stands directly behind the mark, at the same distance as behind a second citation of the same note. | met | .project/review/wave-1.cycle1.md — SC5; evidence: rendered crops, and `test_nothing_stands_behind_a_footnote_mark` in the recorded Verify. |
| A reference to the id of a MyST span `[text]{#id}` and of a MyST literal `` `text`{#id} `` is correct in the PDF, in a paragraph and in the containers of criteria 1 and 2. | met | .project/review/wave-1.cycle1.md — SC6; evidence: own MyST probes and `myst_cases` in the gate, recorded isolated Verify (task Log and `.project/build/verify-ledger.jsonl`, landing c2f3459a, exit 0, 909 passed). |
| Documents that already built correctly keep their extracted PDF text, white space aside, compared with commit 2515f8694161bb38daeacd44c0abc84bf398d23d: the repository's documentation, `examples/basic`, `examples/advanced` and a probe project with the constructs above in places that are not repeated. Notes that were printed more than once, and the numbers they shifted, are not "correct" here. | met | .project/review/wave-1.cycle1.md — SC7; evidence: before and after comparison run in the sidecar; the Log explains the 24 differing gate documents. |
| `CHANGELOG.md` has entries for criteria 1 to 6 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals, and the existing sentences "Tables can now hold every kind of content" and "can now stand anywhere in a line of text" are true for the constructs that criteria 1 to 6 name, or are narrowed. | met | .project/review/wave-1.cycle1.md — SC8 |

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
- tasks/T001-repeated-content-labels.md

## Notes

- none
