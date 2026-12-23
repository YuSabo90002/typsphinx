# Archive — 002-graphviz-fit-page

Milestone: graphviz-fit-page
Shipped: 2026-12-24
Final verdict: all criteria met; project verify passed
Waves: 3  Tasks: 3 done / 3 total  Review cycles used: 3
Carried forward: 1 DOCS-AUDIT ruling(s)

## Success criteria at ship

| Criterion | Verdict | Evidence |
|-----------|---------|----------|
| In the PDF, a diagram whose natural width is larger than the text width is shown whole: every node is visible, its width is at most the text width, and its proportions are unchanged. | met | typsphinx/translator.py:7233, .project/review/wave-1.cycle3.md |
| In the PDF, a too-wide diagram is also shown whole, within the width of its container, in each of these places: with a `:caption:`, in a bullet list item, in a block quote, in an admonition, and in a `list-table` cell. | met | typsphinx/translator.py:7233, .project/review/wave-1.cycle3.md |
| In the PDF, a diagram whose natural height is larger than the text height is shown whole on one page, with its proportions unchanged. When it has a `:caption:`, including one that wraps to three lines, the diagram and the whole caption are inside the text area of that same page. | met | typsphinx/translator.py:7352, .project/review/wave-1.cycle3.md |
| In the PDF, a diagram that fits, including one whose natural size equals the available width or height, has the same size and position as before this milestone. It is never enlarged. | met | .project/review/wave-1.cycle3.md, tests/test_graphviz_fit_render_gate.py |
| `docs/source/user_guide/diagrams.rst` says that a diagram that does not fit is scaled down, that a very large one therefore gets very small text, and that no warning is given. `CHANGELOG.md` has an entry for the change under `## [Unreleased]`. | met | docs/source/user_guide/diagrams.rst:57, CHANGELOG.md:11 |
| The two stale statements are correct: `CLAUDE.md` no longer says that tests take the `rootdir` fixture to reach `test-basic`, and `typsphinx/templates/README.md` says that the built-in bundle is copied only in builds that use it. | met | CLAUDE.md:80, typsphinx/templates/README.md:3 |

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
- review/wave-1.cycle3.md
- tasks/T001-fit-graphviz-diagrams.md
- tasks/T002-fix-wave-1-cycle-1.md
- tasks/T003-fix-wave-1-cycle-2.md

## Notes

- none
