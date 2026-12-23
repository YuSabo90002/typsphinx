---
id: T002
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
  - tests/fixtures/inline_image_separator_render_gate/goldens
  - tests/fixtures/inline_image_visibility_render_gate
  - tests/test_inline_image_separator_render_gate.py
  - tests/test_inline_image_visibility_render_gate.py
  - tests/test_release_1_0_0_docs_gate.py
  - tests/test_translator.py
  - typsphinx/translator.py
---

# T002 — Fix wave 1 cycle 1 review findings in T001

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

1. A standalone `.. image::` with `:target:` followed by a paragraph, or by another linked standalone image, compiles to a PDF in which the image is visible and still links to its target.
2. SC5: a linked standalone image followed by a paragraph, and one followed by another linked standalone image, each build a PDF in which the image is visible and a link annotation points to its target.

## Verify

```bash
set -e
(
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run python -c "import myst_parser, PIL.Image, typst" && uv run black --check typsphinx tests/test_inline_image_visibility_render_gate.py tests/test_inline_image_separator_render_gate.py tests/test_translator.py && uv run ruff check typsphinx tests && uv run mypy typsphinx/ && grep -A3 '^## \[Unreleased\]' CHANGELOG.md && sed -n '/^## \[Unreleased\]/,/^## \[1\.0\.0\]/p' CHANGELOG.md | grep -q '^### Fixed' && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_inline_image_visibility_render_gate.py tests/test_inline_image_separator_render_gate.py tests/test_translator.py tests/test_pdf_render_gate.py tests/test_nested_figure_render_gate.py tests/test_nested_master_render_gate.py tests/test_changelog_page_gate.py tests/test_release_1_0_0_docs_gate.py && cp typsphinx/translator.py /tmp/t001-translator.$$ && git show e253c439fe1cb9b95e94daa940dc83ea809a4dac:typsphinx/translator.py > typsphinx/translator.py && { LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_inline_image_visibility_render_gate.py; rc=$?; cp /tmp/t001-translator.$$ typsphinx/translator.py; rm -f /tmp/t001-translator.$$; test "$rc" -eq 1; }
)
```

Heavy: no

## Review findings

### sc5
Criterion: A standalone `.. image::` with `:target:` followed by a paragraph, or by another linked standalone image, compiles to a PDF in which the image is visible and still links to its target.
- A standalone `.. image::` with `:target:` followed by a paragraph, or by another linked standalone image, compiles to a PDF in which the image is visible and still links to its target. — found: a linked standalone image that also has the ordinary `:name:` option aborts the PDF compile. Reproduced with `.. image:: g.png`, `:target: https://example.com/a`, `:name: nm`, then a paragraph: `sphinx-build -b typstpdf` exits 2, no PDF, `TypstError: expected comma`. The same happens when the next block is another linked standalone image. Cause: `visit_image` calls `_emit_id_anchors` (typsphinx/translator.py, start of `visit_image`) while the `link(` argument list is open, so the output is `link("https://example.com/a", [#metadata(none) <c:nm>]` newline `image("g.png"))`, two expressions in one argument. The base translator fails the same way, so this is a remaining case of the criterion and not a regression; HTML output of the same source is correct. The criterion does not exclude the option and no INTENT.md correction does. fix: when the image is the body of a reference and carries ids, keep the anchor and the image in one argument, for example `link("...", {` anchor, newline, `image("...")` `})`; this form was compiled successfully by hand on the failing file. Emitting the anchor before `link(` also fits. Leave the output of images without ids unchanged, and add a `:target:` plus `:name:` document (followed by a paragraph, and by another linked image) to `tests/fixtures/inline_image_visibility_render_gate/rest` and `LINKED_STANDALONE_TARGETS`.

### t001_ac5
Criterion: SC5: a linked standalone image followed by a paragraph, and one followed by another linked standalone image, each build a PDF in which the image is visible and a link annotation points to its target.
- SC5: a linked standalone image followed by a paragraph, and one followed by another linked standalone image, each build a PDF in which the image is visible and a link annotation points to its target. — found: a linked standalone image that also has the ordinary `:name:` option aborts the PDF compile. Reproduced with `.. image:: g.png`, `:target: https://example.com/a`, `:name: nm`, then a paragraph: `sphinx-build -b typstpdf` exits 2, no PDF, `TypstError: expected comma`. The same happens when the next block is another linked standalone image. Cause: `visit_image` calls `_emit_id_anchors` (typsphinx/translator.py, start of `visit_image`) while the `link(` argument list is open, so the output is `link("https://example.com/a", [#metadata(none) <c:nm>]` newline `image("g.png"))`, two expressions in one argument. The base translator fails the same way, so this is a remaining case of the criterion and not a regression; HTML output of the same source is correct. The criterion does not exclude the option and no INTENT.md correction does. fix: when the image is the body of a reference and carries ids, keep the anchor and the image in one argument, for example `link("...", {` anchor, newline, `image("...")` `})`; this form was compiled successfully by hand on the failing file. Emitting the anchor before `link(` also fits. Leave the output of images without ids unchanged, and add a `:target:` plus `:name:` document (followed by a paragraph, and by another linked image) to `tests/fixtures/inline_image_visibility_render_gate/rest` and `LINKED_STANDALONE_TARGETS`.

## Log

- 2026-12-23 — created by dispatch_driver.py fix-tasks from wave 1 cycle 1
