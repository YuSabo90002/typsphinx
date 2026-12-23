# Review — wave 1, cycle 2

Reviewed HEAD: c21fbc8500017571209871fd470f142732e1ba23
Review scope: final

Wave verdict: blocked
Cycle: 2
Depth: full
Tasks reviewed: 1

Inspection mode: immutable patch on the combined checkout. Landing `1381d49a^` equals T001's base 06d8caf79ac0eccfe47bdcf7cb3819e41f3ea4f4 and repair landing `cf5d0778^` equals T002's base c1b600cabd25c74cdb65e54fc452ec1568a71b60. Only these two commits change product files since the milestone base, and the only change after the repair is `.project/build/verify-ledger.jsonl`, so every product blob equals the repair landing blob. Repair evidence: receipt `/tmp/t002-repair-evidence.json` (status ok, no later repairs), landing cf5d0778c0497ae027a11861cfde68f6fc2e4dc9, orchestrator Verify entry in the T002 Log and in the verify ledger. Recorded Verify commands and the project Verify were not re-run. Base output comes from the e253c439 `typsphinx` package extracted from git; the imported path was checked for both.

## T001 — Render inline images in the PDF and separate linked standalone images: pass

- ✅ T001/AC1 — `test_reported_myst_source` and the reST `reported` cases passed without skips in the T002 recorded Verify (316 passed); own MyST build confirms it (SC1).
- ✅ T001/AC2 — `CONTAINER_IMAGES` still covers every named container and now also a linked inline image with an id; recorded pass; own pages confirm it (SC2).
- ✅ T001/AC3 — own unlinked standalone and figure project gives identical `.typ` with the base and the current translator; `pass_c_image_first_in_paragraph` is the only golden changed since the base.
- ✅ T001/AC4 — CHANGELOG.md has `### Fixed` under `## [Unreleased]` with both entries; the repair adds the `:name:` case to the second.
- ✅ T001/AC5 — repaired by T002: `linked_named_then_paragraph` and `linked_named_then_linked` join `LINKED_STANDALONE_TARGETS`, and the test checks the image area inside each link annotation; recorded pass; own pages confirm it (SC5).
- ✅ T001/AC6 — `test_image_shares_the_text_line` covers `list_item`, `heading`, `caption` and `field_body`; recorded pass. The tests exist and prove the listed documents; the case they miss is reported under SC6.
- ✅ T001/AC7 — the natural-size and scaling tests are unchanged and passed in the recorded Verify.
- ✅ T001/AC8 — verify ledger: against the e253c439 translator 65 failed, 9 passed, as intended; with the change the gate passed.
- ✅ T001/AC9 — recorded Verify exit 0 includes `black --check`, `ruff check` and `mypy`.
- ✅ T001/IF1 — the interface contract is None.

Repair T002: its two acceptance criteria are the SC5 and T001/AC5 texts and both hold. `visit_image` puts the id anchor and the image into one `{ }` body when a `link(` argument is open; output of images without ids is unchanged. Changed paths are all in T002's files list or its task file, whose contract body the landing commit does not change.

Warnings (non-blocking):
- `.. _lab:` on a linked standalone image that is directly followed by another explicit target still loses its anchor, so a reference to `lab` aborts the compile (`label ... does not exist`). Without that reference the page compiles and both images are visible and linked. The base cannot resolve it either. Already ruled non-blocking in cycle 1: the criteria do not cover cross-references to an image.
- T002 Log, image with an id in a legend or caption: reproduced for both with a reference to it, base and current both fail with `label ... does not exist`. Without the reference both compile and the image is visible, in the caption on its line. Cross-references to an image are in no criterion, and SC3 fixes the output of unlinked standalone images.
- T002 Log, inline image with an id in a definition term: reproduced, base and current both fail with `expected comma`. A definition term is not a container named in SC2 or SC6; the SC6 fix removes this failure as well.
- T002 Log, reference to an image id inside a heading: reproduced, base and current both fail with `label ... occurs multiple times`. Without the reference the heading compiles with the image on its line. Cross-references are in no criterion.

Contract violations (blocking):
- none

## Intent coverage

### SC1 — Building the reported MyST source (`![](Pixel.svg)`, newline, `テキスト`) with `sphinx-build -b typstpdf` gives a typstpdf PDF output in which the image and the text are both visible, on the same line.: pass
- ✅ Own MyST build exits 0; image and text are both visible on one line.
- **Surface**: typstpdf PDF output
- **Check**: built a MyST project holding exactly `![](Pixel.svg)`, newline, `テキスト`, with an orange 48x24 SVG, using `python -m sphinx -b typstpdf`; rendered the pages to PNG and viewed the body page
- **Observed**: exit 0; the orange rectangle is at the left margin with the text directly to its right on the same line; no Typst warnings

### SC2 — In the PDF, an image is visible in each of these containers: a paragraph (first, middle, last, two images, and alone), a reST substitution image, a linked inline image, an image inside strong text, a table cell, a block quote, an admonition, and a footnote. Compiling the generated `.typ` for each of them with `typst.compile_with_warnings` returns no warning whose message contains `block may not occur inside of a paragraph`.: pass
- ✅ Every container shows its image and `typst.compile_with_warnings` returned an empty warning list. E2 and N1 hold.
- **Surface**: typstpdf PDF output
- **Check**: built own reST and MyST projects with images first, middle, last, twice and alone in a paragraph, as substitutions, linked inline, in strong text, table header and body cells, a block quote, an admonition and a footnote, and again with MyST ids on the images (strong text, quote, table cell, admonition, footnote, linked); compiled the generated `.typ` files with `typst.compile_with_warnings` and viewed the PNG pages
- **Observed**: exit 0 and every image visible in its text; linked images have link annotations; no warnings; images with ids are visible too

### SC3 — For a standalone `.. image::` without `:target:` and for the image of a `.. figure::`, the emitted `.typ` text is byte-identical to the output before this milestone.: pass
- ✅ Own project with unlinked standalone images (plain, sized, aligned, named; in lists, notes, table cells, field bodies, definitions, version changes) and figures (named, labelled, linked, aligned, with legend, in a list item): a recursive diff of all `.typ` output between the e253c439 and the current translator is empty.

### SC4 — `CHANGELOG.md` has entries under `## [Unreleased]` describing both fixes: inline images missing from the PDF, and the linked standalone image that aborted the compile.: pass
- ✅ CHANGELOG.md, `### Fixed` under `## [Unreleased]`: one entry for images in running text missing from the PDF, one for the linked standalone image that aborted the build, now also naming the `:name:` case.

### SC5 — A standalone `.. image::` with `:target:` followed by a paragraph, or by another linked standalone image, compiles to a PDF in which the image is visible and still links to its target.: pass
- ✅ Linked standalone images with and without ids compile, are visible and keep a link annotation of the image's size. E4 holds.
- **Surface**: typstpdf PDF output
- **Check**: built an own page with linked standalone images, plain, with `:name:`, with a label, with both, and with an internal target, each followed by a paragraph or another linked image, also in list items, a note, table cells, a field body, a definition, a quote, a legend, a version change and before a heading, with references to the names; also a cross-document link from MyST; viewed the PNG pages and read the PDF link annotations
- **Observed**: exit 0, no Typst warnings; each image stands as its own block, all 17 external image targets (and the linked figure) have an annotation at the image, and the references to the ids resolve; the base aborts on the same page

### SC6 — In the PDF, an image with text around it in a bullet list item, a section heading, a figure caption and a field body is on the same line as that text.: fail
- ❌ In the PDF, an image with text around it in a bullet list item, a section heading, a figure caption and a field body is on the same line as that text. — found: an image that carries an id and follows text in a field body aborts the PDF compile. Reproduced from MyST (`attrs_inline` and `fieldlist` enabled) with `:field: before ![](g.png){#fi} after`: `sphinx-build -b typstpdf` exits 2, no PDF, `TypstError: cannot apply unary '+' to content`; the same with nothing after the image. Without the id, or with only `{width=20px}`, the same field body builds and the image is on the text line. Cause: `visit_image` (typsphinx/translator.py:5141-5143) emits the id anchor before `_emit_inline_concat_separator()` (line 5161), so the field body becomes `text("before ")` newline `[#metadata(none) <index:fi>]` newline ` + box(image("g.png"))`. The base e253c439 fails the same way, so this is a remaining case and not a regression; HTML output of the same source has the image between the words. No reST source reaches it, because docutils gives an inline image no id. The criterion does not exclude the id and no INTENT.md correction does; this is the reading that failed SC5 in cycle 1.
  fix: apply the T002 form to every inline image with ids in an active concat context, not only inside `link(`: emit the separator first, then `{`, the anchor, the `box(image(...))` and `}`. Setting `anchor_in_link` to `bool(node.get("ids")) and (self._in_link or (self._is_inline_image(node) and self._inline_concat_context() is not None))` was tried in a scratch copy: both failing field bodies and the same defect in a definition term compile, and `.typ` output of the reviewer's reST container, linked and standalone projects does not change. Restrict it to inline images, so that SC3 output stays identical. Add a field body with text, an image with an id and text to `tests/fixtures/inline_image_visibility_render_gate/rest` (through a role, like `linkednamedimage`) and to `CONTAINER_IMAGES` and `test_image_shares_the_text_line`.
- **Surface**: typstpdf PDF output
- **Check**: built own pages with images inside bullet items, headings, a figure caption and field bodies, then with MyST ids on the images in all four containers; viewed the PNG pages
- **Observed**: without ids the image sits on its text line in all four containers, and with ids it does in bullet items, headings and captions; a field body with text before an image with an id gives exit 2 and no PDF, so E3 is not met for that case

### SC7 — In the PDF, a paragraph holding only an image shows it at the start of the paragraph at its natural size, and an image wider than the available width is scaled down to fit that width.: pass
- ✅ An image alone starts at the paragraph's left edge at natural size; an over-wide image is scaled to the available width. E5 holds.
- **Surface**: typstpdf PDF output
- **Check**: built an own page with a reference text line, a paragraph holding only a 48x24 px SVG, one holding only a 2400x120 px PNG, one at 50% width, and the wide image in a list item and a note; viewed the PNG page
- **Observed**: the small image starts at the left edge of the text at natural size; the wide image spans exactly the text width, or the narrower width of the list item and note; the 50% image takes half

Edge coverage and Prohibitions: E1 to E5 are resolved by SC1, SC2, SC6, SC5 and SC7, and N1 by SC2; only E3 (SC6) is not met. E6, E7 and N2 to N7 are dismissed. There are no `held-out` edges and no `judgment` prohibitions.

## Fixed since last cycle

- SC5 and T001/AC5 — confirmed fixed: the failing source from cycle 1 (`:target:` plus `:name:`, followed by a paragraph and by another linked image) builds, shows the images and links them. No regression found: the linked, container and standalone pages without ids are correct.

## Summary for orchestrator

- blocked findings: SC6, one root cause in `typsphinx/translator.py` (`visit_image` emits the anchor before the concat separator); tests in `tests/test_inline_image_visibility_render_gate.py` and its fixture directory. The case is narrow: MyST only, two opt-in MyST extensions, an id on the image, the same failure on the base. If the owner wants it left out, that needs an INTENT.md correction; everything else in final scope passes.
- repeat offenders: none; SC6 passed in cycle 1, where images with ids in a field body were not tried
- warnings worth a human eye: references to an image id abort the compile in the three reproduced cases above (same on the base)
