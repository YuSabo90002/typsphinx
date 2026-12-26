# Final Review — typsphinx

Reviewed HEAD: 334f101bec7bd9c86b4ee138893b6bfdb5f3456b
Overall verdict: pass

## Success criteria

### SC1 — Inside a table cell, each of these is correct in the PDF: a footnote whose first reference is in the cell, a figure with a caption, a figure with a legend, a captioned `.. graphviz::`, an admonition with a title, a topic, a definition list, an option list, a glossary, a field list, a citation definition, a `py:function` and a `c:function` signature with parameters, a nested table, and a table after a paragraph in a list item. This holds for body and header cells of `list-table` and grid tables. A footnote in a table caption is correct as well.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf <own cells project> <out>; text extracted with pypdf, pages rendered to PNG and viewed`
- **Observed**: Exit 0, no warning (the code before the change aborts on the same project with `unclosed delimiter`). In a `list-table` the footnote reference, figure with caption and legend, titled admonition, definition list, option list, glossary, `py:function` and `c:function` signatures, captioned graphviz diagram, field list, citation, nested table and table after a paragraph in a list item are complete, once, in order and inside their cells; header cells of a grid table hold a titled admonition and a definition list. The three notes (header cell, body cell, table caption) stand once each at the bottom of the page. A legend prints above its caption, in cells as in the unchanged layout outside tables, and the gate records that order. E1: the empty cells stay empty and their neighbours `after empty` and `gridafter` are intact; the held-out `cell-*` and `cell-without-output` tests passed in the project Verify. A topic cannot be written in a cell with the plain directive; the gate places the node there and passed.
- **Reference**: E1: tests/test_container_markup_render_gate.py, recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (2490 passed, 7 skipped, 0 failed); footnote body holding a table: .project/review/wave-1.cycle2.md SC1
- **Finding**: none
- **Fix direction**: none

### SC2 — Each of `:sub:`, `:sup:`, a footnote reference, an inline target, `:index:`, `:envvar:`, `:pep:` and an inline raw Typst role is correct in the PDF in each of these containers: paragraph, bullet and enumerated list item, table cell, definition term, classifier, glossary term, field body, `:param:` description, attribution, section heading, rubric, `centered`, `hlist`, figure caption, legend, table caption, the titles of an admonition, a topic and a sidebar, and a sidebar subtitle. Emphasis, strong and literal markup in a field name is correct as well. The exceptions are named under Scope: out.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf <own inline project> <out>; text extracted with pypdf, page rendered to PNG and viewed`
- **Observed**: Exit 0, no warning (the code before the change aborts with `expected semicolon or line break`). `:sub:`, inline target, `:envvar:`, `:pep:` and a raw Typst role are present once and in order in a paragraph, list item, definition term, `:param:` description, heading, figure caption and admonition title, and a footnote reference in each of these but the heading (Scope: out); the notes 1 to 6 are at the bottom of the page. Classifier, rubric, `centered`, sidebar title and subtitle, attribution and a field name with emphasis, strong and literal are correct too. Subscripts and superscripts are set as such; no Typst code is printed. E3: the paragraph holds `:sub:` directly followed by text, then `:sup:` directly followed by `:sub:`, printed as H2Oupdn, and list item, term and title end in markup; the held-out start, middle, end and direct-neighbour cases of `inline_case` and the `chain-*` documents passed in the project Verify, which also covers the remaining containers.
- **Reference**: E3: tests/test_container_markup_render_gate.py, recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (2490 passed, 7 skipped, 0 failed)
- **Finding**: none
- **Fix direction**: none

### SC3 — The text of an inline target is in the PDF in every container of criterion 2, and a reference to it from a paragraph links to it when it stands outside a heading. Targets without text of their own still print nothing.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `walkthrough step 4 on the inline PDF: link annotations read with pypdf and their destinations compared with the target positions`
- **Observed**: The nine references in the paragraph on page 4 (paragraph, list item, term, `:param:`, figure caption, admonition title, rubric, sidebar title, attribution) lead to page 3, each to the line and x position of its own target. The text of the heading target is printed. The empty targets of `:envvar:`, `:pep:` and `:index:` print nothing and leave no gap.
- **Reference**: tests/test_container_markup_render_gate.py (`inline-target-*`, `empty-targets`), recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (2490 passed, 7 skipped, 0 failed)
- **Finding**: none
- **Fix direction**: none

### SC4 — In an admonition with a title that is nested in another admonition, a note or a topic, every level shows its own title, once.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `uv run python -m sphinx -b typstpdf <own nested admonitions project> <out>; text extracted, pages rendered to PNG and viewed`
- **Observed**: Exit 0, no warning. `Warning` and `Innerwarn`; `Levelone`, `Leveltwo` and `Levelthree`; `Note` and `Innote`; `Topichead` and `Intopic` stand once each on their own box, and text after an inner box stays in the outer one. The code before the change prints `Innerwarn` and `Levelthree` in place of the outer titles. E5: three levels keep three titles, and the untitled note inside `Holdsnote` keeps both titles; the held-out tests `titles-three-levels` and `titles-note-in-admonition` passed in the project Verify.
- **Reference**: E5: tests/test_container_markup_render_gate.py, recorded project Verify at this HEAD in .project/build/verify-ledger.jsonl (2490 passed, 7 skipped, 0 failed)
- **Finding**: none
- **Fix direction**: none

### SC5 — Documents that already built correctly keep their extracted PDF text, white space aside, compared with commit 41b70bebed3dd2ea576d03e05501610404a3b521: the repository's documentation, the examples `examples/basic` and `examples/advanced`, and a probe project with every construct of criteria 1 and 2 in a paragraph or outside a table, as far as it built before.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: `python -m sphinx -b typstpdf with the code of 41b70bebed3dd2ea576d03e05501610404a3b521 (git archive) and of the reviewed HEAD on docs/source (same doctrees), examples/basic and examples/advanced; pypdf texts compared without white space`
- **Observed**: All six builds exit 0, with the same number of output lines before and after (documentation 1, basic 1, advanced 0). The texts are equal: documentation 311010 characters, basic 1920, advanced 8591. The imported module path was printed for each build to prove which code ran. The probe project was compared in the wave reviews: pages that built before are equal or gain or correct text that was missing or wrong; the product is unchanged since the cycle 2 review (git diff ce0ea307..334f101b outside .project/ is empty).
- **Reference**: .project/review/wave-1.cycle1.md SC5, .project/review/wave-1.cycle2.md SC5, .project/tasks/T001-container-markup.md Log
- **Finding**: none
- **Fix direction**: none

### SC6 — `.github/workflows/ci.yml` has no macOS job. A separate workflow runs the test suite on macOS with Python 3.14 once a week and on manual dispatch, and on no other event. `CLAUDE.md`, the comments in the workflows and `tests/test_ci_matrix_gate.py` describe that arrangement, and a test pins both workflow files.

- **Verdict**: met
- **Check**: `read ci.yml, macos.yml, CLAUDE.md and tests/test_ci_matrix_gate.py; grep -n -i macos CLAUDE.md`
- **Observed**: `ci.yml` has only ubuntu-latest and windows-latest and no macOS job. `macos.yml` has exactly `schedule` (`17 3 * * 3`, once a week) and `workflow_dispatch`, and one `macos-latest` job that runs `tox -e py314` on Python 3.14. `CLAUDE.md`, the comments of both workflows and the gate docstring describe this. The gate pins both files and passed in the project Verify.
- **Reference**: .github/workflows/ci.yml:14, .github/workflows/macos.yml:8, CLAUDE.md:88, tests/test_ci_matrix_gate.py
- **Finding**: none
- **Fix direction**: none

### SC7 — `CHANGELOG.md` has entries for the fixes of criteria 1 to 4 under `## [Unreleased]`, `### Fixed`, readable without knowing the internals.

- **Verdict**: met
- **Check**: `sed -n 10,60p CHANGELOG.md`
- **Observed**: Under `## [Unreleased]`, `### Fixed`: entries for content in table cells and captions (criterion 1), inline markup and field names (criterion 2), the text of inline targets (criterion 3) and titles of nested admonitions (criterion 4), in terms of reStructuredText and visible errors, without internals.
- **Reference**: CHANGELOG.md, `### Fixed` under `## [Unreleased]`
- **Finding**: none
- **Fix direction**: none
