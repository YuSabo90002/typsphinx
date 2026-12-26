# Review — wave 1, cycle 1

Reviewed HEAD: 32c9431392ae0db3abaefd7ab384b229064d4af2
Review scope: final

Wave verdict: blocked
Cycle: 1
Depth: full
Tasks reviewed: 1

## T001 — Print blocks in single fields, wrapped inline literals and nested literals: fail

- ✅ T001/AC1 — `tests/test_field_blocks_literals_render_gate.py` `FIELDS` x `BLOCKS`, MyST, C++, C, JavaScript, Google and NumPy cases; recorded isolated Verify in the task Log and `.project/build/verify-ledger.jsonl`, 3215 passed. Own autodoc module with Google and NumPy docstrings and nested functions built with exit 0, all text in order.
- ✅ T001/AC2 — `assert_flow` checks the start of the line and the left edge; own pages show the same for text, list, code, table and later paragraphs.
- ✅ T001/AC3 — `filled-*` cases; own document with six filled paragraphs drew all 6 images and all text.
- ✅ T001/AC4 — `line-*`, `kept-line-ends`, `plain-captions`, `type-wrapped` cases; own page confirms them.
- ✅ T001/AC5 — `nested-*` cases with font size, font and box count; own measurement with six templates gave one size per template and 25 boxes for 25 literals.
- ✅ T001/AC6 — `place-*` cases for each place of SC6 with exact image and note counts.
- ✅ T001/AC7 — the Log names six files with reasons; own comparison of `docs/source`, `examples/basic` and `examples/advanced` agrees. `test_emitted_code` pins `two-params` and `two-params-image-and-raw`.
- ✅ T001/AC8 — `CHANGELOG.md` has the entries for #249 and #250 under Unreleased, Fixed.
- ❌ E1: a test proves a `:param:` and a `:returns:` that begin with a block. — found: an `image` directive that begins the description stays on the line of the label, and is not below it. Probes: `:param x:` with an `image` directive and the paragraph `After text`; the same under `:returns:`; and two `image` directives and a list. In each the page shows the first image beside `Parameters: x --` or `Returns:`, and the second image stands below, so two equal directives are printed in two ways. The emitted code is `strong(raw("x")) + text(" -- ") + box(image("dot.png"))`. A figure, raw Typst, table, code, math, rubric and container at the start do go below. Cause: `typsphinx/translator.py`, `_paragraph_parts` wraps a lone image in a synthetic paragraph, and `_add_field_parts` takes that paragraph as the first paragraph of the line. The place does tell the cases apart: with anything behind it, an image from a role is inside a paragraph node of its own, and an image from the directive is a direct child (checked with `pseudoxml`). The gate does not see it: the cases `first-param-image`, `first-param-two-images` and `first-returns-image` have no entry for the image position in their flow, and the Log names only a description that holds nothing but an image or raw Typst.
  fix: in `_add_field_parts` (or by a mark set in `_paragraph_parts`) close the line in front of a paragraph made from a directive image when the description holds more parts, so that it is written by `_add_part` like the later images; an image inside its own paragraph node stays in the line. Add to the gate a check of the image position (below the line of the label, at its left edge) for `:param:` and `:returns:` with an `image`, a linked `image` and two `image` directives in front of a paragraph and of a list. A `:returns:` with only an image has the same tree shape as one with only an image role; it can stay as it is, if the Log says so
- ✅ T001/AC10 — every `field-*` case checks that the next label begins a line at the left edge.
- ✅ T001/AC11 — `hidden-parts`, `hidden-parts-in-returns`, `test_hidden_parts_leave_no_gap`; own page with ten targets resolved every link.
- ✅ T001/AC12 — `paragraphs-ends-*` for emphasis, strong, literal and link.
- ✅ T001/AC13 — `icon-*` cases for four kinds of icons in five places; own page confirms them.
- ✅ T001/AC14 — `carriage-returns`, `nested-*-carriage`, `nested-*-spaces`; written as bytes.
- ✅ T001/AC15 — `nested-*-same`, `only_link`, `deep`, `note-in-literal`.
- ✅ T001/AC16 — five `page-end-*` sweeps; own sweep of 30 positions in a list item with two notes each printed every note, item and paragraph once.
- ✅ T001/AC17 — repeated on a `git archive` of the base with the new gate: 1287 failed, 142 passed, as the Log says.
- ✅ T001/AC18 — black, ruff and mypy are part of the recorded Verify, exit 0.

Warnings (non-blocking):
- A `highlight` or `tabularcolumns` directive, or a footnote definition, in front of the first paragraph prints nothing there but closes the line, so for `tabularcolumns` and a footnote the first paragraph moves below `x --`. Nothing is lost.
- Extended gates: only additions, no assertion was weakened. By reading, the new gate has no path, locale or encoding assumption that fails on Windows; it took 46 s here.
- `par()` puts raw Typst blocks between words of a paragraph on the line, as the Log states; unchanged from before.

Contract violations (blocking):
- none; the landing commit is a child of the recorded base and changes only declared files

## Intent coverage

### SC1 — When a function has a single `:param:` (with and without a type), `:keyword:`, `:ivar:`, `:returns:`, `:rtype:` or `:raises:`, its description is correct in the PDF with each of these after the text: bullet, enumerated, definition, option and field list, literal block, `code-block` with and without a caption, doctest, math, image, figure, table, admonition with and without a title, version directive, block quote, line block, rubric, raw Typst block, glossary and nested function description. This holds in reST, in MyST, in the C++, C and JavaScript domains where Sphinx builds the field the same way, and for autodoc docstrings with `sphinx.ext.napoleon`.: fail
- ❌ When a function has a single `:param:` (with and without a type), `:keyword:`, `:ivar:`, `:returns:`, `:rtype:` or `:raises:`, its description is correct in the PDF with each of these after the text: bullet, enumerated, definition, option and field list, literal block, `code-block` with and without a caption, doctest, math, image, figure, table, admonition with and without a title, version directive, block quote, line block, rubric, raw Typst block, glossary and nested function description. This holds in reST, in MyST, in the C++, C and JavaScript domains where Sphinx builds the field the same way, and for autodoc docstrings with `sphinx.ext.napoleon`. — Edge E1 is violated; found: an `image` directive that begins the description stays on the line of the label, and is not below it. Probes: `:param x:` with an `image` directive and the paragraph `After text`; the same under `:returns:`; and two `image` directives and a list. In each the page shows the first image beside `Parameters: x --` or `Returns:`, and the second image stands below, so two equal directives are printed in two ways. The emitted code is `strong(raw("x")) + text(" -- ") + box(image("dot.png"))`. A figure, raw Typst, table, code, math, rubric and container at the start do go below. Cause: `typsphinx/translator.py`, `_paragraph_parts` wraps a lone image in a synthetic paragraph, and `_add_field_parts` takes that paragraph as the first paragraph of the line. The place does tell the cases apart: with anything behind it, an image from a role is inside a paragraph node of its own, and an image from the directive is a direct child (checked with `pseudoxml`). The gate does not see it: the cases `first-param-image`, `first-param-two-images` and `first-returns-image` have no entry for the image position in their flow, and the Log names only a description that holds nothing but an image or raw Typst.
  fix: in `_add_field_parts` (or by a mark set in `_paragraph_parts`) close the line in front of a paragraph made from a directive image when the description holds more parts, so that it is written by `_add_part` like the later images; an image inside its own paragraph node stays in the line. Add to the gate a check of the image position (below the line of the label, at its left edge) for `:param:` and `:returns:` with an `image`, a linked `image` and two `image` directives in front of a paragraph and of a list. A `:returns:` with only an image has the same tree shape as one with only an image role; it can stay as it is, if the Log says so
- E2 (`field-*`: next label on its own line) and E3 (`hidden-parts*`, `gap-*`) pass in tests/test_field_blocks_literals_render_gate.py, and blocks after text pass for each field and block.
- **Surface**: typstpdf PDF output
- **Check**: `sphinx-build -b typstpdf` for walkthrough 1 and 2, and for descriptions that begin with each kind of block; pages rendered to PNG
- **Observed**: exit 0; after text everything is below the label and `Returns:` begins its own line; an image at the start is on the line of the label

### SC2 — Several paragraphs in such a description are printed as separate paragraphs, with and without markup and also behind a list. The name of the parameter and the first paragraph stand on the line of the field label, as with one paragraph today; the other paragraphs and blocks stand below, at the left edge of the field.: pass
- ✅ Paragraphs are separate, the name and first paragraph are beside the label, the rest is below at its left edge. E4: `paragraphs-ends-*` in tests/test_field_blocks_literals_render_gate.py, passed in the recorded Verify. An image directive in front of the first paragraph is judged under SC1, E1.
- **Surface**: typstpdf PDF output
- **Check**: `sphinx-build -b typstpdf` for walkthrough 3: one `:param:` with three paragraphs, bold at the end of the second; also with a non-breaking space and a substitution at the end of the first
- **Observed**: three separate paragraphs at one left edge; bold kept; `Returns:` on its own line

### SC3 — A paragraph of another extension that holds blocks is correct in the PDF outside of fields as well.: pass
- ✅ Text, list, text, images, diagram and formula in filled paragraphs are complete and in order. E5: `icon-*` in tests/test_field_blocks_literals_render_gate.py, passed in the recorded Verify.
- **Surface**: typstpdf PDF output
- **Check**: `sphinx-build -b typstpdf` with an extension that fills paragraphs, with images between text, alone and between lists, and with icons of four kinds
- **Observed**: 6 of 6 images drawn, icons stay in the line, each list and later text begins below

### SC4 — A line end in the source of an inline literal is printed as one space. This covers literals in every place of a line of text, `:samp:` and `:file:` without a variable part, `:code:`, `:kbd:`, `:program:`, `:command:`, `:mimetype:`, a wrapped type in a field, and the caption of a code block. A `parsed-literal` and code blocks keep their line ends, and several spaces in a literal stay.: pass
- ✅ Each named literal prints a space. E6: `carriage-returns`, `nested-text-carriage`, `nested-text-spaces` in tests/test_field_blocks_literals_render_gate.py, passed in the recorded Verify.
- **Surface**: typstpdf PDF output
- **Check**: `sphinx-build -b typstpdf` for walkthrough 4: literal, `:program:`, `:file:`, `:samp:`, `:mimetype:`, `:kbd:`, `:code:` and a code caption over a line end, next to a `parsed-literal`
- **Observed**: all on one line with one space; only the `parsed-literal` keeps two lines

### SC5 — A literal of another extension that holds a literal, a link with a literal, an image or raw Typst with code is correct in the PDF. The inner code has the size of the outer one, and a template that draws a box around inline code draws one box.: pass
- ✅ One size and one box per literal, nothing lost. E7: `nested-*-same`, `nested-*-only_link`, `nested-*-deep`, `note-in-literal` in tests/test_field_blocks_literals_render_gate.py, passed in the recorded Verify.
- **Surface**: typstpdf PDF output
- **Check**: `sphinx-build -b typstpdf` for walkthrough 5 with ten nested literals in text, a heading, a list item and a `parsed-literal`, with the default template and five others (boxes, fixed size, relative size, box function, other font)
- **Observed**: inner and outer code have the same font size with each template; 25 boxes for 25 literals; images and links present

### SC6 — Criteria 1, 2 and 4 hold in each of these places: paragraph level, list item, admonition with and without a title, block quote, definition list, field list, option list, method in a class, figure legend, table cell, header cell of a table longer than a page, and footnote body.: pass
- ✅ `place-*` cases of tests/test_field_blocks_literals_render_gate.py cover each named place with exact counts, passed in the recorded Verify. E8: `page-end-*`, and an own sweep of 30 positions, each note once.
- **Surface**: typstpdf PDF output
- **Check**: `sphinx-build -b typstpdf` for walkthrough 6: list item, titled admonition, figure legend, footnote body, header of a table over five pages
- **Observed**: list, code, table, image and second paragraph drawn in each place and on each of the five header pages; each note printed once

### SC7 — These are written to the `.typ` file byte for byte as at commit 700a17509ee623ea964ef03699f7ba7c86a25071: fields with one paragraph of text, descriptions of two or more parameters, literals without a line end, and `:samp:` and `:file:` literals. The one exception is an `image` directive or raw Typst block after text in the description of one of several parameters, which moves to its own line. In the repository's documentation and examples only line ends in literals change, to spaces.: pass
- ✅ Byte comparison against commit 700a17509ee623ea964ef03699f7ba7c86a25071: own API pages with 18 texts in 9 single fields and in two-parameter forms, 57 `.typ` files, no difference; the Log has the comparison of 1003 files. `test_emitted_code` pins the exception.
- **Surface**: typstpdf PDF output
- **Check**: `sphinx-build -b typst` for walkthrough 7 with a `git archive` of the old commit and with the new code, then `diff -r`
- **Observed**: `examples` identical; in `docs/source` only `api/index.typ` differs, by line ends to spaces in literals and by the text of the changed docstrings that autodoc prints

### SC8 — `CHANGELOG.md` has one entry for criteria 1 to 3 and one for criterion 4 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals.: pass
- ✅ `CHANGELOG.md` has the entry for #249, which names joined paragraphs, page breaks and paragraphs of extensions, and the entry for #250, both in the words of a user. The sentence that everything else stands below the line becomes true for an image at the start with the fix of SC1.

## Summary for orchestrator

- blocked findings: one, T001/AC9 and SC1 (edge E1): an `image` directive that begins a description is printed on the line of the label; files `typsphinx/translator.py` and `tests/test_field_blocks_literals_render_gate.py`
- repeat offenders: none
- warnings worth a human eye: `tabularcolumns` or a footnote definition in front of the first paragraph moves that paragraph below the label
