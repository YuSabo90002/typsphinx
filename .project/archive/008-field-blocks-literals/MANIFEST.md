# Archive — 008-field-blocks-literals

Milestone: field-blocks-literals
Shipped: 2026-12-27
Final verdict: all criteria met; project verify passed
Waves: 3  Tasks: 3 done / 3 total  Review cycles used: 3
Carried forward: none

## Success criteria at ship

| Criterion | Verdict | Evidence |
|-----------|---------|----------|
| When a function has a single `:param:` (with and without a type), `:keyword:`, `:ivar:`, `:returns:`, `:rtype:` or `:raises:`, its description is correct in the PDF with each of these after the text: bullet, enumerated, definition, option and field list, literal block, `code-block` with and without a caption, doctest, math, image, figure, table, admonition with and without a title, version directive, block quote, line block, rubric, raw Typst block, glossary and nested function description. This holds in reST, in MyST, in the C++, C and JavaScript domains where Sphinx builds the field the same way, and for autodoc docstrings with `sphinx.ext.napoleon`. | met | typsphinx/translator.py `_paragraph_parts`, `_add_field_parts`; .project/review/wave-1.cycle1.md; .project/build/verify-ledger.jsonl (commit 7507866d) |
| Several paragraphs in such a description are printed as separate paragraphs, with and without markup and also behind a list. The name of the parameter and the first paragraph stand on the line of the field label, as with one paragraph today; the other paragraphs and blocks stand below, at the left edge of the field. | met | typsphinx/translator.py `_add_field_parts`; .project/build/verify-ledger.jsonl (commit 7507866d) |
| A paragraph of another extension that holds blocks is correct in the PDF outside of fields as well. | met | typsphinx/translator.py `_add_part`, `_enter_link_body`; .project/review/wave-1.cycle2.md; .project/build/verify-ledger.jsonl (commit 7507866d) |
| A line end in the source of an inline literal is printed as one space. This covers literals in every place of a line of text, `:samp:` and `:file:` without a variable part, `:code:`, `:kbd:`, `:program:`, `:command:`, `:mimetype:`, a wrapped type in a field, and the caption of a code block. A `parsed-literal` and code blocks keep their line ends, and several spaces in a literal stay. | met | typsphinx/translator.py `visit_literal`; .project/build/verify-ledger.jsonl (commit 7507866d) |
| A literal of another extension that holds a literal, a link with a literal, an image or raw Typst with code is correct in the PDF. The inner code has the size of the outer one, and a template that draws a box around inline code draws one box. | met | typsphinx/translator.py `_add_literal_with_markup`, `_with_code_as_text`; .project/build/verify-ledger.jsonl (commit 7507866d) |
| Criteria 1, 2 and 4 hold in each of these places: paragraph level, list item, admonition with and without a title, block quote, definition list, field list, option list, method in a class, figure legend, table cell, header cell of a table longer than a page, and footnote body. | met | typsphinx/translator.py `visit_paragraph`; .project/build/verify-ledger.jsonl (commit 7507866d) |
| These are written to the `.typ` file byte for byte as at commit 700a17509ee623ea964ef03699f7ba7c86a25071: fields with one paragraph of text, descriptions of two or more parameters, literals without a line end, and `:samp:` and `:file:` literals. The one exception is an `image` directive or raw Typst block after text in the description of one of several parameters, which moves to its own line. In the repository's documentation and examples only line ends in literals change, to spaces. | met | .project/review/wave-1.cycle3.md SC7; tests/test_field_blocks_literals_render_gate.py `test_emitted_code |
| `CHANGELOG.md` has one entry for criteria 1 to 3 and one for criterion 4 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals. | met | CHANGELOG.md:106-122 |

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
- tasks/T001-field-blocks-literals.md
- tasks/T002-fix-wave-1-cycle-1.md
- tasks/T003-fix-wave-1-cycle-2.md

## Notes

- none
