---
id: T003
title: Fix wave 1 cycle 2 review findings in T001
wave: 3
deps: [T001, T002]
status: done
agent: build_T003
base: de0d4561ab135b6169e44dff67d81382e16704db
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

# T003 — Fix wave 1 cycle 2 review findings in T001

## Context

Repair task created from the wave 1 cycle 2 review of T001.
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
- A `parsed-literal` with markup looks like a code block of today: background, stripes, border, line numbers, highlighted lines, language badge, syntax colours and the indentation of wrapped lines are the same as for the same text without markup. Markup over several lines keeps the line breaks and the indentation of the source. — found: see T001/AC4. With a language set, code inside `:abbr:` and inside markup directly followed by a footnote reference takes the colour of its last token wherever the highlighter gives none: `(x,` green, `z` and `x` purple, `a` and `b` grey instead of black. At 2ede8b1b the same source has the colours of the unmarked block. Everything else named in the criterion holds. Held-out E6 (`markup-over-lines`) and E7 (`test_tall_image_covers_no_other_line`) passed in the recorded Verify of T002. fix: as in T001/AC4: colour only the note mark, the explanation and other additions, not the code of the piece.

### t001_ac4
Criterion: SC4: a test proves that line numbers, highlighted lines and the language are emitted with markup as without it; the Log records the comparison of rendered pages for background, stripes, border, badge, syntax colours and wrapped lines, and for markup over several lines.
- SC4: a test proves that line numbers, highlighted lines and the language are emitted with markup as without it; the Log records the comparison of rendered pages for background, stripes, border, badge, syntax colours and wrapped lines, and for markup over several lines. — found: the cycle 1 cases are repaired, but code inside an abbreviation, or inside markup that a footnote reference follows directly, still changes its colours when a language is set. In python, ``**print(x, "text"**\ [#one]_)`` prints `(x,` in the green of the string instead of black; ``**z = x + 1**\ [#one]_`` prints `z` and `x` in the purple of the number; ``:abbr:`for x in "abc" (loop)` `` prints `x` green; ``:abbr:`a = b # rest (why)` `` prints `a` and `b` in the grey of the comment. Measured per character in the PDF: 8 of 52 characters differ from the unmarked block, 0 at 2ede8b1b. Cause: for pieces with `more = True` (`_MORE_THAN_CODE`, typsphinx/translator.py) the helper runs `body = color(part, body)` over the whole piece, so every token without a colour of its own takes the colour of the last token. The Log's "0 differences in 66 pairs" and `COLORED_KINDS` in `tests/test_literal_markup_render_gate.py` do not hold these kinds. fix: give the colour of the neighbouring code only to what is not code (the note mark, the explanation, math, raw content), not to the `typsphinx-slice` parts of the piece; for example let the visitors wrap these additions in a second function that the piece receives. Checked prototype of a smaller variant: take `let base = text.fill` in `render` and let the slice function of a coloured piece return `{ set text(fill: base); cut(…) }`; the four lines above then have 0 differences. That variant also overrides a colour that a template's `show link` sets on a link directly before a note, so the first way is better. Add `abbr`, and strong and link with a footnote directly behind them, to the colour comparison of the gate, with snippets whose marked part holds a token without colour before a coloured last token.

## Log

- 2026-12-26 — created by dispatch_driver.py fix-tasks from wave 1 cycle 2
- 2026-12-26 — build_T003: implemented.
  - Change: the visitors of notes, math, raw Typst and the explanation of an abbreviation write `typsphinx-beside(at, …)` around what they print in a code block. Only this takes the color of the code in front of it; the `typsphinx-slice` parts keep their own. A piece is now `(from, to, (typsphinx-slice, typsphinx-beside) => {…})`; the flag for the whole piece and `_MORE_THAN_CODE` are gone. A color that a template's `show link` sets stays on a link with a note behind it (looked at the rendered page).
  - Warning of the review (image or note at the start of a line, space behind it): remedied. The private-use character now stands in only if the line holds no code at all. The yaml `-` keeps its color. If such a line wraps, its next lines are indented by the space, as for the same text without the image.
  - Gate: new kinds `abbreviation`, `strong-footnote`, `link-footnote`, `strong-raw`, `footnote-strong` in the color comparison, new snippet lines whose marked part has a token without color before a colored last one, and a yaml block with images in front of the dash. Color of the additions is checked too. Against the translator of de0d4561 11 of these tests fail (5 kinds in python and in html, and yaml), all pass now. Changed assertions: pins of the emitted code, here and in `test_translator.py`.
  - Random probe (scratch): 1560 blocks in 13 documents, 20 language settings, nested markup of all kinds up to 3 levels, additions next to and inside of it, over lines, with numbers and highlighted lines, and on empty lines. All code characters have the color of the unmarked block except for the case below; order of the text, images, notes (each once) and link addresses are correct. One explanation is missing on purpose: that of an abbreviation whose text is only `*`, as everywhere in a document. Where an image stands on an empty last line, that line is printed and gets a number.
  - SC5: 204 projects, 1003 `.typ` files against 2ede8b1b, 1 differs, `tests/fixtures/citation_caption_dangling_label_gate/index.typ`; exit codes and warning counts are equal.
  - Compile time, own document of 300 blocks of 8 lines with about 3 pieces per line, median against 2ede8b1b: without a language 5.27 to 5.77 s (+9 %), python 11.41 to 12.44 s (+9 %; de0d4561 12.31 s).
  - Whole suite: 3355 passed, 7 skipped. black, ruff and mypy are clean.
  - What remains: a line that holds only an image or a note still gets the private-use character, because codly leaves out an empty last line. It can change the color of indented code behind it in markdown (4 characters each in 38 of the 1560 blocks), and in yaml a note alone in a line can be colored. Without it, lines that hold only images would have equal texts and could be mixed up if a project shifts the line numbers of all blocks. A `set` rule in a raw Typst role no longer reaches markup directly behind it in a block. The limits in the T002 Log for codly's own settings are unchanged.
- 2026-12-26 — orchestrator Verify (sidecar gsd-path-verify/task-t003-verify): pass, exit 0; output tail:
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
   + typsphinx==1.0.0 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t003-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  422 files would be left unchanged.
  ```
- 2026-12-26 — orchestrator regression Verify of T001 (sidecar gsd-path-verify/task-t003-verify): pass, exit 0; output tail:
  ```
  ........................................................................ [ 56%]
  ........................................................................ [ 61%]
  ......................                                                   [ 63%]
  tests/test_container_markup_render_gate.py ............................. [ 65%]
  ........................................................................ [ 70%]
  ........................................................................ [ 76%]
  ........................................................................ [ 81%]
  ........................................................................ [ 86%]
  .............                                                            [ 87%]
  tests/test_citation_caption_dangling_label_gate.py ...                   [ 87%]
  tests/test_codly2_output_gate.py ..........                              [ 88%]
  tests/test_translator.py ............................................... [ 92%]
  ........................................................................ [ 97%]
  ................................                                         [100%]
  
  ============================ 1341 passed in 47.84s =============================
  Resolved 96 packages in 1ms
  Checked 95 packages in 0.85ms
  All done! ✨ 🍰 ✨
  422 files would be left unchanged.
  ```
