# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Repeated headers — an item keeps its number on every page, and the numbers after the table equal those of Sphinx; figures, tables, code and equations numbered by a template (INTENT.md SC1, SC2).
- Method — position-based differences on the counters; absolute values restored per page do not converge (INTENT.md Constraints; prototype in T001).
- Place of the code — no new name in `/_typsphinx/deps.typ` (INTENT.md Constraints, E6).
- Lists of figures — one entry per item of a repeated header (INTENT.md SC3).
- Rubric and raw blocks — one rule for all wrappers, in and outside of lists (INTENT.md SC4; evidence-codebase.md "The defect is in every wrapper").
- Unaffected projects keep their `.typ` files (INTENT.md SC5).
- Raw Typst counters and headings, and uncaptioned figures being counted (#262), stay as they are (INTENT.md Scope: out).

## For the planner

- **Walking skeleton**: one long table with a figure in the header, numbers read from the PDF; then the other kinds, table shapes and routes; then the line breaks.
- **Pitfalls → tasks**: two emission routes for the header, and `measure()` of the header in the second (T001); a nested table resets `in_thead` (T001); `in_list_item` does not mean "in a list item" (T001); split field paragraphs already write a `parbreak()` (T001); compiler warnings of typst-py do not show in the build output by themselves (T001).
