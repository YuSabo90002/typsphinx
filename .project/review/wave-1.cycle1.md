# Review — wave 1, cycle 1

Reviewed HEAD: 353d28467d8b23326272a60776b779d8e904c919
Review scope: final

Wave verdict: blocked
Cycle: 1
Depth: full
Tasks reviewed: 1

Inspection mode: product at the reviewed HEAD. The parent of landing 1ffd8749ee08f0dc30c1bf62a6bfae264d2c2d96 is T001's base 19e35fab73a9fe32f0f795515acbe6e3200fa8a9, and the only later change is `.project/build/verify-ledger.jsonl`, so every product blob equals the landing blob. The recorded Verify and the project Verify were not re-run. Own projects were built with the current translator and with the base translator in a copy of the package.

## T001 — Scale Graphviz diagrams that do not fit down to the space they are in: pass

- ✅ T001/AC1 — `test_wide_diagram_is_whole_and_as_wide_as_its_container[wide_plain]` checks both end nodes, the container width and the proportions; recorded Verify 359 passed, 6 skipped.
- ✅ T001/AC2 — the same test covers `wide_caption`, `wide_list`, `wide_list_caption`, `wide_list_text`, `wide_quote`, `wide_admonition` and `wide_table`; recorded pass.
- ✅ T001/AC3 — `test_tall_diagram_is_whole_on_one_page` and `test_caption_of_tall_diagram_is_below_it_in_the_text_area` cover no caption, one line and three lines, in body text; recorded pass. The tests this criterion asks for exist; SC3 itself fails in an admonition, see below.
- ✅ T001/AC4 — `test_diagrams_that_fit_look_like_a_bare_render_call` compares pixels and `test_diagram_that_fits_exactly_is_not_scaled` has a 3pt control; recorded pass, repeated with own inputs.
- ✅ T001/AC5 — docs/source/user_guide/diagrams.rst:57-74 and CHANGELOG.md:10-16.
- ✅ T001/AC6 — CLAUDE.md:80 and typsphinx/templates/README.md:6-10.
- ✅ T001/AC7 — `test_user_supplied_dependencies_file_needs_no_new_export`, recorded pass; an own project with the base `deps.typ` as `typst_dependencies` also builds.
- ✅ T001/AC8 — own `:name:`, `:numref:`, `:ref:`, `:layout:` and `:alt:` pages resolve the same as on the base; existing gates passed in the recorded Verify.
- ✅ T001/AC9 — recorded Verify: 22 failed, 17 passed for the new gate on the base translator, as intended; it passes with the change.
- ✅ T001/AC10 — recorded Verify with exit 0 includes `black --check`, `ruff check` and `mypy`.
- ✅ T001/IF1 — the interface contract is None.

Warnings (non-blocking):
- An inline target in a diagram caption loses its text in the PDF; the base does the same.
- A tall diagram in a `list-table` cell under a one-line header row is whole and visible, but it crosses the bottom border of the table and ends 11pt inside the bottom margin.

Contract violations (blocking):
- none

## Intent coverage

### SC1 — In the PDF, a diagram whose natural width is larger than the text width is shown whole: every node is visible, its width is at most the text width, and its proportions are unchanged.: pass
- ✅ Own 12-node diagram is whole between x=72.5 and x=523.0 of a text area from 70.9 to 524.4; the first node shrank from 113x35.5 to 32x9.5pt measured, in proportion within pixel rounding. E1 (SC4), E5 and N1 (SC5) hold.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf src new`, own project with 12 long-labelled nodes on one rank, page rendered to PNG, viewed and measured
- **Observed**: exit 0, no Typst warning, all 12 nodes visible in the text area; on the base the last nodes are cut off

### SC2 — In the PDF, a too-wide diagram is also shown whole, within the width of its container, in each of these places: with a `:caption:`, in a bullet list item, in a block quote, in an admonition, and in a `list-table` cell.: pass
- ✅ The diagram is whole within its container in every named place. E2 holds.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf src new`, own pages with the diagram captioned, in bullet items (alone, and between text), a quote with attribution, a warning, and table cells (alone, and after text); also nested lists, a table inside a list inside a note, a definition, a field body, a topic, a container, a footnote, an auto-width table and a figure legend
- **Observed**: exit 0, no Typst warnings, first and last node visible inside the container on every page; text before and after keeps its order. The base cuts all of them, or aborts when text precedes the diagram in a list item

### SC3 — In the PDF, a diagram whose natural height is larger than the text height is shown whole on one page, with its proportions unchanged. When it has a `:caption:`, including one that wraps to three lines, the diagram and the whole caption are inside the text area of that same page.: fail
- ❌ In the PDF, a diagram whose natural height is larger than the text height is shown whole on one page, with its proportions unchanged. When it has a `:caption:`, including one that wraps to three lines, the diagram and the whole caption are inside the text area of that same page. — found: whole in body text, a list item and a quote, but not in an admonition or under a tall table header. (a) A 26-node chain in `.. note::` with nothing else in it loses most of its last node (3pt of 12pt visible). (b) With one five-line paragraph before it, node 22 is cut, and nodes 23 to 25 and the text after the diagram are missing. (c) The chain in a note with a caption that wraps to four lines there loses the last caption line, which is also what N2 forbids. (d) In a `list-table` cell whose header row is ten lines high, the last nodes run off the paper. The build exits 0 without a warning each time. `typsphinx/translator.py:7273` takes `size.height`, the full page height, as the room, and `_visit_admonition` (`typsphinx/translator.py:6649`) opens a gentle-clues block that does not break and clips. The base cuts these too, so this is not a regression, but SC3 has no exception for containers, no numbered correction adds one, and the paragraph in `docs/source/user_guide/diagrams.rst` cannot waive a criterion; (d) is not documented at all.
  fix: for an admonition that contains a graphviz node, bind its body and emit the clue inside `layout(area => ...)` with `breakable: measure(width: area.width, clue).height > area.height`, so only a clue that cannot fit on a page may break. Tried by hand on the emitted files of (b), (c) and a topic: the whole diagram and whole caption land on one page, with no Typst warning. Check that labels and footnotes in the body are not duplicated, that clues that fit are pixel-identical, and nested clues. For (d), reserve the height of the repeated header, or do not repeat it when the cell holds a diagram that needs the room. Add gate pages for (a) to (d) and remove the limitation from `diagrams.rst`. The alternative is a user ruling through define that narrows SC3 in `## Corrections`.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf src new` and `uv run python -m sphinx -b typstpdf src2 new2`, own 26-node and 60-node chains without a caption, with one line, with three lines, with markup, a footnote, math and references in the caption, as the tenth figure, and in a list item, quote, table cell, note and topic; pages viewed and measured
- **Observed**: in body text, list and quote the chain is whole on one page (y 73 to 769 of a text area ending at 771) and the caption is whole below it, inside the text area; the footnote and caption appear once. In a note and a topic the last nodes or the last caption line are cut; under a tall table header the last nodes leave the paper. E3 and N2 fail for those cases

### SC4 — In the PDF, a diagram that fits, including one whose natural size equals the available width or height, has the same size and position as before this milestone. It is never enlarged.: pass
- ✅ Pages with fitting diagrams are byte-identical PNGs between the base and the current translator, and an exact fit is not scaled. E4 holds.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf src3 new3` with both translators: small diagrams plain, captioned, in a list item, quote, note, fixed and auto-width table cells, one-node and empty graphs, and a 9-node chain that moves to the next page; then the emitted expression against the bare `render` call in a block of exactly the natural width or height, and 1pt more and less
- **Observed**: all 12 compared pages of the three documents are identical; exact width and exact height are identical to the bare call, 1pt more too, and 1pt less is scaled

### SC5 — `docs/source/user_guide/diagrams.rst` says that a diagram that does not fit is scaled down, that a very large one therefore gets very small text, and that no warning is given. `CHANGELOG.md` has an entry for the change under `## [Unreleased]`.: pass
- ✅ docs/source/user_guide/diagrams.rst:57-69 says scaled down, very small text and no warning; CHANGELOG.md:11-14 is under `## [Unreleased]`, `### Fixed`. E5 and N1 hold; E6 and N5 are dismissed.

### SC6 — The two stale statements are correct: `CLAUDE.md` no longer says that tests take the `rootdir` fixture to reach `test-basic`, and `typsphinx/templates/README.md` says that the built-in bundle is copied only in builds that use it.: pass
- ✅ CLAUDE.md:80 says that none takes the `rootdir` fixture; a search of `tests/*.py` finds only its definition in conftest.py:16. typsphinx/templates/README.md:6-10 ties the copy to use of the `"typst"` key, which matches `_copy_used_template_bundles()` in typsphinx/builder.py:2332. E7 and N6 are dismissed.

Edge coverage and Prohibitions: there are no `held-out` edges and no `judgment` prohibitions. E1, E2, E4, E5 and N1 hold; E3 and N2 fail with SC3. E6, E7 and N3 to N6 are dismissed.

## Summary for orchestrator

- blocked findings: SC3, one group — `typsphinx/translator.py`, `tests/test_graphviz_fit_render_gate.py`, its fixtures and `docs/source/user_guide/diagrams.rst`
- repeat offenders: none
- warnings worth a human eye: if the owner accepts the container limit, SC3 needs a numbered correction; the task Log cannot waive it
