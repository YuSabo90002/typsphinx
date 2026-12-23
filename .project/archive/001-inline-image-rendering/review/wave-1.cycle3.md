# Review — wave 1, cycle 3

Reviewed HEAD: b4f46221c452550fbbef9eb12830a70f65f1d018
Review scope: final

Wave verdict: pass
Cycle: 3
Depth: full
Tasks reviewed: 1

Inspection mode: full review of the product at the reviewed HEAD, without a repair receipt, as briefed: `repair-evidence` rejects T002 and T003 because both repairs change the same files. Identity checks: the parent of landing 1381d49a is T001's base 06d8caf7, the parent of cf5d0778 is T002's base c1b600ca, and the parent of 0b117dde is T003's base 1dacc2cc. The only change after 0b117dde is `.project/build/verify-ledger.jsonl`, so every product blob equals the last landing blob. Recorded Verify commands and the project Verify were not re-run.

## T001 — Render inline images in the PDF and separate linked standalone images: pass

- ✅ T001/AC1 — `test_reported_myst_source` and the reST `reported` cases passed in the T003 recorded Verify, whose environment has `myst_parser`; own MyST build confirms it (SC1).
- ✅ T001/AC2 — `CONTAINER_IMAGES` covers every named container for visibility and for the ignored-block warning; recorded pass; own pages confirm it (SC2).
- ✅ T001/AC3 — own unlinked standalone and figure documents are byte-identical between e253c439 and the current translator; `pass_c_image_first_in_paragraph` is the only golden changed since the base.
- ✅ T001/AC4 — CHANGELOG.md:10 `### Fixed` under `## [Unreleased]` has both entries.
- ✅ T001/AC5 — `linked_then_paragraph`, `linked_then_linked` and the named forms check the image area inside each link annotation; recorded pass; own pages confirm it (SC5).
- ✅ T001/AC6 — `test_image_shares_the_text_line` covers `list_item`, `heading`, `caption` and `field_body`, and now `field_body_named`, `field_body_named_last` and `list_item_named`; recorded pass; own pages confirm it (SC6).
- ✅ T001/AC7 — the left-edge, natural-size and text-width tests passed in the recorded Verify; own page confirms it (SC7).
- ✅ T001/AC8 — T003 Log: against the e253c439 translator the gate gives 78 failed, 11 passed, as intended; with the change it passes.
- ✅ T001/AC9 — the recorded Verify with exit 0 includes `black --check`, `ruff check` and `mypy`.
- ✅ T001/IF1 — the interface contract is None.

Warnings (non-blocking):
- Constructs that abort with no image present, reproduced on e253c439 and on the current translator, with the image and with a word in its place: `:sub:` in a list item, heading or field body; a footnote reference in a field body; a reST inline target in a field body. The image is not the cause, so no criterion covers them. The T003 Log also lists a footnote reference in a heading; that did not reproduce here.
- A reference to the id of an image in a heading, caption or legend aborts on both translators. Without the reference the page builds with the image on its line. A reference to the id of an ordinary word in the same places aborts too. This is a cross-reference defect outside the criteria.
- An image substitution inside `.. parsed-literal::` is still missing from the PDF, without a warning, and its output equals the base. The code block path keeps only text. It is not a container named in SC2 or SC6 and the cause is not an ignored block; it is a candidate for a later milestone.

Contract violations (blocking):
- none

## Intent coverage

### SC1 — Building the reported MyST source (`![](Pixel.svg)`, newline, `テキスト`) with `sphinx-build -b typstpdf` gives a typstpdf PDF output in which the image and the text are both visible, on the same line.: pass
- ✅ Own MyST build exits 0; image and text are both visible on one line. E1 holds.
- **Surface**: typstpdf PDF output
- **Check**: built a MyST project holding exactly `![](Pixel.svg)`, newline, `テキスト`, with a solid magenta 48x24 SVG, using `python -m sphinx -b typstpdf`; rendered the pages to PNG and viewed the body page
- **Observed**: exit 0; the magenta rectangle is at the left margin and the text is directly to its right on the same line; no Typst warnings

### SC2 — In the PDF, an image is visible in each of these containers: a paragraph (first, middle, last, two images, and alone), a reST substitution image, a linked inline image, an image inside strong text, a table cell, a block quote, an admonition, and a footnote. Compiling the generated `.typ` for each of them with `typst.compile_with_warnings` returns no warning whose message contains `block may not occur inside of a paragraph`.: pass
- ✅ Every named container shows its image and `typst.compile_with_warnings` returned an empty warning list for each document. E2 and N1 hold.
- **Surface**: typstpdf PDF output
- **Check**: built one own master document per container (paragraph first, middle, last, two, alone; substitution; linked inline; strong; list table and grid table; quote with attribution; admonition; footnote), and MyST versions with an id on each image; compiled each generated wrapper with `typst.compile_with_warnings`, measured the magenta area per page and viewed the PNG pages
- **Observed**: every image is drawn at its full area beside its text, footnote images at the page foot included; no warning of any kind. With the e253c439 translator the same documents show no image in the paragraph, table, admonition and footnote cases and give the ignored-block warning

### SC3 — For a standalone `.. image::` without `:target:` and for the image of a `.. figure::`, the emitted `.typ` text is byte-identical to the output before this milestone.: pass
- ✅ Own project with nine unlinked standalone images (plain, sized, scaled, aligned, named; in a list item, note, field body, definition, version change and table cell) and five figure or legend images (named, sized, linked, aligned, in a list item, inside a legend): `cmp` finds the two content `.typ` files byte-identical between e253c439 and the current translator. The base run used the e253c439 package, confirmed by its imported path. None of the images is boxed.

### SC4 — `CHANGELOG.md` has entries under `## [Unreleased]` describing both fixes: inline images missing from the PDF, and the linked standalone image that aborted the compile.: pass
- ✅ CHANGELOG.md:10-21, `### Fixed` under `## [Unreleased]`: one entry for images in running text missing from the PDF, one for the linked standalone image that aborted the build, and one for the image with an id in a field list or term.

### SC5 — A standalone `.. image::` with `:target:` followed by a paragraph, or by another linked standalone image, compiles to a PDF in which the image is visible and still links to its target.: pass
- ✅ Linked standalone images compile, are visible and keep a link annotation of the image's size; the cycle 1 failure is gone. E4 holds.
- **Surface**: typstpdf PDF output
- **Check**: built 16 own pages with linked standalone images: followed by a paragraph and by other linked images, with `:name:`, with a label, with size and align options, with an internal target, in list items, a note, a field body, a quote, a table cell and a definition, and before headings, lists, code, math, tables, figures and comments; viewed the PNG pages and read the PDF link annotations
- **Observed**: exit 0 for the project, no Typst warnings; each image stands as its own block and each external target has one annotation of exactly the image's size; references to the names resolve. With the e253c439 translator all but the list page abort

### SC6 — In the PDF, an image with text around it in a bullet list item, a section heading, a figure caption and a field body is on the same line as that text.: pass
- ✅ Images sit on their text line in all four containers, with and without an id; the cycle 2 failure is gone. E3 holds.
- **Surface**: typstpdf PDF output
- **Check**: built own pages with an image inside bullet items (also nested and in a second paragraph), a heading, a figure caption and field bodies, then with MyST ids on the images, including `:field: before ![](g.png){#f1} after` and the same with nothing after it, then beside strong, literal, math, link, footnote and second-image siblings; viewed the PNG pages
- **Observed**: the image is between its words on one line in every page that compiles; both failing sources from cycle 2 build and also resolve a reference to the image id in a field body. The pages that abort also abort when the image is replaced by a word (see Warnings)

### SC7 — In the PDF, a paragraph holding only an image shows it at the start of the paragraph at its natural size, and an image wider than the available width is scaled down to fit that width.: pass
- ✅ An image alone starts at the paragraph's left edge at natural size; an over-wide image is scaled to the available width. E5 holds.
- **Surface**: typstpdf PDF output
- **Check**: built an own page with a reference text line, a paragraph holding only a 48x24 px PNG, one holding only a 2400x120 px PNG, one at 50% width, and the wide image in a list item and in a note; viewed the PNG page
- **Observed**: the small image starts at the left edge of the text line at 48x24 pt; the wide image spans exactly the text width, or the narrower width of the list item and the note; the 50% image takes half the text width

Edge coverage and Prohibitions: E1 to E5 are resolved by SC1, SC2, SC6, SC5 and SC7, and N1 by SC2; all hold. E6, E7 and N2 to N7 are dismissed. There are no `held-out` edges and no `judgment` prohibitions.

## Fixed since last cycle

- SC6 — confirmed fixed: a field body with text before an image that has an id builds, with and without text after the image, and the image is on the text line.
- SC5 and T001/AC5 (cycle 1) — still fixed: `:target:` plus `:name:`, followed by a paragraph and by another linked image, builds with visible, linked images. No regression found from T003.

## Summary for orchestrator

- blocked findings: none
- repeat offenders: none
- warnings worth a human eye: image substitutions in `parsed-literal` still vanish silently; several constructs without an image abort the compile (both same as the base)
