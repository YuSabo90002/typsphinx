# Review — wave 1, cycle 2

Reviewed HEAD: ce0ea307bb6c7f1d1bc176d2342f3d65252bbd34
Review scope: final

Wave verdict: pass
Cycle: 2
Depth: full
Tasks reviewed: 2

Inspection mode: immutable patch in the supplied sidecar. Landing parents equal the recorded bases: cd09b5cf has parent 88798083 (T002), b0f2115a has parent cd09b5cf and shares no file with it (T001), 85143484 has parent 16b74ca5 (T003). Every product blob at the reviewed HEAD equals the last landing blob.
Repair: T003, landing 851434847eb883abd07737efc0e5b22f10e3ca2a, runtime receipt `status: ok`, linked to T001/AC1 and SC1. It changes `typsphinx/translator.py` and `tests/test_container_markup_render_gate.py`, both in its files list. Its recorded orchestrator Verify: exit 0; the Log gives 520 passed.

## T001 — Keep constructs whole in table cells and inline markup valid in every container: pass

- ✅ T001/AC1 — repaired by T003. The gate now has `footnote-with-table-in-captioned-table`, `footnote-with-table-in-header-cell`, `footnote-with-figure-in-diagram-caption` and `test_footnote_table_has_no_header_of_the_citing_table`; recorded Verify passed, and the T003 Log records 4 failures against the code before the repair. Own documents confirm the result, see SC1.
- ✅ T001/AC2 — all inline cases passed again in the recorded Verify of T003; the gate's lists are unchanged since cycle 1.
- ✅ T001/AC3 — `inline-target-*` and `empty-targets` passed in the same Verify; own links followed, see SC3.
- ✅ T001/AC4 — `titles-*` passed in the same Verify; own page, see SC4.
- ✅ T001/AC5 — the T001 Log records the comparison; repeated at the reviewed HEAD, see SC5.
- ✅ T001/AC6 — `CHANGELOG.md` lines 30-48, unchanged since cycle 1.
- ✅ T001/AC7 — E1: `cell-*` and `cell-without-output` passed in the same Verify.
- ✅ T001/AC8 — E3: `inline_case` and `chain-*` passed in the same Verify.
- ✅ T001/AC9 — E5: `titles-three-levels` and `titles-note-in-admonition` passed in the same Verify.
- ✅ T001/AC10 — cycle 1 re-run with the base translator: 226 failed, 82 passed; the repair only adds cases.
- ✅ T001/AC11 — the repair changes no visitor and no capture, only the start values of `_separate_container`; cycle 1's reading of every use of `self.body` stands.
- ✅ T001/AC12 — black, ruff and mypy ran in the `&&` chain of the T003 Verify, exit 0.
- ✅ T001/IF1 — the contract is None; T001 and T002 share no file.

Warnings (non-blocking):
- An option list or a glossary in a footnote that is first cited from a definition term aborts with `unexpected comma`, like the definition list that Scope: out excludes; same buffers, and these pages did not build before either.
- Carried from cycle 1, unchanged: references into the repeated header of a table longer than a page abort (#237 class); a titled admonition in a footnote first cited from a topic title prints Typst source, like the excluded admonition-title case; an inline raw role that ends in a `//` comment aborts in a cell; the footnote number stands on a line above the note text, as before.

Contract violations (blocking):
- none

## T002 — Move the macOS tests into their own weekly workflow: pass

- ✅ T002/AC1 — the workflows, `CLAUDE.md` and the gate are byte-identical to the landing; cycle 1 read them: ubuntu and windows only in `ci.yml`, `schedule` and `workflow_dispatch` only in `macos.yml`, py314.
- ✅ T002/AC2 — cycle 1 saw the gate fail for macOS in the matrix, an added `push` and a missing `macos.yml`; files unchanged.
- ✅ T002/AC3 — `test_required_check_names_are_unchanged` passed in the recorded Verify; files unchanged.
- ✅ T002/AC4 — both files parse in the gate, and the Log records `actionlint` clean; files unchanged.
- ✅ T002/AC5 — recorded Verify: black and ruff clean; the T003 Verify ran black, ruff and mypy again, exit 0.
- ✅ T002/IF1 — the contract is None; no shared file.

Warnings (non-blocking):
- The comment at `tests/test_codly2_render_gate.py:23` still says CI runs ubuntu/windows/macos; outside the files named by SC6.

Contract violations (blocking):
- none

## Intent coverage

### SC1 — Inside a table cell, each of these is correct in the PDF: a footnote whose first reference is in the cell, a figure with a caption, a figure with a legend, a captioned `.. graphviz::`, an admonition with a title, a topic, a definition list, an option list, a glossary, a field list, a citation definition, a `py:function` and a `c:function` signature with parameters, a nested table, and a table after a paragraph in a list item. This holds for body and header cells of `list-table` and grid tables. A footnote in a table caption is correct as well.: pass
- ✅ The cycle 1 failure is gone, seen on own documents at the reviewed HEAD, and the repair is complete within the contract: a footnote body from 57 citing places with 37 contents (2109 pages) is identical to the same footnote cited in a paragraph, in every page. The text around it is unchanged and all pages compile, except the three pages with a definition list, glossary or option list in a footnote cited from a term (Scope: out and warnings of T001). The same comparison with the code before the repair finds the leak at 21 citing places. The recorded Verify of T003 (520 passed) covers the 15 constructs in 4 cell kinds and three new documents for the defect. E1: the `cell-*` documents in `tests/test_container_markup_render_gate.py` passed in that Verify.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf` on an own project: a `list-table` with a footnote, captioned figure with legend, titled admonition, definition list, option list, glossary, empty cell, `py:function`, nested table and a table in a list item; a captioned table with a footnote in its caption and an uncaptioned table in a cell's footnote; the same kind of footnote cited in a header cell; a diagram caption whose footnote holds a figure. Pages rendered to PNG and viewed, text extracted, `.typ` read
- **Observed**: exit 0, no warning. Every construct is complete, in order and inside its cell; the empty cell is empty and its neighbour intact; notes are at the bottom of the page. `Table 1: Prices` with mark 2 and `Caption note.` occur once, the footnote's table has no caption, and the next table is `Table 2`. For the header cell the `.typ` holds one `table.header(`, that of the outer table. The diagram has `Figure 1: Drawn` with its mark, the note holds `Figure 2: Shown figure` with its legend

### SC2 — Each of `:sub:`, `:sup:`, a footnote reference, an inline target, `:index:`, `:envvar:`, `:pep:` and an inline raw Typst role is correct in the PDF in each of these containers: paragraph, bullet and enumerated list item, table cell, definition term, classifier, glossary term, field body, `:param:` description, attribution, section heading, rubric, `centered`, `hlist`, figure caption, legend, table caption, the titles of an admonition, a topic and a sidebar, and a sidebar subtitle. Emphasis, strong and literal markup in a field name is correct as well. The exceptions are named under Scope: out.: pass
- ✅ Recorded Verify of T003, 520 passed, with the whole gate: 8 markups in 24 containers at 5 positions, and field names. E3: `inline_case` (start, middle, end, alone, direct neighbours) and `chain-*` passed in it. The repair touches only the start state of a footnote body; the own sweep above includes footnotes cited in terms, classifiers, fields, `:param:`, attributions, headings, rubrics, `centered`, `hlist`, captions, legends and titles. For the other markups the cycle 1 evidence (694 own pages) stands.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf` on an own page with `:sub:`, footnote, inline target, `:envvar:`, `:pep:` and a raw Typst role in a heading, list item, term, `:param:` description, figure caption and admonition title (no footnote in the heading, see Scope: out); text extracted, page viewed as PNG
- **Observed**: exit 0, no warning, every text present once per place and in order, subscripts set as subscripts, notes 1 to 5 at the bottom of the page

### SC3 — The text of an inline target is in the PDF in every container of criterion 2, and a reference to it from a paragraph links to it when it stands outside a heading. Targets without text of their own still print nothing.: pass
- ✅ Recorded Verify of T003: `inline-target-*` and `empty-targets` passed; the repair changes no target code; own links followed again.
- **Surface**: typstpdf PDF output
- **Check**: read the link annotations of that PDF with `pypdf` and compare each destination with the position of the target text
- **Observed**: the five references in the paragraph on page 4 lead to the x position and line of their own target on page 3 (list item, term, `:param:`, figure caption, admonition title); the heading target's text is printed

### SC4 — In an admonition with a title that is nested in another admonition, a note or a topic, every level shows its own title, once.: pass
- ✅ Recorded Verify of T003: the `titles-*` documents passed. E5: `titles-three-levels` and `titles-note-in-admonition` are among them. Own page viewed.
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf` on an own page with a titled admonition in a `.. warning::`, three titled levels, and a note in a titled admonition; page viewed as PNG
- **Observed**: exit 0; `Warning`, `Inner of warning`, `Outer titled`, `Middle titled`, `Deepest titled` and `Note` stand once each on their own box, and the text after the inner boxes stays in the outer ones

### SC5 — Documents that already built correctly keep their extracted PDF text, white space aside, compared with commit 41b70bebed3dd2ea576d03e05501610404a3b521: the repository's documentation, the examples `examples/basic` and `examples/advanced`, and a probe project with every construct of criteria 1 and 2 in a paragraph or outside a table, as far as it built before.: pass
- ✅ Own comparison at the reviewed HEAD with a `git archive` of 41b70bebed3dd2ea576d03e05501610404a3b521: documentation (same doctrees, 311010 characters), `examples/basic` (1920) and `examples/advanced` (8591) have equal text without white space. Of the 2109 own footnote pages, none that built before fails now: 961 are equal, 394 only gain text, 46 change because the old title or order was wrong (titles of nested admonitions, footnote text inside the line). For probe pages without a footnote body the cycle 1 comparison stands; the repair cannot reach them.
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -b typstpdf` with the code before and after on `docs/source`, `examples/basic` and `examples/advanced`, texts extracted with `pypdf` and compared
- **Observed**: all six builds exit 0, with the same warnings before and after; the three texts are equal

### SC6 — `.github/workflows/ci.yml` has no macOS job. A separate workflow runs the test suite on macOS with Python 3.14 once a week and on manual dispatch, and on no other event. `CLAUDE.md`, the comments in the workflows and `tests/test_ci_matrix_gate.py` describe that arrangement, and a test pins both workflow files.: pass
- ✅ `.github/workflows/ci.yml`, `.github/workflows/macos.yml`, `CLAUDE.md` and `tests/test_ci_matrix_gate.py` are byte-identical to the T002 landing, so the cycle 1 evidence stands: files read, recorded Verify of T002 with 6 passed.

### SC7 — `CHANGELOG.md` has entries for the fixes of criteria 1 to 4 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals.: pass
- ✅ `CHANGELOG.md` is byte-identical to the T001 landing; read again, lines 30-48: entries for cells and captions (SC1), inline markup and field names (SC2), inline target text (SC3) and nested titles (SC4), still accurate after the repair.

## Fixed since last cycle

- SC1 and T001/AC1 — confirmed fixed: `table_caption`, `in_thead` and `_captioned_diagram` now start neutral in a footnote body and are restored after it. One caption, one `Caption note.`, no header rows from the citing cell, and the figure in a diagram caption's footnote builds. No other state leaks in the 2109 own pages. No regression found.

## Summary for orchestrator

- blocked findings: none
- repeat offenders: none
- warnings worth a human eye: references into the repeated header of a table longer than a page abort (belongs to #237); an option list or glossary in a footnote first cited from a definition term aborts, next to the excluded definition list
