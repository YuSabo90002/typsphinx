---
id: T001
title: Keep numbers in repeated headers and break lines before rubric and raw blocks
wave: 1
deps: []
status: done
agent: build_T001
base: 28ad4164663f07011c2e99f15379b6a2bc6397cb
worktree: null
task_branch: null
files:
  - typsphinx/translator.py
  - tests/test_repeated_header_numbers_gate.py
  - tests/test_block_line_breaks_gate.py
  - tests/test_translator.py
  - tests/fixtures/desc_rubric_decoupling_render_gate/golden.typ
  - CHANGELOG.md
---

# T001 — Keep numbers in repeated headers and break lines before rubric and raw blocks

## Context

Two defects in the PDF output, both in `typsphinx/translator.py`. Read the codebase evidence of this milestone
completely; it holds the emitted Typst, the measured tables of affected constructs and the line numbers.

1. Typst lays out `table.header` again on each page and steps its counters each time (#243). The header is emitted
   by two routes: `depart_table` and `_table_with_diagram_room` (a table that holds a diagram; it binds the header
   cells to a variable and also uses them in `measure()`). Labels and notes of the header are already collected and
   written before the table (`_open_repeated`, `_collect_label`, #237).
2. `strong({...})` of a rubric and raw Typst content are inline for Typst. Inside list items, and in figure legends
   and nodes without a handler, paragraphs are written as `text(...)` without `par()`, so a rubric or raw block after
   text continues its line. PR #261 (`_start_list_item_block`) corrected direct children of `list_item` only (#252).

A prototype in plain Typst gave right numbers for eight tables with figures, tables and equations in the header and
figures in the body rows, 73 pages, 0.2 s, without a warning, and one entry per item in the lists:

```typst
#let ks = (figure.where(kind: image), figure.where(kind: table), figure.where(kind: raw), math.equation.where(block: true))
#let cn(s) = counter(s)
#let num(s) = query(s).filter(e => e.numbering != none).len()
#let opens(id) = query(selector(label("o" + id)).before(here())).len()
#let cs = (counter(figure.where(kind: image)), counter(figure.where(kind: table)), counter(figure.where(kind: raw)), counter(math.equation))
#let calc-d(id) = {
  let os = query(label("o" + id)); let c1 = query(label("c" + id)).first().location(); let o1 = os.first().location()
  let reps = query(selector(label("c" + id)).before(here())).len()
  ks.map(k => {
    let d = num(selector(k).after(o1).before(c1))
    (d: d, reps: reps, all: num(selector(k).after(o1).before(here())))
  })
}
#let open(id) = [#metadata(none)#label("o" + id)] + context if opens(id) > 1 {
  for (c, x) in cs.zip(calc-d(id)) { let body = x.all - x.d * x.reps; if x.d > 0 { c.update(n => n - x.d - body) } }
}
#let close(id) = context { if opens(id) > 1 {
  for (c, x) in cs.zip(calc-d(id)) { let body = x.all - x.d * (x.reps + 1); if x.d > 0 { c.update(n => n + body) } }
} } + [#metadata(none)#label("c" + id)]
#let cell(id, body) = context { set figure(outlined: opens(id) < 2); body }
#let tab(id, n) = table(columns: 2,
  table.header([#open(id)#cell(id)[..first cell..]], [#cell(id)[..last cell..]#close(id)]), ..rows)
```

It counts from positions (`query` between metadata labels at the start and the end of the header) how many items the
header and the rows contain, and shifts the counters by differences: back at the start of each repeat, forward at its
end. Saving and restoring absolute values per page (state, `counter.get()`) did not converge: each page depended on
the page before it.

## Approach

- Start with a failing PDF test for one long table, then widen. Use the prototype as a start, not as a given: check the cases of E1 to E7 and simplify where the result stays right. Name what you emit `typsphinx-...`, and keep its labels unique per document and table, also when documents are included into one PDF.
- The helper code must not need a new name in `/_typsphinx/deps.typ`; a user can replace that file. Write it only where a header holds something that can be numbered: a figure (also without a caption, also Graphviz), a captioned code block, a captioned table, or a displayed equation (the translator cannot know whether the template numbers it). Every other table keeps its bytes.
- The number may look as the template wants (`numbering` function, reset per chapter). Change how often an item is counted only. Unlabelled content of the header must not become a paragraph or take space: compare the header height with and without the code.
- `measure()` in the diagram route, tables in a cell of a long table, and a header inside a header must each keep right numbers.
- typst-py returns compiler warnings only through its warnings API. The tests for "did not converge" must read them, not only the output of Sphinx.
- Line breaks: decide from the document tree whether a rubric or raw node is a block that follows other content, with one rule for all wrappers instead of a list of names; `_is_inline()` and `_begins_with_text()` already look at the same nodes. A raw role or raw substitution stays in its line. No second `parbreak()` where one is written already, and no break before the first content of an item, cell, note or quote.
- `:numref:` and `:eq:` text stays as Sphinx resolves it.
- Changelog: under `[Unreleased]`, `### Fixed`, in the words and form of the entries there, with the issue links; credit PR #261 to @frp769 with a link to the PR. Released sections stay as they are.
- Tests: small projects built with `sys.executable -m sphinx` in a subprocess, as in the other gates; read numbers and line positions with pypdf. Write the projects from the test into a temporary directory, as other gates do; list any further changed test file in the Log. Put several cases into one build and keep both files together under about 40 s in four workers.

## Interface contract

None

## Intent coverage

- SC1
- SC2
- SC3
- SC4
- SC5
- SC6

## Acceptance criteria

1. SC1: a test builds a table over at least three pages with a captioned figure, a captioned Graphviz diagram, a captioned code block and a nested captioned table in the header. Each has one number on all pages, the items after the table continue from it, and all equal `:numref:`. Neither the build output nor the warnings of the compiler contain "did not converge".
2. SC2: with a user template that numbers equations, a header equation has one number on all pages, and the next one has the number that `:eq:` prints.
3. SC3: with a user template that prints lists of figures, tables and code blocks, each header item is listed once, with the page where the table starts.
4. SC4: a test builds text, rubric, text, raw Typst block and text in every construct marked "joined" in the evidence, in a list item, and at the top level where it is joined there, and reads from the PDF that rubric and raw block start on their own line. A raw role and a raw substitution stay in their line.
5. SC5: the `.typ` files of `docs/source`, `examples/basic`, `examples/advanced` and the fixture projects are compared before and after. Every difference comes from an item or block named in SC5; the count and the reasons are in the Log.
6. SC6: `CHANGELOG.md` differs only under `[Unreleased]` and names #243, #252 and PR #261.
7. E1: tables on one page and on exactly two pages have right numbers.
8. E2: several long tables in a row, and captioned figures in body rows between two repeats, are counted once each in document order.
9. E3: two header rows, two figures in one header, a nested table whose own header holds the figure, a long table inside a body cell, and a table with a diagram have right numbers.
10. E4: documents joined by a toctree, and one document used in two `typst_documents` entries, build with right numbers.
11. E5: a figure without a caption in the header counts once.
12. E6: a project with its own `typst_dependencies` file builds with right numbers, and the file is copied unchanged.
13. E7: a template that does not number equations prints no number.
14. E9: text before the wrapper and the rubric or raw block as its first child also start a new line; a block at the start of an item has no empty space before it.
15. E10: a target, comment, index entry or raw HTML between the text and the block changes nothing.
16. black, ruff and mypy are clean.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider -n 4 --dist loadfile tests/test_repeated_header_numbers_gate.py tests/test_block_line_breaks_gate.py tests/test_changelog_extraction.py tests/test_changelog_page_gate.py tests/test_container_markup_render_gate.py tests/test_custom_node_handlers_gate.py tests/test_desc_rubric_decoupling_render_gate.py tests/test_field_blocks_literals_render_gate.py tests/test_graphviz_docs_gate.py tests/test_graphviz_external_dot_gate.py tests/test_graphviz_fit_render_gate.py tests/test_graphviz_malformed_dot_gate.py tests/test_graphviz_render_gate.py tests/test_list_item_nested_block_render_gate.py tests/test_nested_table_render_gate.py tests/test_remaining_nodes_render_gate.py tests/test_repeated_content_render_gate.py tests/test_rubric_strong_nesting_render_gate.py tests/test_table_in_list_item_render_gate.py tests/test_translator.py
```

Heavy: no

## Log

- 2026-12-28 — planner: created from the approved intent and the codebase evidence; no work done yet.
- 2026-12-28 — coder: numbers. Each header cell that holds a figure, a captioned code block, a captioned table or a displayed equation is wrapped in `typsphinx-repeated("typsphinx-cell <docname> <n>", ...)`. The definition is written once at the start of the content file, only if such a cell exists; nothing in `deps.typ`. Wrapped per cell instead of per header (prototype): Typst places a cell with a rowspan behind the body rows, outside of a pair of markers around the header. The steps for all copies of a cell are computed in one pass (memoized by Typst); counting per copy made a table of 3000 rows take 24 s instead of 7 s.
- 2026-12-28 — coder: convergence. First version gave "did not converge" for a captioned diagram in the header plus lists of figures plus a toctree. Cause: `typsphinx-room` changes the content of the cell between two attempts, so `here()` is not found. It now reaches the cell through a style. Found only through the warnings API, the numbers were right.
- 2026-12-28 — coder: line breaks. `_start_text_block` replaces `_start_list_item_block`: the tree says whether the node stands in a line and whether something is printed before it in the same flow; direct children of a list item keep the rule of PR #261. No second `parbreak()`, none before the first block of a wrapper that Typst lays out as a block.
- 2026-12-28 — coder: tests added in `test_repeated_header_numbers_gate.py` (11) and `test_block_line_breaks_gate.py` (29); 6 s and 1.5 s, serial. Without the change (base sources) 28 of the 40 fail. `test_translator.py` and `golden.typ` needed no change; no other test file changed.
- 2026-12-28 — coder: SC5, base against change, `-b typst`: 204 projects (`docs/source`, all examples and fixtures), 1003 `.typ` files. 2 files differ, 3 added `parbreak()`, nothing removed: `graphviz_fit_render_gate/fit_containers_bare.typ` (raw Typst after text in a legend) and `footnotes_bare.typ` (raw Typst after text in an admonition in a list item, and in a legend). 24 projects stop with the same error before and after (collision fixtures, `examples/charged-ieee`). In a matrix of 392 documents (25 wrappers x 8 bodies x top level/list item) only cases marked "joined" change, each by added `parbreak()` lines.
- 2026-12-28 — coder: cost, compile time before/after: 50 tables with a figure and a code block in the header, 211 pages, 6.0 s / 7.9 s (one more layout pass, because lists and numbers change; the counting itself 0.1 s); one table of 3000 rows 7.3 s / 10.3 s; no change without such headers.
- 2026-12-28 — coder: tried once each: numbering function with reset per chapter and show rule on figures, breakable figures, two columns, tables starting at 24 heights of the page, rowspan in the header, diagram in a note or legend in the header, table in a note, quote, list item and body cell, footnotes with figures. One number per item, no compiler warning.
- 2026-12-28 — coder: known limits, all as before: Typst numbers a cell with a rowspan after the other cells, so its order can differ from `:numref:` also on one page; a rubric directly behind a raw block (no text between) continues its line at the top level; a list of equations in a template shows a header equation per page; figures from raw Typst in a header are not covered.
- 2026-12-28 — orchestrator Verify (sidecar gsd-path-verify/task-t001-verify): pass, exit 0; output tail:
  ```
   + sphinxcontrib-devhelp==2.0.0
   + sphinxcontrib-htmlhelp==2.1.0
   + sphinxcontrib-jsmath==1.0.1
   + sphinxcontrib-qthelp==2.0.0
   + sphinxcontrib-serializinghtml==2.0.0
   + sphinxext-opengraph==0.13.0
   + tomli-w==1.2.0
   + tox==4.71.1
   + tox-uv==1.40.1
   + tox-uv-bare==1.40.1
   + twine==7.0.0
   + types-docutils==0.23.0.20261122
   + typing-extensions==4.16.0
   + typsphinx==1.0.1 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t001-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  442 files would be left unchanged.
  ```
