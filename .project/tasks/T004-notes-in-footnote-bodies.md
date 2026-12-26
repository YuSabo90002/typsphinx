---
id: T004
title: Print notes cited in a footnote body at every place of a page
wave: 4
deps: [T001, T002, T003]
status: done
agent: build_T004
base: 0b8b31a0b935e24911c4f3f7241f40527c2b382a
worktree: null
task_branch: null
files:
  - typsphinx/translator.py
  - tests/test_nested_footnote_render_gate.py
  - tests/test_literal_markup_render_gate.py
  - tests/test_repeated_content_render_gate.py
  - tests/test_container_markup_render_gate.py
  - tests/test_citation_caption_dangling_label_gate.py
  - tests/test_codly2_output_gate.py
  - tests/test_translator.py
  - tests/test_footnotes.py
  - CHANGELOG.md
---

# T004 — Print notes cited in a footnote body at every place of a page

## Context

Patch task for finding P001 of `.project/review/PATCH-FINDINGS.md` (source `.project/review/FINAL.md`, SC3). Evidence, verbatim:

> When a footnote body holds a block with a note and the footnote is cited near the end of a page, the notes of the block are missing from the PDF without a warning. The criterion names the footnote body, asks that every note is printed exactly once, and E5 extends this to the end of a page. Reproduction: `.. raw:: typst` with `block(height: 500pt)[f]`, then `holder [#hold]_`, and a note `[#hold]` that holds `holder text`, a `parsed-literal` with an image, `[#p]_`, bold text and a target, and a `code-block` whose caption holds the same with `[#c]_`: neither inner note is printed (at 480pt only one). Origin: Typst 0.15.2 itself drops a footnote inside a footnote there (plain Typst without typsphinx: 12 of 130 positions), and a note cited in a plain paragraph of a footnote body is lost in the same way, at 2ede8b1ba75561c991a9ab34475ba8d4a161055d too. So this milestone did not introduce the defect, and no intent line excepts it

Established by the orchestrator:

- Typst 0.15.2 alone loses the inner note of `#footnote[.. #footnote[..]]` near the end of a page (6 of 65 positions, 300 pt page). With the inner note written behind the outer one in the main text, hidden, and only a reference inside (`#footnote[.. #footnote(<i>)]#place(..show footnote: none..)`), none was lost at the same positions, and none was printed twice.
- With typsphinx, in 40 positions (`v(480pt)` to `v(636pt)` in steps of 4, then `Text [#a]_ end.`) the inner note is lost in 3, both for a note cited in a plain paragraph of the footnote body (at 2ede8b1b as well) and for one cited in a `parsed-literal` there.
- The defect belongs to the place (a footnote body), not to the kind of content that cites the note. One mechanism in `visit_footnote_reference` covers paragraphs, lists, tables, code blocks and captions in a footnote body, and notes in notes in notes. The model is the form that headings, headers and captions use for collected notes (`_open_repeated`, `_close_repeated`, `_collected_code`).

Checked by the planner with a scratch prototype (about 20 changed lines in `visit_footnote_reference`, one new list of nested notes next to `_collected`):

- 16 combinations of body (paragraph, `parsed-literal`, code caption, table with header, list, three levels, notes citing each other) and citing place (paragraph, end of the document, term, code block, cell, list item, heading, table caption, header cell, field), 25 positions each: the present code lost a note in 10 combinations (three levels: 5 of 25), the prototype in none, and printed none twice. At the first position, where nothing is lost, the text of the PDF including all numbers was equal for all 16.
- The existing footnote, bibtex-footnote, container, repeated-content, literal-markup, diagram and PDF gates passed with it (1352 tests), although in an earlier form of the hidden part.
- The form of the hidden part decides whether the citing line stays as it is, see Approach.

## Approach

- Scope: `visit_footnote_reference` and the state it needs. A note cited inside a footnote body writes only `footnote(<label>)` there; its definition goes to the outermost open footnote. That one writes the definitions, hidden, directly behind its own mark, or, in repeated content, appends them behind its own entry in `_collected`.
- Hidden part in a line of text: `place()` as in `_collected_code` starts a new block and breaks the citing line ("A¹ B" becomes two lines). A `box` around it allows a line break between the mark and a following `.`, `,` or `)`. `sym.wj` puts a U+2060 into the text of the PDF. A bare `{ show footnote: none; .. }` is lost when nothing follows, a `metadata` behind it does not help. What worked in plain Typst, without a difference in line breaks at 47 page widths with 5 following texts, and with no loss: `[#footnote({..})<outer>#{ show footnote: none; [#footnote({..})<inner>] }#h(0pt)]`. Another form is fine if it passes the same comparison.
- Keep the whole thing one expression in one content block, so that it can be joined with `+` (term, field, cell) and passed to `typsphinx-beside(…)` in a code block (`_beside_code`).
- Numbers: today Typst numbers depth first in reading order: outer 1, its first inner 2, the notes in that one 3, the next inner of the outer 4, then the next note of the main text 5. Writing the hidden notes in pre-order (each note, then the notes in it, then its next sibling) gives the same numbers, checked in plain Typst with three levels; breadth first gives other ones. Do not change this order.
- Repeated content inside a footnote body (a caption of a code block, a figure or a table, the header of a table): `_collected_code` would write the note inside the body, where it can be lost again. Notes go past it to the outermost footnote; labels (targets, images, citations) stay in the body, where they are today, because a footnote body is laid out once.
- Outer footnote in repeated content (heading, header of a long table, table and figure and code caption): the inner notes go through `_collected` as flat entries behind the outer one. Do not nest them in its body.
- State: `_separate_container` is used both for a footnote body and by `_capture_inline`. A value that is reset there is lost in a caption or a code block inside the footnote body, as `_collected` would be without its special treatment in `_capture_inline`. Restore the state of the outer footnote on the way out, so that a note cited later in the main text is written there.
- `_emitted_footnote_ids` is filled before the body is rendered. This must stay, because notes can cite each other or themselves. A note cited first in a footnote body and again in the main text, and two outer notes citing the same inner note, have one definition at the first place and references elsewhere.
- A note must keep its font, size and color when the outer mark stands in bold text, a heading or a code block. The marks inside a hidden note must be visible (`show footnote: none` does not reach into the note; checked for three levels).
- Only documents with a note cited in a footnote body may change in the emitted `.typ`. For every other document the output stays byte for byte, the form `[#footnote({..})<label>]` included.
- Emitted files must work with a user's template and a user's `deps.typ`: no new export, no change to the bundled template or to `typsphinx/typst_deps.py`.
- Out of scope: #243, #245, #246, #247.
- `tests/test_nested_footnote_render_gate.py`, new, in the way of `tests/test_repeated_content_render_gate.py`: many cases in few parallel Sphinx builds, cases generated from lists, the failing combination and position in the message, no locale-dependent text, explicit utf-8, no path separators. A document can hold many positions, one per page after `pagebreak()`. No `dot`, only the `dev` extra, below about a minute. The positions at which a note is lost depend on the length of the note and on the place that cites it: measure them with the present translator, and choose the sweep so that each case that must fail there does.
- No existing test pins a footnote inside a footnote; `tests/test_footnotes.py` pins the plain form and must keep passing unchanged. Add a test there or in the new gate for the emitted text of a nested note. Extend the existing gates only where that fits their lists. Name every changed assertion in the Log.
- Correct the docstrings of `visit_footnote_reference` and of the helpers whose behavior changes.
- `CHANGELOG.md`: one entry under `## [Unreleased]`, `### Fixed`, for a user: a footnote cited inside another footnote could be missing from the PDF without a warning when it stood near the end of a page. Do not name internals or change entries of released versions.

## Interface contract

- None

## Intent coverage

- SC3

## Acceptance criteria

1. SC3 and E5: the gate proves for a `parsed-literal`, and for the captions of a `code-block` and a `literalinclude`, in a footnote body, each with an image, a note, strong text and a referenced target, at a sweep of positions near the end of a page, that every note is printed exactly once, that the image is drawn and that the links lead to their targets.
2. The gate proves at such a sweep for a note cited in a plain paragraph, a list and a table (body cell and header cell) of a footnote body, and for three nested levels, that every note is printed exactly once.
3. The sweeps of a `parsed-literal`, a code caption, a plain paragraph, a table and three levels each contain positions where the translator of the task base loses a note: these tests fail against it. The Log records the number of lost positions per case before and after.
4. The gate proves numbers and links: marks and notes have matching numbers in depth-first reading order (outer 1, first inner 2, the note in it 3, second inner 4, next note of the main text 5), and each mark links to the page of its note.
5. The gate proves the outer footnote in a heading (with the contents page), the header of a table over several pages, a table caption, a figure caption and a code caption, a `parsed-literal`, a definition term, a table cell and a field: the build succeeds without a new warning, and outer and inner notes are printed once.
6. The gate proves a note cited first in a footnote body and again in the main text, two outer notes that cite the same inner note, and notes that cite each other: one definition, correct numbers, exit 0.
7. The citing line does not change: a test proves that no line or page break, no space and no extra character stands behind the mark, that a following comma or period stays on the line of the mark, and that nothing is lost when the mark is the last thing in the document.
8. A test pins the emitted text of a note in a footnote body, and one proves that a footnote body without a note has the text `[#footnote({..})<label>]` as before. Labels of targets, images and citations in a footnote body stand in that body.
9. The Log records that the `.typ` files of all projects under `tests/fixtures`, `examples` and `docs/source`, compared with 2ede8b1ba75561c991a9ab34475ba8d4a161055d as in T001, do not change, except `tests/fixtures/citation_caption_dangling_label_gate/index.typ`, whose reason T001 names, and that it is identical to the output of the task base.
10. `CHANGELOG.md` has the entry in user words under `## [Unreleased]`, `### Fixed`.
11. The full Verify of T001, `tests/test_footnotes.py` and the bibtex footnote gates pass; black, ruff and mypy are clean; the new gate file takes below about a minute, with the time in the Log.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check typsphinx tests && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_nested_footnote_render_gate.py tests/test_literal_markup_render_gate.py tests/test_repeated_content_render_gate.py tests/test_container_markup_render_gate.py tests/test_citation_caption_dangling_label_gate.py tests/test_codly2_output_gate.py tests/test_translator.py tests/test_footnotes.py tests/test_bibtex_footcite_render_gate.py tests/test_bibtex_full_form_render_gate.py
```

Heavy: no

## Log

- 2026-12-26 — created by planner (patch mode, P001)

- 2026-12-26 — build_T004: implemented.
  - Change: a note cited in a footnote body writes only `footnote(<label>)` there. Its definition goes to the outermost open footnote (`_inner_notes`), flat and in pre-order. In repeated content (heading, header, captions) the outer note and its inner notes are appended to `_collected` as before. Collected notes of a caption or table header inside a footnote body are handed over by `_take_inner_notes`, at the point where they were written until now, so that a legend keeps its number before the caption. Labels stay in the body. `_capture_inline` passes `_inner_notes` on; `_separate_container` resets and restores it.
  - Hidden part: `[#footnote({..})<outer>#{ show footnote: none; [#footnote({..})<inner>] }#h(0pt)]`, the planner's form. Without `h(0pt)` a note can get lost when nothing follows. It leaves no text and no line break: 200 combinations of width and justification with 16 following texts (punctuation, letters, brackets, quotes, CJK, no-break space, nothing) are pixel-equal to the nested form.
  - Lost positions, own sweeps (scratch), before and after, each combination of body, citing place and "text behind / nothing behind": 504 combinations x 32 heights: 416 of 16128 positions (236 combinations) before, 0 after. Per body before: paragraph 26, parsed-literal 20, code caption 22, literalinclude caption 22, both blocks 38, table 40, figure 38, list 18, three levels 60, citing each other 44, inner note longer than a page 26, outer note longer than a page 2, 60-word notes 36, citation and image 24; after: 0 each. After only: 216 combinations x 42 heights at 3 pt steps 0 of 9072 (before the change of the caption order below), 540 x 34 heights with the final code 0 of 18360. Table with caption, header, cell and a figure in the header: 4 of 936 before, 0 after.
  - Many outer notes near the end of the page (4 to 8 paragraphs, items, terms, code lines, headings, captions, each with three inner notes), `:footcite:` in a note, in a `parsed-literal` and in a code caption in a note, and reuse of inner notes: 66 of 852 before, 0 of 852 and 0 of 1056 after. All 12 documents in one master at 8 heights: the note counts are the same at each height.
  - Inner note on another page than the mark of the outer one, same 16128 positions: 5679 (35 %) before, 5971 (37 %) after. In the six combinations looked at in detail the pages of mark, outer and inner note are equal at every height where the old form lost nothing. The outer note is on another page than its mark at 2749 before, 2413 after, because the old form also moved the mark.
  - Look: 540 pages (15 bodies, 18 places) at a height where nothing is lost are pixel-equal to the task base, numbers included. Notes keep font, size and color (7 surroundings compared). A first version numbered a caption before its legend; this comparison found it.
  - Links: the mark of an inner note leads to the note. The number in an inner note now leads to the mark of the outermost note instead of the mark in the outer note's body.
  - Gate `tests/test_nested_footnote_render_gate.py`: 63 passed in 9 s alone (18 s on a busy machine). Against the translator of the base 57 of 63 fail. Heights lost there, of 32: paragraph 3, list 5, table 5, captioned table 4, figure 5, parsed-literal 2, code caption 3, literalinclude caption 3, two blocks 6, three levels 9, long notes 3; 0 now. Of the 42 pairs in other places 16 lose notes there; the others fail because the back links differ. The 6 that pass there cover what must not change (numbers of notes cited twice, comma, no warning).
  - Byte comparison: 204 projects under `tests/fixtures`, `tests/roots`, `examples` and `docs/source`: all `.typ` files are identical to the task base; against 2ede8b1b only `tests/fixtures/citation_caption_dangling_label_gate/index.typ` differs, as T001 names. Exit codes are equal. For `docs/source` with one shared document tree; with trees of their own `api/index.typ` differs, because autodoc prints the changed docstring of `visit_footnote_reference`.
  - Whole suite: 3418 passed, 7 skipped. black, ruff and mypy are clean. Changed assertions in existing tests: none.
  - Found, not changed: near the end of a page Typst can put the number of a note at the end of the page and its text on the next one, because the body of a note is written as `par({..})`. Two plain notes in one paragraph do the same, so it is not about nested notes, and a remedy would change every document with notes. No text is lost. The gate accepts this.
- 2026-12-26 — orchestrator Verify (sidecar gsd-path-verify/task-t004-verify): pass, exit 0; output tail:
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
   + typsphinx==1.0.0 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t004-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  423 files would be left unchanged.
  ```
- 2026-12-26 — orchestrator regression Verify of T001 (sidecar gsd-path-verify/task-t004-verify): pass, exit 0; output tail:
  ```
  ........................................................................ [ 56%]
  ........................................................................ [ 61%]
  ......................                                                   [ 63%]
  tests/test_container_markup_render_gate.py ............................. [ 65%]
  ........................................................................ [ 70%]
  ........................................................................ [ 76%]
  ........................................................................ [ 81%]
  ........................................................................ [ 86%]
  .............                                                            [ 87%]
  tests/test_citation_caption_dangling_label_gate.py ...                   [ 87%]
  tests/test_codly2_output_gate.py ..........                              [ 88%]
  tests/test_translator.py ............................................... [ 92%]
  ........................................................................ [ 97%]
  ................................                                         [100%]
  
  ============================ 1341 passed in 47.11s =============================
  Resolved 96 packages in 1ms
  Checked 95 packages in 0.72ms
  All done! ✨ 🍰 ✨
  423 files would be left unchanged.
  ```
- 2026-12-26 — orchestrator regression Verify of T002, T003 (sidecar gsd-path-verify/task-t004-verify): pass, exit 0; output tail:
  ```
  ........................................................................ [ 56%]
  ........................................................................ [ 61%]
  ......................                                                   [ 63%]
  tests/test_container_markup_render_gate.py ............................. [ 65%]
  ........................................................................ [ 70%]
  ........................................................................ [ 76%]
  ........................................................................ [ 81%]
  ........................................................................ [ 86%]
  .............                                                            [ 87%]
  tests/test_citation_caption_dangling_label_gate.py ...                   [ 87%]
  tests/test_codly2_output_gate.py ..........                              [ 88%]
  tests/test_translator.py ............................................... [ 92%]
  ........................................................................ [ 97%]
  ................................                                         [100%]
  
  ============================ 1341 passed in 47.25s =============================
  Resolved 96 packages in 1ms
  Checked 95 packages in 0.57ms
  All done! ✨ 🍰 ✨
  423 files would be left unchanged.
  ```
