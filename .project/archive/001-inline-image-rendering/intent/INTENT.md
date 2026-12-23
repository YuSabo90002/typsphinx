# Intent — typsphinx: inline images render in the PDF

Lane: quick   <!-- One visitor family in translator.py plus its tests and a changelog entry; one wave, at most two tasks, no open questions. -->

Review panel: off

Finding skeptics: off

Surfaces: typstpdf PDF output

## Summary

An image written inside a paragraph disappears from the PDF that the `typstpdf` builder
produces: typsphinx emits a bare `image(...)` inside Typst's `par({...})`, Typst treats it as a
block, ignores it, and only issues a warning that typsphinx does not show. The build reports
success. This milestone makes every inline image visible and places it on the same line as its
text, as HTML output does. It also fixes a second defect in the same area: a standalone image
with a `:target:` link, followed by any other block, aborts the whole PDF compile.

## Problem

The owner reported that this MyST source seems to produce an error:

```
![](Pixel.svg)
テキスト
```

Measured on e253c439 (v1.0.0 code) with real compiles and a pixel check of the rendered pages:

- The build exits 0 and writes a PDF, but the image is absent. Typst's warning is
  `block may not occur inside of a paragraph and was ignored`. The owner answered "1a" (yes, or
  probably) when asked whether this was the message they saw.
- It is not specific to MyST or SVG. Images vanish in paragraphs (including reST `|substitution|`
  images and linked ones), table cells, block quotes, admonitions, footnotes and
  definition-like paragraphs. `strong({image(...) ...})` inside a paragraph loses it too.
- Images in bullet lists, headings, figure captions and field bodies are visible, but not on the
  same line as the text.
- A block `.. image::` with `:target:` followed by another block emits
  `link("...", image("..."))par({...})` with no separator, and the compile fails with
  `expected semicolon or line break`. Reproduced on 0.9.8, 0.10.0 and HEAD, from reST and MyST.

## Users

Sphinx users who build PDFs with typsphinx, from reST or MyST sources, and who place icons,
badges or small pictures in running text or tables, or link standalone images.

## Success criteria

1. Building the reported MyST source (`![](Pixel.svg)`, newline, `テキスト`) with `sphinx-build -b typstpdf` gives a typstpdf PDF output in which the image and the text are both visible, on the same line.
2. In the PDF, an image is visible in each of these containers: a paragraph (first, middle, last, two images, and alone), a reST substitution image, a linked inline image, an image inside strong text, a table cell, a block quote, an admonition, and a footnote. Compiling the generated `.typ` for each of them with `typst.compile_with_warnings` returns no warning whose message contains `block may not occur inside of a paragraph`.
3. For a standalone `.. image::` without `:target:` and for the image of a `.. figure::`, the emitted `.typ` text is byte-identical to the output before this milestone.
4. `CHANGELOG.md` has entries under `## [Unreleased]` describing both fixes: inline images missing from the PDF, and the linked standalone image that aborted the compile.
5. A standalone `.. image::` with `:target:` followed by a paragraph, or by another linked standalone image, compiles to a PDF in which the image is visible and still links to its target.
6. In the PDF, an image with text around it in a bullet list item, a section heading, a figure caption and a field body is on the same line as that text.
7. In the PDF, a paragraph holding only an image shows it at the start of the paragraph at its natural size, and an image wider than the available width is scaled down to fit that width.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC1 | adjacency | criterion SC1 | |
| E2 | SC2 | adjacency | criterion SC2 | |
| E3 | SC6 | adjacency | criterion SC6 | |
| E4 | SC5 | adjacency | criterion SC5 | |
| E5 | SC7 | boundary | criterion SC7 | |
| E6 | SC3 | none | dismissed | fixed output comparison with no variable input |
| E7 | SC4 | none | dismissed | static changelog text |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | SC2 | report a successful build while an inline image is missing from the PDF | criterion SC2 | |
| N2 | SC1 | none | dismissed | same silent-loss risk as N1, covered by SC2 |
| N3 | SC3 | none | dismissed | output comparison; no person affected |
| N4 | SC4 | none | dismissed | changelog text; no person affected |
| N5 | SC5 | none | dismissed | the failure is a loud compile error, not a silent one |
| N6 | SC6 | none | dismissed | layout only |
| N7 | SC7 | none | dismissed | layout only |

## Scope: in

- Emission of inline images in `typsphinx/translator.py`, in every container named in SC2 and SC6.
- The missing separator after a linked standalone image.
- Regression tests that check the rendered result, not only that the compile succeeds.
- Updates to existing tests and goldens that pin the old inline form.
- Changelog entries.

## Scope: out (vetoes)

- Showing Typst compiler warnings in the `typstpdf` build log — owner ruling "4a": a separate milestone, because `-W` builds could fail on warnings from external packages.
- The MyST hard line break (trailing `\`) having no effect in the PDF — owner ruling "4a" in the edge round: a separate cause.
- Centring a paragraph that holds only an image — owner chose start-of-paragraph placement ("3a").
- A version bump or a 1.0.1 release — done separately.
- Missing or unreachable image files aborting the PDF — existing behaviour, not part of this report.

## Constraints

- Integration is `pull-request`. PR checks, merge, tag and publication are not success criteria. Do not press "Update branch" on the integration PR.
- `myst-parser` is only in the `docs` extra and no CI lane runs pytest with it, so the regression must also be covered by an equivalent reST source that runs with the `dev` extra alone.
- Tests must pass on Windows and Linux and under `LC_ALL=C`. Follow the `tests/test_*_gate.py` subprocess convention.
- Support the declared range `typst>=0.15.0,<0.16`.
- Measured candidate, not a mandate: `box(image(...))` made the image visible inside `par`, inside `link` and at percentage widths, and scaled an over-wide image to fit, with no warning.

## Current state (brownfield only)

- **What exists**: Sphinx extension at v1.0.0; doctree to Typst conversion lives in `typsphinx/translator.py` (`visit_image`, `depart_image`, `visit_reference`). The suite is green at e253c439: 1949 passed, 28 skipped.
- **Must not break**: standalone images and figures (SC3); inline separator behaviour covered by `tests/test_inline_image_separator_render_gate.py`, whose goldens may change only by the new inline image form.
- **Doc-vs-code rulings**: README.md "Production ready" → accept-drift ("3: a").
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- About a dozen test files pin `image(` text, so goldens need careful, reviewed updates rather than bulk regeneration.
- A linked standalone image has a `reference` parent, so telling inline from standalone by the direct parent alone would misclassify it.

## Open questions

None.

## Corrections

