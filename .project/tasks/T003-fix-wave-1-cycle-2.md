---
id: T003
title: Fix wave 1 cycle 2 review findings in T001
wave: 3
deps: [T001, T002]
status: pending
agent: null
base: null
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
