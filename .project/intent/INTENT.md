# Intent — typsphinx

Lane: quick   <!-- two deliverable-sized tasks without shared files in one wave, no open questions -->

Review panel: off

Finding skeptics: off

Surfaces: typstpdf PDF output

## Summary

Ordinary reStructuredText still makes the `typstpdf` build fail, or loses text
without a warning, depending on where it stands. This milestone fixes two root
causes: output that is written past a table cell (#238), and inline markup that
does not take part in separating its neighbours (#236). It also fixes two silent
losses found next to them: the text of inline targets and the titles of nested
admonitions. Separately, the macOS job leaves the main CI workflow, so that a
missing macOS runner no longer turns a CI run red (#239).

## Problem

- In a table cell, a footnote loses its text, an option list is printed out of
  order, and captioned figures, titled admonitions, definition lists, function
  signatures, glossaries and citations abort the build.
- `:sub:`, `:sup:`, footnote references, inline targets, `:index:`, `:envvar:`,
  `:pep:` and raw Typst roles abort the build in many containers, `:param:`
  descriptions included.
- The text of an inline target never reaches the PDF, not even in a paragraph.
- A CI run ends as `failure` when GitHub assigns no macOS runner.

## Users

- Authors who build PDFs from Sphinx projects, API documentation in particular.
- The maintainer, who reads the CI state of `main` and of pull requests.

## Success criteria

"Correct in the PDF" means: `sphinx-build -b typstpdf` exits 0 without a new
warning, and the extracted text of the PDF holds all text of the construct once,
in source order.

1. Inside a table cell, each of these is correct in the PDF: a footnote whose
   first reference is in the cell, a figure with a caption, a figure with a
   legend, a captioned `.. graphviz::`, an admonition with a title, a topic, a
   definition list, an option list, a glossary, a field list, a citation
   definition, a `py:function` and a `c:function` signature with parameters, a
   nested table, and a table after a paragraph in a list item. This holds for body
   and header cells of `list-table` and grid tables. A footnote in a table caption
   is correct as well.
2. Each of `:sub:`, `:sup:`, a footnote reference, an inline target, `:index:`,
   `:envvar:`, `:pep:` and an inline raw Typst role is correct in the PDF in each of
   these containers: paragraph, bullet and enumerated list item, table cell,
   definition term, classifier, glossary term, field body, `:param:` description,
   attribution, section heading, rubric, `centered`, `hlist`, figure caption,
   legend, table caption, the titles of an admonition, a topic and a sidebar, and a
   sidebar subtitle. Emphasis, strong and literal markup in a field name is correct
   as well. The exceptions are named under Scope: out.
3. The text of an inline target is in the PDF in every container of criterion 2,
   and a reference to it from a paragraph links to it when it stands outside a
   heading. Targets without text of their own still print nothing.
4. In an admonition with a title that is nested in another admonition, a note or a
   topic, every level shows its own title, once.
5. Documents that already built correctly keep their extracted PDF text, white
   space aside, compared with commit 41b70bebed3dd2ea576d03e05501610404a3b521: the
   repository's documentation, the examples `examples/basic` and
   `examples/advanced`, and a probe project with every construct of criteria 1 and 2
   in a paragraph or outside a table, as far as it built before.
6. `.github/workflows/ci.yml` has no macOS job. A separate workflow runs the test
   suite on macOS with Python 3.14 once a week and on manual dispatch, and on no
   other event. `CLAUDE.md`, the comments in the workflows and
   `tests/test_ci_matrix_gate.py` describe that arrangement, and a test pins both
   workflow files.
7. `CHANGELOG.md` has entries for the fixes of criteria 1 to 4 under
   `## [Unreleased]`, `### Fixed`, readable without knowing the internals.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC1 | empty | held-out | An empty cell and a cell that holds nothing but one of the listed constructs both build, and the cells after them keep their own content |
| E2 | SC1 | ordering | criterion SC1 | |
| E3 | SC2 | adjacency | held-out | The markup stands at the start, in the middle or at the end of the container, or directly next to another markup without text between them (such as a subscript followed by a superscript); all are correct |
| E4 | SC3 | empty | criterion SC3 | |
| E5 | SC4 | boundary | held-out | Three levels of nesting also keep three titles, and an untitled note inside a titled admonition keeps both titles |
| E6 | SC5 | none | dismissed | Comparison of two fixed commits |
| E7 | SC6 | none | dismissed | Static content of workflow files |
| E8 | SC7 | none | dismissed | Prose in one file |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | all | none | dismissed | Rendering fixes and CI configuration; nobody's data or safety is involved |

## Scope: in

- #238 and #236 with every combination of criteria 1 and 2, not only the reported ones ("3a").
- The text of inline targets and nested admonition titles ("2a").
- #239: macOS in its own workflow, weekly and on demand ("4a"). This replaces the
  earlier ruling that kept one macOS job in the CI matrix.

## Scope: out (vetoes)

- #235: markup inside `parsed-literal` and code-block captions — next milestone ("1a").
- #237: references to labels in headings, captions and legends, citations in
  headings, and a footnote in a heading that the contents page repeats — next
  milestone ("1a", "2a").
- Two rare nestings: a definition list inside a footnote that is first referenced
  from a definition term, and an admonition inside a footnote that is referenced from
  an admonition title.
- A release or a version change.
- Changes to the `@preview` package versions or to the names exported by `deps.typ`.

## Constraints

- A project can replace `deps.typ` through `typst_dependencies`; emitted files must
  not need a new export.
- Tests run on Linux and Windows in CI, need no `dot` binary and assert no
  locale-dependent text.
- The new workflow cannot run before it is on `main`; its first run is checked after
  the merge, outside the criteria.
- Required checks on `main` stay as they are; none of them is the macOS job.

## Current state (brownfield only)

- **What exists**: typsphinx 1.0.0; `typsphinx/translator.py` turns docutils nodes
  into Typst code. Inside tables, output goes to a second buffer, which several
  visitors do not know. Inline visitors follow three separator protocols; five
  visitors skip parts of them. Prototypes of both fixes passed the existing suite.
- **Must not break**: documents that build correctly today (criterion 5).
- **Doc-vs-code rulings**: DOCS-AUDIT queue 2 (`CLAUDE.md`, macOS lane) → fix-code,
  now in scope as criterion 6.
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- The combinations are many; the test must cover the lists of criteria 1 and 2 without
  making the suite slow.
- Extracted text does not show layout; footnotes in lists and rubrics in cells change
  their emitted Typst and need a look at the rendered page.

## Open questions

None.

## Corrections
