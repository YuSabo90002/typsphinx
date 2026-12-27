# Review — wave 1, cycle 1

Reviewed HEAD: adb46e3238cf6dcce6ece5b456311982f1b9eea9
Review scope: final

Wave verdict: blocked
Cycle: 1
Depth: full
Tasks reviewed: 1

Inspection mode: reconstructed product. Landing 2f9c06756ed2fd89e462074e0faea3fbecef27e7 has the parent e629daf220f13bbf313cb5c085d9374f5ce4d8c4, the recorded base; product files at the reviewed HEAD equal the landing commit.

## T001 — Render the markup in parsed-literal blocks and code captions: fail

- ✅ T001/AC1 — `KINDS` x `parsed-literal` and `MYST_KINDS` in `tests/test_literal_markup_render_gate.py` check order, image count, note count, links and warnings per document; task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed. Own probes with nested markup agree (see SC1).
- ✅ T001/AC2 — `HOLDERS` covers `code-block` and `literalinclude` with the bundled and the `lists` template, with `listed`, `listed_images` and the note count; task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed.
- ✅ T001/AC3 — `PLACES` (23 places) x both holders; task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed.
- ❌ SC4: a test proves that line numbers, highlighted lines and the language are emitted with markup as without it; the Log records the comparison of rendered pages for background, stripes, border, badge, syntax colours and wrapped lines, and for markup over several lines. — found: with a language set, the syntax colours are not those of the same text without markup, and the Log's record "Only the markup differs" does not hold. Rendered pages and per-character colours of the PDF: in `**class** Foo(Bar):` (python) `class` is black instead of red and `Bar`, outside of the markup, is black instead of purple; in `**# note** more words` the comment behind the markup is black instead of grey; in `x = **"abc** d" + 1` the rest of the line changes colour; in `<**p** class="a">` (html) the attribute and its value lose their colours; `**"""** doc text` recolours all following lines. `_code_with_markup` (typsphinx/translator.py:3000-3078) hides the marked text from the highlighter behind one character. At 2ede8b1b all these blocks have the full colours. `LOOK` in `tests/test_literal_markup_render_gate.py` avoids the case: its comment says that the words in the targets have no colour.
  fix: keep the real text of the markup in `raw()`, so that the highlighter sees it, and put the markup on the coloured text afterwards. Checked prototype, about 12 lines of Typst: a scoped `codly.line-show_` (or `codly.e.show_(codly.line, ...)`) rule that cuts the highlighted `raw.line` body at the known offsets of the line, wraps those parts in the markup and passes the line to `codly.line` again; it gives today's colours inside and outside of the markup and keeps highlighted lines, badge, stripes and the indentation of wrapped lines, with the exports `deps.typ` already has. Images, notes and math, which have no code text, can stay placeholders. Add a render test that marks coloured tokens (keyword, start of a comment, one of two quotes) and compares the colours with the unmarked block; keep the compile time within the 10 % of the constraints; correct the sentence "only text with markup gets no syntax colors" in `CHANGELOG.md` and the "Limit" note. If the limit is wanted instead, only a correction of SC4 by the user through define can allow it.
- ✅ T001/AC5 — Reproduced against `git archive` of 2ede8b1b: 198 fixture projects plus documentation and both examples, 999 `.typ` files, only `citation_caption_dangling_label_gate/index.typ` differs (caption with a citation); extracted text equal for documentation (163 pages), basic (4) and advanced (9).
- ✅ T001/AC6 — `test_only_downloads_go_without_a_warning`; task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed; own `-W` build with `:download:` in a paragraph, a list item and a `parsed-literal` exits 0.
- ✅ T001/AC7 — `CHANGELOG.md` read: two new entries under Unreleased / Fixed, the exception for `parsed-literal` and captions is gone, the limit sentence names code blocks. See the warning on one sentence.
- ✅ T001/AC8 — cases `neighbours` and `test_neighbours_have_no_space_between_them`; task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed.
- ✅ T001/AC9 — cases `only-an-image` and `only-left-out-content`, `test_left_out_content_leaves_an_empty_block`; task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed.
- ✅ T001/AC10 — case `special-characters` and `test_private_use_characters_are_kept`; task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed. Own probe with the placeholder characters in text, bold, URL and image file name is unchanged.
- ✅ T001/AC11 — holders without the `lists` template; task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed.
- ✅ T001/AC12 — cases `note-at-page-end-*` and `test_note_at_the_end_of_a_page_is_printed_once`; task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed. Own probe: 45 blocks with a note each over five pages, every note exactly once.
- ✅ T001/AC13 — case `markup-over-lines` and `test_emitted_code_of_markup_over_lines`; task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed.
- ✅ T001/AC14 — `test_tall_image_covers_no_other_line`; task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed. Rendered page of an own probe agrees.
- ✅ T001/AC15 — Reproduced: the gate against the base package gives 207 failed, 41 passed; the Log records the same.
- ✅ T001/AC16 — The Log records 5.09 to 5.11 s without markup and 5.04 to 5.35 s (+6 %) with 7200 pieces.
- ✅ T001/AC17 — `black --check .`, `ruff check .` and `mypy typsphinx/` run again: all clean.
- ✅ T001/IF1 — the interface contract is `None`; nothing is exchanged with other tasks.

Warnings (non-blocking):
- `test_block_with_markup_looks_like_one_without` cannot see a change of syntax colours, because its marked words have none (part of the AC4 finding).
- `CHANGELOG.md` says that only text with markup gets no syntax colors; text behind the markup changes too (part of the AC4 finding).
- Only blocks with a language are affected, from `highlight_language` or `.. highlight::`; with Sphinx's default there are no colours. Of 27 marked snippets in seven languages, 5 changed colours outside of the markup and 14 inside.
- Changed assertions in the four existing test files still prove what they did or more; the replaced translator test pins the new output and that the doctree is unchanged.
- `_is_single_content_block`: its removal changes no file of the comparison; a definition that is one block only gets a second pair of braces, which renders the same.
- Windows, by reading: the new gate sets utf-8 for files and output, matches both path separators and needs no `dot`; nothing found. CI is run by the orchestrator.

Contract violations (blocking):
- none; the commit changes only declared files and the task file

## Intent coverage

### SC1 — In a `parsed-literal`, each of these is correct in the PDF: an image through a substitution (plain, with a link, with a size, larger than the line), a footnote reference (also cited twice), a citation reference, `:abbr:`, strong, emphasis, literal, subscript, superscript, an external link, `:ref:`, `:doc:`, `:term:`, `:download:`, an inline target with and without a reference to it, math, a raw Typst role and a text substitution. In MyST, so is an image, a span and a literal with an id that is referenced.: pass
- ✅ All kinds proven by the gate (task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed). Held-out E1 (`neighbours`), E2 (`only-an-image`, `only-left-out-content`) and E3 (`special-characters`, `test_private_use_characters_are_kept`) passed in that run.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -b typstpdf` on own pages: a note that holds a `parsed-literal` with markup and a note, markup over lines, targets in front of named blocks, MyST ids, 13 roles, placeholder characters in text, URL and image path; images counted and links resolved per page; pages looked at
- **Observed**: exit 0, no new warning; every image drawn, each note once, text in order, each link at its target, also in a block in a note of a block. `html` then `typstpdf` from one doctree cache and the reverse give identical output, so the doctree is not changed.

### SC2 — The markup of criterion 1 is correct in the PDF in the captions of `code-block` and `literalinclude`, also with a user template that prints a list of code blocks. The list shows the caption with its markup, and the note is printed once, not in the list.: pass
- ✅ `HOLDERS` with and without the list template (task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed). Held-out E4 (holders with the bundled template) passed in that run.
- **Surface**: typstpdf PDF output
- **Check**: the same build with a user template that prints a list of code blocks: captions with bold, image, note, target and MyST ids, and a block that cites the same note
- **Observed**: list and caption show image, bold and mark; the note is printed once, on the page of the block; links to a named block, to the target in front of it and to the target in its caption lead there.

### SC3 — Criteria 1 and 2 hold in each of these places: paragraph level, list item, admonition with and without a title, topic, block quote, definition list, field list, option list, function description, figure legend, table cell, header cell of a table longer than a page, and footnote body.: pass
- ✅ `PLACES` x both holders (task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed). Held-out E5 (`note-at-page-end-*`) passed in that run.
- **Surface**: typstpdf PDF output
- **Check**: own pages: two marked blocks in one definition, both constructs in the header cell of a table over three pages in a list item, in a function description and in a footnote body; 45 blocks with a note each over page ends
- **Observed**: header block and caption with their images on all three pages, both notes once on the first; the reference to the target in the header works; all 45 notes once and all 45 images drawn.

### SC4 — A `parsed-literal` with markup looks like a code block of today: background, stripes, border, line numbers, highlighted lines, language badge, syntax colours and the indentation of wrapped lines are the same as for the same text without markup. Markup over several lines keeps the line breaks and the indentation of the source.: fail
- ❌ A `parsed-literal` with markup looks like a code block of today: background, stripes, border, line numbers, highlighted lines, language badge, syntax colours and the indentation of wrapped lines are the same as for the same text without markup. Markup over several lines keeps the line breaks and the indentation of the source. — found: see T001/AC4. Syntax colours differ from the same text without markup, inside of the markup and in the code behind it, so "only the markup differs" of the Surface walkthrough step 2 fails under either reading of the criterion. Everything else named in the criterion holds. Held-out E6 (`markup-over-lines`) and E7 (`test_tall_image_covers_no_other_line`) passed (task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed).
  fix: as in T001/AC4: highlight the real text and apply the markup to the coloured line, or a correction of SC4 by the user.
- **Surface**: typstpdf PDF output
- **Check**: a python block of four lines built with and without bold and emphasis, rendered pages compared; colour of each character read from the PDF for 27 snippets in python, bash, json, c, html, yaml and ini; the same source at 2ede8b1b
- **Observed**: background, stripes, border, badge, line breaks and indentation equal; `Bar` in `**class** Foo(Bar):`, the comment behind `**# note**` and the code behind `**"abc**` have other colours; at 2ede8b1b both blocks are emitted identically with full colours.

### SC5 — Code blocks without markup inside and captions of plain text are written to the `.typ` file byte for byte as at commit 2ede8b1ba75561c991a9ab34475ba8d4a161055d. The repository's documentation, `examples/basic` and `examples/advanced` keep their extracted PDF text.: pass
- ✅ Reproduced, see T001/AC5: 999 `.typ` files, one differs, a caption with a citation, which is not plain text.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -b typstpdf` for `docs/source`, `examples/basic`, `examples/advanced` with both code versions, `typst` for 198 fixture projects, `diff -rq`, pypdf text
- **Observed**: documentation 163 pages, basic 4, advanced 9: `.typ` files and extracted text equal; exit codes of the fixtures equal.

### SC6 — `:download:` prints no "empty URL" warning anywhere in a document; its text is in the PDF as before. Other references without a URL still print the warning.: pass
- ✅ `test_only_downloads_go_without_a_warning` (task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed); translator.py `visit_reference` tests the node class.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -W -b typstpdf` on a page with `:download:` in a paragraph, a list item and a `parsed-literal`
- **Observed**: exit 0, no warning, all texts in the PDF.

### SC7 — `CHANGELOG.md` has an entry for criteria 1 to 4 and one for criterion 6 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals. The sentence that excepts `parsed-literal` blocks and code captions is gone, and the "One limit remains" sentence names captioned code blocks too.: pass
- ✅ `CHANGELOG.md` read under `## [Unreleased]`, `### Fixed`: entry for the markup, entry for `:download:`, exception removed, code blocks named in the limit. Its sentence on syntax colours has to follow the outcome of SC4.

## Fixed since last cycle

- none, first cycle

## Summary for orchestrator

- blocked findings: T001/AC4 and SC4, one cause, scope `typsphinx/translator.py`, `tests/test_literal_markup_render_gate.py`, `CHANGELOG.md`
- repeat offenders: none
- warnings worth a human eye: SC4 can also be settled by the user with a correction that accepts the changed colours; a remedy was prototyped and works, so the fix is recommended
