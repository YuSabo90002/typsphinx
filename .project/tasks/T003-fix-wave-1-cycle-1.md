---
id: T003
title: Fix wave 1 cycle 1 review findings in T001
wave: 2
deps: [T001]
status: pending
agent: null
base: null
worktree: null
task_branch: null
files:
  - CHANGELOG.md
  - tests/fixtures/container_markup_render_gate
  - tests/test_captioned_table_propagated_target_render_gate.py
  - tests/test_container_markup_render_gate.py
  - tests/test_desc_break_marker_buffer_swap_gate.py
  - tests/test_footnotes.py
  - tests/test_inline_image_separator_render_gate.py
  - tests/test_nested_table_render_gate.py
  - tests/test_table_in_list_item_render_gate.py
  - tests/test_translator.py
  - typsphinx/translator.py
---

# T003 — Fix wave 1 cycle 1 review findings in T001

## Context

Repair task created from the wave 1 cycle 1 review of T001.
The failed criteria and every reviewer observation are recorded verbatim under Review findings.
The source task contracts are unchanged; read them and .project/intent/INTENT.md before editing.

## Approach

- Fix only what the Review findings name, inside the listed files; do not change the source
  tasks' acceptance criteria or interface contracts.
- Re-run the source tasks' Verify commands after the fix and record the result in the Log.

## Interface contract

- None

## Intent coverage

- None

## Acceptance criteria

1. Inside a table cell, each of these is correct in the PDF: a footnote whose first reference is in the cell, a figure with a caption, a figure with a legend, a captioned `.. graphviz::`, an admonition with a title, a topic, a definition list, an option list, a glossary, a field list, a citation definition, a `py:function` and a `c:function` signature with parameters, a nested table, and a table after a paragraph in a list item. This holds for body and header cells of `list-table` and grid tables. A footnote in a table caption is correct as well.
2. SC1: the gate proves for every construct listed in SC1, in body and header cells of `list-table` and grid tables, that the build succeeds without a new warning and the text is in the PDF once and in source order; and the same for a footnote in a table caption.

## Verify

```bash
set -e
(
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --locked && uv run black --check typsphinx tests && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_container_markup_render_gate.py tests/test_translator.py tests/test_footnotes.py tests/test_inline_image_separator_render_gate.py tests/test_nested_table_render_gate.py tests/test_table_in_list_item_render_gate.py tests/test_captioned_table_propagated_target_render_gate.py tests/test_desc_break_marker_buffer_swap_gate.py
)
```

Heavy: no

## Review findings

### sc1
Criterion: Inside a table cell, each of these is correct in the PDF: a footnote whose first reference is in the cell, a figure with a caption, a figure with a legend, a captioned `.. graphviz::`, an admonition with a title, a topic, a definition list, an option list, a glossary, a field list, a citation definition, a `py:function` and a `c:function` signature with parameters, a nested table, and a table after a paragraph in a list item. This holds for body and header cells of `list-table` and grid tables. A footnote in a table caption is correct as well.
- Inside a table cell, each of these is correct in the PDF: a footnote whose first reference is in the cell, a figure with a caption, a figure with a legend, a captioned `.. graphviz::`, an admonition with a title, a topic, a definition list, an option list, a glossary, a field list, a citation definition, a `py:function` and a `c:function` signature with parameters, a nested table, and a table after a paragraph in a list item. This holds for body and header cells of `list-table` and grid tables. A footnote in a table caption is correct as well. — found: a footnote body does not start neutral. `_separate_container` in `typsphinx/translator.py:1867` only saves `table_caption` and `in_thead` (`_CONTAINER_SLOTS`, lines 1837 and 1839) and does not reset them, while `in_table` is reset; so `visit_table` (line 4564) takes the footnote's table for a top-level one and `depart_table` (line 4701) gives it the caption of the outer table. Source: `.. list-table:: Prices [#cap]_ today` with a cell `apple [#cell]_`, where note `cell` holds a paragraph and an uncaptioned `list-table`. The build exits 0 without a warning, but the PDF shows a false `Table 2: Prices 2 today` under the footnote's table, and the caption's footnote `Caption note.` is printed twice (as 2 and 3), so the mark in the real caption is 3. Without a footnote in the caption the outer caption is still printed twice. When the citing cell is a header cell, `in_thead` leaks as well and every row of the footnote's table is written into `table.header(...)`. The gate has no such document, so its 308 tests stay green. fix: in `_CONTAINER_START` add `"table_caption": lambda: None`, `"in_thead": bool` and, for the same reason, `"_captioned_diagram": lambda: None` (line 1847), and drop them from `_CONTAINER_SLOTS`; tried in a scratch copy, this gives one caption, one `Caption note.` and no header rows. Add gate documents for a captioned table (footnote in its caption) and for a header cell whose cited footnote holds an uncaptioned table, and check that caption and note occur once.

### t001_ac1
Criterion: SC1: the gate proves for every construct listed in SC1, in body and header cells of `list-table` and grid tables, that the build succeeds without a new warning and the text is in the PDF once and in source order; and the same for a footnote in a table caption.
- SC1: the gate proves for every construct listed in SC1, in body and header cells of `list-table` and grid tables, that the build succeeds without a new warning and the text is in the PDF once and in source order; and the same for a footnote in a table caption. — found: a footnote body does not start neutral. `_separate_container` in `typsphinx/translator.py:1867` only saves `table_caption` and `in_thead` (`_CONTAINER_SLOTS`, lines 1837 and 1839) and does not reset them, while `in_table` is reset; so `visit_table` (line 4564) takes the footnote's table for a top-level one and `depart_table` (line 4701) gives it the caption of the outer table. Source: `.. list-table:: Prices [#cap]_ today` with a cell `apple [#cell]_`, where note `cell` holds a paragraph and an uncaptioned `list-table`. The build exits 0 without a warning, but the PDF shows a false `Table 2: Prices 2 today` under the footnote's table, and the caption's footnote `Caption note.` is printed twice (as 2 and 3), so the mark in the real caption is 3. Without a footnote in the caption the outer caption is still printed twice. When the citing cell is a header cell, `in_thead` leaks as well and every row of the footnote's table is written into `table.header(...)`. The gate has no such document, so its 308 tests stay green. fix: in `_CONTAINER_START` add `"table_caption": lambda: None`, `"in_thead": bool` and, for the same reason, `"_captioned_diagram": lambda: None` (line 1847), and drop them from `_CONTAINER_SLOTS`; tried in a scratch copy, this gives one caption, one `Caption note.` and no header rows. Add gate documents for a captioned table (footnote in its caption) and for a header cell whose cited footnote holds an uncaptioned table, and check that caption and note occur once.

## Log

- 2026-12-26 — created by dispatch_driver.py fix-tasks from wave 1 cycle 1
