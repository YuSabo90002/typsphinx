# Intent — typsphinx

Lane: quick   <!-- two deliverable-sized tasks in one wave, no open questions -->

Review panel: off

Finding skeptics: off

Surfaces: documentation site, sphinx-build

## Summary

Correct the errors in the English documentation that came up during its translation and in
the inspection of this milestone: false statements, examples that fail or print garbage,
broken markup, and outdated docstrings on the API page. Make `app.add_node(...,
typst=...)` work as documented. Build the corrected examples in the test suite, so that
they stay right.

## Problem

- The user guide tells users to register Typst handlers for custom nodes with
  `app.add_node()`. typsphinx never reads them: the node ends in `unknown node type`.
- Several examples abort the PDF build when copied; the math examples print text like
  "int0infty" without a warning.
- About 60 further places are wrong, misleading or badly rendered (findings R01–R27 and
  N01–N33 in `evidence-codebase.md`, 14 rows in `DOCS-AUDIT.md`).

## Users

- People who set up typsphinx by copying from the documentation.
- Extension authors and users of extensions with nodes of their own.
- Japanese readers: the translation follows the English text.

## Success criteria

1. With `app.add_node(<node>, typst=(visit, depart))` in `conf.py`, `sphinx-build -b typst`
   and `-b typstpdf` both run the handlers: their output is in the `.typ` file and in the
   PDF, and there is no `unknown node type` warning. A registered handler wins over the
   handler of typsphinx for the same node. A project without such handlers gets the same
   `.typ` files as before.
2. On the documentation site, each confirmed finding on an `.rst` page (R01–R16, N01–N28
   in `evidence-codebase.md`) no longer applies: the statement agrees with the code, or it
   is gone. The section on third-party nodes shows an example that works. N27 is corrected
   in the text only.
3. The suite builds the corrected examples from the text of the pages with typstpdf, and
   fails when one stops compiling: the configuration, template, output layout and math
   examples named in the findings, the two samples of the 0.7.1 guide, and both approaches
   of `examples/charged-ieee/README.md`.
4. On the API page of the documentation site, the built `api/index.html` contains no
   `<cite>` element from a typsphinx docstring and no lost backslash (the nine docstrings
   of R27), and the docstrings of R21–R25 and N29–N31 say what the code does.
5. In `CHANGELOG.md` only the errors R17, R19, R20 and the dates of 0.9.0 (2026-08-22) and
   0.9.6 (2026-09-22) are corrected in released sections; no other released line changes.
   `[Unreleased]` names what users notice.
6. Rows 1, 2, 4 and 6–14 of the remediation queue in `DOCS-AUDIT.md` are done as
   suggested; "Tables and figures" becomes "Tables" in the advanced example.
7. The error message for a missing typst package no longer names the `[pdf]` extra and
   gives a command that installs the package.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC1 | ordering | held-out | With handlers for both builders, `typstpdf` uses its own; a node with only a `typst=` handler still works there, also when another node has a `typstpdf=` handler |
| E2 | SC1 | empty | held-out | A handler without a depart function, a visit that raises SkipNode, and a node registered for `html` only, which keeps the warning and its text |
| E3 | SC3 | empty | held-out | A page that lost the marked example fails the test; it does not pass with nothing to build |
| E4 | SC2 | none | dismissed | Prose |
| E5 | SC4 | none | dismissed | The search space is one built page; the check counts the elements |
| E6 | SC5 | none | dismissed | The diff of the file is the check |
| E7 | SC6 | none | dismissed | Twelve named rows |
| E8 | SC7 | none | dismissed | One message |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | all | none | dismissed | Documentation, docstrings and handler lookup; nobody's data or safety is involved |

## Scope: in

- `docs/source/**/*.rst`, `CHANGELOG.md`, `CLAUDE.md` (row 4), `examples/`, docstrings and
  the message in `typsphinx/`.
- The handler lookup for `app.add_node()`.
- Tests for the handlers and for the examples.

## Scope: out (vetoes)

- Loading fonts from a template bundle. The documentation says that a font must be
  installed on the system.
- A new warning for the deprecated `typst_template_function = "<name>"` package form.
- Removing the internal ids (`D-07`, `Phase 54`) from docstrings (N32).
- Rewriting history in released changelog sections or migration guides beyond the named
  errors. R18 and rows 3 and 5 of the queue stay as they are.
- GitHub Discussions and a code of conduct; the text about them is removed.
- A release.

## Constraints

- Gates read much of this text; see finding T01 for the tests per file.
- No dependency on network access beyond the packages that the tests fetch already.
- The new example builds must not make the CI test jobs noticeably slower.
- After the merge, the Japanese catalogs are updated in `typsphinx-doc-translations`. This
  is outside the repository and no criterion. The English `stable` pages change with the
  next release.

## Current state (brownfield only)

- **What exists**: a green suite (5456 passed, 7 skipped), documentation that builds as
  HTML and PDF without warnings about its content, 98 checked Markdown claims.
- **Must not break**: output of existing projects, the documentation gates, the Renovate
  patterns in the version table.
- **Doc-vs-code rulings**: recorded in DOCS-AUDIT.md, "全部推奨どおりでOK".
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- The outdated internal statements in `translator.py` docstrings were not all read; more
  can exist than the findings name.
- A project that registered `typst=` handlers so far without effect now runs them.

## Open questions

None.

## Corrections
