---
id: T002
title: Fix wave 1 cycle 1 review findings in T001
wave: 2
deps: [T001]
status: done
agent: build_T002
base: c1b600cabd25c74cdb65e54fc452ec1568a71b60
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
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run python -c "import myst_parser, PIL.Image, typst" && uv run black --check typsphinx tests/test_inline_image_visibility_render_gate.py tests/test_inline_image_separator_render_gate.py tests/test_translator.py && uv run ruff check typsphinx tests && uv run mypy typsphinx/ && grep -A3 '^## \[Unreleased\]' CHANGELOG.md && sed -n '/^## \[Unreleased\]/,/^## \[1\.0\.0\]/p' CHANGELOG.md | grep -q '^### Fixed' && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_inline_image_visibility_render_gate.py tests/test_inline_image_separator_render_gate.py tests/test_translator.py tests/test_pdf_render_gate.py tests/test_nested_figure_render_gate.py tests/test_nested_master_render_gate.py tests/test_changelog_page_gate.py tests/test_release_1_0_0_docs_gate.py && cp typsphinx/translator.py /tmp/t001-translator.$$ && git show e253c439fe1cb9b95e94daa940dc83ea809a4dac:typsphinx/translator.py > typsphinx/translator.py && { rc=0; LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_inline_image_visibility_render_gate.py || rc=$?; cp /tmp/t001-translator.$$ typsphinx/translator.py; rm -f /tmp/t001-translator.$$; test "$rc" -eq 1; }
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
- 2026-12-23 — build_T002: implementation complete in the declared files. An image with ids inside an open `link(` body now emits `{` anchor, image `}` as one argument (`visit_image`); this also anchors a linked image in a figure caption or legend, which had no anchor before. Six new gate documents and two unit tests. Against the translator at base 327fe7b4, all six documents and the linked unit test fail; with the change they pass. Emitted `.typ` of both image fixtures differs from the base only for the six new documents. Whole suite: 2059 passed, 7 skipped, 0 failed; black, ruff, mypy clean. T001's Verify, exactly as written, run in a scratch clone with this patch: rc 0.
- 2026-12-23 — build_T002: BLOCKED — T002's Verify exits 1 for any correct change. The generated wrapper adds `set -e` around T001's Verify, whose last step runs the gate against the pre-milestone translator and expects pytest to fail: `{ pytest ...; rc=$?; ...; test "$rc" -eq 1; }`. As the last member of the `&&` list that group is not exempt from `set -e`, so the intended pytest failure ends the subshell before `rc=$?`. Observed: lint, types and the 316 tests pass, the base run fails as intended (65 failed, 9 passed), then exit 1. Reproduced without the project: `set -e; ( true && { (exit 1); rc=$?; test "$rc" -eq 1; } )` exits 1, and 0 without `set -e`. Needs a Verify repair (drop `set -e`, or write `rc=0; pytest ... || rc=$?`); no product or test change can satisfy it.
- 2026-12-23 — build_T002: observed, not changed (outside the findings, not in a `link(` argument): an unlinked image with an id in a figure legend or caption has no anchor, so a reference to it aborts the compile; an unlinked inline image with an id (possible from MyST attributes only) after text in a field body or definition term aborts it too; a reference to an image id inside a heading fails because the outline repeats the label. docutils rejects `:name:` in substitution definitions, so that listed case cannot occur in reST.
- 2026-12-23 — Orchestrator: plan defect repaired in Verify only. The last step now records the intended pytest failure with `|| rc=$?`, so the generated `set -e` no longer ends the command early; every check and its required result are unchanged. The implementation from the first dispatch is kept as the starting point (tracked patch sha256 5e7ea0fd19e02231537ca8f27886783baa6f66991e23afcb5a46f305075d048d).
- 2026-12-23 — build_T002: redispatch at base c1b600ca. The working tree is the complete first-dispatch diff, unchanged. Repaired Verify: rc 0 (316 passed; gate against the pre-milestone translator: 65 failed, 9 passed, as intended); black, ruff, mypy clean. Whole suite not rerun, as instructed; its last result on this diff was 2059 passed, 7 skipped, 0 failed. Ready.
- 2026-12-23 — orchestrator Verify (sidecar gsd-path-verify/task-t002-verify): pass, exit 0; output tail:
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
   + typsphinx==1.0.0 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t002-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  13 files would be left unchanged.
  ```
- 2026-12-23 — orchestrator regression Verify of T001 (sidecar gsd-path-verify/task-t002-verify): pass, exit 0; output tail:
  ```
  FAILED tests/test_inline_image_visibility_render_gate.py::test_image_shares_the_text_line[caption-True-True]
  FAILED tests/test_inline_image_visibility_render_gate.py::test_image_shares_the_text_line[field_body-True-True]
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
  ========================= 65 failed, 9 passed in 6.49s =========================
  Resolved 95 packages in 1ms
  Checked 94 packages in 0.60ms
  All done! ✨ 🍰 ✨
  13 files would be left unchanged.
  ```
