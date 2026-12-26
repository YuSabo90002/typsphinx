# Archive — 004-container-markup

Milestone: container-markup
Shipped: 2026-12-26
Final verdict: all criteria met; project verify passed
Waves: 2  Tasks: 3 done / 3 total  Review cycles used: 2
Carried forward: none

## Success criteria at ship

| Criterion | Verdict | Evidence |
|-----------|---------|----------|
| Inside a table cell, each of these is correct in the PDF: a footnote whose first reference is in the cell, a figure with a caption, a figure with a legend, a captioned `.. graphviz::`, an admonition with a title, a topic, a definition list, an option list, a glossary, a field list, a citation definition, a `py:function` and a `c:function` signature with parameters, a nested table, and a table after a paragraph in a list item. This holds for body and header cells of `list-table` and grid tables. A footnote in a table caption is correct as well. | met | E1: tests/test_container_markup_render_gate.py, recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (2490 passed, 7 skipped, 0 failed); footnote body holding a table: .project/review/wave-1.cycle2.md SC1 |
| Each of `:sub:`, `:sup:`, a footnote reference, an inline target, `:index:`, `:envvar:`, `:pep:` and an inline raw Typst role is correct in the PDF in each of these containers: paragraph, bullet and enumerated list item, table cell, definition term, classifier, glossary term, field body, `:param:` description, attribution, section heading, rubric, `centered`, `hlist`, figure caption, legend, table caption, the titles of an admonition, a topic and a sidebar, and a sidebar subtitle. Emphasis, strong and literal markup in a field name is correct as well. The exceptions are named under Scope: out. | met | E3: tests/test_container_markup_render_gate.py, recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (2490 passed, 7 skipped, 0 failed) |
| The text of an inline target is in the PDF in every container of criterion 2, and a reference to it from a paragraph links to it when it stands outside a heading. Targets without text of their own still print nothing. | met | tests/test_container_markup_render_gate.py (`inline-target-*`, `empty-targets`), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (2490 passed, 7 skipped, 0 failed) |
| In an admonition with a title that is nested in another admonition, a note or a topic, every level shows its own title, once. | met | E5: tests/test_container_markup_render_gate.py, recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (2490 passed, 7 skipped, 0 failed) |
| Documents that already built correctly keep their extracted PDF text, white space aside, compared with commit 41b70bebed3dd2ea576d03e05501610404a3b521: the repository's documentation, the examples `examples/basic` and `examples/advanced`, and a probe project with every construct of criteria 1 and 2 in a paragraph or outside a table, as far as it built before. | met | .project/review/wave-1.cycle1.md SC5, .project/review/wave-1.cycle2.md SC5, .project/tasks/T001-container-markup.md Log |
| `.github/workflows/ci.yml` has no macOS job. A separate workflow runs the test suite on macOS with Python 3.14 once a week and on manual dispatch, and on no other event. `CLAUDE.md`, the comments in the workflows and `tests/test_ci_matrix_gate.py` describe that arrangement, and a test pins both workflow files. | met | .github/workflows/ci.yml:14, .github/workflows/macos.yml:8, CLAUDE.md:88, tests/test_ci_matrix_gate.py |
| `CHANGELOG.md` has entries for the fixes of criteria 1 to 4 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals. | met | CHANGELOG.md, `### Fixed` under `## [Unreleased] |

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
- review/wave-1.cycle2.md
- tasks/T001-container-markup.md
- tasks/T002-macos-workflow.md
- tasks/T003-fix-wave-1-cycle-1.md

## Notes

- none
