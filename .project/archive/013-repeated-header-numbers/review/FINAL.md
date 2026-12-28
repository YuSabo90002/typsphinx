# Final Review — reused full wave

Reviewed HEAD: 15fc8edec5594773ad94c908aec9e3648dbe5b61
Overall verdict: pass
Source review: .project/review/wave-1.cycle1.md
Source commit: 2bf9260c9af7c0f61c4fcf55a8909d18b8c32d27

## Success criteria

### SC1 — `sphinx-build -b typstpdf` of a project with a table on three or more pages, whose header holds a captioned figure, a captioned Graphviz diagram, a captioned code block or a nested captioned table: the PDF shows the same number for the item on every page, and the items after the table continue from it. All these numbers equal those of `:numref:`. The build output and the warnings of the Typst compiler contain no "did not converge".

- **Verdict**: met
- **Check**: `sphinx-build -b typstpdf` of the project in walkthrough step 1, 100 rows, `numfig = True`; also a table without a numbered item, MyST, a longtable class with `:width:`, 14 tables at different heights of the page, and ten templates (chapter numbers, show rules on figures, `repeat` and `metadata`, two columns, own figure kind)
- **Observed**: Figure 1, Figure 2, Listing 1 and Table 1 on every page; Figure 3, Figure 4, Listing 2 and Table 2 after the table; all equal their `:numref:`. In the ten templates the counts are right as well. No "did not converge" in the output or the compiler warnings. Empty state: `.typ` identical to before. Error state: no build that worked before failed
- **Reference**: .project/review/wave-1.cycle1.md — SC1; evidence: T001/AC1, T001/AC7 to T001/AC12. Held-out edges, all passed in the recorded Verify: E1 (`onepage`, `Cg`), E2 (`row`), E3 (`headers`, `nested`, `diagrams`), E4 (`all` and `again`), E5 (`test_other_templates`), E6 (`test_own_dependencies_file`), all in `tests/test_repeated_header_numbers_gate.py`. Swap in cells that span rows: see the first warning.
- **Finding**: none
- **Fix direction**: none
- **Surface**: sphinx-build

### SC2 — The same holds for equations when the user template numbers them: the number in the header is the same on every page, and the next equation has the number that `:eq:` prints.

- **Verdict**: met
- **Check**: walkthrough step 2 with a template that sets `math.equation(numbering: "(1)")`; also a header with only an equation and one more in a body row
- **Observed**: (1) on each of 34 header pages, then (2); in the second project (1) on every page, (2) in the row, (3) after the table; `:eq:` prints the same. The bundled template prints no number
- **Reference**: .project/review/wave-1.cycle1.md — SC2; evidence: T001/AC2, T001/AC13. E7: `test_other_templates` in `tests/test_repeated_header_numbers_gate.py`, recorded pass.
- **Finding**: none
- **Fix direction**: none
- **Surface**: sphinx-build

### SC3 — In a user template that prints lists of figures, tables or code blocks, an item in a repeated header is listed once, with the page where the table starts.

- **Verdict**: met
- **Check**: walkthrough step 2 with `outline()` for images, tables and code
- **Observed**: each header item is listed once, with page 1, where the table starts; later items with pages 35 and 36. In a project of 12 documents the items have the pages 1, 9 and 17 on which their tables start
- **Reference**: .project/review/wave-1.cycle1.md — SC3; evidence: T001/AC3; `test_lists_show_each_item_once`, recorded pass.
- **Finding**: none
- **Fix direction**: none
- **Surface**: sphinx-build

### SC4 — In the PDF, a rubric and a raw Typst block that follow text start on their own line in every construct of the table "The defect is in every wrapper" in `evidence-codebase.md` that is marked "joined", in a list item and at the top level. A raw role or a raw substitution in a line of text stays in that line.

- **Verdict**: met
- **Check**: walkthrough step 3: rubric and raw block after text in note, quote, container, definition list and table cell in a list item, in a legend at the top level, and in 26 more wrappers; 490 documents with raw Typst inside emphasis, links, titles, captions, field names, signatures, terms and unknown nodes
- **Observed**: each block starts a line of its own. Raw Typst in a line of a paragraph, title, caption, term, field or signature stays in it, with an unchanged `.typ`. 35 artificial documents fail to compile, the same ones with the same error as before; no new failure
- **Reference**: .project/review/wave-1.cycle1.md — SC4; evidence: T001/AC4, T001/AC14, T001/AC15. E9 and E10: `test_blocks_start_a_line`, `test_first_block_stands_beside_the_mark` and `test_no_break_is_written_twice_or_first` in `tests/test_block_line_breaks_gate.py`, recorded pass.
- **Finding**: none
- **Fix direction**: none
- **Surface**: sphinx-build

### SC5 — A project with neither a numbered item in a table header nor a rubric or raw Typst block in such a construct gets the same `.typ` files as before.

- **Verdict**: met
- **Check**: none
- **Observed**: T001/AC5. Also a project of 12 documents: only those with a header figure or such a rubric differ from before; a rebuild after touching three of them, and a build with `-j 4`, give the same bytes.
- **Reference**: .project/review/wave-1.cycle1.md — SC5
- **Finding**: none
- **Fix direction**: none

### SC6 — `[Unreleased]` in `CHANGELOG.md` names, in words for users, the numbers in repeated headers (#243) and the rubric and raw blocks (#252, with PR #261 by its author). No released section changes.

- **Verdict**: met
- **Check**: none
- **Observed**: T001/AC6. The text is true in own builds: numbers, equations with a template, lists, and the constructs it names. The limit stated in the released 1.0.1 section is unchanged, as required.
- **Reference**: .project/review/wave-1.cycle1.md — SC6
- **Finding**: none
- **Fix direction**: none
