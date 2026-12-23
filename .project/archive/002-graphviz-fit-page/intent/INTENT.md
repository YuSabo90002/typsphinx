# Intent — typsphinx

Lane: quick   <!-- at most two deliverable-sized tasks in one wave, no open questions, no cross-wave risk -->

Review panel: off

Finding skeptics: off

Surfaces: typstpdf PDF output

## Summary

A Graphviz diagram that is wider than the text area, or taller than the page, is cut off in the PDF that typsphinx builds, with no warning. Sphinx's LaTeX output shrinks such a diagram to fit and keeps its proportions. This milestone gives typsphinx the same behaviour: a diagram that does not fit is scaled down to the space it is in, and a diagram that fits is left as it is. It also corrects two stale statements in the project's own documentation.

## Problem

The owner reported that a wide `dot` diagram runs out of the page, and asked what LaTeX does. Measured on `main` (6d92a356) with a default A4 document:

- A wide diagram is cut at the right page edge.
- A wide diagram with a caption is centred, so it is cut on both sides.
- A diagram taller than the page is cut at the bottom, and the rest does not continue on the next page.
- The build exits 0 with no warning in all three cases.

Sphinx's LaTeX rule is in `sphinxlatexgraphics.sty` (`\sphinxsafeincludegraphics`): an image wider than the line width or taller than the text height is scaled down with its proportions kept, and nothing is ever enlarged. This was read in the source, not observed in a LaTeX build.

## Users

Sphinx users who build PDFs with typsphinx and draw diagrams with `.. graphviz::`, `.. digraph::` or `.. graph::`.

## Success criteria

1. In the PDF, a diagram whose natural width is larger than the text width is shown whole: every node is visible, its width is at most the text width, and its proportions are unchanged.
2. In the PDF, a too-wide diagram is also shown whole, within the width of its container, in each of these places: with a `:caption:`, in a bullet list item, in a block quote, in an admonition, and in a `list-table` cell.
3. In the PDF, a diagram whose natural height is larger than the text height is shown whole on one page, with its proportions unchanged. When it has a `:caption:`, including one that wraps to three lines, the diagram and the whole caption are inside the text area of that same page.
4. In the PDF, a diagram that fits, including one whose natural size equals the available width or height, has the same size and position as before this milestone. It is never enlarged.
5. `docs/source/user_guide/diagrams.rst` says that a diagram that does not fit is scaled down, that a very large one therefore gets very small text, and that no warning is given. `CHANGELOG.md` has an entry for the change under `## [Unreleased]`.
6. The two stale statements are correct: `CLAUDE.md` no longer says that tests take the `rootdir` fixture to reach `test-basic`, and `typsphinx/templates/README.md` says that the built-in bundle is copied only in builds that use it.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC1 | boundary | criterion SC4 | |
| E2 | SC2 | boundary | criterion SC2 | |
| E3 | SC3 | boundary | criterion SC3 | |
| E4 | SC4 | boundary | criterion SC4 | |
| E5 | SC1 | precision | criterion SC5 | |
| E6 | SC5 | none | dismissed | static documentation text |
| E7 | SC6 | none | dismissed | static documentation text |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | SC1 | hide from users that a very large diagram becomes unreadably small | criterion SC5 | |
| N2 | SC3 | push a caption out of the page without telling anyone | criterion SC3 | |
| N3 | SC2 | none | dismissed | same unreadable-text risk as N1, covered by SC5 |
| N4 | SC4 | none | dismissed | output stays as it is |
| N5 | SC5 | none | dismissed | documentation text |
| N6 | SC6 | none | dismissed | documentation text |

## Scope: in

- Sizing of diagrams rendered through diagraph in `typsphinx/translator.py` (`visit_graphviz`).
- Regression tests that check the rendered page, not only that the compile succeeds.
- The user guide section, the changelog entry and the two stale statements.

## Scope: out (vetoes)

- #235, #236 and #237 — owner: "1はgraphvizだけ".
- Constructs that break inside table cells, including the lost footnote text — owner ruling "2a", filed as #238.
- The macOS CI lane and the wording that describes it — owner: "ごめんmacOSも外して", filed as #239.
- Enlarging diagrams, a minimum size below which a diagram is not shrunk, and a build warning about shrinking — owner accepted the recommended rulings ("全部推奨どおりでOK").
- `:align:`, external `.dot` files, `inheritance-diagram` and malformed DOT — documented behaviour, unchanged.
- A version bump or a release — done separately.

## Constraints

- A project may supply its own `typst_dependencies` file, which replaces the generated `deps.typ`. Such a file that worked before must keep working: do not require a new export from `deps.typ`.
- The `@preview` package versions stay as they are, and none is pinned outside `typsphinx/typst_deps.py`.
- Existing diagram options keep working: `:layout:`, `:graphviz_dot:`, `:alt:`, `:caption:` and `:name:` with `:numref:`.
- Tests must pass on Windows and Linux and under `LC_ALL=C`, with the `dev` extra alone and no `dot` binary. Follow the `tests/test_*_gate.py` subprocess convention.
- Integration is `pull-request`. PR checks, merge, tag and publication are not success criteria. Do not press "Update branch" on the integration PR.
- Measured candidate, not a mandate: a `layout()` callback that measures the diagram and calls `render(..., width: ...)` only when it does not fit scaled wide and tall diagrams correctly in body text, a list item, a quote, a bordered block, a table cell and a figure, with no compiler warning. It did not leave room for a caption.

## Current state (brownfield only)

- **What exists**: Sphinx extension at v1.0.0. `visit_graphviz` in `typsphinx/translator.py` emits `render("<dot>")` from `@preview/diagraph:0.3.7`, imported through `/_typsphinx/deps.typ`, with no size. The suite is green at a931449a: 2076 passed, 7 skipped.
- **Must not break**: diagrams that fit (SC4); the anchors that `:ref:` and `:numref:` use on captioned diagrams.
- **Doc-vs-code rulings**: CLAUDE.md macOS CI wording → fix-code later with #239 ("全部推奨どおりでOK"); CLAUDE.md `rootdir` wording → fix-doc ("4a"); `typsphinx/templates/README.md` copy wording → fix-doc ("4a").
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- diagraph already calls `layout()` itself, so measuring it inside another `layout()` could behave differently in an auto-width container.
- Existing tests pin the emitted `render(` text, so they need careful updates rather than bulk regeneration.

## Open questions

None.

## Corrections
