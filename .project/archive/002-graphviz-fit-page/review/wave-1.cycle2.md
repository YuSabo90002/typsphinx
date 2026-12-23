# Review — wave 1, cycle 2

Reviewed HEAD: c62cf24341befade1c56ee8b810e2cd002a69b7d
Review scope: final

Wave verdict: blocked
Cycle: 2
Depth: full
Tasks reviewed: 1

Inspection mode: product at the reviewed HEAD. The parent of landing 1ffd8749ee08f0dc30c1bf62a6bfae264d2c2d96 is T001's base 19e35fab73a9fe32f0f795515acbe6e3200fa8a9, the parent of repair landing 15c1a8c079f3171bfb712091c24acba17f4917e4 is T002's base de9e8b0c8028dceeb3872f4491680aef297db5ec, and the only later change is `.project/build/verify-ledger.jsonl`, so every product blob equals the repair landing blob. The recorded Verify commands and the project Verify were not re-run. Own projects were built with the current translator, the base translator (19e35fab) and the T001 translator, each in a copy of the package; the imported path was checked. Where the base aborts with `expected semicolon or line break`, a base copy with only the list-item separator added served as the comparison.

## T001 — Scale Graphviz diagrams that do not fit down to the space they are in: pass

- ✅ T001/AC1 — `test_wide_diagram_is_whole_and_as_wide_as_its_container[wide_plain]`; recorded Verify of T002 395 passed, 6 skipped.
- ✅ T001/AC2 — the same test covers `wide_caption`, `wide_list`, `wide_quote`, `wide_admonition` and `wide_table`; recorded pass.
- ✅ T001/AC3 — `test_tall_diagram_is_whole_on_one_page` and `test_caption_of_tall_diagram_is_below_it_in_the_text_area`, now also with ten container documents; recorded pass.
- ✅ T001/AC4 — `test_diagrams_that_fit_look_like_a_bare_render_call` and the exact-width test exist and pass as recorded. The containers they do not cover are reported under SC4.
- ✅ T001/AC5 — docs/source/user_guide/diagrams.rst:57-75 and CHANGELOG.md:11-18.
- ✅ T001/AC6 — CLAUDE.md:80 and typsphinx/templates/README.md:6-10, unchanged by the repair.
- ✅ T001/AC7 — `test_user_supplied_dependencies_file_needs_no_new_export`, recorded pass, for a too-wide diagram. The too-tall case in an admonition is reported under SC3.
- ✅ T001/AC8 — the `:numref:`, `:layout:` and `:alt:` gates passed in the recorded Verify.
- ✅ T001/AC9 — the recorded Verify ends with the new gate failing on the base translator (the command requires pytest exit code 1 there, and exited 0 overall).
- ✅ T001/AC10 — the recorded Verify with exit 0 includes `black --check`, `ruff check` and `mypy`.
- ✅ T001/IF1 — the interface contract is None.

Repair T002: its one acceptance criterion is the SC3 text. The cycle 1 cases (a) to (d) are fixed, but the repair makes a supported `typst_dependencies` file fail (SC3) and moves diagrams that fit (SC4). Changed paths are all in T002's files list or its task file.

Warnings (non-blocking):
- An admonition that starts with a page-tall diagram leaves its title bar alone on the page before it. Nothing is cut.
- A captioned table with a tall diagram in its last row can put its caption alone on the next page. SC3 speaks about the caption of the diagram, not of the table.
- Compile time: 80 captioned diagrams, 80 nested admonitions and 80 captioned tables take 5.2 s against 2.9 s on the base; 20 diagrams each inside five nested notes take 2.6 s against 0.5 s, because every level measures the levels inside it.
- Footnote text cited in a table cell is lost, on the base too (#238).

Contract violations (blocking):
- none

## Intent coverage

### SC1 — In the PDF, a diagram whose natural width is larger than the text width is shown whole: every node is visible, its width is at most the text width, and its proportions are unchanged.: pass
- ✅ Own 12-node diagram is whole between x=73 and x=522 of a text area from 70.9 to 524.4; first and last node have equal size and the picture is in proportion. E1 (SC4), E5 and N1 (SC5) are covered there.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf wide out`, 12 labelled nodes on one rank; page rendered to PNG, viewed and measured
- **Observed**: exit 0, no Typst warning, all 12 nodes visible in the text area; on the base the last nodes are cut off

### SC2 — In the PDF, a too-wide diagram is also shown whole, within the width of its container, in each of these places: with a `:caption:`, in a bullet list item, in a block quote, in an admonition, and in a `list-table` cell.: pass
- ✅ The diagram is whole within its container in every named place. E2 holds.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf wide out`, the same diagram with a caption, in a bullet item between text, in a quote, in a note, in a table cell and in a captioned table; pages viewed and measured
- **Observed**: exit 0, no Typst warnings; both end nodes are inside the container on every page and text before and after keeps its order

### SC3 — In the PDF, a diagram whose natural height is larger than the text height is shown whole on one page, with its proportions unchanged. When it has a `:caption:`, including one that wraps to three lines, the diagram and the whole caption are inside the text area of that same page.: fail
- ❌ In the PDF, a diagram whose natural height is larger than the text height is shown whole on one page, with its proportions unchanged. When it has a `:caption:`, including one that wraps to three lines, the diagram and the whole caption are inside the text area of that same page. — found: with the packages typsphinx ships, all cycle 1 cases (a) to (d) are whole. But a project whose `typst_dependencies` file defines its own `info`, `tip` or `warning` function without a `breakable` parameter now gets no PDF at all when such an admonition holds a too-tall diagram: `unexpected argument: breakable`, exit 2 (own project `deps`, documents `b_note` and `two_note`). The base builds both with exit 0. This is a new failure, with a different reason than in cycle 1. INTENT.md Constraints: "Such a file that worked before must keep working". Cause: `typsphinx/translator.py:7368` passes `breakable: true` to the clue function, which the translator never did before.
  fix: do not pass a new argument to a clue function. Make the block breakable from outside instead. Tried by hand on the emitted files: replace `typsphinx-clue(breakable: true)` with `show block.where(breakable: false): it => { let f = it.fields(); let b = f.remove("body"); let _ = f.remove("breakable"); if type(b) == content { block(..f, breakable: true, b) } else { it } }` followed by `typsphinx-clue()`. Seven own tall documents (`.. note::`, nested, two diagrams, with a captioned table, in a table) stay pixel-identical to the current output, and the two failing documents build with every diagram whole. Add a gate with a dependencies file whose clue functions accept only `title` and a body.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf tall out`, `wide`, `refs_big` and `deps`: own 26-node and 30-node chains in body text, list, quote, note, nested admonitions, two in one note, sidebar, `versionadded`, figure legend, tables with one, two and ten-line headers, stub column, nested table, note in a table, table in a note, captions of one, three and four lines; pages viewed and measured
- **Observed**: with the shipped packages the first and last node of every chain are on one page inside the text area, captions are whole below them, table headers repeat, and there is no convergence warning. In a document with footnotes, equations, `:numref:`, `:ref:` and `:name:` inside and after such containers all numbers are right, each is counted once, and the PDF has the same 34 links as the base. E3 and N2 hold there. With the own clue functions the build aborts

### SC4 — In the PDF, a diagram that fits, including one whose natural size equals the available width or height, has the same size and position as before this milestone. It is never enlarged.: fail
- ❌ In the PDF, a diagram that fits, including one whose natural size equals the available width or height, has the same size and position as before this milestone. It is never enlarged. — found: three cases in which a small diagram that fits is now at another position than on the base. The T001 translator gives the same pages as the base in all three, so the cause is the outer `layout()` that T002 added (`typsphinx/translator.py:7349` and `typsphinx/translator.py:7401`). (1) Footnotes: a `.. note::` with one `[#f]_` and a 4-node diagram, near the page end. For four of 34 vertical positions (5pt steps, a 20pt window) the diagram moves from page 21, y=444 to page 22, y=128, and a half page stays empty. With two or three footnotes this happens for 12 and 17 of 34 positions. In other positions the note is on the same page as on the base, but the text of its footnote is printed on the page before the note, without its mark. Topics and captioned tables do the same; a whole document grew from 5 to 6 pages. (2) A template with `show figure: set block(above: 40pt, below: 50pt)` or `show table: set block(spacing: 33pt)`: a table that contains a diagram loses this spacing and shifts, captioned or not. (3) A template with `set figure(placement: auto)`: a captioned table with a diagram no longer floats to the top of the page. In both template cases the base honours the rule. Documents without a diagram are unaffected.
  fix: a `layout()` around the block is itself a breakable block with its own spacing, and hides the clue, table or figure from the page. Take the available size from a probe instead and emit the block directly in a `context`. Tried by hand on the emitted files, together with the SC3 fix: replace each `layout(typsphinx-area => {` with `(f => { place(layout(size => [#metadata(size) <typsphinx-area>])); context f(query(selector(<typsphinx-area>).before(here())).last().value) })(typsphinx-area => {`; the closing text stays as it is. With that all footnote pages (six documents, 34 positions each) and the note and table pages of the two template projects are identical to the base, ten tall documents are identical to the current output, and there is no new Typst warning. One other document, a captioned table in a list item, differed from the current output by a one-pixel antialiasing dot on the first page that differs. Another form is fine if it meets the same comparison. Add gate pages for a note and a captioned table with footnotes, swept over the positions near a page end, and for a template with figure and table spacing and with a floating figure, each compared with the bare form.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf fit out` and the projects `fn`, `fn2`, `t_space`, `t_float`, `t_col`, `t_par`, `t_brk`, `t_frame`, `t_auto`, each with the current and the base translator; 26 container documents with 14 vertical positions each, footnotes in 5pt and 14pt steps, seven template variants; every page compared as PNG
- **Observed**: without footnotes and with the default template all comparable container pages are identical, also near a page end, nested, in list items, and with long tables, stub columns, merged cells and nested tables; small plain, captioned and one-node diagrams are identical, so the walkthrough step 5 holds. With footnotes, with figure or table spacing, and with floating figures the positions differ as described. For exact width and height, E1 and E4, the emitted diagram expression is unchanged since cycle 1, where it was identical to the bare call. All 157 fixture and example projects without a diagram directive give byte-identical `.typ` files

### SC5 — `docs/source/user_guide/diagrams.rst` says that a diagram that does not fit is scaled down, that a very large one therefore gets very small text, and that no warning is given. `CHANGELOG.md` has an entry for the change under `## [Unreleased]`.: pass
- ✅ docs/source/user_guide/diagrams.rst:57-69 says scaled down, very small text and no warning; CHANGELOG.md:11-16 is under `## [Unreleased]`, `### Fixed`. E5 and N1 hold; E6 and N5 are dismissed.

### SC6 — The two stale statements are correct: `CLAUDE.md` no longer says that tests take the `rootdir` fixture to reach `test-basic`, and `typsphinx/templates/README.md` says that the built-in bundle is copied only in builds that use it.: pass
- ✅ CLAUDE.md:80 says that none takes the `rootdir` fixture, and a search of `tests/*.py` finds only its definition in conftest.py:16. typsphinx/templates/README.md:6-10 ties the copy to use of the `"typst"` key. E7 and N6 are dismissed.

Edge coverage and Prohibitions: there are no `held-out` edges and no `judgment` prohibitions. E1 to E3, E5, N1 and N2 hold; E4 holds for the exact-fit boundary. E6, E7 and N3 to N6 are dismissed.

## Fixed since last cycle

- SC3 (a), (b), (c) and (d) — confirmed fixed with own documents: chain alone in a note, after a long paragraph, with a caption of four lines, and under a ten-line table header, captioned or not.
- SC4 — regressed by the repair: identical to the base with the T001 translator, different now.

## Summary for orchestrator

- blocked findings: SC3 and SC4, one group — `typsphinx/translator.py`, `tests/test_graphviz_fit_render_gate.py` and its fixtures
- repeat offenders: SC3, for a different reason (a user dependencies file, not a cut diagram)
- warnings worth a human eye: this was cycle 2 of 3; the two suggested fixes were tried together on 33 emitted documents
