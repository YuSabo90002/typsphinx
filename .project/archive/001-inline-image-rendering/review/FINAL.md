# Final Review — typsphinx

Reviewed HEAD: 6d4d8e5628bf9f33a7cf5d716938f5f5c2713b79
Overall verdict: pass

## Success criteria

### SC1 — Building the reported MyST source (`![](Pixel.svg)`, newline, `テキスト`) with `sphinx-build -b typstpdf` gives a typstpdf PDF output in which the image and the text are both visible, on the same line.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: built a MyST project whose index.md is `![](Pixel.svg)`, newline, `テキスト`, with a solid magenta 48x24 px SVG, using `uv run python -m sphinx -b typstpdf`; rendered the PDF pages to PNG and viewed body page 3
- **Observed**: exit 0, `build succeeded`; the page shows the magenta rectangle at the left margin with テキスト directly to its right on the same line; `typst.compile_with_warnings` on the wrapper returned no warnings. E1 holds.
- **Reference**: typsphinx/translator.py visit_image, .project/review/wave-1.cycle3.md
- **Finding**: none
- **Fix direction**: none

### SC2 — In the PDF, an image is visible in each of these containers: a paragraph (first, middle, last, two images, and alone), a reST substitution image, a linked inline image, an image inside strong text, a table cell, a block quote, an admonition, and a footnote. Compiling the generated `.typ` for each of them with `typst.compile_with_warnings` returns no warning whose message contains `block may not occur inside of a paragraph`.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: built one master document per container with `uv run python -m sphinx -b typstpdf`: paragraph first, middle, last, two, alone; substitution; linked inline; strong (MyST); list-table cell; block quote; admonition; footnote. Rendered every PDF to PNG, viewed the pages, measured the magenta area, and ran `typst.compile_with_warnings` on each generated wrapper
- **Observed**: exit 0; every image is visible beside its text at full area, both images in the two-image paragraph and the footnote image at the page foot included; 0 warnings of any kind for every document. The same sources emitted by the e253c439 package give `block may not occur inside of a paragraph and was ignored` for every one of these containers, so the check detects the defect. E2 holds and N1 holds: no successful build lost an image.
- **Reference**: typsphinx/translator.py visit_image, tests/test_inline_image_visibility_render_gate.py
- **Finding**: none
- **Fix direction**: none

### SC3 — For a standalone `.. image::` without `:target:` and for the image of a `.. figure::`, the emitted `.typ` text is byte-identical to the output before this milestone.

- **Verdict**: met
- **Check**: built one reST project (unlinked standalone images: plain, sized with align/alt/name, scaled, in a list item, in a note, in a field body; figures: named and sized with legend, without caption, linked, in a list item) with the package from `git archive e253c439` and with the reviewed HEAD, then `cmp` on the two content `index.typ` files
- **Observed**: identical, both SHA-256 14d89ecb0b351a516cea5435465b4bcabe3655c9f02ac8bddbab2072c21a3b1f; the base run printed its package path under the extracted e253c439 tree; no image in the file is boxed
- **Reference**: tests/test_inline_image_separator_render_gate.py, .project/review/wave-1.cycle3.md
- **Finding**: none
- **Fix direction**: none

### SC4 — `CHANGELOG.md` has entries under `## [Unreleased]` describing both fixes: inline images missing from the PDF, and the linked standalone image that aborted the compile.

- **Verdict**: met
- **Check**: `sed -n 8,24p CHANGELOG.md`
- **Observed**: `### Fixed` under `## [Unreleased]` has an entry for images in running text silently missing from the PDF and an entry for the standalone `.. image::` with `:target:` that aborted the PDF build
- **Reference**: CHANGELOG.md:10
- **Finding**: none
- **Fix direction**: none

### SC5 — A standalone `.. image::` with `:target:` followed by a paragraph, or by another linked standalone image, compiles to a PDF in which the image is visible and still links to its target.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: built one page with a standalone `.. image::` with `:target:` followed by a paragraph and one with two linked standalone images in a row, using `uv run python -m sphinx -b typstpdf`; viewed the PNG pages and read the PDF link annotations with pypdf
- **Observed**: exit 0; both PDFs exist; each image stands as its own visible block above the following block. Annotations: https://example.com/standalone 36x18 pt; https://example.com/one 36x18 pt and https://example.com/two 48x24 pt, each the size of its image. The e253c439 output for both pages fails to compile with `expected semicolon or line break`. E4 holds.
- **Reference**: typsphinx/translator.py _end_linked_standalone_image
- **Finding**: none
- **Fix direction**: none

### SC6 — In the PDF, an image with text around it in a bullet list item, a section heading, a figure caption and a field body is on the same line as that text.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: built pages with an image between words in a bullet list item, a section heading, a figure caption and a field body using `uv run python -m sphinx -b typstpdf`; viewed the PNG pages
- **Observed**: exit 0; in all four the image sits between its words on one line (`item [image] end`, `2.1 Head [image] ing`, `Figure 1: Caption [image] words`, `myfield: body [image] words`); the heading's contents entry also shows it on one line. E3 holds.
- **Reference**: typsphinx/translator.py visit_image
- **Finding**: none
- **Fix direction**: none

### SC7 — In the PDF, a paragraph holding only an image shows it at the start of the paragraph at its natural size, and an image wider than the available width is scaled down to fit that width.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: built a page with a paragraph holding only the 48x24 px SVG between two text lines, and a page with a paragraph holding only a 2400x120 px PNG, using `uv run python -m sphinx -b typstpdf`; viewed the PNG pages and measured the image boxes
- **Observed**: the small image starts at the left edge of the text lines (x=70 pt) at its natural 36x18 pt (48x24 px at 96 dpi); the wide image is scaled to x=70 to 526 pt, the full text width, about 23 pt high with its aspect ratio kept. E5 holds.
- **Reference**: typsphinx/translator.py visit_image
- **Finding**: none
- **Fix direction**: none
