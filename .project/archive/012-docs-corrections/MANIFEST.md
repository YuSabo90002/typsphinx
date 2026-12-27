# Archive — 012-docs-corrections

Milestone: docs-corrections
Shipped: 2026-12-28
Final verdict: all criteria met; project verify passed
Waves: 1  Tasks: 2 done / 2 total  Review cycles used: 1
Carried forward: none

## Success criteria at ship

| Criterion | Verdict | Evidence |
|-----------|---------|----------|
| With `app.add_node(<node>, typst=(visit, depart))` in `conf.py`, `sphinx-build -b typst` and `-b typstpdf` both run the handlers: their output is in the `.typ` file and in the PDF, and there is no `unknown node type` warning. A registered handler wins over the handler of typsphinx for the same node. A project without such handlers gets the same `.typ` files as before. | met | .project/review/wave-1.cycle1.md — SC1; evidence: T001/AC1, recorded Verify plus own builds: handlers run with both builders, output in `.typ` and PDF, no `unknown node type`; output of 198 fixture projects is byte-identical to base da5fc16c. E1: `test_handlers_of_new_nodes_run` passes for `typst` and `typstpdf` (pair_box own handler, plain_box fallback); own build with `typstpdf=` on one node and only `typst=` on another shows both in one PDF. E2: the same test covers a missing depart, SkipNode and an `html`-only node with one warning and its text; `test_handler_wins_and_gets_only_its_own_nodes` passes. |
| On the documentation site, each confirmed finding on an `.rst` page (R01–R16, N01–N28 in `evidence-codebase.md`) no longer applies: the statement agrees with the code, or it is gone. The section on third-party nodes shows an example that works. N27 is corrected in the text only. | met | .project/review/wave-1.cycle1.md — SC2; evidence: T002/AC1: R01-R16 and N01-N28 on `.rst` pages compared one by one with the diff d3476e3c..HEAD, the code and the built HTML; none still applies. The third-party node example works as written; N27 changed in the text only. |
| The suite builds the corrected examples from the text of the pages with typstpdf, and fails when one stops compiling: the configuration, template, output layout and math examples named in the findings, the two samples of the 0.7.1 guide, and both approaches of `examples/charged-ieee/README.md`. | met | .project/review/wave-1.cycle1.md — SC3; evidence: T002/AC2: `tests/test_docs_examples_build_gate.py` takes the blocks from the pages and builds them with typstpdf; recorded Verify passes. Own mutation: with the d3476e3c version of each page put back, the matching tests fail (configuration 12, templates 2, basic 3, advanced 3, changelog guide 2, README 3, output layout 1 failures). E3: `test_a_missing_example_is_an_error` passes for every marked example (missing block, doubled block, renamed section). |
| On the API page of the documentation site, the built `api/index.html` contains no `<cite>` element from a typsphinx docstring and no lost backslash (the nine docstrings of R27), and the docstrings of R21–R25 and N29–N31 say what the code does. | met | .project/review/wave-1.cycle1.md — SC4 |
| In `CHANGELOG.md` only the errors R17, R19, R20 and the dates of 0.9.0 (2026-08-22) and 0.9.6 (2026-09-22) are corrected in released sections; no other released line changes. `[Unreleased]` names what users notice. | met | .project/review/wave-1.cycle1.md — SC5 |
| Rows 1, 2, 4 and 6–14 of the remediation queue in `DOCS-AUDIT.md` are done as suggested; "Tables and figures" becomes "Tables" in the advanced example. | met | .project/review/wave-1.cycle1.md — SC6 |
| The error message for a missing typst package no longer names the `[pdf]` extra and gives a command that installs the package. | met | .project/review/wave-1.cycle1.md — SC7 |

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
- tasks/T001-node-handlers-docstrings.md
- tasks/T002-documentation-corrections.md

## Notes

- none
