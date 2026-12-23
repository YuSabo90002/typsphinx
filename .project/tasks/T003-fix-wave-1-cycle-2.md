---
id: T003
title: Fix wave 1 cycle 2 review findings in T001
wave: 3
deps: [T001]
status: pending
agent: null
base: null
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
