# Review — wave 1, cycle 1

Reviewed HEAD: f6188242f26cbcbd66943e3c857684c74777537d
Review scope: final

Wave verdict: blocked
Cycle: 1
Depth: full
Tasks reviewed: 2

Inspection mode: immutable patch in the supplied combined sidecar. Both tasks have base
88798083714009a9778f99375a544eac6851197d. T002 landed directly on it. T001's parent is the T002 landing;
the two commits share no file, and all seven declared product blobs at the reviewed HEAD equal those of the landing commits.

## T001 — Keep constructs whole in table cells and inline markup valid in every container: fail

- ❌ SC1: the gate proves for every construct listed in SC1, in body and header cells of `list-table` and grid tables, that the build succeeds without a new warning and the text is in the PDF once and in source order; and the same for a footnote in a table caption. — found: a footnote body does not start neutral. `_separate_container` in `typsphinx/translator.py:1867` only saves `table_caption` and `in_thead` (`_CONTAINER_SLOTS`, lines 1837 and 1839) and does not reset them, while `in_table` is reset; so `visit_table` (line 4564) takes the footnote's table for a top-level one and `depart_table` (line 4701) gives it the caption of the outer table. Source: `.. list-table:: Prices [#cap]_ today` with a cell `apple [#cell]_`, where note `cell` holds a paragraph and an uncaptioned `list-table`. The build exits 0 without a warning, but the PDF shows a false `Table 2: Prices 2 today` under the footnote's table, and the caption's footnote `Caption note.` is printed twice (as 2 and 3), so the mark in the real caption is 3. Without a footnote in the caption the outer caption is still printed twice. When the citing cell is a header cell, `in_thead` leaks as well and every row of the footnote's table is written into `table.header(...)`. The gate has no such document, so its 308 tests stay green.
  fix: in `_CONTAINER_START` add `"table_caption": lambda: None`, `"in_thead": bool` and, for the same reason, `"_captioned_diagram": lambda: None` (line 1847), and drop them from `_CONTAINER_SLOTS`; tried in a scratch copy, this gives one caption, one `Caption note.` and no header rows. Add gate documents for a captioned table (footnote in its caption) and for a header cell whose cited footnote holds an uncaptioned table, and check that caption and note occur once.
- ✅ T001/AC2 — recorded Verify: 516 passed; the gate's lists hold all 8 markups and all SC2 containers (`tests/test_container_markup_render_gate.py`, `INLINE_MARKUPS`, `INLINE_CONTAINERS`, `FIELD_NAME_CONTAINERS`). Own generator, 694 pages (10 markups, 24 further containers, neighbours such as math, links, images, literal): 692 build with all words once and in order; the other 2 are author raw code ending in a `//` comment, see warnings.
- ✅ T001/AC3 — gate `inline-target-*` checks text and 6 internal links per container, `empty-targets` the silent ones; own walkthrough followed 6 link annotations to the target positions, see SC3.
- ✅ T001/AC4 — gate `titles-admonition`, `titles-note`, `titles-warning`, `titles-topic`; disabling the title restore in a scratch copy made 7 gate tests fail, these included.
- ✅ T001/AC5 — the task Log records the comparison; repeated independently, see SC5.
- ✅ T001/AC6 — `CHANGELOG.md` lines 30-48, under `## [Unreleased]`, `### Fixed`, cover SC1 to SC4 in user terms.
- ✅ T001/AC7 — E1: every `cell-*` document has a cell with only the construct, an empty cell, and checked neighbours; `cell-without-output` covers comment cells. Recorded Verify passed.
- ✅ T001/AC8 — E3: `inline_case` puts the markup at start, middle, end, alone and between direct neighbours; `chain-*` joins all markups in both orders. Recorded Verify passed.
- ✅ T001/AC9 — E5: `titles-three-levels` and `titles-note-in-admonition`. Recorded Verify passed.
- ✅ T001/AC10 — re-run with the base translator in a scratch copy: 226 failed, 82 passed, as logged. Mutations are caught and named too: duplicated cells 87 failures, dropped footnote bodies 57.
- ✅ T001/AC11 — read every use of `self.body`: `add_text` (line 923) is the only append, `table_cell_content` and `_current_output` are gone, and cell, caption, title, term, definition, citation label and `_capture_children` all swap `self.body`; the Log names the check.
- ✅ T001/AC12 — recorded Verify ran black, ruff and mypy in one `&&` chain, exit 0.
- ✅ T001/IF1 — the contract is None; T001 and T002 share no file.

Warnings (non-blocking):
- A header cell is repeated on each page of a long table, so a label in it exists more than once. A second reference to such a footnote, or a reference to a target, citation, glossary term, function or figure in it, aborts with `label ... occurs multiple times`; a single footnote is printed once per page. Block targets failed the same way before; this is the #237 class (labels in repeated bodies), and the task forbids moving labels. Worth adding to #237.
- An option list in a footnote that is first cited from a definition term aborts (`unexpected comma`), like the excluded definition list; both use the same buffers. It did not build before either.
- A titled admonition in a footnote first cited from a topic title prints Typst source, like the excluded admonition-title case; not a regression.
- An inline raw role that ends in a `//` comment and stands last in a cell still aborts; the code is the author's.
- Rendered pages: the footnote number stands on a line above the note text, as before.

Contract violations (blocking):
- none

## T002 — Move the macOS tests into their own weekly workflow: pass

- ✅ T002/AC1 — `ci.yml` lines 14-19 hold ubuntu and windows only; `macos.yml` lines 8-12 have `schedule` (`17 3 * * 3`) and `workflow_dispatch` only, one `macos-latest` job with `tox -e py314`; `CLAUDE.md` line 88, both workflows' comments and the gate docstring say the same.
- ✅ T002/AC2 — seen again in a scratch copy: macOS back in the matrix 2 failed, `push` added 1 failed, `macos.yml` missing 2 failed, unchanged 6 passed; the Log records each.
- ✅ T002/AC3 — `test_required_check_names_are_unchanged` passed in the recorded Verify; the diff changes no job name.
- ✅ T002/AC4 — both files parse (the gate loads them); the Log records `actionlint` 1.7.12 clean on both through `nix run`; not repeated here.
- ✅ T002/AC5 — recorded Verify: black and ruff clean on the test; the Log records repository-wide black, ruff and mypy clean, and mypy covers no file of this task.
- ✅ T002/IF1 — the contract is None; no shared file.

Warnings (non-blocking):
- The comment at `tests/test_codly2_render_gate.py:23` still says CI runs ubuntu/windows/macos; outside the files named by SC6 and already reported in the Log.

Contract violations (blocking):
- none

## Intent coverage

### SC1 — Inside a table cell, each of these is correct in the PDF: a footnote whose first reference is in the cell, a figure with a caption, a figure with a legend, a captioned `.. graphviz::`, an admonition with a title, a topic, a definition list, an option list, a glossary, a field list, a citation definition, a `py:function` and a `c:function` signature with parameters, a nested table, and a table after a paragraph in a list item. This holds for body and header cells of `list-table` and grid tables. A footnote in a table caption is correct as well.: fail
- ❌ Inside a table cell, each of these is correct in the PDF: a footnote whose first reference is in the cell, a figure with a caption, a figure with a legend, a captioned `.. graphviz::`, an admonition with a title, a topic, a definition list, an option list, a glossary, a field list, a citation definition, a `py:function` and a `c:function` signature with parameters, a nested table, and a table after a paragraph in a list item. This holds for body and header cells of `list-table` and grid tables. A footnote in a table caption is correct as well. — found: a footnote body does not start neutral. `_separate_container` in `typsphinx/translator.py:1867` only saves `table_caption` and `in_thead` (`_CONTAINER_SLOTS`, lines 1837 and 1839) and does not reset them, while `in_table` is reset; so `visit_table` (line 4564) takes the footnote's table for a top-level one and `depart_table` (line 4701) gives it the caption of the outer table. Source: `.. list-table:: Prices [#cap]_ today` with a cell `apple [#cell]_`, where note `cell` holds a paragraph and an uncaptioned `list-table`. The build exits 0 without a warning, but the PDF shows a false `Table 2: Prices 2 today` under the footnote's table, and the caption's footnote `Caption note.` is printed twice (as 2 and 3), so the mark in the real caption is 3. Without a footnote in the caption the outer caption is still printed twice. When the citing cell is a header cell, `in_thead` leaks as well and every row of the footnote's table is written into `table.header(...)`. The gate has no such document, so its 308 tests stay green.
  fix: in `_CONTAINER_START` add `"table_caption": lambda: None`, `"in_thead": bool` and, for the same reason, `"_captioned_diagram": lambda: None` (line 1847), and drop them from `_CONTAINER_SLOTS`; tried in a scratch copy, this gives one caption, one `Caption note.` and no header rows. Add gate documents for a captioned table (footnote in its caption) and for a header cell whose cited footnote holds an uncaptioned table, and check that caption and note occur once.
- ✅ All other parts hold: the gate covers the 15 constructs in 4 cell kinds, and in the walkthrough every construct was whole, in order and inside its cell. E1: the `cell-*` documents of `tests/test_container_markup_render_gate.py` passed in the recorded Verify (516 passed). A footnote body emitted from 28 citing places with 21 kinds of content was compared with the same footnote cited in a paragraph: within the contract, only an uncaptioned table cited from a captioned table or a header cell differs.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf` on an own `list-table` page with all constructs in cells, an empty cell and footnotes in lists, pages rendered to PNG and viewed; then the page with a captioned table and a table in a cell's footnote
- **Observed**: first page set: exit 0, no warning, all constructs complete and inside their cells, notes at the bottom of the page, the empty cell empty and its neighbour intact. Second page: exit 0, but the outer caption also stands under the footnote's table and `Caption note.` is printed twice.

### SC2 — Each of `:sub:`, `:sup:`, a footnote reference, an inline target, `:index:`, `:envvar:`, `:pep:` and an inline raw Typst role is correct in the PDF in each of these containers: paragraph, bullet and enumerated list item, table cell, definition term, classifier, glossary term, field body, `:param:` description, attribution, section heading, rubric, `centered`, `hlist`, figure caption, legend, table caption, the titles of an admonition, a topic and a sidebar, and a sidebar subtitle. Emphasis, strong and literal markup in a field name is correct as well. The exceptions are named under Scope: out.: pass
- ✅ Recorded Verify (516 passed) covers 8 markups x 24 containers x 5 positions and field names; E3: `inline_case` and `chain-*` in the same gate passed, start, middle, end and direct neighbours; own 694-page generator found no lost, doubled or reordered word.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf` on an own page with `:sub:`, `:sup:`, footnote, target, `:envvar:`, `:pep:` and raw role in a paragraph, list item, term, `:param:` description, heading, figure caption and admonition title; text extracted, page viewed as PNG
- **Observed**: exit 0, no warning, every text present in order, subscripts set as subscripts, no Typst code printed. The heading's footnote is repeated on the contents page, which Scope: out leaves to #237.

### SC3 — The text of an inline target is in the PDF in every container of criterion 2, and a reference to it from a paragraph links to it when it stands outside a heading. Targets without text of their own still print nothing.: pass
- ✅ Recorded Verify: `inline-target-*` (text in all containers, 6 internal links each outside headings) and `empty-targets` passed; own walkthrough resolved the links by position.
- **Surface**: typstpdf PDF output
- **Check**: read the link annotations of the walkthrough PDF with `pypdf` and compared each destination with the position of the target text
- **Observed**: the six references (paragraph, list item, term, `:param:`, figure caption, admonition title) lead from page 4 to the x position and line of their own target on page 3; the heading target's text is printed; `:envvar:` and `:pep:` targets print nothing extra and leave no gap.

### SC4 — In an admonition with a title that is nested in another admonition, a note or a topic, every level shows its own title, once.: pass
- ✅ Recorded Verify: `titles-*` passed; E5: `titles-three-levels` and `titles-note-in-admonition` passed; own nested page viewed.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf` on an own page with a titled admonition in a `warning`, a topic and a sidebar, three titled levels, and a note in a titled admonition; page viewed as PNG
- **Observed**: exit 0; `Warning`, `Inner of warning`, `Outer titled`, `Middle titled`, `Deepest titled`, `Note`, `Topic title`, `In topic`, `Side title` and `In sidebar` each once on their own box.

### SC5 — Documents that already built correctly keep their extracted PDF text, white space aside, compared with commit 41b70bebed3dd2ea576d03e05501610404a3b521: the repository's documentation, the examples `examples/basic` and `examples/advanced`, and a probe project with every construct of criteria 1 and 2 in a paragraph or outside a table, as far as it built before.: pass
- ✅ Own comparison with a `git archive` of 41b70bebed3dd2ea576d03e05501610404a3b521: documentation (same doctrees, 310894 characters), `examples/basic` (1925) and `examples/advanced` (8611) are equal without white space. Of 51 pages with the constructs and markups outside tables, 50 are equal and the inline-target page only gains its missing text. Among 211 pages of the own generator that built before, 166 are equal and 45 only gain target or footnote text.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -b typstpdf` with the code before and after on `docs/source`, `examples/basic`, `examples/advanced` and the probe pages, texts from `pdftotext` compared by hash
- **Observed**: all builds exit 0 for the documentation and both examples and their text is equal; no page that was correct before lost or reordered text.

### SC6 — `.github/workflows/ci.yml` has no macOS job. A separate workflow runs the test suite on macOS with Python 3.14 once a week and on manual dispatch, and on no other event. `CLAUDE.md`, the comments in the workflows and `tests/test_ci_matrix_gate.py` describe that arrangement, and a test pins both workflow files.: pass
- ✅ `.github/workflows/ci.yml`, `.github/workflows/macos.yml`, `CLAUDE.md` line 88 and `tests/test_ci_matrix_gate.py` read; recorded Verify: 6 passed; a repository search found no other statement in the named files that puts macOS into the CI matrix.

### SC7 — `CHANGELOG.md` has entries for the fixes of criteria 1 to 4 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals.: pass
- ✅ `CHANGELOG.md` lines 30-48: entries for table cells and captions (SC1), inline markup and field names (SC2), inline target text (SC3) and nested titles (SC4), in user terms.

## Summary for orchestrator

- blocked findings: T001/AC1 and SC1, one defect in `typsphinx/translator.py` (`_CONTAINER_START`), with a regression case for `tests/test_container_markup_render_gate.py`
- repeat offenders: none
- warnings worth a human eye: references into the repeated header of a table longer than a page abort (belongs to #237)
