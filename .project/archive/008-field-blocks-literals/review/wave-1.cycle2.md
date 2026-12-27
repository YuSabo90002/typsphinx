# Review — wave 1, cycle 2

Reviewed HEAD: eb487934aa987e8722b4b42a1545dc5e76300df9

Wave verdict: blocked
Cycle: 2
Depth: full
Tasks reviewed: 1

Provenance: T001 landing c8cf728267f3fe4e6ecd92418f999906c8a2d65a (parent is the recorded base); repair T002 landing 578b75e6 (parent 75725374, its recorded base), receipt `/tmp/m008-T002-repair.json`. The blobs of `typsphinx/translator.py` and `tests/test_field_blocks_literals_render_gate.py` at the reviewed HEAD equal those of the repair landing.

## T001 — Print blocks in single fields, wrapped inline literals and nested literals: pass

- ✅ T001/AC1 — recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed); own documents for seven fields, C++, C, JavaScript, MyST and Google and NumPy docstrings built with exit 0, all text and images in order.
- ✅ T001/AC2 — `assert_flow` now also demands that an entry stands on one line; own measurement: name and first paragraph on the line of the label, the rest at the same left edge (x = 126).
- ✅ T001/AC3 — the `filled-*` cases prove text, list and text again; recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed). The product still breaks another form of such a paragraph, see SC3.
- ✅ T001/AC4 — `.project/review/wave-1.cycle1.md`; the repair does not touch literals; recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed).
- ✅ T001/AC5 — `.project/review/wave-1.cycle1.md`; the repair does not touch literals; recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed).
- ✅ T001/AC6 — `place-*` cases, now with the position of the image; recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed).
- ✅ T001/AC7 — the Logs of T001 and T002 name the six fixture and documentation files; own comparison under SC7 agrees; `test_emitted_code` pins the exception.
- ✅ T001/AC8 — `CHANGELOG.md` is unchanged since `.project/review/wave-1.cycle1.md` and has both entries.
- ✅ T001/AC9 — `first-*` and `start-*` cases check the image position for `:param:`, `:returns:` and `:raises:`. On the cycle 1 translator the new gate gives 88 failed, 1483 passed (own run), among them each `start-*` case with an image directive.
- ✅ T001/AC10 — `field-*` cases; recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed); own pages show the next label at the left edge on its own line.
- ✅ T001/AC11 — `hidden-parts*` and `gap-*` cases; recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed); own document under SC1.
- ✅ T001/AC12 — `paragraphs-ends-*`; recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed).
- ✅ T001/AC13 — `icon-*`; recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed).
- ✅ T001/AC14 — `carriage-returns`, `nested-*-carriage`, `nested-*-spaces`; recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed).
- ✅ T001/AC15 — `nested-*-same`, `only_link`, `deep`, `note-in-literal`; recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed).
- ✅ T001/AC16 — `page-end-*`; recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed); own sweep of 30 positions with 90 notes, each printed once.
- ✅ T001/AC17 — `.project/review/wave-1.cycle1.md`: 1287 cases failed on the base.
- ✅ T001/AC18 — black, ruff and mypy are part of the recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed).

Warnings (non-blocking):
- The gate has no linked node that holds a block (its `reference` helper is used for literals only), so it does not see the failure under SC3.
- A `:returns:` with only `image` directives keeps the image beside the label. Checked with `pseudoxml`: its tree equals that of a substitution image. Cycle 1 accepted this limit if logged, and the Log says so.
- A first paragraph with a substituted diagram and more paragraphs behind it, or one behind a hidden `toctree` or a comment-only container, stands below the label. Nothing is lost or joined, and INTENT.md names none of these forms.
- By reading, the new gate code has no path, locale or encoding assumption that fails on Windows; it took 49 s here.

Contract violations (blocking):
- none; both landings change only declared files and their own task file

## Intent coverage

### SC1 — When a function has a single `:param:` (with and without a type), `:keyword:`, `:ivar:`, `:returns:`, `:rtype:` or `:raises:`, its description is correct in the PDF with each of these after the text: bullet, enumerated, definition, option and field list, literal block, `code-block` with and without a caption, doctest, math, image, figure, table, admonition with and without a title, version directive, block quote, line block, rubric, raw Typst block, glossary and nested function description. This holds in reST, in MyST, in the C++, C and JavaScript domains where Sphinx builds the field the same way, and for autodoc docstrings with `sphinx.ext.napoleon`.: pass
- ✅ E1 is fixed. Own document, seven fields (`:param:` typed and untyped, `:keyword:`, `:ivar:`, `:returns:`, `:rtype:`, `:raises:`) x plain, linked, sized, aligned and two images x a paragraph, a list and a code block: every image stands below the label at its left edge. Images from substitutions, first in the paragraph or alone in it, stay on the line of the label. `first-*` and `start-*` in `tests/test_field_blocks_literals_render_gate.py`.
- ✅ E2: `field-*` in `tests/test_field_blocks_literals_render_gate.py`, passed in the recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed).
- ✅ E3: `hidden-parts*` in `tests/test_field_blocks_literals_render_gate.py`, passed in the same record. Own document: `tabularcolumns`, `highlight`, a footnote definition, a comment, a target, an index entry, `only`, raw HTML and `currentmodule` in front of the first paragraph print nothing there and the paragraph is beside the label; cited notes appear once and the links resolve.
- ✅ The dash is recognized with `smartquotes` off, with `smartquotes_action` `qd`, `qi` and `e`, and with `language` `ja` and `de`; descriptions that hold ` -- ` or a dash themselves, and types with links or a dash, stay correct.

### SC2 — Several paragraphs in such a description are printed as separate paragraphs, with and without markup and also behind a list. The name of the parameter and the first paragraph stand on the line of the field label, as with one paragraph today; the other paragraphs and blocks stand below, at the left edge of the field.: pass
- ✅ Own pages in reST, MyST and napoleon: separate paragraphs, name and first paragraph beside the label, the rest below at x = 126. E4: `paragraphs-ends-*` in `tests/test_field_blocks_literals_render_gate.py`, passed in the recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed).

### SC3 — A paragraph of another extension that holds blocks is correct in the PDF outside of fields as well.: fail
- ❌ A paragraph of another extension that holds blocks is correct in the PDF outside of fields as well. — found: a paragraph with a link that holds a block aborts the build with `RecursionError: maximum recursion depth exceeded`; no `.typ` file and no PDF is written. This is a regression of the repair. Probes: an extension paragraph of text, a `reference` with a literal block, a container, a figure or a list, and text again (four documents); and plain reST with `see |dia|_ now`, where `|dia|` is a `graphviz` diagram and `dia` a link target, at paragraph level, alone, and in a `:param:`. All eight builds exit 2 now. All eight exit 0 with the code of cycle 1 (32c94313), with all text in order; the four reST documents and two of the four extension documents also build at 700a17509ee623ea964ef03699f7ba7c86a25071. Cause: `typsphinx/translator.py:2045`, `_add_part` wraps every `nodes.reference` in a new paragraph. `_paragraph_parts` also returns a reference that is itself a block (`_is_block` is true for a node that holds one), so `visit_paragraph` splits the new paragraph into the same reference and `_add_part` wraps it again without end.
  fix: in `_add_part`, wrap an image or a reference only if it is not a block itself, for example `isinstance(part, (nodes.image, nodes.reference)) and not self._is_block(part)`. Tried in a temporary copy: all eight documents build, and their `.typ` files equal those of cycle 1. Add to `tests/test_field_blocks_literals_render_gate.py` a linked diagram (`|dia|_`) at paragraph level and in a single `:param:` with a second paragraph, and an extension paragraph with a link that holds a block, each with its text and link target
- E5: `icon-*` in `tests/test_field_blocks_literals_render_gate.py` pass in the recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed).

### SC4 — A line end in the source of an inline literal is printed as one space. This covers literals in every place of a line of text, `:samp:` and `:file:` without a variable part, `:code:`, `:kbd:`, `:program:`, `:command:`, `:mimetype:`, a wrapped type in a field, and the caption of a code block. A `parsed-literal` and code blocks keep their line ends, and several spaces in a literal stay.: pass
- ✅ `.project/review/wave-1.cycle1.md`, evidence unchanged: the repair does not touch the code for literals, and the `.typ` files of the repository's documentation equal those of cycle 1. E6: `carriage-returns`, `nested-text-carriage`, `nested-text-spaces` in `tests/test_field_blocks_literals_render_gate.py`, passed in the recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed).

### SC5 — A literal of another extension that holds a literal, a link with a literal, an image or raw Typst with code is correct in the PDF. The inner code has the size of the outer one, and a template that draws a box around inline code draws one box.: pass
- ✅ `.project/review/wave-1.cycle1.md`, evidence unchanged: the repair does not touch the code for literals. E7: `nested-*-same`, `nested-*-only_link`, `nested-*-deep`, `note-in-literal` in `tests/test_field_blocks_literals_render_gate.py`, passed in the recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed).

### SC6 — Criteria 1, 2 and 4 hold in each of these places: paragraph level, list item, admonition with and without a title, block quote, definition list, field list, option list, method in a class, figure legend, table cell, header cell of a table longer than a page, and footnote body.: pass
- ✅ `place-*` in `tests/test_field_blocks_literals_render_gate.py` cover each named place, now with the image position, passed in the recorded isolated Verify of the last repair (T002 Log and `.project/build/verify-ledger.jsonl`, commit 578b75e6, 3357 passed). E8: `page-end-*`, and an own sweep of 30 positions: a single `:param:` with an image, a note, a list and a nested function with its own fields; each of the 90 notes, all texts and all 60 images appear exactly once.

### SC7 — These are written to the `.typ` file byte for byte as at commit 700a17509ee623ea964ef03699f7ba7c86a25071: fields with one paragraph of text, descriptions of two or more parameters, literals without a line end, and `:samp:` and `:file:` literals. The one exception is an `image` directive or raw Typst block after text in the description of one of several parameters, which moves to its own line. In the repository's documentation and examples only line ends in literals change, to spaces.: pass
- ✅ Own comparison against 700a17509ee623ea964ef03699f7ba7c86a25071: 198 functions (18 texts in nine single fields and in two-parameter forms), `examples/basic` and `examples/advanced` give identical files; in `docs/source` only `api/index.typ` differs. Against cycle 1 no file differs at all, so its line-by-line check of that file still holds.

### SC8 — `CHANGELOG.md` has one entry for criteria 1 to 3 and one for criterion 4 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals.: pass
- ✅ `CHANGELOG.md` has the entries for #249 and #250; `.project/review/wave-1.cycle1.md`, file unchanged. The sentence that everything else stands below the line is now also true for an image at the start.

## Fixed since last cycle

- E1: a test proves a `:param:` and a `:returns:` that begin with a block. — confirmed fixed: own measurement under SC1, and the new gate fails on the old code
- SC1 (edge E1, an `image` directive at the start of a description) — confirmed fixed: 105 combinations measured in the PDF
- SC3 — regressed: passed in cycle 1, now fails for a link that holds a block, because `_add_part` wraps it without end

## Summary for orchestrator

- blocked findings: one, SC3: a paragraph with a link that holds a block, such as a linked `graphviz` diagram, aborts the build with a RecursionError; files `typsphinx/translator.py` and `tests/test_field_blocks_literals_render_gate.py`
- repeat offenders: none; the cycle 1 finding is fixed and this one was introduced by its repair
- warnings worth a human eye: the regression also reaches plain reST outside of fields that version 700a17509ee623ea964ef03699f7ba7c86a25071 built
