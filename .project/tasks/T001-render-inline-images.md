---
id: T001
title: Render inline images in the PDF and separate linked standalone images
wave: 1
deps: []
status: done
agent: build_T001
base: 06d8caf79ac0eccfe47bdcf7cb3819e41f3ea4f4
worktree: null
task_branch: null
files:
  - typsphinx/translator.py
  - tests/test_inline_image_visibility_render_gate.py
  - tests/fixtures/inline_image_visibility_render_gate
  - tests/test_inline_image_separator_render_gate.py
  - tests/fixtures/inline_image_separator_render_gate/goldens
  - tests/test_translator.py
  - tests/test_release_1_0_0_docs_gate.py
  - CHANGELOG.md
---

# T001 — Render inline images in the PDF and separate linked standalone images

## Context

`visit_image` in `typsphinx/translator.py` emits a bare `image("...")`. Inside `par({...})`
Typst treats it as a block, ignores it, and issues only the warning `block may not occur inside
of a paragraph and was ignored`; typsphinx does not show that warning, so the build succeeds and
the image is missing from the PDF. This hits paragraphs, table cells, quotes, admonitions and
footnotes, with or without a link. In list items, headings, captions and field bodies the image
is visible but breaks out of its text line. Separately, a standalone `.. image::` with
`:target:` emits `link("...", image("..."))` with nothing after it, so a following block is
juxtaposed (`)par(`) and the compile fails with `expected semicolon or line break`.

## Approach

- Measured on e253c439: `box(image(...))` is visible inside `par` and `link`, keeps percentage widths working, scales an over-wide image to the available width, and removes the warning. Another form is acceptable if it meets every criterion.
- Decide inline versus standalone from the document tree, not from translator flags alone. A linked image has a `reference` parent, which is itself a docutils `TextElement`; look past reference ancestors. A standalone image, linked or not, sits in a body container; a figure's own image has the `figure` (possibly through a `reference`) as parent and must stay as it is.
- An image in a figure caption is inline even though `self.in_figure` is true.
- `depart_image` appends a blank-line break after images outside a concat context. Inline siblings are separated by the next visitor (`_add_paragraph_separator`, `_emit_inline_concat_separator`, the list-item flag); keep every pair of siblings separated in all concat contexts in `_CONCAT_CONTEXTS`.
- Keep the anchors for propagated ids on images (`_emit_id_anchors`) and the escaping order of the path.
- The new gate must inspect the result, not only compile success: build with `sys.executable -m sphinx -b typstpdf` as the other `tests/test_*_gate.py` files do, then check rendered pages or laid-out positions (typst-py PNG export with Pillow, both in the `dev` extra; see `tests/test_admonition_greyscale_pipeline.py`) and `typst.compile_with_warnings`. Use an image with a colour that occurs nowhere else on the page.
- Cover every container with reST sources that run with the `dev` extra alone. Add the reported MyST source as one more test that skips only when `myst_parser` is not installed.
- `tests/test_inline_image_separator_render_gate.py` pins `pass_c_image_first_in_paragraph` in two ways: the golden and an exact one-blank-line delta against its `.pre_fix.typ` capture. Update only that golden and that delta test and its prose; the other eight goldens must not change.
- `tests/test_release_1_0_0_docs_gate.py` asserts that `## [Unreleased]` holds only `### Planned for Future Releases`, a release-day condition that SC4 ends. Relax only that subsection pin and the matching docstring rule: the planned section and its three entries must still be present and checked; every 1.0.0 assertion stays.
- Out of scope: showing Typst warnings in the build log, the MyST trailing-backslash line break, centring, version bumps, `typsphinx/pdf.py`.
- Tests run on Windows too: text reads with an explicit utf-8 encoding, no assumptions about path separators, no warning-text assertions that depend on locale.
- Write code, comments, tests and changelog text in English. The changelog entries go under `## [Unreleased]` in a `### Fixed` section, in the style of earlier entries, readable by a user who does not know the internals.

## Interface contract

- None

## Intent coverage

- SC1
- SC2
- SC3
- SC4
- SC5
- SC6
- SC7

## Acceptance criteria

1. SC1: a test builds the MyST source `![](Pixel.svg)`, newline, `テキスト` with `-b typstpdf` and proves that the image is visible and vertically overlaps the text line; it passes, not skips, when `myst_parser` is installed. An equivalent reST source proves the same with the `dev` extra alone.
2. SC2: tests prove the image is visible in a paragraph (first, middle, last, two images, alone), as a reST substitution, linked inline, inside strong text, in a table cell, a block quote, an admonition and a footnote; for each, `typst.compile_with_warnings` on the generated file returns no warning containing `block may not occur inside of a paragraph`.
3. SC3: the emitted `.typ` for unlinked standalone images and for figure images is byte-identical to the base; the eight goldens other than `pass_c_image_first_in_paragraph` are unchanged in the diff and pass.
4. SC4: `CHANGELOG.md` has a `### Fixed` section under `## [Unreleased]` with an entry for the missing inline images and an entry for the linked standalone image that aborted the compile.
5. SC5: a linked standalone image followed by a paragraph, and one followed by another linked standalone image, each build a PDF in which the image is visible and a link annotation points to its target.
6. SC6: tests prove that an image with text around it in a bullet list item, a section heading, a figure caption and a field body vertically overlaps that text line.
7. SC7: tests prove that an image alone in a paragraph starts at the paragraph's left edge at its natural size, and that an image wider than the text area is scaled to the text width.
8. The new gate file fails against the base `typsphinx/translator.py` and passes with the change.
9. black, ruff and mypy are clean.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run python -c "import myst_parser, PIL.Image, typst" && uv run black --check typsphinx tests/test_inline_image_visibility_render_gate.py tests/test_inline_image_separator_render_gate.py tests/test_translator.py && uv run ruff check typsphinx tests && uv run mypy typsphinx/ && grep -A3 '^## \[Unreleased\]' CHANGELOG.md && sed -n '/^## \[Unreleased\]/,/^## \[1\.0\.0\]/p' CHANGELOG.md | grep -q '^### Fixed' && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_inline_image_visibility_render_gate.py tests/test_inline_image_separator_render_gate.py tests/test_translator.py tests/test_pdf_render_gate.py tests/test_nested_figure_render_gate.py tests/test_nested_master_render_gate.py tests/test_changelog_page_gate.py tests/test_release_1_0_0_docs_gate.py && cp typsphinx/translator.py /tmp/t001-translator.$$ && git show e253c439fe1cb9b95e94daa940dc83ea809a4dac:typsphinx/translator.py > typsphinx/translator.py && { LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_inline_image_visibility_render_gate.py; rc=$?; cp /tmp/t001-translator.$$ typsphinx/translator.py; rm -f /tmp/t001-translator.$$; test "$rc" -eq 1; }
```

Heavy: no

## Log

- 2026-12-23 — created by planner
- 2026-12-23 — build_T001: implementation complete in the declared files. Inline images are emitted as `box(image(...))`, decided from the doctree (nearest non-reference ancestor is a TextElement and not an Admonition, because `versionmodified` is both); a linked standalone image is now followed by a block break. Verify: rc 0 (new gate against base translator: 52 failed, 9 passed). Emitted `.typ` for `docs/source` is identical to the base; in the two image fixtures only inline images and linked standalone images differ.
- 2026-12-23 — build_T001: BLOCKED — whole suite has one failure, outside `files`: `tests/test_release_1_0_0_docs_gate.py::test_unreleased_holds_only_planned_for_future_releases` asserts that `## [Unreleased]` contains only `### Planned for Future Releases`, which contradicts SC4/AC4 (`### Fixed` under `## [Unreleased]`). It needs that file added to `files` and the subsection pin relaxed (the module docstring states the same rule); no product change can satisfy both.
- 2026-12-23 — Orchestrator answer: plan defect repaired. `tests/test_release_1_0_0_docs_gate.py` is added to `files` and to Verify, with its pin relaxed as stated in Approach — INTENT.md SC4 requires entries under `## [Unreleased]`, which pins exactly one answer. No acceptance criterion changed. The implementation from the first dispatch is kept as the starting point for the next one (tracked patch sha256 2f8df52ab87e66726d718335fb71572f268ea91d77e71b9bc989ceb208cd0bb0).
- 2026-12-23 — build_T001: relaxed the `[Unreleased]` pin in `tests/test_release_1_0_0_docs_gate.py`: the planned section (exactly once) and its three entries are still required, other subsections are allowed; test renamed to `test_unreleased_keeps_planned_for_future_releases`, docstring rule updated, 1.0.0 assertions untouched. Product code unchanged since the first dispatch. Verify rc 0; whole suite 2044 passed, 7 skipped, 0 failed; black, ruff, mypy clean. Ready.
- 2026-12-23 — orchestrator Verify (sidecar gsd-path-verify/task-t001-verify): pass, exit 0; output tail:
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
  13 files would be left unchanged.
  ```
