# Review — wave 1, cycle 1

Reviewed HEAD: 2bf9260c9af7c0f61c4fcf55a8909d18b8c32d27
Review scope: final

Wave verdict: pass
Cycle: 1
Depth: full
Tasks reviewed: 1

## T001 — Keep numbers in repeated headers and break lines before rubric and raw blocks: pass

Inspection: landing a9e9a720, parent equals the recorded base 28ad4164. HEAD adds only the ledger to it. "Own build" means a project written for this review, built with `sphinx-build -b typstpdf` at HEAD and with the sources of 28ad4164. Numbers come from the PDF, warnings from `typst.compile_with_warnings`.

- ✅ T001/AC1 — own build with figure, `graphviz`, code block, nested table and equation in one header: one number for each on 4 pages (bundled template) and 34 pages (small pages); the items after the table and all `:numref:` agree; no compiler warning. Test `test_numbers_are_those_of_sphinx`, recorded isolated Verify, `.project/build/verify-ledger.jsonl`: exit 0, 2795 passed, 6 skipped.
- ✅ T001/AC2 — same build: (1) on all 34 header pages, (2) after the table, `:eq:` prints (1) and (2). Test `test_equation_numbers`.
- ✅ T001/AC3 — same build: lists show Figure 1, Figure 2, Table 1, Listing 1 once each with page 1, and the items after the table with pages 35 and 36. Test `test_lists_show_each_item_once`.
- ✅ T001/AC4 — own matrix of 2646 cases (32 wrappers, 21 kinds of content before the block, top level and list item): 230 joined cases now start a line, none is newly joined. `tests/test_block_line_breaks_gate.py` covers the evidence table with its raw role and substitution; recorded isolated Verify, `.project/build/verify-ledger.jsonl`: exit 0, 2795 passed, 6 skipped.
- ✅ T001/AC5 — `docs/source` (19 files), `examples/basic` (4), `examples/advanced` (6): identical. 34 fixture projects sampled: only `graphviz_fit_render_gate/fit_containers_bare.typ` and `footnotes_bare.typ` differ, by 3 added `parbreak()`, as the Log says.
- ✅ T001/AC6 — `git diff` of the landing: one hunk in `CHANGELOG.md`, under `[Unreleased]`, `### Fixed`; it names #243, #252 and #261 with its author.
- ✅ T001/AC7 — recorded cases `onepage` and `Cg` (exactly two pages) in `tests/test_repeated_header_numbers_gate.py`; own builds on one and two pages.
- ✅ T001/AC8 — recorded case `row`; own builds with several tables, with figures in body rows, and with body rows that break across pages: right order, each counted once.
- ✅ T001/AC9 — recorded cases `headers`, `nested`, `diagrams`; own builds with a cell that spans columns, and with the table in a list item and in a note.
- ✅ T001/AC10 — recorded `test_document_in_a_second_entry`; own build of four documents with spaces, quotes, `#` and Japanese in their names in three entries: right numbers. A document in two toctrees also builds right.
- ✅ T001/AC11 — recorded `test_other_templates` (`Hb` is Figure 3 behind a captioned and an uncaptioned header figure).
- ✅ T001/AC12 — recorded `test_own_dependencies_file`; own build with a file that sets `repeat`, hides `metadata` and changes `figure`: right numbers, file copied unchanged.
- ✅ T001/AC13 — recorded `test_other_templates`; own build with the bundled template prints no equation number.
- ✅ T001/AC14 — recorded `rubric-first`, `raw-first`, `test_first_block_stands_beside_the_mark`, `test_no_break_is_written_twice_or_first`; own matrix: first blocks keep their position within 0.1 pt.
- ✅ T001/AC15 — recorded bodies `target`, `comment`, `index`, `html`; own matrix with target and raw HTML.
- ✅ T001/AC16 — recorded Verify runs black, ruff and mypy before the tests with `&&`; exit 0.

Interface contract: None.

Warnings (non-blocking):
- SC1, cells that span rows: if a header cell that spans rows and another cell of the same header both hold a figure, the two numbers are swapped against `:numref:` (own build: printed Aa 2, Ab 1; references 1, 2). Each number is the same on all pages and the items after the table are right. Before the change a one-page table had the same swap: it is the layout order of Typst, not repeated counting. Judged by INTENT.md Constraints ("the correction changes how often an item is counted"); the words "All these numbers equal those of `:numref:`" are wider than that. One figure alone in such a cell is right. Worth an issue.
- SC4, a rubric or raw block directly behind an inline raw Typst block, without text between: still on the same line at the top level, as before; corrected in list items. Outside of SC4, which names blocks that follow text and constructs marked "joined".
- Raw Typst figures alone in a header cell are still counted on each page and shift later numbers, as before. Vetoed in INTENT.md Scope: out.
- Two rubrics in a row inside a wrapper in a list item are now 20.3 pt apart, before 14.3 pt. It is the distance that direct children of a list item already have, but the output was not joined before.

Contract violations (blocking):
- none; the landing changes only the listed files, and in the task file only orchestrator fields and the Log.

## Intent coverage

### SC1 — `sphinx-build -b typstpdf` of a project with a table on three or more pages, whose header holds a captioned figure, a captioned Graphviz diagram, a captioned code block or a nested captioned table: the PDF shows the same number for the item on every page, and the items after the table continue from it. All these numbers equal those of `:numref:`. The build output and the warnings of the Typst compiler contain no "did not converge".: pass
- ✅ T001/AC1, T001/AC7 to T001/AC12. Held-out edges, all passed in the recorded Verify: E1 (`onepage`, `Cg`), E2 (`row`), E3 (`headers`, `nested`, `diagrams`), E4 (`all` and `again`), E5 (`test_other_templates`), E6 (`test_own_dependencies_file`), all in `tests/test_repeated_header_numbers_gate.py`. Swap in cells that span rows: see the first warning.
- **Surface**: sphinx-build
- **Check**: `sphinx-build -b typstpdf` of the project in walkthrough step 1, 100 rows, `numfig = True`; also a table without a numbered item, MyST, a longtable class with `:width:`, 14 tables at different heights of the page, and ten templates (chapter numbers, show rules on figures, `repeat` and `metadata`, two columns, own figure kind)
- **Observed**: Figure 1, Figure 2, Listing 1 and Table 1 on every page; Figure 3, Figure 4, Listing 2 and Table 2 after the table; all equal their `:numref:`. In the ten templates the counts are right as well. No "did not converge" in the output or the compiler warnings. Empty state: `.typ` identical to before. Error state: no build that worked before failed

### SC2 — The same holds for equations when the user template numbers them: the number in the header is the same on every page, and the next equation has the number that `:eq:` prints.: pass
- ✅ T001/AC2, T001/AC13. E7: `test_other_templates` in `tests/test_repeated_header_numbers_gate.py`, recorded pass.
- **Surface**: sphinx-build
- **Check**: walkthrough step 2 with a template that sets `math.equation(numbering: "(1)")`; also a header with only an equation and one more in a body row
- **Observed**: (1) on each of 34 header pages, then (2); in the second project (1) on every page, (2) in the row, (3) after the table; `:eq:` prints the same. The bundled template prints no number

### SC3 — In a user template that prints lists of figures, tables or code blocks, an item in a repeated header is listed once, with the page where the table starts.: pass
- ✅ T001/AC3; `test_lists_show_each_item_once`, recorded pass.
- **Surface**: sphinx-build
- **Check**: walkthrough step 2 with `outline()` for images, tables and code
- **Observed**: each header item is listed once, with page 1, where the table starts; later items with pages 35 and 36. In a project of 12 documents the items have the pages 1, 9 and 17 on which their tables start

### SC4 — In the PDF, a rubric and a raw Typst block that follow text start on their own line in every construct of the table "The defect is in every wrapper" in `evidence-codebase.md` that is marked "joined", in a list item and at the top level. A raw role or a raw substitution in a line of text stays in that line.: pass
- ✅ T001/AC4, T001/AC14, T001/AC15. E9 and E10: `test_blocks_start_a_line`, `test_first_block_stands_beside_the_mark` and `test_no_break_is_written_twice_or_first` in `tests/test_block_line_breaks_gate.py`, recorded pass.
- **Surface**: sphinx-build
- **Check**: walkthrough step 3: rubric and raw block after text in note, quote, container, definition list and table cell in a list item, in a legend at the top level, and in 26 more wrappers; 490 documents with raw Typst inside emphasis, links, titles, captions, field names, signatures, terms and unknown nodes
- **Observed**: each block starts a line of its own. Raw Typst in a line of a paragraph, title, caption, term, field or signature stays in it, with an unchanged `.typ`. 35 artificial documents fail to compile, the same ones with the same error as before; no new failure

### SC5 — A project with neither a numbered item in a table header nor a rubric or raw Typst block in such a construct gets the same `.typ` files as before.: pass
- ✅ T001/AC5. Also a project of 12 documents: only those with a header figure or such a rubric differ from before; a rebuild after touching three of them, and a build with `-j 4`, give the same bytes.

### SC6 — `[Unreleased]` in `CHANGELOG.md` names, in words for users, the numbers in repeated headers (#243) and the rubric and raw blocks (#252, with PR #261 by its author). No released section changes.: pass
- ✅ T001/AC6. The text is true in own builds: numbers, equations with a template, lists, and the constructs it names. The limit stated in the released 1.0.1 section is unchanged, as required.

## Summary for orchestrator

- blocked findings: none
- repeat offenders: none
- warnings worth a human eye: swapped numbers when a header cell that spans rows and another cell both hold a figure (as before the change)
