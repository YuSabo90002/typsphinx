---
id: T003
title: Fix wave 1 cycle 2 review findings in T001
wave: 3
deps: [T001]
status: done
agent: build_T003
base: 1dacc2cc890739c0b6ce47aeb731e7a4e7c9b115
worktree: null
task_branch: null
files:
  - CHANGELOG.md
  - tests/fixtures/inline_image_separator_render_gate/goldens
  - tests/fixtures/inline_image_visibility_render_gate
  - tests/test_inline_image_separator_render_gate.py
  - tests/test_inline_image_visibility_render_gate.py
  - tests/test_release_1_0_0_docs_gate.py
  - tests/test_translator.py
  - typsphinx/translator.py
---

# T003 — Fix wave 1 cycle 2 review findings in T001

## Context

Repair task created from the wave 1 cycle 2 review of T001.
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

1. In the PDF, an image with text around it in a bullet list item, a section heading, a figure caption and a field body is on the same line as that text.

## Verify

```bash
set -e
(
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run python -c "import myst_parser, PIL.Image, typst" && uv run black --check typsphinx tests/test_inline_image_visibility_render_gate.py tests/test_inline_image_separator_render_gate.py tests/test_translator.py && uv run ruff check typsphinx tests && uv run mypy typsphinx/ && grep -A3 '^## \[Unreleased\]' CHANGELOG.md && sed -n '/^## \[Unreleased\]/,/^## \[1\.0\.0\]/p' CHANGELOG.md | grep -q '^### Fixed' && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_inline_image_visibility_render_gate.py tests/test_inline_image_separator_render_gate.py tests/test_translator.py tests/test_pdf_render_gate.py tests/test_nested_figure_render_gate.py tests/test_nested_master_render_gate.py tests/test_changelog_page_gate.py tests/test_release_1_0_0_docs_gate.py && cp typsphinx/translator.py /tmp/t001-translator.$$ && git show e253c439fe1cb9b95e94daa940dc83ea809a4dac:typsphinx/translator.py > typsphinx/translator.py && { rc=0; LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_inline_image_visibility_render_gate.py || rc=$?; cp /tmp/t001-translator.$$ typsphinx/translator.py; rm -f /tmp/t001-translator.$$; test "$rc" -eq 1; }
)
```

Heavy: no

## Review findings

### sc6
Criterion: In the PDF, an image with text around it in a bullet list item, a section heading, a figure caption and a field body is on the same line as that text.
- In the PDF, an image with text around it in a bullet list item, a section heading, a figure caption and a field body is on the same line as that text. — found: an image that carries an id and follows text in a field body aborts the PDF compile. Reproduced from MyST (`attrs_inline` and `fieldlist` enabled) with `:field: before ![](g.png){#fi} after`: `sphinx-build -b typstpdf` exits 2, no PDF, `TypstError: cannot apply unary '+' to content`; the same with nothing after the image. Without the id, or with only `{width=20px}`, the same field body builds and the image is on the text line. Cause: `visit_image` (typsphinx/translator.py:5141-5143) emits the id anchor before `_emit_inline_concat_separator()` (line 5161), so the field body becomes `text("before ")` newline `[#metadata(none) <index:fi>]` newline ` + box(image("g.png"))`. The base e253c439 fails the same way, so this is a remaining case and not a regression; HTML output of the same source has the image between the words. No reST source reaches it, because docutils gives an inline image no id. The criterion does not exclude the id and no INTENT.md correction does; this is the reading that failed SC5 in cycle 1. fix: apply the T002 form to every inline image with ids in an active concat context, not only inside `link(`: emit the separator first, then `{`, the anchor, the `box(image(...))` and `}`. Setting `anchor_in_link` to `bool(node.get("ids")) and (self._in_link or (self._is_inline_image(node) and self._inline_concat_context() is not None))` was tried in a scratch copy: both failing field bodies and the same defect in a definition term compile, and `.typ` output of the reviewer's reST container, linked and standalone projects does not change. Restrict it to inline images, so that SC3 output stays identical. Add a field body with text, an image with an id and text to `tests/fixtures/inline_image_visibility_render_gate/rest` (through a role, like `linkednamedimage`) and to `CONTAINER_IMAGES` and `test_image_shares_the_text_line`.

## Log

- 2026-12-23 — created by dispatch_driver.py fix-tasks from wave 1 cycle 2
- 2026-12-23 — Orchestrator: plan defect repaired in Verify only, as in T002: the intended pytest failure is recorded with `|| rc=$?`, so the generated `set -e` does not end the command early. Every check and its required result are unchanged.
- 2026-12-23 — build_T003: implementation complete in the declared files. `visit_image` now emits separator, `{`, anchor, `box(image(...))`, `}` for an inline image with ids in any active concat context (field body, definition term, attribution, production), as T002 did inside `link(`. New: five gate documents with an unlinked named image (field body middle and last, definition term, paragraph, list item) in `CONTAINER_IMAGES` and `test_image_shares_the_text_line`, one unit test (field body, term), one changelog entry. Against the translator at base 1dacc2cc, the three field body/term documents and both unit cases fail (12 failures); the paragraph and list item documents are guards that also pass there. Verify: rc 0 (333 passed; gate against the pre-milestone translator: 78 failed, 11 passed, as intended). Whole suite: 2076 passed, 7 skipped, 0 failed; black, ruff, mypy clean.
- 2026-12-23 — build_T003: class check, 3550 generated documents, each compiled and rendered: 16 containers (paragraph, table cell, quote, admonition, footnote, bullet and enumerated item, heading, caption, legend, field body in three forms and in a list item, term, definition, line block in reST) × position (middle, first, last, two, alone) × none/id/size/width/scale/alt/id+width/id with a reference to it × linked or not × reST/MyST, plus strong, emphasis and mixed text inside a link. Checked: compiles, no ignored-block warning, visible, on the text line. Failing cells: 3320 at e253c439, 132 at base, 56 now. All 56 are the known out-of-scope references to an image id in a heading, caption or legend; all fail at e253c439 too. Emitted `.typ` differs from the base in 112 documents, all unlinked images with an id in a field body or term; none without an id.
- 2026-12-23 — build_T003: a second matrix put the image between other inline elements (literal, strong, emphasis, math, footnote reference, link, inline target, image, `doc`, `sub`, `kbd`). No failure is caused by the image. Observed, not changed, identical when the image is replaced by a word: `sub` in list items, headings, legends, field bodies and terms, a footnote reference in field bodies, terms and headings, and a reST inline target in field bodies and terms abort the compile.
- 2026-12-23 — orchestrator Verify (sidecar gsd-path-verify/task-t003-verify): pass, exit 0; output tail:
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
  13 files would be left unchanged.
  ```
- 2026-12-23 — orchestrator regression Verify of T001 (sidecar gsd-path-verify/task-t003-verify): pass, exit 0; output tail:
  ```
  FAILED tests/test_inline_image_visibility_render_gate.py::test_image_shares_the_text_line[para_named-True-True]
  FAILED tests/test_inline_image_visibility_render_gate.py::test_image_shares_the_text_line[list_item_named-True-True]
  FAILED tests/test_inline_image_visibility_render_gate.py::test_reported_myst_source
  FAILED tests/test_inline_image_visibility_render_gate.py::test_image_alone_in_paragraph_starts_at_left_edge_at_natural_size
  FAILED tests/test_inline_image_visibility_render_gate.py::test_image_is_scaled_relative_to_the_text_width[para_wide-1]
  FAILED tests/test_inline_image_visibility_render_gate.py::test_image_is_scaled_relative_to_the_text_width[para_percent-0.5]
  FAILED tests/test_inline_image_visibility_render_gate.py::test_linked_standalone_image_is_visible_and_linked[linked_then_paragraph]
  FAILED tests/test_inline_image_visibility_render_gate.py::test_linked_standalone_image_is_visible_and_linked[linked_then_linked]
  FAILED tests/test_inline_image_visibility_render_gate.py::test_linked_standalone_image_is_visible_and_linked[linked_then_target]
  FAILED tests/test_inline_image_visibility_render_gate.py::test_linked_standalone_image_is_visible_and_linked[linked_in_containers]
  FAILED tests/test_inline_image_visibility_render_gate.py::test_linked_standalone_image_is_visible_and_linked[linked_named_then_paragraph]
  FAILED tests/test_inline_image_visibility_render_gate.py::test_linked_standalone_image_is_visible_and_linked[linked_named_then_linked]
  FAILED tests/test_inline_image_visibility_render_gate.py::test_linked_standalone_image_is_visible_and_linked[linked_named_internal]
  FAILED tests/test_inline_image_visibility_render_gate.py::test_linked_standalone_image_is_visible_and_linked[linked_named_in_containers]
  FAILED tests/test_inline_image_visibility_render_gate.py::test_linked_standalone_image_is_visible_and_linked[linked_labelled]
  ======================== 78 failed, 11 passed in 7.20s =========================
  Resolved 95 packages in 1ms
  Checked 94 packages in 0.64ms
  All done! ✨ 🍰 ✨
  13 files would be left unchanged.
  ```
