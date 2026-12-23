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
  - CLAUDE.md
  - docs/source/user_guide/diagrams.rst
  - tests/fixtures/graphviz_fit_render_gate
  - tests/test_diagraph_escaping_render_gate.py
  - tests/test_graphviz_docs_gate.py
  - tests/test_graphviz_fit_render_gate.py
  - tests/test_graphviz_malformed_dot_gate.py
  - tests/test_graphviz_render_gate.py
  - tests/test_inline_image_visibility_render_gate.py
  - tests/test_translator.py
  - typsphinx/templates/README.md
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

1. In the PDF, a diagram whose natural height is larger than the text height is shown whole on one page, with its proportions unchanged. When it has a `:caption:`, including one that wraps to three lines, the diagram and the whole caption are inside the text area of that same page.
2. In the PDF, a diagram that fits, including one whose natural size equals the available width or height, has the same size and position as before this milestone. It is never enlarged.

## Verify

```bash
set -e
(
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run python -c "import PIL.Image, typst, pypdf" && uv run black --check typsphinx tests && uv run ruff check typsphinx tests && uv run mypy typsphinx/ && sed -n '/^## \[Unreleased\]/,/^## \[1\.0\.0\]/p' CHANGELOG.md | grep -qi 'graphviz' && grep -qi 'scaled down' docs/source/user_guide/diagrams.rst && ! grep -q 'take the `rootdir` fixture' CLAUDE.md && ! grep -q 'on every build' typsphinx/templates/README.md && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_graphviz_fit_render_gate.py tests/test_graphviz_render_gate.py tests/test_graphviz_docs_gate.py tests/test_graphviz_malformed_dot_gate.py tests/test_graphviz_external_dot_gate.py tests/test_diagraph_escaping_render_gate.py tests/test_inline_image_visibility_render_gate.py tests/test_translator.py tests/test_deps_output_gate.py tests/test_changelog_page_gate.py tests/test_release_1_0_0_docs_gate.py tests/test_toolchain_config_gate.py && cp typsphinx/translator.py /tmp/m002-t001-translator.$$ && git show a931449a4c0f91198aa689811fc00d8f50c40d84:typsphinx/translator.py > typsphinx/translator.py && { rc=0; LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_graphviz_fit_render_gate.py || rc=$?; cp /tmp/m002-t001-translator.$$ typsphinx/translator.py; rm -f /tmp/m002-t001-translator.$$; test "$rc" -eq 1; }
)
```

Heavy: no

## Review findings

### sc3
Criterion: In the PDF, a diagram whose natural height is larger than the text height is shown whole on one page, with its proportions unchanged. When it has a `:caption:`, including one that wraps to three lines, the diagram and the whole caption are inside the text area of that same page.
- In the PDF, a diagram whose natural height is larger than the text height is shown whole on one page, with its proportions unchanged. When it has a `:caption:`, including one that wraps to three lines, the diagram and the whole caption are inside the text area of that same page. — found: with the packages typsphinx ships, all cycle 1 cases (a) to (d) are whole. But a project whose `typst_dependencies` file defines its own `info`, `tip` or `warning` function without a `breakable` parameter now gets no PDF at all when such an admonition holds a too-tall diagram: `unexpected argument: breakable`, exit 2 (own project `deps`, documents `b_note` and `two_note`). The base builds both with exit 0. This is a new failure, with a different reason than in cycle 1. INTENT.md Constraints: "Such a file that worked before must keep working". Cause: `typsphinx/translator.py:7368` passes `breakable: true` to the clue function, which the translator never did before. fix: do not pass a new argument to a clue function. Make the block breakable from outside instead. Tried by hand on the emitted files: replace `typsphinx-clue(breakable: true)` with `show block.where(breakable: false): it => { let f = it.fields(); let b = f.remove("body"); let _ = f.remove("breakable"); if type(b) == content { block(..f, breakable: true, b) } else { it } }` followed by `typsphinx-clue()`. Seven own tall documents (`.. note::`, nested, two diagrams, with a captioned table, in a table) stay pixel-identical to the current output, and the two failing documents build with every diagram whole. Add a gate with a dependencies file whose clue functions accept only `title` and a body.

### sc4
Criterion: In the PDF, a diagram that fits, including one whose natural size equals the available width or height, has the same size and position as before this milestone. It is never enlarged.
- In the PDF, a diagram that fits, including one whose natural size equals the available width or height, has the same size and position as before this milestone. It is never enlarged. — found: three cases in which a small diagram that fits is now at another position than on the base. The T001 translator gives the same pages as the base in all three, so the cause is the outer `layout()` that T002 added (`typsphinx/translator.py:7349` and `typsphinx/translator.py:7401`). (1) Footnotes: a `.. note::` with one `[#f]_` and a 4-node diagram, near the page end. For four of 34 vertical positions (5pt steps, a 20pt window) the diagram moves from page 21, y=444 to page 22, y=128, and a half page stays empty. With two or three footnotes this happens for 12 and 17 of 34 positions. In other positions the note is on the same page as on the base, but the text of its footnote is printed on the page before the note, without its mark. Topics and captioned tables do the same; a whole document grew from 5 to 6 pages. (2) A template with `show figure: set block(above: 40pt, below: 50pt)` or `show table: set block(spacing: 33pt)`: a table that contains a diagram loses this spacing and shifts, captioned or not. (3) A template with `set figure(placement: auto)`: a captioned table with a diagram no longer floats to the top of the page. In both template cases the base honours the rule. Documents without a diagram are unaffected. fix: a `layout()` around the block is itself a breakable block with its own spacing, and hides the clue, table or figure from the page. Take the available size from a probe instead and emit the block directly in a `context`. Tried by hand on the emitted files, together with the SC3 fix: replace each `layout(typsphinx-area => {` with `(f => { place(layout(size => [#metadata(size) <typsphinx-area>])); context f(query(selector(<typsphinx-area>).before(here())).last().value) })(typsphinx-area => {`; the closing text stays as it is. With that all footnote pages (six documents, 34 positions each) and the note and table pages of the two template projects are identical to the base, ten tall documents are identical to the current output, and there is no new Typst warning. One other document, a captioned table in a list item, differed from the current output by a one-pixel antialiasing dot on the first page that differs. Another form is fine if it meets the same comparison. Add gate pages for a note and a captioned table with footnotes, swept over the positions near a page end, and for a template with figure and table spacing and with a floating figure, each compared with the bare form.

## Log

- 2026-12-23 — created by dispatch_driver.py fix-tasks from wave 1 cycle 2
