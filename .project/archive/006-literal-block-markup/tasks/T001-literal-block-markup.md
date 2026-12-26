---
id: T001
title: Render the markup in parsed-literal blocks and code captions
wave: 1
deps: []
status: done
agent: build_T001
base: e629daf220f13bbf313cb5c085d9374f5ce4d8c4
worktree: null
task_branch: null
files:
  - typsphinx/translator.py
  - tests/test_literal_markup_render_gate.py
  - tests/test_repeated_content_render_gate.py
  - tests/test_container_markup_render_gate.py
  - tests/test_citation_caption_dangling_label_gate.py
  - tests/test_codly2_output_gate.py
  - tests/test_translator.py
  - CHANGELOG.md
---

# T001 — Render the markup in parsed-literal blocks and code captions

## Context

`visit_literal_block` writes a code block as one `codly.new(raw("..."))` from `node.astext()`, and
`visit_container` takes the caption of a code block the same way. Images, footnote texts, the
explanations of abbreviations and links in them are missing from the PDF without a warning, math and
raw Typst are printed as source, and a reference to a target inside aborts the build (#235). The
codebase evidence in this milestone's research folder holds the results per kind of markup, a working
design with its measurements, and the traps; read it completely.

## Approach

- `parsed-literal`: keep codly. Put one private-use character per run of markup into the `raw()` text and one show rule, scoped to the block, that looks the rendered markup up. The evidence shows the emitted form and lists the details that are easy to get wrong.
- Choose the characters so that none of them is in the author's text or in the rendered markup, and stay away from the range that icon fonts use.
- Render the pieces through the normal visitors, so that a kind of markup added later works here too. Literals inside the block must not shrink twice; a footnote body keeps its normal font and size.
- Markup over several lines: one piece per line, the indentation outside of it, the ids on one piece only. Do not change the doctree in a way that another builder or a second visit could see.
- Neighbouring markup nodes without text between them share one piece.
- Captions of code blocks: a caption with markup goes through the normal visitors with the rules that figure captions follow since M005 (`_open_repeated`, `_close_repeated`); labels and notes stand at the end of the figure body.
- A block without markup and a caption of plain text keep today's emitted text exactly. An `inline` node without an id carries nothing visible and is not markup.
- A block whose markup renders to nothing gets the treatment of an empty block.
- State belongs in the push and pop pairs and in the separated state of a footnote body, like the state next to it.
- Highlighting, line numbers and the language badge stay as today, although Sphinx does not highlight a `parsed-literal` with markup.
- `:download:`: no "empty URL" warning, anywhere in a document. Keep the warning for every other reference without a URL. Test for the node class and not for the text.
- The bundled template, `typsphinx/typst_deps.py` and the names in `deps.typ` stay as they are. Emitted files must work with a user's template and a user's `deps.typ`.
- Out of scope: `.. acks::` (#246), the emphasis in `:samp:` and `:file:` (#247), #243 and #245.
- `tests/test_literal_markup_render_gate.py`, in the way of `tests/test_repeated_content_render_gate.py` (many small documents in few parallel Sphinx builds, a failing combination named in its message):
  - Generate the cases from lists: kinds of markup of SC1 x `parsed-literal` and caption, and the places of SC3 x both.
  - Count images and notes exactly, resolve links to their pages and compare the text in order; exit code and text alone do not show a missing image.
  - Pin the emitted text of one block with markup, one with markup over several lines, and one with line numbers and a language.
  - No `dot`, no network beyond the `@preview` packages the other gates use, explicit utf-8, no path separator or locale assumption. Cases that need MyST skip without `myst-parser`; everything else runs with only the `dev` extra. Keep the file under a minute on this machine.
- Replace `test_parsed_literal_children_are_flattened`, which pins the defect. Add code captions to the caption cases of `tests/test_repeated_content_render_gate.py`, and `parsed-literal` to the inline containers of `tests/test_container_markup_render_gate.py`, where that fits their structure. Correct the docstring of `tests/test_citation_caption_dangling_label_gate.py`. Name every changed assertion in the task Log.
- Correct the docstrings and comments in the translator that describe the flattening.
- Compare before and after for SC5 with a `git archive` of 2ede8b1ba75561c991a9ab34475ba8d4a161055d in a temporary directory, over all projects under `tests/fixtures`, `examples` and `docs/source`. Look at rendered pages for SC4.
- `CHANGELOG.md`: entries under `## [Unreleased]`, `### Fixed`, in the words of a user, including that page breaks and footnote numbers can change and that raw Typst in these places now runs. Correct the two existing sentences that SC7 names; do not touch entries of released versions.

## Interface contract

- None

## Intent coverage

- SC1
- SC2
- SC3
- SC4
- SC5
- SC6
- SC7

## Acceptance criteria

1. SC1: the gate proves for each kind of markup listed in SC1 in a `parsed-literal` that the build succeeds without a new warning, that the text is complete and in order, that each image is drawn, that each note is printed exactly once, and that each link leads to its target; the MyST kinds included.
2. SC2: the gate proves the same for captions of `code-block` and `literalinclude`, and with a user template that prints a list of code blocks, where the list shows the markup and the note is printed once and not in the list.
3. SC3: the gate proves an image, a footnote, a referenced target and strong text in both, in each place that SC3 names.
4. SC4: a test proves that line numbers, highlighted lines and the language are emitted with markup as without it; the Log records the comparison of rendered pages for background, stripes, border, badge, syntax colours and wrapped lines, and for markup over several lines.
5. SC5: the Log records that the `.typ` files of all fixture projects, the examples and the documentation are byte-identical before and after, names each file that differs with its reason, and that the extracted text of the documentation and both examples is equal.
6. SC6: a test proves that `:download:` in a paragraph and in a `parsed-literal` prints no warning and keeps its text, and that another reference without a URL still prints it.
7. SC7: `CHANGELOG.md` has the entries, and the two sentences named in SC7 are correct.
8. E1: a test proves two pieces of markup without a space between them, and markup at the start and at the end of a line, in the order of the source and without extra space.
9. E2: a test proves that a block with one image only is drawn, and that a block with only raw content for another format is emitted like an empty code block.
10. E3: a test proves that private-use characters, also those the placeholders would use, and quotes, backslashes, `#` and `$` are in the PDF unchanged, inside and outside of markup.
11. E4: a test proves that captions show the same markup with a template without a list of code blocks.
12. E5: a test proves that a note cited in a block at the end of a page is printed exactly once.
13. E6: a test proves that strong text over two lines is strong on both and that a target over two lines has one label.
14. E7: a test proves that an image taller than a line makes its row higher and covers no other line.
15. The new gate fails against the base `typsphinx/translator.py`; the Log records how many cases failed.
16. The Log records the compile time before and after for a long document with many code blocks, without markup and with it; about 10 % more with markup is acceptable.
17. black, ruff and mypy are clean.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check typsphinx tests && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_literal_markup_render_gate.py tests/test_repeated_content_render_gate.py tests/test_container_markup_render_gate.py tests/test_citation_caption_dangling_label_gate.py tests/test_codly2_output_gate.py tests/test_translator.py
```

Heavy: no

## Log

- 2026-12-26 — created by planner (quick lane)
- 2026-12-26 — build_T001: implemented.
  - Translator: `_code_with_markup` puts one private-use character per run of markup into `raw()` and one show rule in front of the block; `_split_lines` works on copies (one element per line, ids on the first, the explanation of an abbreviation on the last, math and raw code stay whole); `_code_figure` renders captions with `_open_repeated`/`_close_repeated`, after the block, so that notes are numbered in the order of the page. Literal, `:command:` and signature leaves use `text()` inside a block. `:download:` is excluded from the "empty URL" warning by node class. State: `_code_caption` and `_in_code_text` are in `_CONTAINER_START`. `_is_single_content_block` is gone: a definition is now always wrapped, because a definition with two marked blocks also begins with `{` and ends with `}`.
  - Placeholders start behind every character of the block and its markup from U+100000 on, `\u{...}` escapes in raw Typst included.
  - Checks: Verify passed; new gate 248 passed in 11 s; against the base translator 207 of 248 fail. Whole suite passed: 3167 passed, 7 skipped. black, ruff and mypy are clean.
  - SC5: 203 projects under `tests/fixtures`, `examples` and `docs/source`, built with 2ede8b1b and with this change: 999 `.typ` files, 1 differs, `tests/fixtures/citation_caption_dangling_label_gate/index.typ` (a caption with a citation, now a link with an anchor). Exit codes and warnings are equal; the projects that fail do so on purpose, before and after. `examples/charged-ieee` (built with `-c`) is identical too. Extracted PDF text is equal: documentation 163 pages, basic 4, advanced 9.
  - SC4: `test_block_with_markup_looks_like_one_without` compares pages with and without inline targets pixel by pixel (background, stripes, border, numbers, offset, highlighted line, badge, colours, wrapped lines). Also looked at rendered pages: the same text with and without bold, plain and with language, numbers and highlighted line; bold over three lines; an image taller than a line; a header cell in a nested list; MyST. Only the markup differs, wrapped lines break and indent the same.
  - Limit of the placeholder method: the highlighter does not see text inside markup. That text takes the colour of its surroundings (`def **f**` gives a black bold `f`, not a blue one), and markup that contains only one of two quotes (`**"abc** d" + 1`) changes the colours behind it on that line. `CHANGELOG.md` names the first.
  - AC16: 300 blocks of 8 lines, median of 3: without markup 5.09 s before, 5.11 s after (identical `.typ`); with 7200 pieces of markup 5.04 s before, 5.35 s after (+6 %).
  - Changed assertions: `test_translator.py` `test_parsed_literal_children_are_flattened` replaced by `test_parsed_literal_children_are_rendered` (pins the emitted code). `test_repeated_content_render_gate.py`: `code-caption` added to `CAPTIONS`, a list of code blocks to the template, `Listing` to the caption pattern. `test_container_markup_render_gate.py`: `code-caption` and `parsed-literal` added to `INLINE_CONTAINERS`. `test_citation_caption_dangling_label_gate.py`: docstrings only.
  - Cannot be written in reStructuredText: an auto-numbered footnote or a citation inside a substitution ("References to auto-numbered and auto-symbol footnotes are not supported in a substitution definition", "Targets (names and identifiers) are not supported in a substitution definition"), and markup inside markup except through a substitution; the MyST case `linked-image-in-bold-text-over-lines` covers nesting. An unknown substitution (`problematic`) additionally prints "unknown node type", as in a paragraph.
- 2026-12-26 — orchestrator Verify (sidecar gsd-path-verify/task-t001-verify): pass, exit 0; output tail:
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
   + typsphinx==1.0.0 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t001-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  422 files would be left unchanged.
  ```
