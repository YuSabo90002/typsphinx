---
id: T001
title: Keep constructs whole in table cells and inline markup valid in every container
wave: 1
deps: []
status: done
agent: build_T001
base: 88798083714009a9778f99375a544eac6851197d
worktree: null
task_branch: null
files:
  - typsphinx/translator.py
  - tests/test_container_markup_render_gate.py
  - tests/fixtures/container_markup_render_gate
  - tests/test_translator.py
  - tests/test_footnotes.py
  - tests/test_inline_image_separator_render_gate.py
  - tests/test_nested_table_render_gate.py
  - tests/test_table_in_list_item_render_gate.py
  - tests/test_captioned_table_propagated_target_render_gate.py
  - tests/test_desc_break_marker_buffer_swap_gate.py
  - CHANGELOG.md
---

# T001 — Keep constructs whole in table cells and inline markup valid in every container

## Context

Two root causes make the `typstpdf` build fail or lose text (#238, #236). Inside a table,
`add_text` writes to `self.table_cell_content` while several visitors capture children by swapping
`self.body`, so they capture nothing. And `visit_subscript`, `visit_superscript`,
`visit_footnote_reference`, `visit_target`, `visit_raw` and `visit_field_name` skip parts of the
three protocols (paragraph, concat, list item) that separate inline siblings. Two silent losses sit
next to them: `visit_target` drops the text of an inline target everywhere, and a nested titled
admonition overwrites the outer title. The codebase evidence in this milestone's research folder holds the full
tables of sites, protocols and failing combinations, with line numbers at the base commit; read it.

## Approach

- Table cells: remove the second destination instead of patching visitor by visitor. A prototype that lets `visit_entry` and the table caption swap `self.body`, lets `add_text` always write to `self.body`, and makes `visit_title` test for a table parent instead of `in_table` removed every cell-only failure with about 15 lines. Check the direct `self.body.append` calls and the code that compares the identity or length of `self.body` (listed in the evidence). Remove what becomes dead.
- Keep `in_table` as a flag where it decides layout, as in `visit_literal`.
- Inline markup: use the existing helpers (`_enter_inline_concat_element`, `_exit_inline_concat_element`, `_emit_inline_concat_separator`, `_mark_inline_concat_content`, `_add_paragraph_separator`), and cover all three protocols on both sides. Children of an element must not inherit the outer concat state. A field name needs a separator context for its children. Watch a field inside a list item: a prototype emitted a list-item newline before ` + ` there.
- A footnote body is its own container: it must not inherit list, term or field state from the place of its first reference, and must restore that state afterwards.
- Inline targets: emit the text of the target, with its anchor exactly once. A target without children still prints nothing. `:index:`, `:envvar:` and `:pep:` put an empty target in front of their text.
- Nested admonitions: save and restore the pending and custom titles; topics and sidebars use the same state.
- Labels in headings and captions (#237) and markup in `parsed-literal` or code captions (#235) are out of scope. Do not change where labels go.
- Use only what emitted files already import; add no export to `deps.typ` and do not touch `typsphinx/typst_deps.py`.
- `tests/test_container_markup_render_gate.py`, following the other render gates (`sys.executable -m sphinx -b typstpdf` in a subprocess):
  - Cover every construct and cell kind of SC1 and every markup and container of SC2, generated from lists in the test so that the coverage is readable; checked-in fixtures only where generation does not fit.
  - Prove text, not only success: unique marker words, present once and in order in the extracted text. A failing combination must be named in the failure message, not hidden by a failed build of everything.
  - Keep it fast: many small documents in few Sphinx builds (several `typst_documents` entries per project), not one build per combination. Aim for less than a minute for the file on this machine.
  - Check that a reference to a target, and a second reference to a footnote, resolve.
  - No `dot`, no network beyond the `@preview` packages the other gates use, explicit utf-8, no path separator or locale assumption; Windows runs it too. `:pep:` must not add a network access.
- Existing tests may be changed only where they pin the exact emitted text or the removed buffer; keep what each one proves and name every changed assertion in the task Log. A prototype needed no change.
- Compare before and after for SC5 as the criterion lists; make the "before" copy with `git archive` of 41b70bebed3dd2ea576d03e05501610404a3b521 in a temporary directory. Look at rendered pages for footnotes in lists, rubrics in cells and the constructs of SC1.
- `CHANGELOG.md`: entries under `## [Unreleased]`, `### Fixed`, in the words of a user.

## Interface contract

- None

## Intent coverage

- SC1
- SC2
- SC3
- SC4
- SC5
- SC7

## Acceptance criteria

1. SC1: the gate proves for every construct listed in SC1, in body and header cells of `list-table` and grid tables, that the build succeeds without a new warning and the text is in the PDF once and in source order; and the same for a footnote in a table caption.
2. SC2: the gate proves the same for every markup in every container listed in SC2, and for emphasis, strong and literal in a field name.
3. SC3: the gate proves that the text of an inline target is in the PDF in every container of SC2, that a reference to it from a paragraph links to it when it stands outside a heading, and that a target without text prints nothing.
4. SC4: the gate proves that a titled admonition nested in an admonition, a note and a topic leaves every title in place, once.
5. SC5: the task Log records that the extracted text of the repository's documentation, `examples/basic`, `examples/advanced` and the probe project is equal before and after, white space aside, except for text that was missing before.
6. SC7: `CHANGELOG.md` has entries for SC1 to SC4 under `## [Unreleased]`, `### Fixed`.
7. E1: a test proves that an empty cell and a cell holding only one of the listed constructs build, and that the following cells keep their content.
8. E3: a test proves the markup at the start, in the middle and at the end of a container, and two markups directly next to each other.
9. E5: a test proves three levels of nested titled admonitions, and an untitled note inside a titled admonition.
10. The new gate fails against the base `typsphinx/translator.py`; the Log records how many cases failed.
11. No visitor captures output in a way that a table cell bypasses; the Log names how that was checked.
12. black, ruff and mypy are clean.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --locked && uv run black --check typsphinx tests && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_container_markup_render_gate.py tests/test_translator.py tests/test_footnotes.py tests/test_inline_image_separator_render_gate.py tests/test_nested_table_render_gate.py tests/test_table_in_list_item_render_gate.py tests/test_captioned_table_propagated_target_render_gate.py tests/test_desc_break_marker_buffer_swap_gate.py
```

Heavy: no

## Log

- 2026-12-26 — created by planner (quick lane)
- 2026-12-26 — build_T001: implemented.
  - Preflight: paths, symbols and SCs exist; no sibling exchange.
  - `typsphinx/translator.py`:
    - Table cells and table captions swap `self.body`; `add_text` has one destination; a title is a table caption by its parent, not by `in_table`. `table_cell_content`, `_current_output`, the `in_table` guards of the desc break marker and the `node.astext()` fallback for empty cells are gone (the fallback wrote a comment or HTML in a cell as Typst code). The marker holds the buffer, not its `id()`, which Python reuses.
    - `:sub:`/`:sup:` and field names join their children in a new concat context; footnote references, targets and raw roles follow all three protocols on both sides. Inside a concat context raw code stands in `{...}`.
    - Inline targets print their text behind the anchor. In a line the anchor is `[#metadata(none)<id>]`: with a space before the label Typst prints that space, which would split words. This also removes the double space before `:index:`, `:envvar:` and `:pep:`.
    - A footnote body starts from neutral container state, which is restored afterwards (`_separate_container`).
    - Admonition titles are stacked. Also fixed: a list item that starts with a nested list and goes on with another block aborted the build.
  - Tests: new `tests/test_container_markup_render_gate.py`, 308 tests, about 10 s, 4 parallel builds, one document per combination: 15 constructs x 4 cell kinds, 8 markups x 24 containers x 5 positions, all markups in a row in both orders, field names, titles, E1/E3/E5. No checked-in fixtures. No existing test was changed.
  - AC10: against the base translator 226 of 308 fail (53 cell cases, 134 inline cases, 24 rows of markups, 13 single documents, 2 other tests). `field-list` and `nested-table` in cells already passed there.
  - Not buildable in reStructuredText: a topic in a table cell; docutils says `The "topic" directive may not be used within topics or body elements.` The gate puts the node there with a `doctree-read` handler. Sphinx drops a `:param:` whose only content is an automatically numbered footnote, so the inline cases use manual numbers.
  - SC5, before = 41b70beb, white space aside: documentation (163 pages, both builds from the same doctrees, so docstring edits do not count), `examples/basic` and `examples/advanced` are equal. Probe project of 4005 pages, 2773 built before, all build now; 2415 equal, 358 differ: 211 only gain missing text, 111 had a wrong nested title, 12 are option lists in cells whose descriptions stood before the options, 12 are headings with `:index:`, `:envvar:` or `:pep:` where only the number of leader dots on the contents page changed because the double space is gone.
  - Nested probes: 2955 pages (constructs in 11 containers, two levels deep; inline containers in 6 others): all build, 12 differ from the probe's expectation only (note numbers, Sphinx capitalises field names in a signature).
  - Rendered pages viewed: all SC1 constructs in cells, footnotes in lists, rubrics in cells, nested titles. Footnotes in lists and rubrics in cells look the same as before. Unchanged from before: the number of a footnote stands on a line above its text, and a footnote mark is followed by a small gap.
  - AC11: all assignments to `self.body` and all appends were listed; `add_text` holds the only append of output, and the only other write is the insert of a contents title into `self.body`. Every capture (cell, table and figure caption, title, term, definition, `_capture_children`, footnote, citation label) swaps `self.body`, so a cell cannot be bypassed.
  - Full suite before Verify: 2483 passed, 7 skipped, 0 failed.
  - Verify: first run failed in `ruff check` (C417, one line of the new gate); fixed. Second run: exit 0, 516 passed.
- 2026-12-26 — orchestrator Verify (sidecar gsd-path-verify/task-t001-verify): pass, exit 0; output tail:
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
   + typsphinx==1.0.0 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t001-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  420 files would be left unchanged.
  ```
