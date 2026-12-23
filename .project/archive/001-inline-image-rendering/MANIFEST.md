# Archive — 001-inline-image-rendering

Milestone: inline-image-rendering
Shipped: 2026-12-23
Final verdict: all criteria met; project verify passed
Waves: 3  Tasks: 3 done / 3 total  Review cycles used: 3
Carried forward: none

## Success criteria at ship

| Criterion | Verdict | Evidence |
|-----------|---------|----------|
| Building the reported MyST source (`![](Pixel.svg)`, newline, `テキスト`) with `sphinx-build -b typstpdf` gives a typstpdf PDF output in which the image and the text are both visible, on the same line. | met | typsphinx/translator.py visit_image, .project/review/wave-1.cycle3.md |
| In the PDF, an image is visible in each of these containers: a paragraph (first, middle, last, two images, and alone), a reST substitution image, a linked inline image, an image inside strong text, a table cell, a block quote, an admonition, and a footnote. Compiling the generated `.typ` for each of them with `typst.compile_with_warnings` returns no warning whose message contains `block may not occur inside of a paragraph`. | met | typsphinx/translator.py visit_image, tests/test_inline_image_visibility_render_gate.py |
| For a standalone `.. image::` without `:target:` and for the image of a `.. figure::`, the emitted `.typ` text is byte-identical to the output before this milestone. | met | tests/test_inline_image_separator_render_gate.py, .project/review/wave-1.cycle3.md |
| `CHANGELOG.md` has entries under `## [Unreleased]` describing both fixes: inline images missing from the PDF, and the linked standalone image that aborted the compile. | met | CHANGELOG.md:10 |
| A standalone `.. image::` with `:target:` followed by a paragraph, or by another linked standalone image, compiles to a PDF in which the image is visible and still links to its target. | met | typsphinx/translator.py _end_linked_standalone_image |
| In the PDF, an image with text around it in a bullet list item, a section heading, a figure caption and a field body is on the same line as that text. | met | typsphinx/translator.py visit_image |
| In the PDF, a paragraph holding only an image shows it at the start of the paragraph at its natural size, and an image wider than the available width is scaled down to fit that width. | met | typsphinx/translator.py visit_image |

## Contents

- build/evidence.json
- build/verify-ledger.jsonl
- intent/INTENT.md
- plan/PLAN.md
- research/DOCS-AUDIT.md
- research/SYNTHESIS.md
- research/evidence-codebase.md
- review/FINAL.md
- review/final-gap-1.md
- review/wave-1.cycle1.md
- review/wave-1.cycle2.md
- review/wave-1.cycle3.md
- tasks/T001-render-inline-images.md
- tasks/T002-fix-wave-1-cycle-1.md
- tasks/T003-fix-wave-1-cycle-2.md

## Notes

- none
