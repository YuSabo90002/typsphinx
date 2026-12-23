# Review — wave 1, cycle 3

Reviewed HEAD: 0ab8442cefdb0ea5131f5c038aa849bea078e0b6
Review scope: final

Wave verdict: pass
Cycle: 3
Depth: full
Tasks reviewed: 1

Inspection mode: product at the reviewed HEAD. The parent of landing 1ffd8749ee08f0dc30c1bf62a6bfae264d2c2d96 is T001's base 19e35fab73a9fe32f0f795515acbe6e3200fa8a9, the parent of 15c1a8c079f3171bfb712091c24acba17f4917e4 is T002's base de9e8b0c8028dceeb3872f4491680aef297db5ec, and the parent of 16b5df8c716e833b81edfac2c88f80ec8d66c53a is T003's base 06608d4b6abe0c656a523326528c623c5b2a3d4c. The only later change is `.project/build/verify-ledger.jsonl`, so every product blob equals the last landing blob. The recorded Verify commands and the project Verify were not re-run. Own projects were built with the current translator and the base translator (19e35fab), each in a copy of the package; the imported path was asserted. Where the base aborts with `expected semicolon or line break`, a base copy with only the list-item separator added served as the comparison. The T002 translator served as a control: the same sweep finds its known footnote defect, so the comparison can fail.

## T001 — Scale Graphviz diagrams that do not fit down to the space they are in: pass

- ✅ T001/AC1 — `test_wide_diagram_is_whole_and_as_wide_as_its_container[wide_plain]` in the recorded Verify of T003, exit 0; own page confirms it (SC1).
- ✅ T001/AC2 — the same test covers the caption, list, quote, admonition and table documents; recorded pass; own pages confirm it (SC2).
- ✅ T001/AC3 — `test_tall_diagram_is_whole_on_one_page` and `test_caption_of_tall_diagram_is_below_it_in_the_text_area`, now also with `tall_admonition_blocks`; recorded pass; own pages confirm it (SC3).
- ✅ T001/AC4 — `test_diagrams_that_fit_look_like_a_bare_render_call`, `test_containers_whose_diagrams_fit_break_the_same` with four templates, and the exact-width and exact-height test; recorded pass; own sweeps confirm it (SC4).
- ✅ T001/AC5 — docs/source/user_guide/diagrams.rst:57-75 and CHANGELOG.md:11-18.
- ✅ T001/AC6 — CLAUDE.md:80 and typsphinx/templates/README.md:3-10.
- ✅ T001/AC7 — `test_user_supplied_dependencies_file_needs_no_new_export`, and `test_user_supplied_clue_needs_only_a_title_and_a_body` for three clue forms; recorded pass; own dependencies file confirms it (SC3).
- ✅ T001/AC8 — the `:numref:`, `:layout:` and `:alt:` gates passed in the recorded Verify; own document with references inside and after the containers gives the numbers of the base.
- ✅ T001/AC9 — the recorded Verify ends with the new gate failing on the base translator, 49 failed and 37 passed, as the command requires.
- ✅ T001/AC10 — the recorded Verify with exit 0 includes `black --check`, `ruff check` and `mypy`.
- ✅ T001/IF1 — the interface contract is None.

Repairs T002 and T003: their acceptance criteria are the texts of SC3 and SC4, judged below. Changed paths are all in their files lists or their task files.

Warnings (non-blocking):
- A template with the global rule `#set place(float: true)` no longer compiles when an admonition, table or legend holds a diagram: `vertical floating placement must be auto, top, or bottom`. The base compiles. The probe at `typsphinx/translator.py:7377` calls `place(...)` without a `float` argument; `place(float: false, ...)` is the likely fix, not tried. This was found by searching for rules that disturb the probe. It is not judged as a failure of SC4, because no fitting page of an ordinary template changes and a global rule like this also breaks other `place` calls without a vertical alignment.
- A template that sets an inset or a stroke on every block, globally or with `show figure: set block(inset: 6pt)`, moves a fitting diagram by one more inset (6pt there) and draws one more frame, since T001: the `layout()` around the diagram counts as a block too. Not judged as a failure of SC4, because under such a rule the base already cuts the last node and stacks frames inside every diagram (diagraph's own blocks take the rule), so there is no usable picture before the milestone to keep. Rules for block spacing, width, fill, outset, clip and radius change nothing.
- An own clue function that draws an unbreakable `rect` instead of a `block` is not made breakable. A page-tall diagram in it is whole on the paper, but ends 34pt below the text area, over its border and the text after it. The base cuts the same page after a few nodes, so nothing got worse.
- An admonition that starts with a page-tall diagram leaves its title bar alone on the page before. Nothing is cut and no criterion speaks about the title.
- The Log of T003 reports that the title of a too-tall admonition can appear on two pages when it starts with an unbreakable block that cites a footnote. One own document of that shape did not show it; the diagram and the footnote were whole and printed once. No criterion speaks about the title.
- The caption of a captioned table or of a figure with a legend that is too tall can stand alone on the next page. SC3 speaks about the caption of the diagram.
- In list items one bullet-edge pixel per page differs from the base by 1 of 255 levels. Size and position are the same.
- Compile time: 100 notes, 100 captioned tables and 100 captioned diagrams take 1.9 s against 0.4 s; 20 diagrams inside five nested notes take 1.3 s against 0.1 s.
- Captioned figures in table cells do not compile, on the base too (#238).

Contract violations (blocking):
- none

## Intent coverage

### SC1 — In the PDF, a diagram whose natural width is larger than the text width is shown whole: every node is visible, its width is at most the text width, and its proportions are unchanged.: pass
- ✅ Own 12-node diagram is whole between x=72 and x=523 of a text area from 70.9 to 524.4, with first and last node in proportion. E1 (SC4), E5 and N1 (SC5) are covered there.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf` on an own project with 12 long-labelled nodes on one rank; page rendered to PNG, viewed and measured
- **Observed**: no Typst warning; all 12 nodes visible inside the text area; on the base the last node is cut off

### SC2 — In the PDF, a too-wide diagram is also shown whole, within the width of its container, in each of these places: with a `:caption:`, in a bullet list item, in a block quote, in an admonition, and in a `list-table` cell.: pass
- ✅ The diagram is whole within its container in every named place. E2 holds and N3 is dismissed.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf` on own pages with the same diagram under a three-line caption, in a bullet item between text, in a quote, in a note, in a `list-table` cell, in a captioned table and in a note in a cell; pages viewed and measured
- **Observed**: both end nodes and all nodes between them are inside the container on every page, text before and after keeps its order, no Typst warnings

### SC3 — In the PDF, a diagram whose natural height is larger than the text height is shown whole on one page, with its proportions unchanged. When it has a `:caption:`, including one that wraps to three lines, the diagram and the whole caption are inside the text area of that same page.: pass
- ✅ Every own tall diagram that compiles is whole on one page inside the text area, and every caption is whole below it on the same page. The cycle 2 failure is gone. E3 and N2 hold.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf` on 19 own pages with a 26-node or 60-node chain: plain, captions of one, three and six lines, list, quote, note alone, note after a long paragraph, three nested admonitions, topic, sidebar, `versionadded`, legend, definition, tables with a one-line and a ten-line header, stub column, note in a captioned table; then a `typst_dependencies` file whose clue functions take only `title` and a body, a document reached through two toctrees, four masters sharing documents, a docname with a space, quotes and non-ASCII letters, a content file compiled alone and one included twice under different page sizes; pages viewed and measured
- **Observed**: first and last node have the same size and are on one page inside the text area, the last caption word is on that page, table headers repeat, and no Typst warning appears. The clue functions built from a plain and a labelled block build and break; the `rect` form is under Warnings. With footnotes, equations, `:numref:`, `:ref:` and `:name:` in and after breaking containers all numbers equal the base and each footnote is printed once. The two pages with a captioned diagram in a table cell abort on the base too (#238)

### SC4 — In the PDF, a diagram that fits, including one whose natural size equals the available width or height, has the same size and position as before this milestone. It is never enlarged.: pass
- ✅ Containers whose diagrams fit give the same pages as the base in all sweeps, including footnotes near a page end and the template rules that failed in cycle 2. E1 and E4 hold and N4 is dismissed.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typst` with both translators, wrappers compiled with typst-py: 22 own documents (plain, captioned, notes with 0, 1 and 3 footnotes, footnote in a caption, topic, titled admonition, nested, tables, lists, quote, legend, definition, after a heading, inside a footnote) at 44 vertical positions; 12 of them at 13 positions under 24 template rules for figure, table and block spacing, floating figures, two columns, own `pagebreak`, `block`, `figure` and `place` rules, sticky blocks, alignment and right-to-left text; containers grown in 1pt steps up to the page height; exact width and height with 1pt less and more
- **Observed**: all pages are identical, except one bullet-edge pixel of 1 level in list items; page counts and Typst warnings are the same. Pages with an automatic width and a 500pt height differ only where the diagram or its container does not fit. A container changes only from the point where it is taller than the page. Exact width and height are identical to the bare call, 1pt more too, and 1pt less is scaled. The rules `#set place(float: true)` and `set block` with an inset or a stroke are under Warnings. All 195 fixture and example projects without a diagram directive give byte-identical `.typ` files (886 files)

### SC5 — `docs/source/user_guide/diagrams.rst` says that a diagram that does not fit is scaled down, that a very large one therefore gets very small text, and that no warning is given. `CHANGELOG.md` has an entry for the change under `## [Unreleased]`.: pass
- ✅ docs/source/user_guide/diagrams.rst:57-69 says scaled down, very small text and no warning; CHANGELOG.md:11-16 is under `## [Unreleased]`, `### Fixed`. Both match what was observed. E5 and N1 hold; E6 and N5 are dismissed.

### SC6 — The two stale statements are correct: `CLAUDE.md` no longer says that tests take the `rootdir` fixture to reach `test-basic`, and `typsphinx/templates/README.md` says that the built-in bundle is copied only in builds that use it.: pass
- ✅ CLAUDE.md:80 says that none takes the `rootdir` fixture, and a search of `tests/*.py` finds only its definition in conftest.py:16. typsphinx/templates/README.md:3-10 ties the copy to use of the `"typst"` key. E7 and N6 are dismissed.

Edge coverage and Prohibitions: there are no `held-out` edges and no `judgment` prohibitions. E1 to E5, N1 and N2 hold; E6, E7 and N3 to N6 are dismissed.

## Fixed since last cycle

- SC3 (cycle 2) — confirmed fixed: clue functions that accept only `title` and a body build with a too-tall diagram; the clue function gets no new argument.
- SC3 (a), (b), (c) and (d) (cycle 1) — still fixed: chain alone in a note, after a long paragraph, with a six-line caption in a note, and under a ten-line table header.
- SC4 (cycle 2) — confirmed fixed: notes with one and three footnotes, topics and captioned tables near a page end, figure and table spacing, and floating figures equal the base.

## Summary for orchestrator

- blocked findings: none
- repeat offenders: none
- warnings worth a human eye: a template with a global `#set place(float: true)` does not compile with a diagram in a container; compile time grows for documents with many or nested diagram containers
