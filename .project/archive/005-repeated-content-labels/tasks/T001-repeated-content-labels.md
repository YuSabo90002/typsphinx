---
id: T001
title: Write every label and note once, also in content that Typst repeats
wave: 1
deps: []
status: done
agent: build_T001
base: 29854f407477decd2456568f09c56dc9784f69a6
worktree: null
task_branch: null
files:
  - typsphinx/translator.py
  - tests/test_repeated_content_render_gate.py
  - tests/fixtures/repeated_content_render_gate
  - tests/test_container_markup_render_gate.py
  - tests/test_ref_target_nested_list_render_gate.py
  - tests/test_bibtex_footcite_render_gate.py
  - tests/test_bibtex_full_form_render_gate.py
  - tests/test_citation_render_gate.py
  - tests/test_footnotes.py
  - tests/test_translator.py
  - CHANGELOG.md
---

# T001 — Write every label and note once, also in content that Typst repeats

## Context

Typst lays out a heading again on the contents page, the header of a long table again on each
page, and a caption again in a list of figures. A label in such content exists more than once, so a
reference to it, or any citation, aborts the build; a footnote is printed repeatedly (#237). Next to
that, images in captions and legends get no anchor at all, a footnote body shares buffers with the
place that cites it and can lose content without an error, every footnote mark is followed by a
stray space, and ids of MyST spans and literals are never written. The codebase evidence in this
milestone's research folder holds the table of label sites, the results per case, a working design
and its measurements, with line numbers at the base commit; read it completely.

## Approach

- One mechanism for all repeated bodies, as the evidence describes: while a repeated body is open, collect labels and notes instead of writing them; write them once directly after a heading, directly before a table (inside the figure of a captioned table), and at the end of a figure body. All label sites go through one helper that decides, so that a new site cannot bring the defect back.
- The footnote is the exception: its label must sit on the footnote. The repeated body holds `footnote(<label>)`, and the definition is written once where the labels go. After a heading or caption it stands in `place(...)`; before a table it does not. Forms without that lose the note silently when nothing follows; the evidence lists which.
- Collect only where a body can be repeated, and leave the output of everything else as it is. Header cells of a nested table hand their labels to the outer header. Keep the state for nested tables and figures in the existing push and pop pairs, and in the separated state of a footnote body.
- Images: only the figure's own image goes without an anchor of its own; test for the parent, not for `in_figure`.
- Footnote bodies: add the definition list buffers and the admonition, topic and contents title state to the separated state.
- Footnote mark: no space between the footnote and its label, everywhere.
- MyST: write the ids of `inline` and `literal` nodes once, through the same helper. Check that nodes whose ids are written elsewhere already do not get a second label.
- `:numref:`, `:eq:`, `:ref:` and `:term:` write their own text and need the label only as a link target.
- The bundled template, `typsphinx/typst_deps.py` and the names in `deps.typ` stay as they are. Emitted files must work with a user's template and a user's `deps.typ`.
- Out of scope: #235 (`parsed-literal`, code captions) and #243 (a figure in a repeated header is counted once per page).
- `tests/test_repeated_content_render_gate.py`, following `tests/test_container_markup_render_gate.py` (many small documents in few parallel Sphinx builds, a failing combination named in its message):
  - Generate the cases from lists: label kinds and block constructs of SC1 and SC2 x repeated bodies, with and without references, from the same and from another document.
  - Check the text in order, exactly one note (never "at most one"), equal numbers for repeated marks, and the page that each internal link leads to.
  - Tables over more than one page need many rows; keep them few and small, and the file under a minute on this machine.
  - No `dot`, no network beyond the `@preview` packages the other gates use, explicit utf-8, no path separator or locale assumption. Cases that need MyST skip without `myst-parser`; everything else runs with only the `dev` extra.
- `tests/test_container_markup_render_gate.py` describes the old heading behaviour in three places (evidence, "Tests that pin output here"); headings become a container like the others. Change other existing tests only where they pin the exact emitted text, keep what each one proves, and name every changed assertion in the task Log.
- Compare before and after for SC7 with a `git archive` of 2515f8694161bb38daeacd44c0abc84bf398d23d in a temporary directory. Look at rendered pages for headings, repeated headers, captions and the distance after footnote marks.
- Measure the compile time of a long document with many headings, tables and footnotes before and after.
- `CHANGELOG.md`: entries under `## [Unreleased]`, `### Fixed`, in the words of a user, including that numbers and page breaks can change. Check the two existing sentences that SC8 names against the result and narrow them if something remains (#243, #235).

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
- SC8

## Acceptance criteria

1. SC1: the gate proves for an inline target, an image with an id, a citation reference and a footnote reference in a heading that the contents page lists, that the build succeeds without a new warning with and without references from the same and from another document, that every link leads to the page of its target, that the note is printed exactly once and on the page of the heading, and that the mark has the same number on the contents page; the same when the note is cited a second time.
2. SC2: the gate proves the same for that markup and for every block construct listed in SC2 in the header row of a table longer than one page, for `list-table` and grid tables, with and without a caption; the mark repeats with the same number and the note is printed once, where the table starts.
3. SC3: the gate proves that references to images in captions and legends resolve, and that with a user template that prints lists of figures and tables the markup of SC1 works in the captions of figures, tables and diagrams.
4. SC4: the gate proves that notes with a definition list, an option list, a glossary and a titled admonition are complete, and the citing element as well, when cited from each place listed in SC4.
5. SC5: a test proves that nothing stands between a footnote mark and the character after it, for the first and for a second citation.
6. SC6: the gate proves that references to ids of MyST spans and literals resolve in a paragraph, a heading, a header cell of a long table, a caption and a legend.
7. SC7: the task Log records that the extracted text of the repository's documentation, `examples/basic`, `examples/advanced` and the probe project is equal before and after, white space aside, and explains every difference.
8. SC8: `CHANGELOG.md` has the entries, and its two sentences named in SC8 are true or narrowed.
9. E1: a test proves that the note of a heading is printed exactly once when the heading is the last thing in the document and when a page break follows it.
10. E2: a test proves two footnotes, and a footnote, a citation and a target next to each other in one heading, and one note cited in two headings; each note is printed once and every reference resolves.
11. E3: a test proves that a table on one page and a table over three pages both print the note once.
12. E4: a test proves that a table with labels in its own header, inside a header cell of a long table, builds and that every label resolves.
13. E5: a test proves that captions give the same text as before with a template without lists of figures.
14. E6: a test proves the order of both notes when a note is cited in a definition term inside another note.
15. The new gate fails against the base `typsphinx/translator.py`; the Log records how many cases failed.
16. Every place that writes a label goes through the common helper or cannot stand in a repeated body; the Log names how that was checked.
17. The Log records the compile time before and after for a long document; it is not noticeably worse.
18. black, ruff and mypy are clean.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check typsphinx tests && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_repeated_content_render_gate.py tests/test_container_markup_render_gate.py tests/test_ref_target_nested_list_render_gate.py tests/test_bibtex_footcite_render_gate.py tests/test_bibtex_full_form_render_gate.py tests/test_citation_render_gate.py tests/test_footnotes.py tests/test_translator.py
```

Heavy: no

## Log

- 2026-12-26 — created by planner (quick lane)
- 2026-12-26 — coder: implementation finished, uncommitted in the primary worktree.
  - Changed: `translator.py` collects labels and notes while a repeated body (heading, long-table header, caption) is open and writes them once: after the heading, before the table (inside the figure when captioned), at the end of a figure body. Notes there are hidden with `show footnote: none`; the marks are references. Also: ids of images in captions and legends, MyST span and literal ids, footnote-body state (definition lists, admonitions, topics, contents title, links), no space after a mark, a label for a target before a field list (had none anywhere). New gate `tests/test_repeated_content_render_gate.py`, generated content, no fixture directory. CHANGELOG: new Fixed bullets, limits for #243 and #235.
  - Checks: whole suite 2879 passed, 7 skipped, 0 failed (run in parts, `LC_ALL=C`); new gate 389 passed, and 368 passed, 21 skipped with myst-parser hidden; black, ruff, mypy clean; driver `verify` pass, 909 passed. Not run on Windows.
  - New gate on the base translator (`2515f869`): 323 of 389 fail; 230 of 389 with the static check of emitted code switched off.
  - SC7, base against new, extracted PDF text and page count: `docs/source` (163 pages), `examples/basic` (4), `examples/advanced` (9) equal; same docs build warnings. Of the gate documents that build on the base, 457 equal and 24 differ: notes the base printed several times with shifted numbers, glossary entries lost or Typst source printed because of footnote-body state, and two documents (`image-in-heading`, `image-in-table-caption-listed`) by one leader dot in the contents list. Text after a mark: base `' , next'`, new `', next'`.
  - Changed assertions in existing tests: `test_container_markup_render_gate.py` heading special cases removed in `inline_case` and `chain_case` (4 of its cases now fail on the base); `test_bibtex_footcite_render_gate.py` and `test_bibtex_full_form_render_gate.py` definition marker is `}})<label>]` and `"})<"` is absent from the body; `test_ref_target_nested_list_render_gate.py` label `<index:plantuml>` expected once, in the figure body; `test_citation_render_gate.py` own-id anchors include `inline` ids; `test_footnotes.py` definition `})<fn-f1>]`. `test_translator.py` unchanged.
  - AC16: read every place in `translator.py` that writes a label (`<{label}>`, `#label(`, `metadata(none)`). Each goes through `_collect_label` except the document's own anchor, a heading's own ids, and the note definition and reference, which cannot stand in a repeated body. The gate also checks emitted heading, header and caption code for attached labels.
  - AC17, 300 headings and 100 long tables with notes: compile 2.75-2.85 s before, 2.29-2.32 s after; Sphinx run 2.49 s before, 2.22 s after; 259 pages before, 242 after.
  - Cannot be written in reStructuredText: `topic` and `sidebar` in a table cell or other body element (`The "topic" directive may not be used within topics or body elements.`, same for `sidebar`); a footnote reference to a note in another document.
  - Note position: a heading's note follows the heading, so near a page end it can land on the next page (7-11 of 55 swept positions; a plain Typst footnote 7-8), a table's in 7 of 55, a figure's in none. With the bundled template a captioned table taller than a page still does not break, and its header note is on the next page, as before.
  - Left alone, already so on the base: an explicit target before `centered`, `versionadded`, `only` or `raw` gets no label, so a reference to it stops the PDF build; a figure's own image with its own id (MyST `figure-md`) gets no anchor; #243; #235.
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
  421 files would be left unchanged.
  ```
