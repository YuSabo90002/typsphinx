# Review — wave 1, cycle 1

Reviewed HEAD: 925e473595d26acef4552a953217b05b9194af6f
Review scope: final

Wave verdict: pass
Cycle: 1
Depth: full
Tasks reviewed: 1

## T001 — Write every label and note once, also in content that Typst repeats: pass

- ✅ T001/IF1 — no interface: `typst_deps.py` and the bundled template are not in the diff, and emitted code uses only built-in Typst functions.
- ✅ T001/AC1 — `tests/test_repeated_content_render_gate.py` `markup_cases` for `heading`, with and without references, same and other document: note count, page, number, listed mark, link pages; recorded isolated Verify (task Log and `.project/build/verify-ledger.jsonl`, landing c2f3459a, exit 0, 909 passed). Own probes agree (SC1).
- ✅ T001/AC2 — `BLOCKS` x `TABLES` and `MARKUPS` x `TABLES` in `tests/test_repeated_content_render_gate.py` (`list-table`, grid, each with and without caption), header text checked on each table page; recorded isolated Verify (task Log and `.project/build/verify-ledger.jsonl`, landing c2f3459a, exit 0, 909 passed). Own probes agree (SC2).
- ✅ T001/AC3 — `CAPTIONS` with the `lists` template, `image-ids-in-caption-and-legend`; recorded isolated Verify (task Log and `.project/build/verify-ledger.jsonl`, landing c2f3459a, exit 0, 909 passed). Own probes agree (SC3).
- ✅ T001/AC4 — `NOTE_CONTENTS` x `CITING_PLACES` plus three places in other notes, text in order; recorded isolated Verify (task Log and `.project/build/verify-ledger.jsonl`, landing c2f3459a, exit 0, 909 passed). Own probes cited such a note from 13 more places (SC4).
- ✅ T001/AC5 — `test_nothing_stands_behind_a_footnote_mark` checks both citations and the emitted `})<label>]`; recorded Verify passed. Rendered crops of base and new output confirm it.
- ✅ T001/AC6 — `MYST_MARKUPS` x `MYST_BODIES`: paragraph, heading, header cell of a long table, caption, legend; recorded isolated Verify (task Log and `.project/build/verify-ledger.jsonl`, landing c2f3459a, exit 0, 909 passed).
- ✅ T001/AC7 — the Log records equal text for 163, 4 and 9 pages and names all 24 differing probe documents by cause. Reproduced for the three projects: page-by-page equal (SC7).
- ✅ T001/AC8 — `CHANGELOG.md` 32-77 read against the observed output (SC8).
- ✅ T001/AC9 — E1: `heading-is-last` and `heading-before-page-break` in the gate demand exactly one note on the heading's page; recorded Verify passed. Same result in an own document with both cases.
- ✅ T001/AC10 — E2: `all-in-heading` and `two-headings-cite-one-note`; recorded Verify passed. Own `same_note` cites one note in two headings, two headers and two captions: printed once.
- ✅ T001/AC11 — E3: `table-over-1-pages*` and `table-over-3-pages*`; recorded Verify passed. Own `hdr_fig_leg` over three pages prints each of three notes once.
- ✅ T001/AC12 — E4: `table-with-labels-in-*` with link targets; recorded Verify passed. Own `hdr_deep` nests three levels with a label in each header.
- ✅ T001/AC13 — E5: `test_captions_keep_their_text_without_a_list_of_figures`; recorded Verify passed.
- ✅ T001/AC14 — E6: `note-with-*-in-term-in-note` checks the order of outer and inner note; recorded Verify passed.
- ✅ T001/AC15 — the Log records 323 of 389 failures against the base translator. Own probe project: 12 of 14 documents abort with the base translator with `occurs multiple times`, none with the new one.
- ✅ T001/AC16 — re-read every `metadata(none)`, `#label(` and label postfix in `typsphinx/translator.py`: 12 callers of `_collect_label`; the exceptions are 1220 (document anchor), 1422/1425 (heading ids), 3925 (note definition, guarded by `_collected`). None can stand in a repeated body.
- ✅ T001/AC17 — the Log records 2.75-2.85 s before, 2.29-2.32 s after. Own document with 250 headings and 84 long tables: 2.45 s before, 2.05 s after.
- ✅ T001/AC18 — black, ruff and mypy are part of the recorded Verify, exit 0.

Warnings (non-blocking):
- Near a page end the note of a heading can land on the next page. Own sweep, 300 pt page, 2 pt steps: 11 of 56 positions (194-214 pt); a plain Typst footnote in a heading 15 of 56 (178-206 pt). The note is never lost. SC1 is read as satisfied up to this Typst behaviour, which even a heading without typsphinx code shows; the criterion could say so.
- A glossary entry with several terms above one definition prints only the last term, and `:term:` to another one aborts the build. The base does the same in a plain paragraph, so it is not caused by repetition and not judged here, but the CHANGELOG phrase that a header row `can now hold anything that is referred to` is broader than this. Worth an issue.
- A note first cited in the caption and also in the header of the same long table is printed at the caption, on the last page of the table.
- In a table inside an admonition the note is printed on the page after the admonition. Plain Typst footnotes in a gentle-clues box do the same.
- Changed assertions keep their purpose: the space-free marker, headings now treated like all containers (stricter), and anchors of `inline` nodes added to the expected set. The caption label check now demands exactly one label in the figure body.
- The new gate was read for Windows: utf-8 everywhere, both path separators accepted, `sys.executable`, no forbidden file names, no localized text. It was not run there by this review.

## Intent coverage

### SC1 — In a section heading that the contents page lists, each of these is correct in the PDF, with and without references to it from the same and from another document: an inline target, an image with an id, a citation reference, and a footnote reference, also when the same note is cited again elsewhere. The note is at the bottom of the page of the heading, not on the contents page. The mark is on the contents page as well, with the same number.: pass
- ✅ own nested heading probes and `tests/test_repeated_content_render_gate.py` (E1 `heading-is-last`, `heading-before-page-break`; E2 `all-in-heading`, `two-headings-cite-one-note`), recorded isolated Verify (task Log and `.project/build/verify-ledger.jsonl`, landing c2f3459a, exit 0, 909 passed).
- **Surface**: typstpdf PDF output
- **Check**: Built own project (14 documents and a combined one), a three-document project and a MyST project with `uv run python -m sphinx -b typstpdf`; extracted text, note counts and link annotations; looked at rendered pages
- **Observed**: Exit 0 without new warnings. Headings held targets, images with ids, citations, footnotes, a named link and a note that itself holds a table, a list, a figure, citations and other notes. Every note was printed once and on the page of its heading, no note on the contents page, marks had the same number there. All links from the contents page, the same document and another document led to the target page. E1: a heading with nothing after it keeps its note. E2: adjacent footnotes and citation, and one note in two headings, are correct.

### SC2 — In the header row of a table that is longer than one page, the same markup is correct in the PDF, and so is each block construct that carries a label: a paragraph with a target, a list, an admonition, an image, a captioned figure, a table and a code block with `:name:`, a glossary, a citation definition, a `py:function` and a `c:function` signature. This holds for `list-table` and grid tables, with and without a caption. The header repeats the mark with the same number on each page; the note is printed once, where the table starts.: pass
- ✅ own header probes and `tests/test_repeated_content_render_gate.py` (E3 `table-over-1-pages`, `table-over-3-pages`; E4 `table-with-labels-in-*`), recorded isolated Verify (task Log and `.project/build/verify-ledger.jsonl`, landing c2f3459a, exit 0, 909 passed).
- **Surface**: typstpdf PDF output
- **Check**: Built `list-table`, `csv-table` with two header rows, and captioned tables over 1 to 4 pages with footnotes, citations, targets, glossary, `py:function`, figure, code block, math and nested tables in the header, plus references; followed links and looked at the pages
- **Observed**: The header repeats on each page with unchanged marks; each note is printed once, on the first page of the table (E3). 19 references into one header resolved to that page. Labels in tables nested three levels deep all resolved (E4). Grid tables and `c:function` are covered by the recorded gate.

### SC3 — A reference to the id of an image in a figure caption or a legend is correct in the PDF. With a user template that prints a list of figures and a list of tables, the markup of criterion 1 in the captions of figures, tables and diagrams is correct in the PDF as well.: pass
- ✅ own caption probes and `tests/test_repeated_content_render_gate.py` (E5 `test_captions_keep_their_text_without_a_list_of_figures`), recorded isolated Verify (task Log and `.project/build/verify-ledger.jsonl`, landing c2f3459a, exit 0, 909 passed).
- **Surface**: typstpdf PDF output
- **Check**: Built a figure with images with ids in caption and legend and a table caption with an image, once with the bundled template and once with a template that prints lists of figures and tables; followed 21 references per PDF
- **Observed**: All 12 references from the same and 9 from another document led to the figure or table page with both templates. Caption notes were printed once, listed marks had the same number. E5: with the bundled template captions print once with unchanged text.

### SC4 — A footnote body is the same wherever the note is cited first. A definition list, an option list, a glossary and a titled admonition in a note are correct in the PDF when the note is cited from a definition term, a glossary term, the title of an admonition, a topic or a `contents` directive, or from another note, and the citing element keeps all its content.: pass
- ✅ own note probes and `tests/test_repeated_content_render_gate.py` (`note_cases`; E6 `note-with-*-in-term-in-note`), recorded isolated Verify (task Log and `.project/build/verify-ledger.jsonl`, landing c2f3459a, exit 0, 909 passed).
- **Surface**: typstpdf PDF output
- **Check**: Built one note with a definition list, an option list, a glossary and a titled admonition with a nested note, cited from a glossary term, nested admonition titles, a `contents` title, a field name, a sidebar title, a table caption, a legend term and others, before and after the change
- **Observed**: The note text was complete and printed once in all 13 places that build, and the citing elements kept their text. On the base the `contents` and legend places aborted and the glossary case lost note and entry. E6: the order of both notes holds for a term in another note, by the recorded gate.

### SC5 — No extra space follows a footnote mark: in ``see [#n]_, next`` the comma stands directly behind the mark, at the same distance as behind a second citation of the same note.: pass
- ✅ rendered crops, and `test_nothing_stands_behind_a_footnote_mark` in the recorded Verify.
- **Surface**: typstpdf PDF output
- **Check**: Rendered `see [#n]_, next` and a second citation, base and new, at 250 ppi
- **Observed**: Base shows a gap before the comma after the first citation; now comma and semicolon stand directly behind the mark, as behind the second citation.

### SC6 — A reference to the id of a MyST span `[text]{#id}` and of a MyST literal `` `text`{#id} `` is correct in the PDF, in a paragraph and in the containers of criteria 1 and 2.: pass
- ✅ own MyST probes and `myst_cases` in the gate, recorded isolated Verify (task Log and `.project/build/verify-ledger.jsonl`, landing c2f3459a, exit 0, 909 passed).
- **Surface**: typstpdf PDF output
- **Check**: Built MyST pages with spans and literals with ids in a paragraph, heading, header cell, body cell, term, definition, list, block quote, caption and legend; followed references from the same and another document
- **Observed**: Exit 0, all 15 references of the first page and the 5 span and literal references of the second led to the page of their target.

### SC7 — Documents that already built correctly keep their extracted PDF text, white space aside, compared with commit 2515f8694161bb38daeacd44c0abc84bf398d23d: the repository's documentation, `examples/basic`, `examples/advanced` and a probe project with the constructs above in places that are not repeated. Notes that were printed more than once, and the numbers they shifted, are not "correct" here.: pass
- ✅ before and after comparison run in the sidecar; the Log explains the 24 differing gate documents.
- **Surface**: typstpdf PDF output
- **Check**: Built `docs/source`, `examples/basic`, `examples/advanced` and an own document with every construct in unrepeated places, with `git archive` of 2515f869 and with the reviewed code; compared `pypdf` text without white space
- **Observed**: Equal page by page: 163, 4 and 9 pages; the own document is equal as well (445 characters). Warnings unchanged.

### SC8 — `CHANGELOG.md` has entries for criteria 1 to 6 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals, and the existing sentences "Tables can now hold every kind of content" and "can now stand anywhere in a line of text" are true for the constructs that criteria 1 to 6 name, or are narrowed.: pass
- ✅ `CHANGELOG.md` 52-77 has an entry for each of criteria 1 to 6 under `## [Unreleased]`, `### Fixed`, in user terms, and says that numbers and page breaks can change. `Tables can now hold every kind of content` is narrowed by the repeated figure count (seen in own render: Figure 1, 3, 5), and `can now stand anywhere in a line of text` by `parsed-literal` and code captions. Both hold for the constructs of criteria 1 to 6 in own probes.

## Summary for orchestrator

- blocked findings: none
- repeat offenders: none
- warnings worth a human eye: glossary entries with several terms lose all but the last (already so on the base); a heading's note can move to the next page near a page end, as in plain Typst
