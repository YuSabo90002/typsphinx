---
id: T001
title: Keep constructs whole in table cells and inline markup valid in every container
wave: 1
deps: []
status: pending
agent: null
base: null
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
