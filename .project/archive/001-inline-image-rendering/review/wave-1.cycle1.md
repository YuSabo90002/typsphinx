# Review — wave 1, cycle 1

Reviewed HEAD: 74029c968be826940e8e5cb19e1edc4c4a0bb034
Review scope: final

Wave verdict: blocked
Cycle: 1
Depth: full
Tasks reviewed: 1

Inspection mode: immutable patch on the combined checkout. Landing commit `1381d49a^` equals the recorded base 06d8caf79ac0eccfe47bdcf7cb3819e41f3ea4f4, and the only later change up to the reviewed HEAD is `.project/build/verify-ledger.jsonl`, so every product blob equals the landing blob. Base output was produced by the base `typsphinx` package extracted from git. The recorded Verify and the project Verify were not re-run.

## T001 — Render inline images in the PDF and separate linked standalone images: fail

- ✅ T001/AC1 — recorded Verify: 301 passed, no skips, including `test_reported_myst_source` and the reST `reported` cases, which check magenta area and text ink beside the image; own MyST build confirms it (SC1).
- ✅ T001/AC2 — `CONTAINER_IMAGES` in tests/test_inline_image_visibility_render_gate.py covers every named container with a pixel-area check and a `typst.compile_with_warnings` check; recorded pass; own pages confirm it (SC2).
- ✅ T001/AC3 — own unlinked standalone and figure project gives identical `.typ` on base and landed code; the diff touches only the `pass_c_image_first_in_paragraph` golden, and the golden gate passed in the recorded Verify.
- ✅ T001/AC4 — CHANGELOG.md `## [Unreleased]` has `### Fixed` with both entries.
- ❌ SC5: a linked standalone image followed by a paragraph, and one followed by another linked standalone image, each build a PDF in which the image is visible and a link annotation points to its target. — found: a linked standalone image that also has the ordinary `:name:` option aborts the PDF compile. Reproduced with `.. image:: g.png`, `:target: https://example.com/a`, `:name: nm`, then a paragraph: `sphinx-build -b typstpdf` exits 2, no PDF, `TypstError: expected comma`. The same happens when the next block is another linked standalone image. Cause: `visit_image` calls `_emit_id_anchors` (typsphinx/translator.py, start of `visit_image`) while the `link(` argument list is open, so the output is `link("https://example.com/a", [#metadata(none) <c:nm>]` newline `image("g.png"))`, two expressions in one argument. The base translator fails the same way, so this is a remaining case of the criterion and not a regression; HTML output of the same source is correct. The criterion does not exclude the option and no INTENT.md correction does.
  fix: when the image is the body of a reference and carries ids, keep the anchor and the image in one argument, for example `link("...", {` anchor, newline, `image("...")` `})`; this form was compiled successfully by hand on the failing file. Emitting the anchor before `link(` also fits. Leave the output of images without ids unchanged, and add a `:target:` plus `:name:` document (followed by a paragraph, and by another linked image) to `tests/fixtures/inline_image_visibility_render_gate/rest` and `LINKED_STANDALONE_TARGETS`.
- ✅ T001/AC6 — `test_image_shares_the_text_line` covers `list_item`, `heading`, `caption`, `field_body` with text ink on both sides inside the image height; recorded pass.
- ✅ T001/AC7 — `test_image_alone_in_paragraph_starts_at_left_edge_at_natural_size` and `test_image_is_scaled_relative_to_the_text_width` compare measured edges with the page margins; recorded pass.
- ✅ T001/AC8 — verify ledger: the gate against the e253c439 translator gave 52 failed, 9 passed; with the change it passed.
- ✅ T001/AC9 — recorded Verify exit 0 includes `black --check`, `ruff check` and `mypy`.
- ✅ T001/IF1 — the interface contract is None; a single task exchanges nothing.

Warnings (non-blocking):
- A label on a linked standalone image that is directly followed by another explicit target loses its anchor, so a reference to that label aborts the compile (`label ... does not exist`). The base emits the same markup and fails with the same error. The image itself compiles, is visible and stays linked when nothing refers to the lost label, so no success criterion fails. The task Log at the landing commit does not contain the note about this defect that the brief mentions.
- A figure with a caption inside a table cell emits `image("g.png")text("tc")` and fails to compile. Base and landed output are identical; not part of this milestone.

Contract violations (blocking):
- none; all changed paths are in the task's files list or the task file, whose contract body is unchanged.

## Intent coverage

### SC1 — Building the reported MyST source (`![](Pixel.svg)`, newline, `テキスト`) with `sphinx-build -b typstpdf` gives a typstpdf PDF output in which the image and the text are both visible, on the same line.: pass
- ✅ Own MyST build exits 0; image and text are both visible on one line.
- **Surface**: typstpdf PDF output
- **Check**: built a MyST project holding exactly `![](Pixel.svg)`, newline, `テキスト`, with an orange 48x24 SVG, using `python -m sphinx -b typstpdf`; rendered the pages to PNG and viewed the body page
- **Observed**: exit 0; the orange rectangle stands at the left margin with the text directly to its right on the same line; no Typst warnings

### SC2 — In the PDF, an image is visible in each of these containers: a paragraph (first, middle, last, two images, and alone), a reST substitution image, a linked inline image, an image inside strong text, a table cell, a block quote, an admonition, and a footnote. Compiling the generated `.typ` for each of them with `typst.compile_with_warnings` returns no warning whose message contains `block may not occur inside of a paragraph`.: pass
- ✅ Every container shows its image and `typst.compile_with_warnings` returned an empty warning list for each generated master.
- **Surface**: typstpdf PDF output
- **Check**: built own reST and MyST projects with substitution images first, middle, last, twice and alone in a paragraph, linked inline, in strong text, table header and body cells, block quote, admonition and footnote; compiled each generated `.typ` with `typst.compile_with_warnings` and viewed the PNG pages
- **Observed**: all images visible, the linked one with a link annotation; no warnings; definition terms, line blocks, attribution, topic, sidebar, rubric, version change, glossary, API description and centered text also show theirs

### SC3 — For a standalone `.. image::` without `:target:` and for the image of a `.. figure::`, the emitted `.typ` text is byte-identical to the output before this milestone.: pass
- ✅ Own project with unlinked standalone images (plain, sized, aligned, named; in list items, nested lists, notes, table cells, field bodies, definitions, version changes, topic, container) and figures (plain, sized, aligned, named, with legend, linked, in list items and notes): a recursive diff of all `.typ` output between the base and landed translator is empty.

### SC4 — `CHANGELOG.md` has entries under `## [Unreleased]` describing both fixes: inline images missing from the PDF, and the linked standalone image that aborted the compile.: pass
- ✅ CHANGELOG.md, `### Fixed` under `## [Unreleased]`: one entry for images in running text missing from the PDF, one for the standalone `.. image::` with `:target:` that aborted the build.

### SC5 — A standalone `.. image::` with `:target:` followed by a paragraph, or by another linked standalone image, compiles to a PDF in which the image is visible and still links to its target.: fail
- ❌ A standalone `.. image::` with `:target:` followed by a paragraph, or by another linked standalone image, compiles to a PDF in which the image is visible and still links to its target. — found: a linked standalone image that also has the ordinary `:name:` option aborts the PDF compile. Reproduced with `.. image:: g.png`, `:target: https://example.com/a`, `:name: nm`, then a paragraph: `sphinx-build -b typstpdf` exits 2, no PDF, `TypstError: expected comma`. The same happens when the next block is another linked standalone image. Cause: `visit_image` calls `_emit_id_anchors` (typsphinx/translator.py, start of `visit_image`) while the `link(` argument list is open, so the output is `link("https://example.com/a", [#metadata(none) <c:nm>]` newline `image("g.png"))`, two expressions in one argument. The base translator fails the same way, so this is a remaining case of the criterion and not a regression; HTML output of the same source is correct. The criterion does not exclude the option and no INTENT.md correction does.
  fix: when the image is the body of a reference and carries ids, keep the anchor and the image in one argument, for example `link("...", {` anchor, newline, `image("...")` `})`; this form was compiled successfully by hand on the failing file. Emitting the anchor before `link(` also fits. Leave the output of images without ids unchanged, and add a `:target:` plus `:name:` document (followed by a paragraph, and by another linked image) to `tests/fixtures/inline_image_visibility_render_gate/rest` and `LINKED_STANDALONE_TARGETS`.
- **Surface**: typstpdf PDF output
- **Check**: built own pages with linked standalone images followed by a paragraph, a linked image, a list and a heading, and inside list items, a note, a table cell, a quote, field bodies, a legend, a definition, a version change and containers; then the same directive with `:name:`; viewed the PNG pages and read the PDF link annotations
- **Observed**: without `:name:` every page compiles, each image is visible as its own block and has its link annotation, where the base aborts; with `:name:` the build exits 2 with `expected comma` and writes no PDF

### SC6 — In the PDF, an image with text around it in a bullet list item, a section heading, a figure caption and a field body is on the same line as that text.: pass
- ✅ Images in a bullet item, headings, a figure caption and field bodies stand on their text line.
- **Surface**: typstpdf PDF output
- **Check**: built an own page with images inside a bullet item (first, middle, last), a section heading and a linked one in a subheading, a figure caption and legend, and field bodies (linked and unlinked); viewed the PNG page
- **Observed**: each image sits on the baseline between its neighbouring words in all four container kinds; no Typst warnings

### SC7 — In the PDF, a paragraph holding only an image shows it at the start of the paragraph at its natural size, and an image wider than the available width is scaled down to fit that width.: pass
- ✅ An image alone starts at the paragraph left edge at natural size; an over-wide image is scaled to the available width.
- **Surface**: typstpdf PDF output
- **Check**: built an own page with a reference text line, a paragraph holding only a 48x24 px SVG, one holding only a 2400x120 px PNG, one at 50% width, and the wide image in a list item and a note; viewed the PNG page
- **Observed**: the small image starts at the same left edge as the text at 36 pt width, its natural size; the wide image spans exactly the text width, and the narrower width of the list item and the note; the 50% image takes half

Edge coverage and Prohibitions: E1 to E5 are resolved by SC1, SC2, SC6, SC5 and SC7, and N1 by SC2; the verdicts above apply, so only E4 (SC5) is not met. E6, E7 and N2 to N7 are dismissed. There are no `held-out` edges and no `judgment` prohibitions.

## Summary for orchestrator

- blocked findings: SC5 and T001/AC5, one root cause in `typsphinx/translator.py` (`visit_image` anchor inside an open `link(` argument); tests in `tests/test_inline_image_visibility_render_gate.py` and its fixture directory. If the owner wants the `:name:` case left out, that needs an INTENT.md correction.
- repeat offenders: none
- warnings worth a human eye: the lost anchor when two explicit targets surround a linked standalone image (same on the base)
