# Review — wave 1, cycle 2

Reviewed HEAD: 7177fe617f8bdbb9907ecf12a99f4de166788989
Review scope: final

Wave verdict: blocked
Cycle: 2
Depth: full
Tasks reviewed: 1

Inspection mode: reconstructed product. T001: landing 2f9c06756ed2fd89e462074e0faea3fbecef27e7 on base e629daf220f13bbf313cb5c085d9374f5ce4d8c4.
Repair: T002, landing c73f78bfadc44df0069e923f04dc8c36443ac7a8 on base b9e7e0b57062352f8becec78902c59b0e0e925cf, runtime receipt `status: ok`, linked to T001/AC4 and SC4. Product files at the reviewed HEAD equal that landing. Its recorded orchestrator Verify: exit 0, 1289 passed.

## T001 — Render the markup in parsed-literal blocks and code captions: fail

- ✅ T001/AC1 — recorded Verify of T002 passed with all kinds in `parsed-literal`, now also with a language (`parsed-literal-python`), MyST included. Own pages agree, see SC1.
- ✅ T001/AC2 — recorded Verify of T002; the caption code is unchanged since cycle 1. Own page, see SC2.
- ✅ T001/AC3 — `PLACES` x three holders in the recorded Verify of T002. Own page, see SC3.
- ❌ SC4: a test proves that line numbers, highlighted lines and the language are emitted with markup as without it; the Log records the comparison of rendered pages for background, stripes, border, badge, syntax colours and wrapped lines, and for markup over several lines. — found: the cycle 1 cases are repaired, but code inside an abbreviation, or inside markup that a footnote reference follows directly, still changes its colours when a language is set. In python, ``**print(x, "text"**\ [#one]_)`` prints `(x,` in the green of the string instead of black; ``**z = x + 1**\ [#one]_`` prints `z` and `x` in the purple of the number; ``:abbr:`for x in "abc" (loop)` `` prints `x` green; ``:abbr:`a = b  # rest (why)` `` prints `a` and `b` in the grey of the comment. Measured per character in the PDF: 8 of 52 characters differ from the unmarked block, 0 at 2ede8b1b. Cause: for pieces with `more = True` (`_MORE_THAN_CODE`, typsphinx/translator.py) the helper runs `body = color(part, body)` over the whole piece, so every token without a colour of its own takes the colour of the last token. The Log's "0 differences in 66 pairs" and `COLORED_KINDS` in `tests/test_literal_markup_render_gate.py` do not hold these kinds.
  fix: give the colour of the neighbouring code only to what is not code (the note mark, the explanation, math, raw content), not to the `typsphinx-slice` parts of the piece; for example let the visitors wrap these additions in a second function that the piece receives. Checked prototype of a smaller variant: take `let base = text.fill` in `render` and let the slice function of a coloured piece return `{ set text(fill: base); cut(…) }`; the four lines above then have 0 differences. That variant also overrides a colour that a template's `show link` sets on a link directly before a note, so the first way is better. Add `abbr`, and strong and link with a footnote directly behind them, to the colour comparison of the gate, with snippets whose marked part holds a token without colour before a coloured last token.
- ✅ T001/AC5 — reproduced at the reviewed HEAD, see SC5.
- ✅ T001/AC6 — unchanged since cycle 1; `test_only_downloads_go_without_a_warning` in the recorded Verify of T002; own `-W` build, see SC6.
- ✅ T001/AC7 — `CHANGELOG.md` read: the sentence on syntax colours now says that they stay; true once AC4 is repaired.
- ✅ T001/AC8 — case `neighbours` and `test_neighbours_have_no_space_between_them` in the recorded Verify of T002.
- ✅ T001/AC9 — `only-an-image` and `test_left_out_content_leaves_an_empty_block` in the recorded Verify of T002.
- ✅ T001/AC10 — `special-characters` and `test_private_use_characters_are_kept` in the recorded Verify of T002; no private-use character is in the text of the own pages.
- ✅ T001/AC11 — holders with the bundled template in the recorded Verify of T002; caption code unchanged since cycle 1.
- ✅ T001/AC12 — `note-at-page-end-*` in the recorded Verify of T002; own page with 30 blocks with a note each over seven pages, blocks broken across pages, each note once.
- ✅ T001/AC13 — `test_emitted_code_of_markup_over_lines` in the recorded Verify of T002; own blocks agree.
- ✅ T001/AC14 — `test_tall_image_covers_no_other_line` in the recorded Verify of T002; own page viewed, see SC4.
- ✅ T001/AC15 — the T002 Log records 312 of 384 failures against 2ede8b1b.
- ✅ T001/AC16 — the T002 Log records +10 % and +9 % for 7200 pieces. Own medians of three against 2ede8b1b: 80 sections of prose with one marked block each +3 % without and +4 % with a language, 150 dense python blocks +7 %.
- ✅ T001/AC17 — black, ruff and mypy ran in the `&&` chain of the recorded Verify of T002, exit 0.
- ✅ T001/IF1 — the interface contract is `None`; nothing is exchanged with other tasks.

Warnings (non-blocking):
- If a line begins with an image or a note and a space follows, the private-use character in front of the code can change the colour of that code in languages where the indentation counts: in yaml the `-` of a list entry behind an image is green instead of black. There is no code in the image, so "the same text without markup" is open to reading here; markup of text that begins with a space gives the same result, but reStructuredText cannot express it.
- The three limits in the T002 Log need Typst code of the user: the translator never emits codly's `highlights`, passes its own `offset` to the helper, and neither it nor the bundled template sets `tab-size`. `:linenothreshold:` numbers a `parsed-literal` and works. None violates a criterion.
- A user template with its own `show raw.line` and `show raw.where(block: true)` rules, and a replaced `deps.typ` with exports named `markup` and others, build correctly with three content files.

Contract violations (blocking):
- none; both commits change only declared files and their task file

## Intent coverage

### SC1 — In a `parsed-literal`, each of these is correct in the PDF: an image through a substitution (plain, with a link, with a size, larger than the line), a footnote reference (also cited twice), a citation reference, `:abbr:`, strong, emphasis, literal, subscript, superscript, an external link, `:ref:`, `:doc:`, `:term:`, `:download:`, an inline target with and without a reference to it, math, a raw Typst role and a text substitution. In MyST, so is an image, a span and a literal with an id that is referenced.: pass
- ✅ All kinds with and without a language in the recorded Verify of T002 (exit 0, 1289 passed). Held-out E1 (`neighbours`), E2 (`only-an-image`, `test_left_out_content_leaves_an_empty_block`) and E3 (`special-characters`, `test_private_use_characters_are_kept`) passed in that run.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -b typstpdf` on own projects at the reviewed HEAD: 320 blocks in 18 languages and without one, cut at random places into strong, emphasis, literal, link, superscript, target, span, nested markup, image, note, abbreviation and math; a project with CRLF source, MyST ids and tabs, a block in a note of a block, empty lines, equal lines with different markup, images on the first and last line; images, notes and links read with `pypdf`
- **Observed**: exit 0; all text in order, no character lost or doubled; 150 of 150 images drawn, each note once with equal numbers; every target is linked and the build has no duplicate label, also where the highlighter splits the word; emoji, combining marks, CJK and tabs do not shift the markup.

### SC2 — The markup of criterion 1 is correct in the PDF in the captions of `code-block` and `literalinclude`, also with a user template that prints a list of code blocks. The list shows the caption with its markup, and the note is printed once, not in the list.: pass
- ✅ `HOLDERS` with and without the list template in the recorded Verify of T002; the caption code is unchanged since cycle 1. Held-out E4 (holders with the bundled template) passed in that run.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -W -b typstpdf` on an own page with a user template that prints a list of code blocks; captions with bold, image, note, target and citation in six places; page viewed as PNG
- **Observed**: exit 0; list and captions show bold, image, mark and citation; the notes stand once each at their blocks and not in the list; the links lead to the captions.

### SC3 — Criteria 1 and 2 hold in each of these places: paragraph level, list item, admonition with and without a title, topic, block quote, definition list, field list, option list, function description, figure legend, table cell, header cell of a table longer than a page, and footnote body.: pass
- ✅ `PLACES` x `parsed-literal` with and without a language and `code-block` in the recorded Verify of T002. Held-out E5 (`note-at-page-end-*`) passed in that run.
- **Surface**: typstpdf PDF output
- **Check**: the same own page: python block and caption, each with image, note, target, bold over two lines and link, at paragraph level, in a list item, a titled admonition, a figure legend, a footnote body and the header cell of a table over five pages; pages viewed as PNG
- **Observed**: every construct drawn; header block and caption with both images on all five pages; all 12 notes exactly once; every target reference leads to the page of its target.

### SC4 — A `parsed-literal` with markup looks like a code block of today: background, stripes, border, line numbers, highlighted lines, language badge, syntax colours and the indentation of wrapped lines are the same as for the same text without markup. Markup over several lines keeps the line breaks and the indentation of the source.: fail
- ❌ A `parsed-literal` with markup looks like a code block of today: background, stripes, border, line numbers, highlighted lines, language badge, syntax colours and the indentation of wrapped lines are the same as for the same text without markup. Markup over several lines keeps the line breaks and the indentation of the source. — found: see T001/AC4. With a language set, code inside `:abbr:` and inside markup directly followed by a footnote reference takes the colour of its last token wherever the highlighter gives none: `(x,` green, `z` and `x` purple, `a` and `b` grey instead of black. At 2ede8b1b the same source has the colours of the unmarked block. Everything else named in the criterion holds. Held-out E6 (`markup-over-lines`) and E7 (`test_tall_image_covers_no_other_line`) passed in the recorded Verify of T002.
  fix: as in T001/AC4: colour only the note mark, the explanation and other additions, not the code of the piece.
- **Surface**: typstpdf PDF output
- **Check**: (a) 80 blocks in 20 language settings rendered with random inline targets and without markup, pages compared pixel by pixel; (b) colour of each character in the PDF for 320 blocks with random markup of all kinds; (c) four python lines with `:abbr:` and with bold text followed by a note, also at 2ede8b1b; (d) pages with line numbers, tall and wide image, and blocks across a page end viewed as PNG
- **Observed**: (a) blocks equal in 79 of 80, the other is the leading-space case of the warnings; (b) without abbreviations and notes no difference except that case; with them differences in abbreviations and in code next to a note; (c) 8 of 52 characters have another colour, 0 at 2ede8b1b; (d) stripes, border, numbers and badge as usual, the tall image makes its row higher and covers no line, the wide one is scaled to the block, blocks continue on the next page.

### SC5 — Code blocks without markup inside and captions of plain text are written to the `.typ` file byte for byte as at commit 2ede8b1ba75561c991a9ab34475ba8d4a161055d. The repository's documentation, `examples/basic` and `examples/advanced` keep their extracted PDF text.: pass
- ✅ Reproduced at the reviewed HEAD against `git archive` of 2ede8b1b: 792 `.typ` files of all fixture projects, the documentation and both examples; only `citation_caption_dangling_label_gate/index.typ` differs, a caption with a citation, which is not plain text. The helper is written only into files that use it (`test_only_files_with_markup_in_code_have_the_function`).
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -b typstpdf` for `docs/source`, `examples/basic`, `examples/advanced` and `-b typst` for the fixture projects with both code versions, `diff -rq`, pypdf text
- **Observed**: exit codes and warnings equal; extracted text of 163, 4 and 9 pages equal.

### SC6 — `:download:` prints no "empty URL" warning anywhere in a document; its text is in the PDF as before. Other references without a URL still print the warning.: pass
- ✅ `test_only_downloads_go_without_a_warning` in the recorded Verify of T002; `visit_reference` is unchanged since cycle 1.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -W -b typstpdf` on an own page with `:download:` in a paragraph, a list item and a python `parsed-literal`
- **Observed**: exit 0, no warning, all three texts in the PDF.

### SC7 — `CHANGELOG.md` has an entry for criteria 1 to 4 and one for criterion 6 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals. The sentence that excepts `parsed-literal` blocks and code captions is gone, and the "One limit remains" sentence names captioned code blocks too.: pass
- ✅ `CHANGELOG.md` read: the repair changes only the sentence on syntax colours; both entries, the removed exception and the limit sentence are as in cycle 1.

## Fixed since last cycle

- SC4 and T001/AC4, cycle 1 cases — confirmed fixed for strong, emphasis, literal, link, superscript, target, nested markup and images: marked keywords, comment starts and single quotes keep their colours and those of the code behind them, in the 320 own blocks and in the gate's `colors-*` cases.
- SC4 and T001/AC4 — still failing, for a different reason: the rule that gives notes and explanations the colour of the code also recolours the code of their piece. The repair introduced it.

## Summary for orchestrator

- blocked findings: T001/AC4 and SC4, one cause, scope `typsphinx/translator.py`, `tests/test_literal_markup_render_gate.py`
- repeat offenders: SC4 / T001/AC4 (cycles 1 and 2); the mechanism is sound, the remaining defect is one line of the helper
- warnings worth a human eye: code behind an image at the start of a line can change colour in yaml; worth a look in the same fix, not required
