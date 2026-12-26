---
id: T003
title: Fix wave 1 cycle 1 review findings in T001
wave: 2
deps: [T001]
status: done
agent: build_T003
base: 16b74ca590d92abfda6680b7352c6434d238012b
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
- 2026-12-26 — build_T003: implemented.
  - Change: `_separate_container` in `typsphinx/translator.py` now starts a footnote body with `table_caption = None`, `in_thead = False` and `_captioned_diagram = None` and restores them afterwards; before, they were only saved.
  - State audit, every attribute set in `__init__` or later:
    - Read before it is written, so it leaked: only these three. `_captioned_diagram` showed when a graphviz caption cites a footnote that holds a figure; the build aborted with `expected comma`.
    - Written before it is read by whatever opens in the body (saved and restored only): table cells, columns, spans, `_table_is_captioned`, the figure slots, the `*_was_*` slots, the has-content flags, `is_first_list_item`.
    - Balanced push and pop: all other stacks, the admonition titles in an admonition's body included. `in_definition_list` and `in_caption` are never read.
    - No effect: `_saved_is_first_list_item` (always False inside an item), `_desc_break_marker` (names its buffer), `code_block_caption` (read only together with its flag, which is reset), `_last_field_body_was_inline`, the signature flags (set when a signature starts), `section_level` and `_title_section_ids` (a footnote holds no section).
    - Belongs to the whole document, must not be reset: footnote index and emitted ids, diagram box and toctree counters.
    - Left alone, excluded by INTENT or a non-blocking warning of the review: `current_term_buffer` (definition list, glossary or option list in a footnote first cited from a term), `_in_admonition_title` and its saved body (admonition in a footnote cited from an admonition or topic title).
    - Left alone, not reachable from reStructuredText: the single slots of an open reference (`_reference_*`, `_skip_link_wrapper`, `_in_reference_with_target`); docutils does not put a footnote reference inside a link.
  - Audit by experiment, scratch only: 40 citing places x 28 footnote contents, `-b typst`, each body compared with the same footnote cited in a paragraph, and the text around it with that of a plain footnote. Before: 14 bodies differ, all from the three attributes. After: 0 of 1120. What remains is the excluded cases above: 6 bodies lost from a term, 4 titles around an admonition.
  - Tests in `tests/test_container_markup_render_gate.py`: three documents (captioned table with a note in its caption and an uncaptioned table in a cell's note; the same kind of note cited in a header cell; a figure in the note of a graphviz caption, no `dot` needed) and a check of the emitted `.typ` that only the outer table has a `table.header(`.
  - Against the translator at base: 4 failed, 308 passed. The first document printed `Table2:Prices2today` and `captionnote` twice; the header check found 2 headers; the third did not compile; the fourth failure is the warning check, from that same compile error. The header document itself passes there, its text is not affected.
  - After the fix: 312 passed, 10 s. Full suite: 2456 passed, 41 skipped, 0 failed; the skips are the docs extra, which the scratch environment lacks, and one opt-in corpus measurement.
  - `CHANGELOG.md` unchanged: its entries are still accurate.
  - Verify (`dispatch_driver.py verify`): pass, exit 0, 520 passed.
- 2026-12-26 — orchestrator Verify (sidecar gsd-path-verify/task-t003-verify): pass, exit 0; output tail:
  ```
   + sphinxcontrib-bibtex==2.7.0
   + sphinxcontrib-devhelp==2.0.0
   + sphinxcontrib-htmlhelp==2.1.0
   + sphinxcontrib-jsmath==1.0.1
   + sphinxcontrib-qthelp==2.0.0
   + sphinxcontrib-serializinghtml==2.0.0
   + tomli-w==1.2.0
   + tox==4.68.3
   + tox-uv==1.38.0
   + tox-uv-bare==1.38.0
   + twine==7.0.0
   + types-docutils==0.23.0.20261122
   + typing-extensions==4.16.0
   + typsphinx==1.0.0 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t003-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  420 files would be left unchanged.
  ```
