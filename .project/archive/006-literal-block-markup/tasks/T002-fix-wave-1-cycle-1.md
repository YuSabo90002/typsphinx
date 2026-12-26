---
id: T002
title: Fix wave 1 cycle 1 review findings in T001
wave: 2
deps: [T001]
status: done
agent: build_T002
base: b9e7e0b57062352f8becec78902c59b0e0e925cf
worktree: null
task_branch: null
files:
  - CHANGELOG.md
  - tests/test_citation_caption_dangling_label_gate.py
  - tests/test_codly2_output_gate.py
  - tests/test_container_markup_render_gate.py
  - tests/test_literal_markup_render_gate.py
  - tests/test_repeated_content_render_gate.py
  - tests/test_translator.py
  - typsphinx/translator.py
---

# T002 — Fix wave 1 cycle 1 review findings in T001

## Context

Repair task created from the wave 1 cycle 1 review of T001.
The failed criteria and every reviewer observation are recorded verbatim under Review findings.
The source task contracts are unchanged; read them and .project/intent/INTENT.md before editing.

## Approach

- Fix only what the Review findings name, inside the listed files; do not change the source
  tasks' acceptance criteria or interface contracts.
- Re-run the source tasks' Verify commands after the fix and record the result in the Log.

## Interface contract

- None

## Intent coverage

- None

## Acceptance criteria

1. A `parsed-literal` with markup looks like a code block of today: background, stripes, border, line numbers, highlighted lines, language badge, syntax colours and the indentation of wrapped lines are the same as for the same text without markup. Markup over several lines keeps the line breaks and the indentation of the source.
2. SC4: a test proves that line numbers, highlighted lines and the language are emitted with markup as without it; the Log records the comparison of rendered pages for background, stripes, border, badge, syntax colours and wrapped lines, and for markup over several lines.

## Verify

```bash
set -e
(
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check typsphinx tests && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_literal_markup_render_gate.py tests/test_repeated_content_render_gate.py tests/test_container_markup_render_gate.py tests/test_citation_caption_dangling_label_gate.py tests/test_codly2_output_gate.py tests/test_translator.py
)
```

Heavy: no

## Review findings

### sc4
Criterion: A `parsed-literal` with markup looks like a code block of today: background, stripes, border, line numbers, highlighted lines, language badge, syntax colours and the indentation of wrapped lines are the same as for the same text without markup. Markup over several lines keeps the line breaks and the indentation of the source.
- A `parsed-literal` with markup looks like a code block of today: background, stripes, border, line numbers, highlighted lines, language badge, syntax colours and the indentation of wrapped lines are the same as for the same text without markup. Markup over several lines keeps the line breaks and the indentation of the source. — found: see T001/AC4. Syntax colours differ from the same text without markup, inside of the markup and in the code behind it, so "only the markup differs" of the Surface walkthrough step 2 fails under either reading of the criterion. Everything else named in the criterion holds. Held-out E6 (`markup-over-lines`) and E7 (`test_tall_image_covers_no_other_line`) passed (task Log 2026-12-26 isolated Verify exit 0, ledger evidence 1153 passed). fix: as in T001/AC4: highlight the real text and apply the markup to the coloured line, or a correction of SC4 by the user.

### t001_ac4
Criterion: SC4: a test proves that line numbers, highlighted lines and the language are emitted with markup as without it; the Log records the comparison of rendered pages for background, stripes, border, badge, syntax colours and wrapped lines, and for markup over several lines.
- SC4: a test proves that line numbers, highlighted lines and the language are emitted with markup as without it; the Log records the comparison of rendered pages for background, stripes, border, badge, syntax colours and wrapped lines, and for markup over several lines. — found: with a language set, the syntax colours are not those of the same text without markup, and the Log's record "Only the markup differs" does not hold. Rendered pages and per-character colours of the PDF: in `**class** Foo(Bar):` (python) `class` is black instead of red and `Bar`, outside of the markup, is black instead of purple; in `**# note** more words` the comment behind the markup is black instead of grey; in `x = **"abc** d" + 1` the rest of the line changes colour; in `<**p** class="a">` (html) the attribute and its value lose their colours; `**"""** doc text` recolours all following lines. `_code_with_markup` (typsphinx/translator.py:3000-3078) hides the marked text from the highlighter behind one character. At 2ede8b1b all these blocks have the full colours. `LOOK` in `tests/test_literal_markup_render_gate.py` avoids the case: its comment says that the words in the targets have no colour. fix: keep the real text of the markup in `raw()`, so that the highlighter sees it, and put the markup on the coloured text afterwards. Checked prototype, about 12 lines of Typst: a scoped `codly.line-show_` (or `codly.e.show_(codly.line, ...)`) rule that cuts the highlighted `raw.line` body at the known offsets of the line, wraps those parts in the markup and passes the line to `codly.line` again; it gives today's colours inside and outside of the markup and keeps highlighted lines, badge, stripes and the indentation of wrapped lines, with the exports `deps.typ` already has. Images, notes and math, which have no code text, can stay placeholders. Add a render test that marks coloured tokens (keyword, start of a comment, one of two quotes) and compares the colours with the unmarked block; keep the compile time within the 10 % of the constraints; correct the sentence "only text with markup gets no syntax colors" in `CHANGELOG.md` and the "Limit" note. If the limit is wanted instead, only a correction of SC4 by the user through define can allow it.

## Log

- 2026-12-26 — created by dispatch_driver.py fix-tasks from wave 1 cycle 1
- 2026-12-26 — build_T002: implemented.
  - Change: `raw()` now gets the whole code as plain text, so the highlighter sees all of it. The markup stands next to it: `typsphinx-code(raw("…"), ((line, (from, to, colored, typsphinx-slice => {…}), …), …), …)`. The visitors write `typsphinx-slice(a, b)` where they printed code before, and that is the coloured part of the line. The state `_in_code_text` became `_code_text`, which also notes the code of a piece.
  - Mechanism: a native `show raw.line` rule, local to the block, instead of a rule on `codly.line` as in the prototype. It gets the line after codly has worked on it (rainbow, wrap probes, callout anchors, hanging indent), cuts the coloured text at byte positions and passes a new `raw.line` on, so rules of a user's template still see it. It needs only `codly.new`. The rule on `codly.line` was measured too: +130 % compile time without a language and +80 % with one, because Elembic runs once more for each line.
  - One mechanism for all blocks, with and without a language. The regex rule, the search for unused characters and the placeholders are gone. Images, notes, math and raw Typst have a position but no text, so the code next to them keeps its colours. Only if a line would be empty or begin with a space without them, one private-use character stands in and is not printed, because codly reads the indentation from the text.
  - Notes, marks, math and the explanation of an abbreviation take the colour of the code next to them, as at 2ede8b1b.
  - No endless loop: the new line has a label that the rule skips. Nested blocks: a note is laid out outside of the rule; checked with a note whose blocks have the same lines as the block around it. Lines with equal text are told apart by number (test `same-text`).
  - The function is written once at the start of a content file, only if a block needs it. Its names begin with `typsphinx-`; it is local to the file and `deps.typ` exports no such name.
  - Colours: `test_markup_changes_no_color` compares the colour of every character in the PDF with that of the unmarked block: python, html, bash, json and c with strong, emphasis, literal, link, superscript, target and images on both sides of the part, 35 documents, and 2 with line numbers and a highlighted line. The snippets hold keywords, one of two quotes, the start of a comment and of a multi-line string, tag names, wrapped lines, CJK and combining marks. An own probe with 11 languages and 6 kinds gives 0 differences in 66 pairs. Against T001's translator 37 of these tests fail.
  - Looked at rendered pages: python with bold, superscript and targets next to the unmarked block (background, stripes, border, numbers, badge, colours, wrapped line and its indentation: equal), a note with blocks inside, MyST with tabs, and a project that sets offset, wrap marker, rainbow brackets, indent guides, character highlights and its own `show raw.line`.
  - Gate: 384 passed in 16 s; all kinds and places of SC1 and SC3 also run with a language. Against 2ede8b1b 312 of 384 fail, against T001 44. Whole suite: 3303 passed, 7 skipped. black, ruff and mypy are clean.
  - SC5: 203 projects, 999 `.typ` files, 1 differs from 2ede8b1b, `tests/fixtures/citation_caption_dangling_label_gate/index.typ`, as in T001. Exit codes and warning counts are equal. Extracted text is equal: documentation 163 pages, basic 4, advanced 9. PDF/UA-1, PDF/A-2b and PDF/A-3a exports work for a block without a language; the badge icon has no alternative text, which stops UA-1 and A-3a for a block with a language, with or without markup.
  - Compile time against 2ede8b1b, 300 blocks of 8 lines with 7200 pieces, median: without a language 5.10 to 5.61 s (+10 %; T001 5.31 s), python 11.60 to 12.66 s (+9 %; T001 11.91 s). Blocks without markup are identical files.
  - Changed assertions: the pins of the emitted code (gate and `test_translator.py`), the private-use test (no unused range to look for), "one area per link" is "one or more" for blocks with a language, because a link gets an area for each colour. Corrected: the comment on words without colour, `CHANGELOG.md`, and with this the "Limit" note of T001, which no longer holds.
  - What remains, only with settings a project makes itself: a line that has both markup and a codly character highlight (`highlights`, set for all blocks) is printed with its markup but without colours, highlight and hanging indent; if a project shifts the line numbers of all blocks and two lines of a block have the same text, both get the markup of the first. In MyST a tab in a block with markup always goes to the next multiple of 2 columns, Typst's default, also if a project sets another `tab-size`.
- 2026-12-26 — orchestrator Verify (sidecar gsd-path-verify/task-t002-verify): pass, exit 0; output tail:
  ```
   + sphinxcontrib-devhelp==2.0.0
   + sphinxcontrib-htmlhelp==2.1.0
   + sphinxcontrib-jsmath==1.0.1
   + sphinxcontrib-qthelp==2.0.0
   + sphinxcontrib-serializinghtml==2.0.0
   + sphinxext-opengraph==0.13.0
   + tomli-w==1.2.0
   + tox==4.68.3
   + tox-uv==1.38.0
   + tox-uv-bare==1.38.0
   + twine==7.0.0
   + types-docutils==0.23.0.20261122
   + typing-extensions==4.16.0
   + typsphinx==1.0.0 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t002-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  422 files would be left unchanged.
  ```
