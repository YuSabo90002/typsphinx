# Archive — 011-typst-package-updates

Milestone: typst-package-updates
Shipped: 2026-12-27
Final verdict: all criteria met; project verify passed
Waves: 1  Tasks: 1 done / 1 total  Review cycles used: 1
Carried forward: none

## Success criteria at ship

| Criterion | Verdict | Evidence |
|-----------|---------|----------|
| A default build uses mitex 0.2.8, diagraph 0.3.8 and gentle-clues 1.3.3 with the unchanged codly packages. In the PDF `\lVert` and `\rVert` are one double bar that grows with the formula, and `gather*` works. The documents of the test suite, the documentation and the four examples look as before. | met | .project/review/wave-1.cycle1.md — SC1; evidence: `typstpdf` builds with both versions, pages looked at: `\lVert x \rVert` is one double bar, taller with `\bigl`, `\Biggl` and with `\left` around a nested fraction; backslash-pipe, alone and after `\left`, is unchanged. `gather*` and `\textperthousand` stop the old build (`unknown environment: \gather*`) and work in the new one. Own page comparison at 100 ppi, old against new: docs 166 pages, basic 4, advanced 9, charged-ieee 2 and 2, 0 different. Test-suite documents: `evidence-codebase.md`, 3406 documents, 0 different (recorded, not repeated). E1: `tests/test_math_norm_render_gate.py` passes and has 10 failures with mitex 0.2.7. |
| The documentation names the new versions and quotes the new error text for broken DOT. The changelog says what users notice, among it that `:layout: fdp` can place nodes differently and that a template pinning an old default version gets the drift warning. | met | .project/review/wave-1.cycle1.md — SC2 |
| A change of the five versions in only `typst_deps.py` and the version table of the user guide passes the whole suite. The gates still fail for a missing or reordered package, a malformed version, a table that differs from the module, and a pin elsewhere. | met | .project/review/wave-1.cycle1.md — SC3 |
| Renovate, run locally on a copy with the old versions, finds exactly the five packages in both places, proposes exactly the three updates, each as its own pull request, and proposes nothing for Python and GitHub Actions. `dependabot.yml` is unchanged. | met | .project/review/wave-1.cycle1.md — SC4 |
| A test without network access fails when the Renovate patterns no longer find the five packages or when another part of Renovate is switched on. | met | .project/review/wave-1.cycle1.md — SC5 |
| The test run fetches every Typst package that several tests use before the first test, one after another and with retries. On Windows with an empty cache, a full run stores no further package after that. No package list is kept by hand. | met | .project/review/wave-1.cycle1.md — SC6; evidence: Windows, scratch run 52109548437 at a commit whose only parent is the reviewed HEAD: in all four `suite` jobs 13 packages before and after the full shard and `LISTS EQUAL`; both `repeat` jobs passed 25 of 25 rounds with a deleted cache, no download error. The earlier run 52081651553 shows the unpack error without the fetch. Linux, empty cache, four workers, full suite: 5456 passed, list of files, sizes and times identical before and after. The list of specs is read from files; none is kept by hand. E3 and E4: `tests/test_typst_package_fetch_gate.py` (order with workers, serial, tests with several builds, retry, other errors) passes on Linux and Windows and fails when the hook, the retry or the worker check is removed. By hand: a missing package and a missing version next to mitex 0.2.8 do not stop its fetch. |
| Without a network, tests that need no package still run, after one warning. `pytest <test id>` with a filled cache takes at most one second longer. | met | .project/review/wave-1.cycle1.md — SC7 |
| A new changelog entry under `[Unreleased]` fails no test. | met | .project/review/wave-1.cycle1.md — SC8 |
| `CLAUDE.md` describes the update path, the split between Renovate and Dependabot, and the fetch. | met | .project/review/wave-1.cycle1.md — SC9 |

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
- tasks/T001-typst-package-updates.md

## Notes

- none
