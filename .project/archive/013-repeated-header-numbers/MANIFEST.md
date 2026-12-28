# Archive — 013-repeated-header-numbers

Milestone: repeated-header-numbers
Shipped: 2026-12-28
Final verdict: all criteria met; project verify passed
Waves: 1  Tasks: 1 done / 1 total  Review cycles used: 1
Carried forward: none

## Success criteria at ship

| Criterion | Verdict | Evidence |
|-----------|---------|----------|
| `sphinx-build -b typstpdf` of a project with a table on three or more pages, whose header holds a captioned figure, a captioned Graphviz diagram, a captioned code block or a nested captioned table: the PDF shows the same number for the item on every page, and the items after the table continue from it. All these numbers equal those of `:numref:`. The build output and the warnings of the Typst compiler contain no "did not converge". | met | .project/review/wave-1.cycle1.md — SC1; evidence: T001/AC1, T001/AC7 to T001/AC12. Held-out edges, all passed in the recorded Verify: E1 (`onepage`, `Cg`), E2 (`row`), E3 (`headers`, `nested`, `diagrams`), E4 (`all` and `again`), E5 (`test_other_templates`), E6 (`test_own_dependencies_file`), all in `tests/test_repeated_header_numbers_gate.py`. Swap in cells that span rows: see the first warning. |
| The same holds for equations when the user template numbers them: the number in the header is the same on every page, and the next equation has the number that `:eq:` prints. | met | .project/review/wave-1.cycle1.md — SC2; evidence: T001/AC2, T001/AC13. E7: `test_other_templates` in `tests/test_repeated_header_numbers_gate.py`, recorded pass. |
| In a user template that prints lists of figures, tables or code blocks, an item in a repeated header is listed once, with the page where the table starts. | met | .project/review/wave-1.cycle1.md — SC3; evidence: T001/AC3; `test_lists_show_each_item_once`, recorded pass. |
| In the PDF, a rubric and a raw Typst block that follow text start on their own line in every construct of the table "The defect is in every wrapper" in `evidence-codebase.md` that is marked "joined", in a list item and at the top level. A raw role or a raw substitution in a line of text stays in that line. | met | .project/review/wave-1.cycle1.md — SC4; evidence: T001/AC4, T001/AC14, T001/AC15. E9 and E10: `test_blocks_start_a_line`, `test_first_block_stands_beside_the_mark` and `test_no_break_is_written_twice_or_first` in `tests/test_block_line_breaks_gate.py`, recorded pass. |
| A project with neither a numbered item in a table header nor a rubric or raw Typst block in such a construct gets the same `.typ` files as before. | met | .project/review/wave-1.cycle1.md — SC5 |
| `[Unreleased]` in `CHANGELOG.md` names, in words for users, the numbers in repeated headers (#243) and the rubric and raw blocks (#252, with PR #261 by its author). No released section changes. | met | .project/review/wave-1.cycle1.md — SC6 |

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
- tasks/T001-header-numbers-line-breaks.md

## Notes

- none
