# Review — wave 1, cycle 3

Reviewed HEAD: 93afa51974bd8c0192d4350eb44649ee01c8d44f

Wave verdict: pass
Cycle: 3
Depth: full
Tasks reviewed: 1

Provenance: this is a full review of the product at the reviewed HEAD, without a repair receipt. `/tmp/m008-T003-repair.json` holds an error, not a receipt: `repair base contains unlinked changes to original product`; the same command gave the same error in this review. The unlinked change is T002, which repaired another criterion (SC1) in the same files. The identity was checked directly instead: `git log 017336b9..93afa519` over `typsphinx`, `tests` and `CHANGELOG.md` has exactly three commits, T001 landing c8cf728267f3fe4e6ecd92418f999906c8a2d65a, T002 landing 578b75e6f534f1ec30f849363b41bada2b8b5c00 and T003 landing e400dbc6d237ee43dd327cafc509f3e94cea3e42. The parent of each is the base in its task file, and after e400dbc6 only the verify ledger changed.

## T001 — Print blocks in single fields, wrapped inline literals and nested literals: pass

- ✅ T001/AC1 — recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed); own documents: a linked diagram, and an extension paragraph with a link that holds a block, in a single `:param:` and `:returns:`, build with all text in order.
- ✅ T001/AC2 — recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed); own page: `x --` beside the label, the rest at one left edge below, `Returns:` on its own line. The `.typ` text of one-paragraph fields equals 700a1750.
- ✅ T001/AC3 — the `filled-*` cases now include a link, a plain inline node and bold text that hold a block; recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed); own grid under SC3.
- ✅ T001/AC4 — `.project/review/wave-1.cycle1.md`; T003 does not touch the code that writes literals; recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed).
- ✅ T001/AC5 — `.project/review/wave-1.cycle1.md`; T003 does not touch the code that writes literals; recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed).
- ✅ T001/AC6 — `place-*` cases; recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed).
- ✅ T001/AC7 — own comparison under SC7: 204 projects, the same six files differ as the T001 Log names, each by line ends in literals (`docs/source/api/index` also by the docstrings that autodoc prints).
- ✅ T001/AC8 — `CHANGELOG.md` has both entries unchanged and one more for nested bold and italic text in MyST.
- ✅ T001/AC9 — `first-*` and `start-*` cases; `.project/review/wave-1.cycle2.md`; recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed).
- ✅ T001/AC10 — `field-*` cases; recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed).
- ✅ T001/AC11 — `hidden-parts*` and `gap-*` cases; recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed).
- ✅ T001/AC12 — `paragraphs-ends-*`; recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed).
- ✅ T001/AC13 — `icon-*`; recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed).
- ✅ T001/AC14 — `carriage-returns`, `nested-*-carriage`, `nested-*-spaces`; recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed).
- ✅ T001/AC15 — `nested-*-same`, `only_link`, `deep`, `note-in-literal`; recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed).
- ✅ T001/AC16 — `page-end-*`; recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed).
- ✅ T001/AC17 — `.project/review/wave-1.cycle1.md`: 1287 cases failed on the base.
- ✅ T001/AC18 — black, ruff and mypy are part of the recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed).

Warnings (non-blocking):
- A `reference` node with neither address nor target around text and a block still aborts with `expected semicolon or line break` (14 own documents), as at 700a1750 and in cycle 1. typsphinx already warns that such a node is broken, so it is not a correct link; the Log does not list it. `_add_part` separates the children of a plain `inline` node only.
- An image in an unknown node within emphasis or strong is not drawn, also in a paragraph without any block; the same at 700a1750. The Log names it.
- A link to a target in the same document with nothing printed in it aborts, as at 700a1750. The Log names it; with an address in place of the target it builds.
- A linked diagram in the caption of a table aborts (`unknown variable: typsphinx-room`), and in a line block it is not drawn; both are the same at 700a1750 and are not paragraphs.
- The words `see`, diagram, `now` of a linked diagram in a paragraph are three lines, and `now` begins with the space in front of it. Unlinked diagrams look the same.
- Comments and docstrings near `visit_desc_signature` and `visit_rubric` still say that `visit_strong` shares the `_strong_was_*` slots. Only the signature uses them now, so `_CONTAINER_SLOTS` is still right to list them.
- On the T002 code with only the one condition in `_add_part` changed, the new gate gives 9 failed, 1585 passed (own run, 48 s), the nine that the Log names.
- By reading, the new gate cases have no path, locale or encoding assumption and need no `dot`; CI on Windows for this HEAD is with the orchestrator.

Contract violations (blocking):
- none; each landing changes only declared files and its own task file

## Intent coverage

### SC1 — When a function has a single `:param:` (with and without a type), `:keyword:`, `:ivar:`, `:returns:`, `:rtype:` or `:raises:`, its description is correct in the PDF with each of these after the text: bullet, enumerated, definition, option and field list, literal block, `code-block` with and without a caption, doctest, math, image, figure, table, admonition with and without a title, version directive, block quote, line block, rubric, raw Typst block, glossary and nested function description. This holds in reST, in MyST, in the C++, C and JavaScript domains where Sphinx builds the field the same way, and for autodoc docstrings with `sphinx.ext.napoleon`.: pass
- ✅ E1, E2, E3: `first-*`, `start-*`, `field-*` and `hidden-parts*` in `tests/test_field_blocks_literals_render_gate.py`, passed in the recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed). Not affected by T003: nine generated documents with 15 kinds of text in seven single fields, in functions with two parameters and in general markup are byte for byte as at 700a1750, and the remaining evidence of `.project/review/wave-1.cycle2.md` holds.
- ✅ Fresh for the changed code: a linked `graphviz` diagram and eleven kinds of link content (code, lists, text before and after a block, figure, table, image beside text, note, formula, bold text, rubric) in a single `:param:` and `:returns:`; nested bold and italic text and a list in a MyST `:param:`. All exit 0, text once and in order, next label below.

### SC2 — Several paragraphs in such a description are printed as separate paragraphs, with and without markup and also behind a list. The name of the parameter and the first paragraph stand on the line of the field label, as with one paragraph today; the other paragraphs and blocks stand below, at the left edge of the field.: pass
- ✅ Own rendered page: name beside the label, `Lead text`, diagram, `now` and `last` below at one left edge. E4: `paragraphs-ends-*` in `tests/test_field_blocks_literals_render_gate.py`, passed in the recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed). `**a __b__ c**` in the second paragraph of a single MyST `:param:` builds and keeps its spaces.

### SC3 — A paragraph of another extension that holds blocks is correct in the PDF outside of fields as well.: pass
- ✅ The cycle 2 finding is fixed. Own grid, built with 700a1750, cycle 1 and the reviewed HEAD: links to an address with eleven kinds of content, and to a target (`refid` and `#`) and another document with some of them, x paragraph, list item, `:param:`, `:returns:`, two parameters, table cell, header cell, footnote body, admonition, definition, quote and figure legend, and the linked diagram `|dia|_` in the same twelve places. In all of these the build ends, every word and image is in the PDF exactly once and in order, and the PDF annotations hold the address or the internal link, counted on the pages behind the table of contents. 206 of the 312 documents of the grid have a PDF at the reviewed HEAD and none at 700a1750; 192 have none with cycle 1.
- ✅ 108 further own documents with blocks in emphasis, strong, plain inline nodes and links in each other, a nested function in bold text and in a link, two links in a row, a cited note in a link, hidden nodes beside a block, and linked, sized and named images in an unknown node: all build with complete text, images and links.
- ✅ E5: `icon-*` in `tests/test_field_blocks_literals_render_gate.py`, passed in the recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed).

### SC4 — A line end in the source of an inline literal is printed as one space. This covers literals in every place of a line of text, `:samp:` and `:file:` without a variable part, `:code:`, `:kbd:`, `:program:`, `:command:`, `:mimetype:`, a wrapped type in a field, and the caption of a code block. A `parsed-literal` and code blocks keep their line ends, and several spaces in a literal stay.: pass
- ✅ `.project/review/wave-1.cycle1.md`, evidence unchanged: T003 does not touch the code for literals, and the `.typ` files of the fixtures and the documentation differ from 700a1750 in the same places as before. E6: `carriage-returns`, `nested-text-carriage`, `nested-text-spaces` in `tests/test_field_blocks_literals_render_gate.py`, passed in the recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed).

### SC5 — A literal of another extension that holds a literal, a link with a literal, an image or raw Typst with code is correct in the PDF. The inner code has the size of the outer one, and a template that draws a box around inline code draws one box.: pass
- ✅ `.project/review/wave-1.cycle1.md`, evidence unchanged: T003 does not touch the code for literals. E7: `nested-*-same`, `nested-*-only_link`, `nested-*-deep`, `note-in-literal` in `tests/test_field_blocks_literals_render_gate.py`, passed in the recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed).

### SC6 — Criteria 1, 2 and 4 hold in each of these places: paragraph level, list item, admonition with and without a title, block quote, definition list, field list, option list, method in a class, figure legend, table cell, header cell of a table longer than a page, and footnote body.: pass
- ✅ `place-*` in `tests/test_field_blocks_literals_render_gate.py` cover each named place, passed in the recorded isolated Verify of the last repair (T003 Log and `.project/build/verify-ledger.jsonl`, commit e400dbc6, 3380 passed). The grid under SC3 adds list item, admonition, quote, definition, legend, table cell, header cell and footnote body for the code that T003 changed. E8: `page-end-*` in the same file, and the sweep of `.project/review/wave-1.cycle2.md`; T003 does not touch the code for notes.

### SC7 — These are written to the `.typ` file byte for byte as at commit 700a17509ee623ea964ef03699f7ba7c86a25071: fields with one paragraph of text, descriptions of two or more parameters, literals without a line end, and `:samp:` and `:file:` literals. The one exception is an `image` directive or raw Typst block after text in the description of one of several parameters, which moves to its own line. In the repository's documentation and examples only line ends in literals change, to spaces.: pass
- ✅ Own comparison of all 204 projects under `tests/fixtures`, `tests/roots`, `examples` and `docs/source`, same sources, 700a1750 against the reviewed HEAD: 180 build in both, no exit status differs, 1003 `.typ` files each. Six differ: five fixtures by one or two line ends in literals, and `docs/source/api/index` by line ends in literals and by changed docstrings of `typsphinx/translator.py`. No example differs. Generated one-paragraph fields, two-parameter functions, images in every place, `:samp:` and `:file:` give identical files.

### SC8 — `CHANGELOG.md` has one entry for criteria 1 to 3 and one for criterion 4 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals.: pass
- ✅ `CHANGELOG.md` has the entries for #249 and #250 under `## [Unreleased]`, `### Fixed`. The new third entry is true: `**a __b__ c**` in MyST gives no PDF at 700a1750 and builds now in all 25 MyST documents that were tried (paragraph, list, term, field name, caption, heading, link, footnote, table cell and others).

## Fixed since last cycle

- A paragraph of another extension that holds blocks is correct in the PDF outside of fields as well. — confirmed fixed: the linked diagram and every link with a block of cycle 2 build, see SC3; no regression found
- State handling of the repair, checked by reading and by the documents under SC3 — `visit_emphasis` and `visit_strong` have no early return after the push, and docutils still calls the depart method if a child is skipped, so the stack stays balanced, also around a footnote body. Every path of `visit_reference` that opens a link pushes once, the path without a target neither pushes nor pops. `is_inline` with `in_paragraph` changes no image that was a block before: no `.typ` file of the 204 projects or of the generated documents has a changed image.

## Summary for orchestrator

- blocked findings: none
- repeat offenders: none; SC3 failed once, in cycle 2, and is fixed
- warnings worth a human eye: the repair receipt for T003 was rejected by the runtime because T002 is not linked to the same finding; this review did not use it, and a later gate that wants the receipt will reject it again
