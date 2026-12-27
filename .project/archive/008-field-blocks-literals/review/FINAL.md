# Final Review — typsphinx

Reviewed HEAD: 7507866d59bf29aacf5adee29f1cd459dcab97e6
Overall verdict: pass

## Success criteria

### SC1 — When a function has a single `:param:` (with and without a type), `:keyword:`, `:ivar:`, `:returns:`, `:rtype:` or `:raises:`, its description is correct in the PDF with each of these after the text: bullet, enumerated, definition, option and field list, literal block, `code-block` with and without a caption, doctest, math, image, figure, table, admonition with and without a title, version directive, block quote, line block, rubric, raw Typst block, glossary and nested function description. This holds in reST, in MyST, in the C++, C and JavaScript domains where Sphinx builds the field the same way, and for autodoc docstrings with `sphinx.ext.napoleon`.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf <source> <out>` for walkthrough 1 and 2 with own documents: one function with text, list, code block, table and second paragraph in a lone `:param:` and a list in `:returns:`; a module read by autodoc with `sphinx.ext.napoleon` (Google and NumPy docstring); eight functions with 22 kinds of blocks each behind the text of `:param:` (two forms), `:keyword:`, `:ivar:`, `:returns:`, `:rtype:`, `:raises:` and one in MyST; C and JavaScript functions; `image` directives first in `:param:` and `:returns:`. Pages rendered to PNG and viewed
- **Observed**: All builds exit 0 without a warning; the code of 700a1750 aborts on the walkthrough documents with `expected semicolon or line break`. Success state: all 424 marked words of the block grid are printed exactly once and in source order, each paragraph between two blocks on its own line, all 16 images drawn. The first paragraph is beside the label and the rest below it; `Returns:` and `Raises:` begin their own line. The Google and NumPy pages look the same. Empty state (cycle 1 finding, repeated): an `image` directive first in `:param:` shows `Parameters: z –` and the image below it at the left edge, the same for `:returns:`, for a linked image followed by a second image, and for a list first in `:returns:`. E1: `first-*` and `start-*`, E2: `field-*`, E3: `hidden-parts*` and `gap-*` in `tests/test_field_blocks_literals_render_gate.py`, passed in the recorded project Verify at the reviewed HEAD (5379 passed, 0 failed); own page: a comment leaves no gap and a target inside a description resolves to its page
- **Reference**: typsphinx/translator.py `_paragraph_parts`, `_add_field_parts`; .project/review/wave-1.cycle1.md; .project/build/verify-ledger.jsonl (commit 7507866d)
- **Finding**: none
- **Fix direction**: none

### SC2 — Several paragraphs in such a description are printed as separate paragraphs, with and without markup and also behind a list. The name of the parameter and the first paragraph stand on the line of the field label, as with one paragraph today; the other paragraphs and blocks stand below, at the left edge of the field.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf <source> <out>` for walkthrough 3: a typed `:param:` with three paragraphs, bold words at the end of the second and emphasis at the start of the third; also a paragraph behind a list, code and table, and one with nested bold text in MyST. Page rendered to PNG and viewed
- **Observed**: Exit 0. Three separate paragraphs; `y (int) – Paragraph one stands here.` is beside `Parameters:`, the other two are below at the left edge of the field, bold and emphasis kept; `Return type:` is on its own line and its second paragraph below it. E4: `paragraphs-ends-*` in `tests/test_field_blocks_literals_render_gate.py`, passed in the recorded project Verify at the reviewed HEAD (5379 passed, 0 failed)
- **Reference**: typsphinx/translator.py `_add_field_parts`; .project/build/verify-ledger.jsonl (commit 7507866d)
- **Finding**: none
- **Fix direction**: none

### SC3 — A paragraph of another extension that holds blocks is correct in the PDF outside of fields as well.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf <source> <out>` with a small own extension: a paragraph of text, list and text; one with an image, a list and a figure; one with a link that holds text, a list and a literal block; one with a linked diagram; and `|dia|_` in plain reST, both in a paragraph and in a single `:param:`. Page rendered to PNG and viewed, link annotations read
- **Observed**: Exit 0 without a warning, where 700a1750 aborts. All text is in order, image, figure and the three diagrams are drawn. Cycle 2 finding, repeated: the link that holds a block and the linked diagram build without a RecursionError, and the PDF annotations lead to the addresses given. E5: `icon-*` in `tests/test_field_blocks_literals_render_gate.py`, passed in the recorded project Verify at the reviewed HEAD (5379 passed, 0 failed)
- **Reference**: typsphinx/translator.py `_add_part`, `_enter_link_body`; .project/review/wave-1.cycle2.md; .project/build/verify-ledger.jsonl (commit 7507866d)
- **Finding**: none
- **Fix direction**: none

### SC4 — A line end in the source of an inline literal is printed as one space. This covers literals in every place of a line of text, `:samp:` and `:file:` without a variable part, `:code:`, `:kbd:`, `:program:`, `:command:`, `:mimetype:`, a wrapped type in a field, and the caption of a code block. A `parsed-literal` and code blocks keep their line ends, and several spaces in a literal stay.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf <source> <out>` for walkthrough 4: a plain literal, `:program:`, `:command:`, `:mimetype:`, `:kbd:`, `:samp:`, `:file:`, `:code:`, a wrapped type and a code caption, each over a line end, a literal with three spaces, and a `parsed-literal` and a code block of two lines. Page rendered to PNG and viewed
- **Observed**: Exit 0. Each literal, the type `dict of str` and `Listing 1: A caption that wraps in source` run on with one space; the paragraph breaks only at the right margin. The `parsed-literal` and the code block keep two lines; the three spaces stay. E6: `carriage-returns`, `nested-text-carriage`, `nested-text-spaces` in `tests/test_field_blocks_literals_render_gate.py`, passed in the recorded project Verify at the reviewed HEAD (5379 passed, 0 failed)
- **Reference**: typsphinx/translator.py `visit_literal`; .project/build/verify-ledger.jsonl (commit 7507866d)
- **Finding**: none
- **Fix direction**: none

### SC5 — A literal of another extension that holds a literal, a link with a literal, an image or raw Typst with code is correct in the PDF. The inner code has the size of the outer one, and a template that draws a box around inline code draws one box.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf <source> <out>` for walkthrough 5: an own extension makes literals that hold a literal, a link with a literal, an image, raw Typst with code, only a literal of the same text, and a literal in a literal in a literal; built with the default template and with one that boxes inline code. Pages rendered to PNG and viewed, font sizes and strokes read from the PDF
- **Observed**: Both exit 0 without a warning. All code in the six literals has 8.8 pt in one font, nothing is missing, the link leads to its address and the image is drawn. With the box template there are exactly six boxes for six literals. E7: `nested-*-same`, `nested-*-only_link`, `nested-*-deep`, `note-in-literal` in `tests/test_field_blocks_literals_render_gate.py`, passed in the recorded project Verify at the reviewed HEAD (5379 passed, 0 failed)
- **Reference**: typsphinx/translator.py `_add_literal_with_markup`, `_with_code_as_text`; .project/build/verify-ledger.jsonl (commit 7507866d)
- **Finding**: none
- **Fix direction**: none

### SC6 — Criteria 1, 2 and 4 hold in each of these places: paragraph level, list item, admonition with and without a title, block quote, definition list, field list, option list, method in a class, figure legend, table cell, header cell of a table longer than a page, and footnote body.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf <source> <out>` for walkthrough 6: a function with a wrapped literal, list, code block, table, image, second paragraph with a note, and `:returns:` with a list, in a list item, titled admonition, note, block quote, definition, field list, option list, method, figure legend, footnote body, table cell and the header of a table over three pages; and a sweep of 30 positions near the end of a page with two notes each. Pages rendered to PNG and viewed
- **Observed**: Exit 0 without a warning. In each of the twelve places every text is printed once and the image is drawn; the header is complete on each of its three pages. Each of the 12 notes is printed exactly once, that of the header too. In the sweep all 60 notes and all 90 texts are printed exactly once. A function that is the very first thing in a footnote shows the raw field name `param x`; Sphinx itself does not convert the field there (checked with `pseudoxml`), and with text in front of it the field is correct. E8: `page-end-*` in `tests/test_field_blocks_literals_render_gate.py`, passed in the recorded project Verify at the reviewed HEAD (5379 passed, 0 failed)
- **Reference**: typsphinx/translator.py `visit_paragraph`; .project/build/verify-ledger.jsonl (commit 7507866d)
- **Finding**: none
- **Fix direction**: none

### SC7 — These are written to the `.typ` file byte for byte as at commit 700a17509ee623ea964ef03699f7ba7c86a25071: fields with one paragraph of text, descriptions of two or more parameters, literals without a line end, and `:samp:` and `:file:` literals. The one exception is an `image` directive or raw Typst block after text in the description of one of several parameters, which moves to its own line. In the repository's documentation and examples only line ends in literals change, to spaces.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typst <source> <out>` for walkthrough 7: `docs/source`, `examples/basic` and `examples/advanced` with a `git archive` of 700a17509ee623ea964ef03699f7ba7c86a25071 and with the reviewed HEAD (same `CHANGELOG.md`), then `diff -r`; and an own document through `-b typstpdf` with 12 kinds of one-paragraph text in seven single fields, in functions with two parameters and in plain paragraphs, with both versions
- **Observed**: Both examples are identical. In the documentation only `api/index.typ` differs: four lines by line ends in literals that are now spaces, the rest is the text of the changed docstrings of `typsphinx/translator.py`, which autodoc prints. The own document gives the identical `.typ` file and the PDF builds with exit 0 in both versions, also for `:samp:` and `:file:`. For the 204 fixture, example and documentation projects see the cycle 3 review: six files differ, each only by line ends in literals (and the docstrings named above); the product is unchanged since then. `test_emitted_code` pins the image and raw Typst exception
- **Reference**: .project/review/wave-1.cycle3.md SC7; tests/test_field_blocks_literals_render_gate.py `test_emitted_code`
- **Finding**: none
- **Fix direction**: none

### SC8 — `CHANGELOG.md` has one entry for criteria 1 to 3 and one for criterion 4 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals.

- **Verdict**: met
- **Check**: `git diff 700a17509ee623ea964ef03699f7ba7c86a25071 HEAD -- CHANGELOG.md`
- **Observed**: Under `## [Unreleased]`, `### Fixed` there is one entry for criteria 1 to 3 (#249), which names the joined paragraphs, the changed page breaks and paragraphs of other extensions, and one for criterion 4 (#250). Both are in the words of a user. A third entry covers nested bold and italic text in MyST, which was repaired on the way
- **Reference**: CHANGELOG.md:106-122
- **Finding**: none
- **Fix direction**: none
