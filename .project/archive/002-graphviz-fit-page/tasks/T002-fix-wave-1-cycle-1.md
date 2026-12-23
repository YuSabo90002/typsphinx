---
id: T002
title: Fix wave 1 cycle 1 review findings in T001
wave: 2
deps: [T001]
status: done
agent: build_T002
base: de9e8b0c8028dceeb3872f4491680aef297db5ec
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
- 2026-12-24 build_T002: implemented. A block that contains a drawn graphviz node and that Typst keeps on one page (all `_visit_admonition` types and topics, a captioned table, a figure with the diagram in its legend) is emitted in a `layout()` callback and may break only when its measured height is larger than the page. A table with a diagram measures its header and cell inset and leaves that height out of the room for the diagrams; the header still repeats, unless it alone takes the whole page. Nothing changes in the emitted text without a graphviz node.
  - Beyond (a) to (d), the same defect was found and fixed in captioned tables, in figure legends, and for a diagram in the header row itself. Body text, lists, quotes, sidebars, footnotes, citations, definitions, fields, `py:function` bodies, `deprecated`, containers and `hlist` were already whole, plain and captioned, and are pixel-identical to the previous code.
  - Gate: 10 `tall_*` container documents and `fit_containers` (pixel comparison with bare `render()` calls). 12 of these tests fail on the T001 translator. No existing assertion was changed.
  - Remaining looks, not cut: an admonition whose first content is a page-tall diagram leaves its title alone on the page before the diagram; under a header that takes nearly the whole page a diagram becomes tiny.
  - A replacement `deps.typ` whose clue functions do not accept `breakable` (gentle-clues does) would fail to compile, only for an admonition with a diagram that is too tall for a page.
  - Already on the base and left alone: a footnote in a table caption aborts the compile; an admonition with another one inside shows the inner title.
- 2026-12-24 build_T002: Verify command (dispatch_driver): pass, exit 0. Whole suite: 2151 passed, 7 skipped.
- 2026-12-23 — orchestrator Verify (sidecar gsd-path-verify/task-t002-verify): pass, exit 0; output tail:
  ```
   + sphinxcontrib-bibtex==2.7.0
   + sphinxcontrib-devhelp==2.0.0
   + sphinxcontrib-htmlhelp==2.1.0
   + sphinxcontrib-jsmath==1.0.1
   + sphinxcontrib-qthelp==2.0.0
   + sphinxcontrib-serializinghtml==2.0.0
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
  418 files would be left unchanged.
  ```
