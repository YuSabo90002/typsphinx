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

1. In the PDF, a diagram whose natural height is larger than the text height is shown whole on one page, with its proportions unchanged. When it has a `:caption:`, including one that wraps to three lines, the diagram and the whole caption are inside the text area of that same page.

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
- In the PDF, a diagram whose natural height is larger than the text height is shown whole on one page, with its proportions unchanged. When it has a `:caption:`, including one that wraps to three lines, the diagram and the whole caption are inside the text area of that same page. — found: whole in body text, a list item and a quote, but not in an admonition or under a tall table header. (a) A 26-node chain in `.. note::` with nothing else in it loses most of its last node (3pt of 12pt visible). (b) With one five-line paragraph before it, node 22 is cut, and nodes 23 to 25 and the text after the diagram are missing. (c) The chain in a note with a caption that wraps to four lines there loses the last caption line, which is also what N2 forbids. (d) In a `list-table` cell whose header row is ten lines high, the last nodes run off the paper. The build exits 0 without a warning each time. `typsphinx/translator.py:7273` takes `size.height`, the full page height, as the room, and `_visit_admonition` (`typsphinx/translator.py:6649`) opens a gentle-clues block that does not break and clips. The base cuts these too, so this is not a regression, but SC3 has no exception for containers, no numbered correction adds one, and the paragraph in `docs/source/user_guide/diagrams.rst` cannot waive a criterion; (d) is not documented at all. fix: for an admonition that contains a graphviz node, bind its body and emit the clue inside `layout(area => ...)` with `breakable: measure(width: area.width, clue).height > area.height`, so only a clue that cannot fit on a page may break. Tried by hand on the emitted files of (b), (c) and a topic: the whole diagram and whole caption land on one page, with no Typst warning. Check that labels and footnotes in the body are not duplicated, that clues that fit are pixel-identical, and nested clues. For (d), reserve the height of the repeated header, or do not repeat it when the cell holds a diagram that needs the room. Add gate pages for (a) to (d) and remove the limitation from `diagrams.rst`. The alternative is a user ruling through define that narrows SC3 in `## Corrections`.

## Log

- 2026-12-23 — created by dispatch_driver.py fix-tasks from wave 1 cycle 1
