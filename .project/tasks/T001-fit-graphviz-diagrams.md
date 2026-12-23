---
id: T001
title: Scale Graphviz diagrams that do not fit down to the space they are in
wave: 1
deps: []
status: done
agent: build_T001
base: 19e35fab73a9fe32f0f795515acbe6e3200fa8a9
worktree: null
task_branch: null
files:
  - typsphinx/translator.py
  - tests/test_graphviz_fit_render_gate.py
  - tests/fixtures/graphviz_fit_render_gate
  - tests/test_graphviz_render_gate.py
  - tests/test_graphviz_docs_gate.py
  - tests/test_graphviz_malformed_dot_gate.py
  - tests/test_diagraph_escaping_render_gate.py
  - tests/test_inline_image_visibility_render_gate.py
  - tests/test_translator.py
  - docs/source/user_guide/diagrams.rst
  - CHANGELOG.md
  - CLAUDE.md
  - typsphinx/templates/README.md
---

# T001 — Scale Graphviz diagrams that do not fit down to the space they are in

## Context

`visit_graphviz` in `typsphinx/translator.py` emits `render("<dot>"{params})` from
`@preview/diagraph`, with no size, so diagraph draws the diagram at its natural size. A diagram
wider than the text area is cut at the page edge, on both sides when it has a caption, and one
taller than the page is cut at the bottom. The build exits 0 with no warning. Sphinx's LaTeX
output scales such an image down with its proportions kept and never enlarges one.

## Approach

- Decide the size in Typst, when the document is compiled; the translator cannot know the size of a diagram. Measured with typst 0.15 and diagraph 0.3.7: a `layout(size => { ... })` callback that calls `measure()` on the rendered diagram and scales by `calc.min(1, size.width / width, size.height / height)` works in body text, a list item, a quote, a bordered block, a `1fr` table cell and a figure, with no compiler warning. `layout()` reports the full height of the page's text area, not the height left on the page. Another form is acceptable if it meets every criterion.
- Several existing gates require exactly one `render("` call per diagram in the emitted content file. Emit the DOT source once, for example by binding the rendered diagram to a variable and scaling that with `scale(..., reflow: true)`.
- Use only what the emitted files already import. A project can replace `deps.typ` through `typst_dependencies`, so do not add or require a new export there, and do not change `typsphinx/typst_deps.py`.
- A caption is rendered below the diagram, in `depart_figure`, after `visit_graphviz` has run. Scaling to the full text height pushes the caption into the bottom margin, so the height available to a captioned diagram must leave out the measured caption and the figure's gap. The caption can wrap, so measure it at the width it is laid out in. Do not duplicate labels or footnotes when measuring.
- `visit_graphviz` emits inside a `figure(...)` argument list when `self.in_figure` is true and as a statement otherwise; keep both valid, and keep separators and anchors as they are. A `:name:` anchor and `:numref:` must still resolve.
- An unlimited dimension must not divide by zero or scale to nothing: guard an infinite or zero size, for example in an `auto` table column.
- A diagram whose size equals the available size is not scaled. Guard against floating-point noise in that comparison without shrinking a diagram that fits.
- The new gate must inspect the result, not only compile success. Build with `sys.executable -m sphinx -b typstpdf` as the other `tests/test_*_gate.py` files do, then measure rendered pages (typst-py PNG export with Pillow, both in the `dev` extra; `tests/test_inline_image_visibility_render_gate.py` is a recent model) or extracted text. Give the first and last node of each diagram a fill colour that occurs nowhere else, and check that both are present, inside the text area, and in proportion.
- Existing tests may be changed only where they pin the exact emitted text of a diagram call. Keep what each one proves, and name every changed assertion in the task Log.
- `docs/source/user_guide/diagrams.rst`: add a short section on size: a diagram that does not fit is scaled down, a very large diagram therefore gets very small text, there is no warning, and splitting the graph or using `rankdir` helps. `tests/test_graphviz_docs_gate.py` allows one rendered diagram on that page, so add no second one.
- `CLAUDE.md`: correct only the sentence about `tests/roots/`; a few tests reach `test-basic` by its explicit path, and none takes the `rootdir` fixture. Check that against the tests. Leave the macOS CI wording alone; it belongs to #239.
- `typsphinx/templates/README.md`: the built-in bundle is copied only when a document in the build uses the `"typst"` key. Correct the two statements that say every build.
- Out of scope: #235 to #239, `:align:`, external `.dot` files, enlarging, a minimum size, a warning, version bumps.
- Tests run on Windows too: read text with an explicit utf-8 encoding, assume no path separator, need no `dot` binary, and assert no locale-dependent warning text.
- Write code, comments, tests and documentation in English. The changelog entry goes under `## [Unreleased]`, `### Fixed`, readable by a user who does not know the internals.

## Interface contract

- None

## Intent coverage

- SC1
- SC2
- SC3
- SC4
- SC5
- SC6

## Acceptance criteria

1. SC1: a test proves that a diagram naturally wider than the text area is whole in the PDF: its first and last nodes are visible inside the text area, its width is at most the text width, and its proportions match the natural ones.
2. SC2: tests prove the same, against the width of the container, for a too-wide diagram with a `:caption:`, in a bullet list item, in a block quote, in an admonition and in a `list-table` cell.
3. SC3: tests prove that a diagram naturally taller than the text area is whole on one page with its proportions kept, without a caption, with a one-line caption and with a caption that wraps to three lines; in the captioned cases the whole caption is inside the text area of the same page.
4. SC4: a test proves that diagrams that fit, plain and captioned, and one whose natural width equals the available width, render at the same position and size as the bare `render(...)` call did, and are not enlarged.
5. SC5: `docs/source/user_guide/diagrams.rst` states that a diagram that does not fit is scaled down, that a very large one gets very small text, and that no warning is given; `CHANGELOG.md` has an entry for the change under `## [Unreleased]`.
6. SC6: `CLAUDE.md` no longer says that tests take the `rootdir` fixture to reach `test-basic`, and `typsphinx/templates/README.md` says that the built-in bundle is copied only in builds that use it.
7. A test builds a too-wide diagram with a `typst_dependencies` file that exports only what the generated one exports today, and it succeeds.
8. `:numref:` to a captioned diagram, `:layout:` and `:alt:` still work, as the existing gates prove.
9. The new gate file fails against the base `typsphinx/translator.py` and passes with the change.
10. black, ruff and mypy are clean.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run python -c "import PIL.Image, typst, pypdf" && uv run black --check typsphinx tests && uv run ruff check typsphinx tests && uv run mypy typsphinx/ && sed -n '/^## \[Unreleased\]/,/^## \[1\.0\.0\]/p' CHANGELOG.md | grep -qi 'graphviz' && grep -qi 'scaled down' docs/source/user_guide/diagrams.rst && ! grep -q 'take the `rootdir` fixture' CLAUDE.md && ! grep -q 'on every build' typsphinx/templates/README.md && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_graphviz_fit_render_gate.py tests/test_graphviz_render_gate.py tests/test_graphviz_docs_gate.py tests/test_graphviz_malformed_dot_gate.py tests/test_graphviz_external_dot_gate.py tests/test_diagraph_escaping_render_gate.py tests/test_inline_image_visibility_render_gate.py tests/test_translator.py tests/test_deps_output_gate.py tests/test_changelog_page_gate.py tests/test_release_1_0_0_docs_gate.py tests/test_toolchain_config_gate.py && cp typsphinx/translator.py /tmp/m002-t001-translator.$$ && git show a931449a4c0f91198aa689811fc00d8f50c40d84:typsphinx/translator.py > typsphinx/translator.py && { rc=0; LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_graphviz_fit_render_gate.py || rc=$?; cp /tmp/m002-t001-translator.$$ typsphinx/translator.py; rm -f /tmp/m002-t001-translator.$$; test "$rc" -eq 1; }
```

Heavy: no

## Log

- 2026-12-24: planned from INTENT.md SC1–SC6; no implementation yet.

- 2026-12-24 build_T001: implemented. `visit_graphviz` wraps the one `render()` call in a `layout()` callback that measures the diagram and scales it down when it is too wide or too tall. For a captioned diagram the call is held until `depart_figure`, which binds the caption to a variable and leaves out the measured height of the rest of the figure (caption, number, gap).
  - Changed assertion (one): `test_caption_renders_as_figure_caption` in `tests/test_graphviz_render_gate.py` pinned `caption: {text("...")}`; it now requires `let caption = {text("...")}` and `caption: caption` in the figure.
  - Pages checked by eye against the base: wide, tall, both, captioned (1 and 3 lines), list, quote, admonition, table, nested, after a heading, `:align:`, caption with footnote, reference and target; also templates with a floating figure, a top caption, two columns, an unlimited page height and a figure show rule. No new Typst warning.
  - Limit, not a regression: a diagram about as tall as the page inside an admonition is still cut at the bottom, because gentle-clues keeps the block on one page and `layout()` does not report the height the title and other text take. The base cuts it too. Documented in `diagrams.rst`.
  - Defect already on the base, left alone because Approach says to keep separators: an uncaptioned diagram after text in the same list item (or after text in a figure legend) aborts the compile with `expected semicolon or line break`. A diagram that is first in the item, or that has a caption, works.
  - A captioned diagram in a table cell still fails to compile, as on the base (#238).
- 2026-12-24 build_T001: Verify command (dispatch_driver) result: pass exit 0; the new gate passes with the change and fails on the base translator. black, ruff, mypy clean.
- 2026-12-24 Orchestrator answer: the uncaptioned diagram after text in a list item is in scope, because INTENT.md SC2 requires a too-wide diagram to be whole "in a bullet list item", and text followed by a diagram is the ordinary form of that. "Keep separators as they are" meant not disturbing working output. Fix it, extend the gate, keep the legend case if the same fix covers it, adjust the CHANGELOG; the admonition limit stays as documented.
- 2026-12-24 build_T001: done; this replaces the "left alone" entry above. `visit_graphviz` now follows the list-item separator protocol for uncaptioned diagrams. Checked after text, after a `:name:` anchor and a propagated target, before and after a second diagram, before a nested list and before text. The legend uses the same protocol, so the same fix covers it. In the exploratory page comparison only the cases that used to abort changed. New gate documents: `wide_list_text`, `list_siblings`, `legend`.
  - Not in scope and unchanged: an inline target's text in a figure caption is missing from the PDF, as on the base.
- 2026-12-24 build_T001: after that fix, Verify command (dispatch_driver): pass, exit 0 (359 passed, 6 skipped; new gate on the base translator: 22 failed). Whole suite: 2115 passed, 7 skipped. black, ruff, mypy clean.
- 2026-12-23 — orchestrator Verify (sidecar gsd-path-verify/task-t001-verify): pass, exit 0; output tail:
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
   + typsphinx==1.0.0 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t001-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  418 files would be left unchanged.
  ```
