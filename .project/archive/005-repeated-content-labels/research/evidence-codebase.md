# Evidence — codebase

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-26
Checks run: all against the assigned sidecar at `2515f8694161bb38daeacd44c0abc84bf398d23d`, or a scratch copy of it; `LC_ALL=C`
- `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked` → succeeded
- Probe LABELS: 688 pages (12 inline kinds x 20 containers, 16 block kinds x 9 cell kinds, with and without a reference), each compiled with 3 templates = 2064 PDFs; text, note count and link destinations checked → HEAD: 584 abort, 88 print a note more than once; prototype: 0 and 0
- Probe NOTES: 432 pages = 24 places that cite a footnote x 18 note contents, compared with the same note cited in a paragraph → HEAD: 29 abort, 4 lose the entry, 3 print Typst source, 1 aborts on the document label it cut out; prototype: all equal
- Probe MYST: 49 pages (7 inline kinds x 7 containers) → 19 abort at HEAD, 14 with the prototype (see "ids on MyST spans")
- Probe TYPST: plain Typst sweeps with typst-py: 2125 heading positions near a page end (5 page or heading styles), about 270 table positions, PDF/UA-1 and PDF/A-3a export
- Prototype P (scratch only), whole suite `ls tests/test_*.py | xargs -P 4 -n 25 pytest`: 6 failures. 3 are explained by the change (see "Tests"); the other 3 (`test_release_*_docs_gate.py` dates) come from the copy having no Git history and pass in the sidecar. After that run one line changed (note before a table without `place`); probes and 4 related modules were repeated, the whole suite was not
- Sidecar at HEAD: the 5 modules with failures above → 346 passed. The whole suite was not run on unchanged HEAD

## Map

- **Stack**: Python >=3.12; Sphinx 9.1.1, docutils 0.22.4, typst-py 0.15.x in the sidecar (Python 3.14). uv, tox, black, ruff, mypy. Package version 1.0.0.
- **Entry points**: `sphinx.builders` entry points `typst` and `typstpdf`; `typsphinx/__init__.py` `setup(app)`.
- **Architecture**: `builder.py` writes files and compiles PDFs; `writer.py` writes one content file per document and one wrapper per `typst_documents` entry; `translator.py` (8888 of 14385 package lines) turns nodes into Typst code; `template_engine.py`/`template_registry.py` wrap it; `typst_deps.py` holds the package pins. Both builders write the same `.typ`, so the plain `typst` builder has every defect below; it only shows when the user compiles.
- **Conventions**: `visit_*`/`depart_*` pairs with state in instance attributes; since M004 `add_text` always writes to `self.body`, and a footnote body runs inside `_separate_container` (1868). Tests are mostly `tests/test_*_gate.py`. Fixes get an entry under `## [Unreleased]` / `### Fixed` in `CHANGELOG.md`.
- **Maturity**: released 1.0.0; 203 test modules.
- **Recent activity**: M001-M004, all rendering fixes in `translator.py` except M003. Fixes collect unreleased in `CHANGELOG.md`.

## Reference: where labels are written (`translator.py` at HEAD)

| Label of | Site |
|---|---|
| Block targets, `:name:`, images, block math, rubrics, admonitions, ... | `_emit_id_anchors` 967 |
| Section (first id on the heading, others after it) | `depart_title` 1296-1304 |
| Glossary and definition term | `depart_term` 2997 |
| Grammar token | `visit_productionlist` 3319-3328 |
| Figure; captioned table | `depart_figure` 3488; `depart_table` 4717-4726 |
| Footnote | `visit_footnote_reference` 3738-3758 |
| Citation definition | `visit_citation` 4325 |
| Citation reference (target of the back link) | `visit_reference` / `depart_reference` 6255 |
| Inline target; target after a link | `visit_target` 5285-5321; 5253-5264 |
| Inline math with an id | `visit_math` 6536 |
| py/c/std signatures | `depart_desc_signature` 7821 |
| Diagram size probe | 7356; reads the first match, so copies do no harm |

`:ref:`, `:numref:`, `:eq:`, `:term:` and MyST links write their text themselves and need the label only as a link target. A label may therefore be moved off its element without changing a number. The one exception is the footnote: its label must sit on the footnote.

## Reference: bodies that Typst lays out more than once

| Body | Repeated when |
|---|---|
| Heading | on the contents page, for headings within its depth (`toctree_maxdepth`, default 2; deeper headings are safe). `toctree_caption` does not matter: the default template calls `outline()` in any case. Running headers in a user template that print `heading.body` |
| Header cells | on each page of a table that is longer than a page. Also in lists, with a caption, nested in a cell, with a diagram in the table |
| Figure, diagram and table captions | only with a user template that has a list of figures or tables. The bundled template, `docs/source/_typst` and `examples/` have none |
| Not repeated | body cells, terms, admonition titles, footnotes, legends |

## Finding: Every case of #237 and its comments still reproduces

- **Claim**: All six cases fail at HEAD as described.
- **Source**: probes LABELS and NOTES, script `y.py`.

| Case | Emitted | Result |
|---|---|---|
| Image id in a legend or caption, with a reference | no anchor at all | `label ... does not exist` |
| Inline target or image in a heading, with a reference | `[#metadata(none)<x>]` inside `heading(...)` | `label ... occurs multiple times` |
| Citation in a heading | `[#link(...)#label("...")]` inside `heading(...)` | aborts always |
| Footnote in a heading | `[#footnote({...}) <fn>]` inside `heading(...)` | note on the contents page and under the heading, numbers shifted; **aborts when the note is cited a second time** |
| Label in a repeated header cell, with a reference | label inside `table.header(...)` | `occurs multiple times` |
| Option list in a footnote first cited in a term | broken `terms(...)` | `unexpected comma` |

- **Confidence**: high
- **Why it matters here**: the issue text can be used as acceptance cases without changes.

## Finding: The label kind does not matter, only the repeated body does

- **Claim**: Every label kind fails in every repeated body in the same way.
- **Source**: probe LABELS at HEAD. "ref" = something refers to the label.

| Kind | Heading on the contents page | Header cell, table over one page | Caption, with a list of figures |
|---|---|---|---|
| Inline target, image | ref: abort | ref: abort | ref: abort |
| Footnote | printed twice; second citation: abort | printed once per page with a new number each time; second citation: abort | as in a heading |
| Citation reference | always abort | always abort | always abort |
| Block target (paragraph, list, admonition), rubric, image, figure, table, code block and diagram `:name:`, term, `:label:`, grammar token, citation definition, py/c function | cannot occur | ref: abort | cannot occur |
| Plain links, `:pep:`, `:envvar:`, math without id | ok | ok | ok |

All of these are ok in a paragraph, a body cell, a heading below the contents depth, a table that fits on one page, and a caption without a list of figures. The exception is an image in a caption, which has no anchor. References from another document fail the same way.
- **Confidence**: high
- **Why it matters here**: a fix per label kind would miss some; the fix belongs to the repeated body. It also shows that #237 names only part of the header cell failures: a glossary or a function signature in a header cell aborts too.

## Finding: One mechanism fixes all repeated bodies

- **Claim**: While a repeated body is open, labels are collected instead of written, and are written once next to it. The prototype removes all 584 aborts and all repeated notes.
- **Source**: probes LABELS and TYPST with prototype P, about 130 added lines in `translator.py` including captions and the footnote state fix below.
- **Confidence**: high

| Body | Labels go | Notes go | Link leads to |
|---|---|---|---|
| Heading | directly after it, where extra section ids already are | after it, in `place({show footnote: none; [#footnote({...}) <fn>]})`; the heading holds `footnote(<fn>)` | the line below the heading |
| Header cells | directly before the table (inside the figure if captioned) | before the table, same form without `place` | top of the table, first page |
| Caption | end of the figure body | same place, with `place` | next to the caption |

What was checked:
- One label, one note; every reference leads to the right page and place, also from the contents page and from another document.
- Text of the 1480 pages that already built: 1192 unchanged. The other 288 all have a footnote or image in a heading, caption or header cell; what differs is notes no longer repeated, their numbers, and a space that is no longer doubled.
- Layout: marker lines below the construct did not move, except in tables over a page long, where the repeated notes no longer take room (10 documents), and in 2 where a header cell caption no longer wraps because of the doubled space.
- Bookmarks do not contain the mark, before or after. PDF/UA-1 and PDF/A-3a export still succeed.
- Heading at a page end: heading, label and note stay together; no new stranded heading (85 with and without the change, all from a heading followed by another one under a page-breaking style). In 60 of 2125 positions the page break differs; in the 10 of these that were looked at it is where it would be without a footnote.
- Compile time, 300 headings and 100 tables with footnotes, first compile: 2.8 s before, 2.0 s after (242 pages instead of 259). Without footnotes: no difference.

- **Why it matters here**: numbers and layout change for documents that build today, always towards the expected result. That needs a CHANGELOG entry.

## Finding: A label in a repeated table header cannot stay in the cell, except with a costly trick

- **Claim**: Typst lays out the header again on each page and offers no "first page only" element. A label inside is single only through a marker plus `context` that counts the markers before it.
- **Source**: probe TYPST. The `context` form works for labels and notes, but needs extra layout passes. The label before the table gives the same link target and the same note placement without that.
- **Confidence**: high
- **Why it matters here**: "before the table" is sound. Tables that move to the next page take the label along (checked).

Consequences to state in the criteria:
- On later pages the header repeats the mark with the same number, but the note is only on the first page.
- In 7 of 34 sampled positions near a page end the note stands on the page before the table. Plain Typst does the same for a footnote in a header that is not repeated.
- A captioned figure or table inside a repeated header still counts again on each page (Figure 1, 2, 3), which shifts later numbers. This is outside the label problem and not fixed by the prototype.

## Finding: Two forms of the hidden note lose it without any error

- **Claim**: `{show footnote: none; [#footnote(...) <fn>]}` prints no note when nothing follows on the page: an empty last section, or a page break after the heading. `hide(...)` without `place` adds an empty line below the heading (about 20pt).
- **Source**: probe TYPST. The prototype first lost the note of `footnote-with-figure-in-diagram-caption`; an existing M004 gate caught it. Wrapped in `place(...)` it is correct in all tested positions. Directly before a table `place` is the wrong choice, because it does not move to the next page with the table (11 instead of 7 of 34).
- **Confidence**: high
- **Why it matters here**: silent content loss that a check for "builds" or "at most one note" does not see. Tests must count exactly one note, including for a heading at the very end of the document.

## Finding: The legend and caption image case is a separate, small condition

- **Claim**: `visit_image` (5122) skips the anchor for every image while `in_figure` is set. Only the figure's own image needs that.
- **Source**: probes LABELS and MYST. With the parent tested instead, image ids in captions and legends resolve, also without the caption mechanism.
- **Confidence**: high
- **Why it matters here**: about 5 lines; needed even if lists of figures are ruled out of scope.

## Finding: The footnote body still shares buffers with the place that cites it

- **Claim**: `_separate_container` does not save the definition list buffers or the admonition title state.
- **Source**: `_CONTAINER_START` / `_CONTAINER_SLOTS` (1809-1865) lack `current_term_buffer`, `current_definition_buffer`, `definition_list_items`, `in_definition_list`, `_pending_admonition_title`, `_custom_admonition_title`, `_saved_body_for_admonition_title`, `_in_admonition_title`, `_topic_is_contents`, `_contents_title_insert_at`. Adding them (about 18 lines) makes all 432 pages of probe NOTES correct.
- **Confidence**: high
- **Why it matters here**: the defect is wider than reported:

| Note holds | Cited in | Result at HEAD |
|---|---|---|
| Definition, option list or glossary | definition term | `unexpected comma` |
| Same | **glossary term** | **exit 0, the glossary entry is silently missing** |
| Same, in a note cited inside another note's term | anywhere, also a paragraph | `unexpected comma` |
| Titled admonition | title of an admonition or topic | Typst source printed as text |
| Titled admonition | title of `.. contents::` | `label <...doc> does not exist`, the page is cut |

## Finding: A footnote mark is followed by a stray space everywhere

- **Claim**: `[#footnote({...}) <label>]` prints the space before the label. In ``see [#n]_, and`` the comma stands 2.75pt away from the mark (11pt text). A repeated citation of the note has no such space.
- **Source**: `measure()` in plain Typst: 13.57pt with the space, 10.82pt without. M004 removed the same space for targets (5288, 5321).
- **Confidence**: high
- **Why it matters here**: in no issue. One character in 3758, but it moves text in every document with footnotes, and `tests/test_bibtex_footcite_render_gate.py` 520 and `tests/test_bibtex_full_form_render_gate.py` 1301 pin `}) <label>]`. The prototype removes it only in headings, captions and header cells, so the spacing there would differ from running text if this is left out.

## Finding: ids on MyST spans and literals are never written

- **Claim**: ``[text]{#id}`` and `` `lit`{#id} `` abort with `label ... does not exist` as soon as something refers to them, in a plain paragraph as well.
- **Source**: probe MYST, 14 pages. `visit_inline` 7009 and `visit_literal` 2257 ignore `ids`. Images and links with `{#id}` work.
- **Confidence**: high
- **Why it matters here**: in no issue; not a repeated body. A small fix (one anchor call before each), not prototyped. A criterion that says "MyST attributes" without naming the markup would include it.

## Finding: #235 is unchanged

- **Claim**: `parsed-literal` still emits `codly.new(raw("before i after", block: true), ...)`, and a referenced target inside still aborts.
- **Source**: scripts `v.py`, `x.py`; `visit_literal_block` 2577, `visit_container` 1410. The rest of the loss table (code captions, footnotes, `:abbr:`) was not repeated.
- **Confidence**: high
- **Why it matters here**: a warning plus anchors before the block is small and independent in logic. It edits `translator.py` too, so it cannot run in parallel with #237 and needs a second wave. Rendering the markup is a medium task and first needs the owner's choice.

## Finding: Tests that pin output here, and gates to extend

- **Claim**: Only three existing tests fail with the prototype.
- **Source**: suite run listed at the top.
- **Confidence**: high
- **Why it matters here**:
  - `tests/test_container_markup_render_gate.py` `inline-footnote-heading` and `chain-heading` describe the defect: `inline_case` adds 6 to the numbers (343-345), `chain_case` expects 3 and 4 (386-387), and `refers = container != "heading"` (366) leaves references out. All three have to go, so that headings are tested like every other container.
  - `tests/test_ref_target_nested_list_render_gate.py` pins `#label("index:plantuml")]` in a caption. It fails only if captions are included.
  - Near these visitors but green: `test_footnotes.py`, the two bibtex gates, `test_citation_render_gate.py`, `test_nested_table_render_gate.py`, `test_graphviz_fit_render_gate.py`, `test_translator.py` 2734-2900.
  - Missing today: a table over one page with labels in its header, a footnote in the last heading of a document, a template with a list of figures, a running header, notes cited in terms and titles, link destinations.

## Finding: Size and grouping

- **Claim**: The whole of #237 fits one deliverable-sized task.
- **Source**: prototype sizes in added lines, without comments, docstrings and tests.

| Part | Size | Depends on |
|---|---|---|
| Headings and header cells | ~95 | |
| Image in caption or legend | ~5 | |
| Captions, for lists of figures | ~11 | headings and header cells |
| Footnote body state | ~18 | none, but the same two tables and `visit_footnote_reference` |
| Stray space after the mark | 1, plus 2 tests | |
| #235, warning only | small, not prototyped | |

- **Confidence**: medium (sizes)
- **Why it matters here**: all parts edit `translator.py`, so no two of them can run in parallel. Suggested:
  1. Task 1: everything for #237 and the footnote state, with the container gate extended. One task, one wave.
  2. #235 as the next milestone, or as task 2 in a second wave, if the owner chooses the warning.

Risks:
- The silent note loss described above.
- A new visitor that writes its label directly brings the defect back. All sites should use one helper, and the gate should run every label kind in a repeated header.
- State for nested tables and nested figures must be saved with the existing push/pop pairs; nested header cells hand their labels to the outer header.
- Users who styled around the repeated notes will see other numbers.

## Apparent intent

- Inference: the owner wants every reST construct to survive in every container before a next release — based on #235-#238 and four milestones of rendering fixes.
- Inference: silent loss counts as a defect of its own — based on how #235 and M004 were scoped.

## Open questions for define

- Lists of figures and tables in a user template: in scope? It costs about 11 lines and one changed test; no template in this repository has such a list.
- Footnote marks on the contents page: keep the mark (same number, links to the note), or hide it there in the bundled template? The prototype keeps it.
- Repeated table headers: is it right that later pages show the mark while the note stands only on the first page?
- Stray space after every footnote mark: fix here, although it moves text in all documents with footnotes?
- MyST `{#id}` on spans and literals: include, or file an issue?
- Figure and table numbers that count again in a repeated header: leave as a known limit?
- #235: warn, or render the markup? Same milestone or the next?

## Blocked areas

- PDF viewers other than the extracted link data: not opened. Layout was compared through text positions and one rendered document.
- Inline math with an id (`visit_math` 6536): no markup was found that produces it, so it was not exercised.
- Third-party running-header packages: only a hand-written header that prints `heading.body` was tested.
