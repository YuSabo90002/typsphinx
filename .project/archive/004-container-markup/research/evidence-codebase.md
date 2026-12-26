# Evidence — codebase

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-26
Checks run: all against the assigned sidecar at `41b70bebed3dd2ea576d03e05501610404a3b521`, `LC_ALL=C`
- `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked` → succeeded
- Probe ISSUES: 35 one-page projects, every example of #194, #235-#238 → results below
- Probe INLINE: 6550 pages = 40 inline markups x 55 containers x 3 positions (between text, first, twice), built with the `typst` builder, compiled with typst-py, PDF text checked for every marker and its order → 501 compile failures, 158 silent losses (the `:eq:` rows are left out: their order check gave false alarms)
- Probe BLOCK: 2756 pages = block constructs x 20 containers (list-table, grid, header, captioned, nested cells, lists, notes, ...) x 2 positions; 104 pages were invalid reST → 319 compile failures, 16 silent losses, 19 wrong order in the remaining 2652
- Probes EXTRA (22 pages: labels, captions, parsed-literal) and DEEP (15 pages: nesting) → results below
- Throwaway prototypes in a scratch copy, not in the sidecar: A buffer routing, B separators, C heading labels and image anchor, D nested admonition titles. Each was run through the probes and through the existing suite (`pytest`, 202 modules in 15 batches): unpatched, A, B, C, D and ABCD all gave 2172 passed, 10 skipped, 0 failed. Control: a deliberate break of `visit_block_quote` in the same setup gave 7 failed and 6 errors, so the suite did exercise the patched copy
- `gh api` read-only: branch protection, rulesets, runs and jobs of `ci.yml`

## Map

- **Stack**: Python >=3.12; Sphinx >=9.1,<10; docutils >=0.21,<0.23; typst >=0.15,<0.16. Sidecar: Python 3.14.4, Sphinx 9.1.1, docutils 0.22.4, typst 0.15.2. uv, tox, black, ruff, mypy. Package version 1.0.0.
- **Entry points**: `sphinx.builders` entry points `typst` and `typstpdf`; `typsphinx/__init__.py` `setup(app)`.
- **Architecture**: `builder.py` drives writing, asset copy and PDF compile; `writer.py` writes one content file per docname and one wrapper per `typst_documents` entry; `translator.py` (8952 of 14449 package lines) turns each docutils node into Typst code mode; `template_engine.py`/`template_registry.py` wrap it; `typst_deps.py` holds the `@preview` pins. The default template calls `outline()`, which renders every heading body a second time.
- **Conventions**: `visit_*`/`depart_*` pairs with separator state in instance flags; leaf visitors raise `SkipNode`; labels go through `_namespace_label`, strings through `escape_typst_string`. Tests are mostly `tests/test_*_gate.py` building a project from `tests/fixtures/` in a subprocess. User-visible fixes get an entry under `## [Unreleased]` / `### Fixed` in `CHANGELOG.md`. Pipeline commits: `T###: ...`, `build: ...`, `ship: ...`.
- **Maturity**: released 1.0.0; 202 test modules, 175 fixture entries. No test puts `:sub:`/`:sup:`, an inline raw typst role, or an inline target (other than one graphviz caption) through a real build.
- **Recent activity**: M001 inline images (PR #234), M002 graphviz fit (PR #240), M003 Open Graph metadata for the docs (PR #241). Unreleased fixes are accumulating in `CHANGELOG.md`.

## Reference: how separators are decided

An inline visitor has to take part in three protocols (`translator.py`):

| Protocol | Active when | Emits | Helpers |
|---|---|---|---|
| paragraph | `in_paragraph` (paragraph, figure caption, line block) | newline | `_add_paragraph_separator` 957 |
| concat | a flag of `_CONCAT_CONTEXTS` (~1700): desc parameter, link body, term/classifier, collapsed field body, attribution, production | ` + ` | leaf: `_emit_inline_concat_separator` 1719 + `_mark_inline_concat_content` 1734; element with children: `_enter_`/`_exit_inline_concat_element` 1747/1775 |
| list item | `in_list_item` and `list_item_needs_separator`; also switched on inside emph/strong, headings, table captions, legends, rubrics, centered, desc signatures, titles of admonition/topic/sidebar | newline | inline checks in each visitor |

Visitors that skip part of the protocol:

| Visitor | Skips |
|---|---|
| `visit_subscript` 2243, `visit_superscript` 2283 | concat and list item, on both sides; children also inherit the outer concat flag (`sub( + text("2"))`) |
| `visit_footnote_reference` 3612 | concat; the note body inherits the outer container's flags |
| `visit_target` 5270 | paragraph and concat; also drops its children |
| `visit_raw` 1643 | all three |
| `visit_field_name` 8364 | opens `strong(` without any separator context for its children |

## Reference: how output is buffered

`add_text` (911) and `_current_output` (6298) write to `self.table_cell_content` while `in_table` is set, otherwise to `self.body`. A visitor that swaps only `self.body` therefore captures nothing inside a table.

| Site | Lines | Safe in a cell? |
|---|---|---|
| `visit_title`/`depart_title`, admonition and topic titles | 1230-1231, 1297-1300 | no; in a cell it never gets there: `if self.in_table` (1189) treats any title as the table's caption |
| `depart_title`, contents topic | 1229, 1309 (`body.insert`) | no |
| `visit_term`/`depart_term` | 2870-2872, 2908 | no |
| `visit_definition`/`depart_definition`, also used by `visit_description` (3139) | 2932-2939, 2956-2959 | no |
| `visit_caption`/`depart_caption` (figure, captioned graphviz) | 3478-3479, 3509-3512 | no |
| `visit_footnote_reference` | 3688-3689, 3707-3708 | no |
| `visit_citation` (label) | 4199-4200, 4207-4208 | no |
| `_capture_children` (classifier 3033, production 3201) | 2997-3011 | yes, swaps both |
| Table: caption 1191/1288, nested push 4532-4533, `visit_entry` 4966, `depart_entry` 4985/5005, `depart_table` 4773/4779 | | the cell buffer itself |

Direct `self.body.append` calls that bypass `add_text`: `visit_table` 4514, `visit_desc_parameterlist` 8124/8127, `depart_desc_parameterlist` 8139-8140, `depart_desc_parameter` 8169, `visit_rubric` 8554-8565. Code that compares `self.body` identity or length: `depart_desc` 7652-7658, `depart_desc_content` 7995-8001, guarded by `not self.in_table`.

Single-slot state that nesting overwrites: `_pending_admonition_title`/`_custom_admonition_title` (6703-6719), `current_term_buffer` (2871).

## Finding: Issue #194 no longer reproduces

- **Claim**: Option lists, classifiers, `productionlist`, and `hlist`, `sidebar`, `centered`, `acks` and type parameters all build with their text present and without an `unknown node type` warning.
- **Source**: probe ISSUES, 8 of 8 pages ok; visitors at `translator.py` 3014, 3051-3156, 3209, 6308-6438, 8225-8276.
- **Confidence**: high
- **Why it matters here**: it needs closing, not work. Option lists and glossaries still break inside table cells, but through the cause of #238.

## Finding: #238 is one defect, and one routing change removes all of its failures

- **Claim**: Every table-cell failure found comes from the two output destinations. Prototype A gives cells the same buffer as everything else (`visit_entry` and the table caption swap `self.body`; `add_text` always writes to `self.body`; `visit_title` tests for a table parent instead of `in_table`). It removed every cell-only failure in probe BLOCK.
- **Source**: BLOCK before and after. Prototype A adds or changes 15 lines, breaks no existing test, and leaves the PDF text of all 2281 pages that already worked unchanged (emitted Typst differs in 19, all rubrics in cells).
- **Confidence**: high
- **Why it matters here**: patching the four reported constructs one by one would leave the ones below broken. The issue's hint (`_capture_children` swaps both) fixes a site at a time; the routing change makes the mistake impossible.

Additional cell failures not in #238, same cause:

| Construct in a cell | Result |
|---|---|
| `py:function`, `c:function` and other signatures with parameters | `expected semicolon or line break` (parentheses land before the table) |
| Glossary | same error |
| Citation definition | `unexpected argument` |
| Captioned graphviz, figure with legend | `expected comma`, `expected semicolon or line break` |
| Option list | **builds, but the description is printed before its option** and the entry is empty |
| Footnote in a table caption, or in a list or field list in a cell | `unexpected argument` |
| Table after a paragraph in a list item, inside a cell or in a cell's list | `expected semicolon or line break`, `unexpected argument` |

Plain and header cells, list and grid tables, captioned and nested tables behave the same.

## Finding: #236 is correct for failures, but inline targets also lose their text everywhere

- **Claim**: The text of an inline target (``_`name` ``) never reaches the PDF, in any container, including the paragraph that the issue lists as working. The build succeeds with no warning.
- **Source**: `visit_target` ends in an unconditional `raise nodes.SkipNode` with the comment "target is typically empty" (5345-5346). ``a _`tt` b`` in a paragraph emits `text("a ")`, the anchor, `text(" b")`. Probe INLINE: 83 cells lost the text, the other cells failed to compile.
- **Confidence**: high
- **Why it matters here**: silent content loss in ordinary prose, worse than the crash the issue reports, and in no issue. The earlier map (002) recorded these pages as passing because it checked only that they built. No test pins the loss.

## Finding: The separator defect covers more markup and more containers than #236 lists

- **Claim**: The failures follow the protocol table above.
- **Source**: probe INLINE, containers grouped by cause:

| Markup | Fails in |
|---|---|
| `:sub:`, `:sup:` | term, classifier, glossary term, field body, `:param:`, attribution, list items (all kinds, also in cells), heading, rubric, centered, hlist, legend, table caption, titles of admonition, topic and sidebar, sidebar subtitle |
| Footnote reference | term, classifier, glossary term, field body, `:param:`, attribution (table cells and captions: see #238) |
| Inline target; also `:index:`, `:envvar:`, `:pep:` (they put a target in front of their text) | term, classifier, glossary term, field body, `:param:`, attribution |
| Inline raw typst role | every container, paragraphs included, as soon as text precedes it; as a block after text in a list item or legend too |
| Any markup in a field name (`:a *b*: x`) | always: `expected comma` |

- **Confidence**: high
- **Why it matters here**: `:param x: see :envvar:`Y`` and `:pep:` in a parameter description are common in API documentation and abort the build today. Text, emphasis, strong, literal, math, links, images, abbreviations, `:kbd:`, `:guilabel:`, `:menuselection:`, `:file:`, `:samp:`, `:download:` and substitutions work everywhere except in field names and the literal contexts below.

Prototype B (56 lines: enter/exit form for sub/sup, leaf form for footnotes, targets and raw, a concat context for field names, isolated state for the footnote body, target children kept) together with A, C and D cut INLINE failures and losses from 659 to 54. Of those 54, 48 are literal contexts (#235), 5 are repeated footnotes in headings (below), and 1 was a slip in the prototype (a list-item newline emitted before ` + ` in a field inside a list item). No PDF text of a page that already worked changed.

## Finding: #237 is correct; heading labels, caption labels and repeated footnotes are three separate cases

- **Claim**: In a heading, any label is written twice as soon as the outline renders the body. A reference to it aborts the build.
- **Source**: probes ISSUES and EXTRA plus direct typst-py tests. Fails: inline target and image with a reference; **a citation in a heading, always**, because the bibliography links back to it (`label ... id1 occurs multiple times`); a footnote used in a heading and again elsewhere. An unreferenced duplicate compiles.
- **Confidence**: high
- **Why it matters here**: the fix belongs to every label written inside a heading, not to `visit_image`.

Where labels are written: `_emit_id_anchors` 969 (blocks, images), `visit_target` 5339 and 5297 (`#label` after a link), `visit_reference`/`depart_reference` own anchor 6107/6273, `visit_footnote_reference` 3680/3711, `visit_math` 6564, `depart_term` 2912, `depart_title` 1323-1327.

Placements tested:

| Placement | Labels in the document |
|---|---|
| inside the heading body | 2 (outline + heading) |
| directly after the heading, as `[#metadata(none) <id>]` | 1; `depart_title` already does this for a section's extra ids |
| before the heading | 1, but may be left on the previous page (not tested) |
| inside a figure caption | 1 with the default template; 2 when a user template has `outline(target: figure)` |
| inside the figure body | 1 |

Prototype C (22 lines) collects labels while a heading is open and writes them after it; it fixes targets, images and citations. Not handled in captions with a user's list of figures.

## Finding: The legend and caption half of #237 is one condition

- **Claim**: `visit_image` skips the anchor for every image while `in_figure` is set (5183). Only the figure's own image needs that. A block target before an image in a legend (`.. _im:`) fails the same way.
- **Source**: probes ISSUES `i237leg` and EXTRA `imgtgtleg`; both build when the condition tests for a figure parent.
- **Confidence**: high
- **Why it matters here**: small and independent of the heading half.

## Finding: A footnote in a heading is printed in the table of contents too

- **Claim**: The outline repeats the footnote: its text appears at the bottom of the contents page as note 1 and again under the heading as note 2.
- **Source**: page text of the probe page `heading-fn-mid`; reproduced in plain Typst. Writing `footnote(<label>)` in the heading and the definition directly after it inside `hide()` gave one note, numbered 1 in both places, and allowed later references.
- **Confidence**: high for the defect; medium for the workaround (tested on one page only)
- **Why it matters here**: in no issue. Moving labels out of the heading does not solve it: a footnote's label must sit on the footnote.

## Finding: #235 is one case of a general loss in literal contexts

- **Claim**: `parsed-literal` and code-block captions are written from plain text, so everything but the text is dropped without a warning.
- **Source**: `visit_literal_block` 2580-2616 (`node.astext()`, `SkipNode`) and `visit_container` 1463 (`child.astext()`). Probe EXTRA `plall` emits `raw("B E L H2O W 1 x i R")`.

| In parsed-literal or code caption | Result |
|---|---|
| Image | its substitution name |
| Footnote reference | the bare number; the note text is nowhere in the PDF |
| `:abbr:` | explanation lost |
| Bold, emphasis, sub/sup, links, cross-references | plain text, formatting and link lost |
| Inline target that is referenced elsewhere | build aborts: `label ... does not exist` |

- **Confidence**: high
- **Why it matters here**: the CHANGELOG for codly 2 documents "its inline markup is flattened", so rendering would reverse a stated choice. Only images, footnotes and `:abbr:` lose content; the rest loses formatting.

Two ways, very different in size:
- Warn when a literal block or code caption holds an image, footnote reference or target. Small, output unchanged. An abort on a referenced target remains unless its anchor is emitted.
- Render: `codly.new` takes a raw block, which cannot hold images. A `block({...})` of inline `raw("...")` pieces with `box(image())`, `strong`, `sub`, `link` and `footnote` compiled and kept newlines and indentation in a plain Typst test, but loses codly's look. Only blocks with a non-text child would need it; other code blocks stay as they are. Pinned by `test_parsed_literal_children_are_flattened`.

## Finding: Nested admonitions overwrite the outer title

- **Claim**: A titled `.. admonition::` inside another admonition, note or topic replaces the outer title: `.. warning::` around an admonition "QB" prints "QB" twice and "Warning" never. The build succeeds.
- **Source**: probe DEEP `noteadm`, `admT3`. `_pending_admonition_title` and `_custom_admonition_title` are single values (6703-6719, 6758-6766). Saving and restoring them (prototype D, 2 lines) fixes it.
- **Confidence**: high
- **Why it matters here**: silent, in no issue, and in code next to #238. Two rarer nestings: a definition list inside a footnote that is first referenced from a term fails (`unexpected comma`), and an admonition inside a footnote referenced from an admonition title prints Typst source as text.

## Finding: #239 reproduces, and required checks are not affected by moving the lane

- **Claim**: A run whose macOS job never gets a runner concludes `failure`. The macOS check is not required.
- **Source**: run 51441334633 (2026-12-23, M002 PR): macOS job `cancelled`, 0 steps, 15 minutes, run `failure`; four more in the issue. Runs whose macOS job got a runner are green (latest `main`, 51808990995). Protection on `main` requires ubuntu py3.12 and py3.13, lint, type, coverage and package build; no rulesets.
- **Confidence**: high
- **Why it matters here**: job-level `continue-on-error` cannot be made to cover this. The cheapest correct fix is to take macOS out of `ci.yml` and give it its own workflow, weekly plus `workflow_dispatch` (`drift.yml` is a model). Its red runs then never touch the `ci.yml` run or the README badge. A separate workflow on push and pull request would keep the badge green but still mark commits red.

Must change together: `ci.yml` 14-19, 23-29 (matrix), 54-57 (comment); `tests/test_ci_matrix_gate.py` (docstring, `EXPECTED_TEST_JOB_NAMES`, "exactly seven", the `continue-on-error` test); `CLAUDE.md` 88. The gate reads only `ci.yml`, so the new file needs its own check. It was an owner ruling (M014) that the lane stays in the matrix. A schedule or first dispatch needs the file on `main`, so the new workflow cannot be shown working before integration.

## Finding: No existing test pins the broken output

- **Claim**: Prototypes A, B, C, D and all four together pass the whole suite unchanged.
- **Source**: test runs listed at the top.
- **Confidence**: high
- **Why it matters here**: a fix does not have to rewrite tests, and the suite would not have caught these defects either. Tests that constrain the shape near these visitors: `tests/test_translator.py` 673-706 (`sub(text("2"))` with direct visitor calls), 1408 (parsed-literal flattened), 1933 (`[#metadata(none) <my-label>]`), 2320-2480 (raw passthrough); `tests/test_footnotes.py` 86-149 (definition and reuse form); goldens in `tests/test_inline_image_separator_render_gate.py`; `tests/test_nested_table_render_gate.py`, `tests/test_table_in_list_item_render_gate.py`, `tests/test_captioned_table_propagated_target_render_gate.py`, `tests/test_desc_break_marker_buffer_swap_gate.py` (buffer behaviour).

## Finding: Size and grouping

- **Claim**: The issues reduce to five causes.
- **Source**: prototypes above; line counts are prototype sizes, without tests, docs or comments.

| Cause | Covers | Size | Touches |
|---|---|---|---|
| Two output buffers | #238 and all other cell failures | ~15 lines | `add_text`, table and title visitors |
| Separator protocol skipped | #236, inline target text, raw role, field names | ~55 lines | sub/sup, footnote, target, raw, field name |
| Labels inside repeated bodies | #237, citations in headings | ~20 lines; footnotes in headings extra | title, target, reference, image |
| Literal contexts flattened | #235 | warning: small; rendering: medium | literal block, container |
| CI lane | #239 | small | `ci.yml`, new workflow, gate test, `CLAUDE.md` |

- **Confidence**: medium (sizes are estimates)
- **Why it matters here**: the first two share `visit_footnote_reference` and one test matrix, so they fit one task. #239 shares no file with it and can run beside it. #237 and #235 also edit `translator.py`, so they cannot run in parallel with that task.

Suggested grouping:
1. This milestone: task 1 = #238 + #236 with the silent losses found next to them (target text, nested admonition title); task 2 = #239. Close #194.
2. Next milestone: #237 with footnotes in headings, then #235, one after the other.

Risks: a criterion that says "in containers" covers all of them (lesson from 002), so list the containers or adopt the matrix as the test; isolating the footnote body changes emitted Typst for notes referenced from lists (`par({...})` instead of `parbreak()`), which left the PDF text unchanged but was not compared visually; keep `in_table` as a flag, since `visit_literal` (2178) uses it for line breaks in cells.

## Apparent intent

- Inference: the owner is working through rendering gaps found while fixing earlier ones — based on #235-#238 being filed from M001's probes and referring to PR #234.
- Inference: silent loss counts as a defect of its own — based on #235's and #238's expected behaviour.

## Open questions for define

- Which issues are in this milestone, and does the suggested grouping hold?
- Are the unreported losses in scope: inline target text, nested admonition titles, option lists and signatures in cells, footnotes repeated in the contents page?
- #236: every container and markup in the tables above, or only the reported ones?
- #235: render the markup (losing codly's look for those blocks) or warn? Same answer for code-block captions?
- #237: must it also hold when a user's template has a list of figures?
- #239: may macOS leave the CI matrix, against the M014 ruling? Weekly plus manual, or removed?
- Should the unreleased fixes go out as 1.0.1?

## Blocked areas

- A macOS job that gets a runner and then fails: not observed since the setting was added.
- Page appearance: checked through extracted text and order, not visually.
- MyST sources: not part of the matrix; #237's MyST examples were covered by their reST equivalents only.
