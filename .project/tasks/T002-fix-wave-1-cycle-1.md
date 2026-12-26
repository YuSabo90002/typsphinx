---
id: T002
title: Fix wave 1 cycle 1 review findings in T001
wave: 2
deps: [T001]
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
