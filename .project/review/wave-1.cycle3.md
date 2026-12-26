# Review — wave 1, cycle 3

Reviewed HEAD: 1731566b0483798aa2df47d82fb8348b863e779b
Review scope: final

Wave verdict: pass
Cycle: 3
Depth: full
Tasks reviewed: 1

Inspection mode: reconstructed product. T001: landing 2f9c06756ed2fd89e462074e0faea3fbecef27e7 on base e629daf220f13bbf313cb5c085d9374f5ce4d8c4.
Repairs: T002, landing c73f78bfadc44df0069e923f04dc8c36443ac7a8 on base b9e7e0b57062352f8becec78902c59b0e0e925cf; T003, landing e84e3d8ea88a24ff9fb96e0fd923178180207913, whose parent is its recorded base de0d4561ab135b6169e44dff67d81382e16704db. The runtime receipt has `status: ok` and links T003 to T001/AC4 and SC4. Product files at the reviewed HEAD equal the T003 landing; its base equals the T002 landing in all product files. Recorded orchestrator Verify of T003 (task Log, `.project/build/verify-ledger.jsonl`): exit 0, 1341 passed, black, ruff and mypy clean.

## T001 — Render the markup in parsed-literal blocks and code captions: pass

- ✅ T001/AC1 — recorded Verify of T003 passed with all kinds, with and without a language, MyST included. Own pages agree, see SC1.
- ✅ T001/AC2 — recorded Verify of T003. The repair leaves the emitted code of captions unchanged: an own document with 12 captions and paragraphs with note, explanation, math, raw Typst and image is byte-identical before and after it. Own page with a list, see SC2.
- ✅ T001/AC3 — `PLACES` x three holders in the recorded Verify of T003. Own page, see SC3.
- ✅ T001/AC4 — repaired by T003: `typsphinx-beside` colours only what is not code (typsphinx/translator.py, `_beside_code`), and the gate compares colours for `abbreviation`, `strong-footnote`, `link-footnote`, `strong-raw` and `footnote-strong` too. The T003 Log records the comparison, and that 11 of these tests fail against the code before. Own comparison: no difference in 1120 blocks, see SC4.
- ✅ T001/AC5 — reproduced at the reviewed HEAD, see SC5.
- ✅ T001/AC6 — unchanged code; `test_only_downloads_go_without_a_warning` in the recorded Verify of T003; own `-W` build, see SC6.
- ✅ T001/AC7 — `CHANGELOG.md` read again; unchanged since cycle 2, and its sentence on syntax colours is now true.
- ✅ T001/AC8 — case `neighbours` and `test_neighbours_have_no_space_between_them` in the recorded Verify of T003.
- ✅ T001/AC9 — `only-an-image` and `test_left_out_content_leaves_an_empty_block` in the recorded Verify of T003.
- ✅ T001/AC10 — `special-characters` and `test_private_use_characters_are_kept` in the recorded Verify of T003.
- ✅ T001/AC11 — holders with the bundled template in the recorded Verify of T003; own page.
- ✅ T001/AC12 — `note-at-page-end-*` in the recorded Verify of T003.
- ✅ T001/AC13 — `test_emitted_code_of_markup_over_lines` in the recorded Verify of T003; own page viewed.
- ✅ T001/AC14 — `test_tall_image_covers_no_other_line` in the recorded Verify of T003; own page viewed.
- ✅ T001/AC15 — the T002 Log records 312 of 384 failures against 2ede8b1b; the repair only adds cases.
- ✅ T001/AC16 — the T003 Log records +9 % without a language and +9 % with python for the document with markup; blocks without markup are the same files, see SC5.
- ✅ T001/AC17 — black, ruff and mypy ran in the `&&` chain of the recorded Verify of T003, exit 0.
- ✅ T001/IF1 — the interface contract is `None`; nothing is exchanged with other tasks.

Warnings (non-blocking):
- Indented markdown code behind a line that holds only an image or a note is black instead of grey. Within the contract: the image line is not empty, so SC4 has no "same text without markup" for it, and at 2ede8b1b, where the line held `img` or `1`, the code was black too.
- A note alone in a yaml line has a green mark. Within the contract: the mark is not code, no code character differs, and at 2ede8b1b the `1` was coloured too (purple). The mark, its number and its note are right, as SC1 asks.
- An image or a note alone on the last line gives that line a number, and one on the first line counts as line 1. Within the contract: SC1 asks that it is drawn, so the line exists; it was numbered at 2ede8b1b as well.
- A `set` rule in a raw Typst role has no effect on the text behind it in a block; in a paragraph it changes the rest of the paragraph. Before T003 it reached only markup directly behind it, never the rest of the line. The constraint says that raw Typst "is executed as it is in a paragraph": the code runs and what it prints is there, which satisfies a reasonable reading, and SC4 asks that the code keeps its look. A sentence in the documentation could name it; not required.
- Carried from cycle 2: the three limits in the T002 Log need Typst code of the user and violate no criterion.

Contract violations (blocking):
- none; T003 changes only declared files and its task file

## Intent coverage

### SC1 — In a `parsed-literal`, each of these is correct in the PDF: an image through a substitution (plain, with a link, with a size, larger than the line), a footnote reference (also cited twice), a citation reference, `:abbr:`, strong, emphasis, literal, subscript, superscript, an external link, `:ref:`, `:doc:`, `:term:`, `:download:`, an inline target with and without a reference to it, math, a raw Typst role and a text substitution. In MyST, so is an image, a span and a literal with an id that is referenced.: pass
- ✅ All kinds with and without a language in the recorded Verify of T003 (exit 0, 1341 passed). Held-out E1 (`neighbours`), E2 (`only-an-image`, `test_left_out_content_leaves_an_empty_block`) and E3 (`special-characters`, `test_private_use_characters_are_kept`) passed in that run. The four changed visitors (note, math, raw Typst, explanation) were checked on own documents.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -b typstpdf` on own projects at the reviewed HEAD: 1120 blocks in 13 languages and without one with random markup of 20 kinds, and with `-W` a page whose blocks hold image, note, citation, `:abbr:`, bold, link, math, raw Typst and a referenced target; images, notes and links read with `pypdf`
- **Observed**: exit 0; all text in order; all 545 images drawn; each note printed once, with equal numbers at repeated marks; each explanation, formula and raw text stands once behind its code; all 21 target references lead to the page of their target.

### SC2 — The markup of criterion 1 is correct in the PDF in the captions of `code-block` and `literalinclude`, also with a user template that prints a list of code blocks. The list shows the caption with its markup, and the note is printed once, not in the list.: pass
- ✅ `HOLDERS` with and without the list template in the recorded Verify of T003. Held-out E4 (holders with the bundled template) passed in that run. The emitted code of captions is unchanged by the repair.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -W -b typstpdf` on an own page with captions of `code-block` and `literalinclude` that hold bold or italic, image, note, `:abbr:`, target, citation, math and raw Typst, with the bundled template and with a user template that prints a list of code blocks
- **Observed**: exit 0 both times; list and captions show the same markup with the image; each of the 21 notes stands once, at its block and not in the list; the target links lead to the captions.

### SC3 — Criteria 1 and 2 hold in each of these places: paragraph level, list item, admonition with and without a title, topic, block quote, definition list, field list, option list, function description, figure legend, table cell, header cell of a table longer than a page, and footnote body.: pass
- ✅ `PLACES` x `parsed-literal` with and without a language and `code-block` in the recorded Verify of T003. Held-out E5 (`note-at-page-end-*`) passed in that run.
- **Surface**: typstpdf PDF output
- **Check**: the same own page: a python block and a caption at paragraph level, in a list item, a titled admonition, a note, a figure legend, a definition, a field, a function description, a footnote body and the header cell of a table over five pages; pages viewed as PNG
- **Observed**: every construct is drawn; the header block and its caption show image, explanation and the same note numbers on all five pages, their notes are printed once; the block in the footnote has its own note, printed once.

### SC4 — A `parsed-literal` with markup looks like a code block of today: background, stripes, border, line numbers, highlighted lines, language badge, syntax colours and the indentation of wrapped lines are the same as for the same text without markup. Markup over several lines keeps the line breaks and the indentation of the source.: pass
- ✅ The cycle 2 failure is repaired: its four lines (code in `:abbr:`, bold text followed by a note) have 0 of 52 characters in another colour, and 8 with the code before the repair. Held-out E6 (`markup-over-lines`) and E7 (`test_tall_image_covers_no_other_line`) passed in the recorded Verify of T003.
- **Surface**: typstpdf PDF output
- **Check**: (a) colour of each code character in the PDF, own random documents: 1120 blocks in 13 languages and without one, next to the same block without markup, with `:abbr:`, notes, math, raw Typst and images inside and behind bold, link, literal, target, `:ref:`, `:term:` and `:download:`, a part of them with line numbers and a highlighted line; the same documents with the code of de0d4561; (b) images and notes in front of indented code, on empty first, inner and last lines, in a multi-line string and in wrapped lines, compared with the unmarked text and with 2ede8b1b; (c) a python block with offset numbers, a highlighted line, bold text over two lines, `:abbr:`, a wrapped line and a tall image; (b) and (c) viewed as PNG
- **Observed**: (a) 0 of 1120 blocks differ in text or colour, while the code before the repair differs in 37 of 160; the additions have the colour of the code next to them; (b) yaml dashes keep their colour behind an image or a note, wrapped lines are indented as without it, stripes, numbers and badge are right; what differs is in the warnings and has no unmarked counterpart; (c) background, stripes, border, numbers, highlighted line, badge, colours, wrapping and indentation are those of the unmarked block, both lines are bold, and the tall image covers no line.

### SC5 — Code blocks without markup inside and captions of plain text are written to the `.typ` file byte for byte as at commit 2ede8b1ba75561c991a9ab34475ba8d4a161055d. The repository's documentation, `examples/basic` and `examples/advanced` keep their extracted PDF text.: pass
- ✅ Reproduced at the reviewed HEAD against `git archive` of 2ede8b1ba75561c991a9ab34475ba8d4a161055d: of 763 `.typ` files of the fixture projects only `citation_caption_dangling_label_gate/index.typ` differs, a caption with a citation, which is not plain text; exit codes and warning counts are equal. The `.typ` files of both examples are identical, and those of the documentation are identical from the same document tree.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -b typstpdf` for `docs/source`, `examples/basic`, `examples/advanced` and `-b typst` for the fixture projects with both code versions, `diff -rq`, pypdf text
- **Observed**: exit 0; extracted text of 163, 4 and 9 pages equal. The API page is generated from the docstrings of the imported package, so the documentation was built with both versions from one document tree; with a tree of its own the old version prints its old docstrings there and nothing else differs.

### SC6 — `:download:` prints no "empty URL" warning anywhere in a document; its text is in the PDF as before. Other references without a URL still print the warning.: pass
- ✅ `test_only_downloads_go_without_a_warning` in the recorded Verify of T003; the repair does not touch `visit_reference`.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -W -b typstpdf` on an own page with `:download:` in a paragraph and in a `parsed-literal`
- **Observed**: exit 0, no warning, both texts in the PDF.

### SC7 — `CHANGELOG.md` has an entry for criteria 1 to 4 and one for criterion 6 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals. The sentence that excepts `parsed-literal` blocks and code captions is gone, and the "One limit remains" sentence names captioned code blocks too.: pass
- ✅ `CHANGELOG.md` read: both entries, the removed exception and the "One limit remains" sentence with code blocks are there. The statements on explanations, notes, formulas, raw Typst, syntax colours and unchanged blocks without markup agree with what was seen above.

## Fixed since last cycle

- SC4 and T001/AC4, cycle 2 cases — confirmed fixed: code inside `:abbr:` and inside markup directly followed by a note keeps its colours, also with math or raw Typst instead of the note, a note in front, and two pieces of markup around a note.
- SC4 and T001/AC4, cycle 1 cases — still fixed in the same comparison.
- Cycle 2 warning on code behind an image at the start of a line — remedied for lines that hold code.
- Regressions — none found: notes, math, raw Typst and explanations are printed once in the right place in blocks, repeated headers and notes; the code emitted for paragraphs and captions is unchanged (763 fixture files and an own document, byte-identical before and after the repair).

## Summary for orchestrator

- blocked findings: none
- repeat offenders: SC4 / T001/AC4 failed in cycles 1 and 2 and passes now
- warnings worth a human eye: a `set` rule in a raw Typst role stays without effect on the code behind it in a block
