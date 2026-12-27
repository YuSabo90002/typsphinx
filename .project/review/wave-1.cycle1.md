# Review — wave 1, cycle 1

Reviewed HEAD: 7ec4008f8d6a3a66db8bc2a472cc1298168056b7
Review scope: final

Wave verdict: pass
Cycle: 1
Depth: full
Tasks reviewed: 2

Inspection: immutable patches in the sidecar at the reviewed HEAD; the parent of each landing commit equals the recorded task base (1d0dd214: da5fc16c, a9ad65c2: f7d02166).

## T001 — Run registered node handlers and correct the docstrings: pass

- ✅ T001/AC1 — `typsphinx/writer.py` `_add_registered_handlers()`; recorded Verify exit 0, 2089 passed; own builds with both a new node and `override=True`. No `self.visit_*()` or `self.depart_*()` call is left in `translator.py`. 198 fixture projects (970 `.typ` files) are identical with the package of the base and of HEAD.
- ✅ T001/AC2 — own HTML build: 0 `<cite>`, no lost backslash in the nine docstrings; corrected facts read in the diff.
- ✅ T001/AC3 — `typsphinx/pdf.py` `check_typst_available()` and its two tests.
- ✅ T001/AC4 — E1: `test_handlers_of_new_nodes_run[typstpdf]` in the recorded Verify; own build confirms per-node fallback.
- ✅ T001/AC5 — E2: `write(...), None`, SkipNode and `html_box` in the same test; the warning keeps its text.
- ✅ T001/AC6 — recorded Verify: black, ruff and mypy clean.
- ✅ T001/IF1, T001/IF2, T001/IF3, T001/IF4 — the interface block holds in the code and in the builds above: handler tuples with an optional depart, `self` is the translator, `typstpdf` over `typst` per node, code-mode output with `self.add_text()`.

Warnings (non-blocking):
- none

Contract violations (blocking):
- none

## T002 — Correct the documentation and build its examples in the suite: pass

- ✅ T002/AC1 — the table in the Log lists the findings; each entry compared with the diff of the pages. HTML build: only the known `dot` warning; typstpdf build of the documentation: no warning.
- ✅ T002/AC2 — own mutation with the old pages: the tests of the corrected examples fail; with the new pages they pass. The Academic template had no wrong sample, as the Log says.
- ✅ T002/AC3 — 7 released lines changed, all named; `[Unreleased]` names handlers and message.
- ✅ T002/AC4 — rows checked; four examples built with exit 0; Libertinus Serif is embedded.
- ✅ T002/AC5 — E3: `test_a_missing_example_is_an_error`, one case per marked example.
- ✅ T002/AC6 — the Log records about 8.5 s with one worker; own runs took under 3 s with four.
- ✅ T002/AC7 — recorded Verify exit 0, 284 passed, 6 skipped; black, ruff and mypy clean.
- ✅ T002/IF1, T002/IF2, T002/IF3, T002/IF4 — the page documents the same interface, and its example builds with it.

Warnings (non-blocking):
- `configuration.rst`, "Do not use such a node in a link text or in the term of a definition list": the list is not complete. An inline node with a handler that follows all the rules also stops the PDF build (`cannot apply unary '+' to content`) beside text in a field value (also `:param x:`) and in the attribution of a block quote.
- `docs/source/index.rst` still says "Self-Contained PDF Generation"; `builders.rst` now says that Typst downloads packages. Not a named place of N11.

Contract violations (blocking):
- none

## Intent coverage

### SC1 — With `app.add_node(<node>, typst=(visit, depart))` in `conf.py`, `sphinx-build -b typst` and `-b typstpdf` both run the handlers: their output is in the `.typ` file and in the PDF, and there is no `unknown node type` warning. A registered handler wins over the handler of typsphinx for the same node. A project without such handlers gets the same `.typ` files as before.: pass
- ✅ T001/AC1, recorded Verify plus own builds: handlers run with both builders, output in `.typ` and PDF, no `unknown node type`; output of 198 fixture projects is byte-identical to base da5fc16c. E1: `test_handlers_of_new_nodes_run` passes for `typst` and `typstpdf` (pair_box own handler, plain_box fallback); own build with `typstpdf=` on one node and only `typst=` on another shows both in one PDF. E2: the same test covers a missing depart, SkipNode and an `html`-only node with one warning and its text; `test_handler_wins_and_gets_only_its_own_nodes` passes.
- **Surface**: sphinx-build
- **Check**: `sphinx-build -b typstpdf` (it also writes the `.typ` files) on a new project with the box directive, node and `typst=` handler; the same project with the `typst=` line removed; recorded E1 and E2 tests for `-b typst`
- **Observed**: success — `rect({` with the children in `index.typ`, "This paragraph stands in a frame." in the PDF, no warning; error — without the registration one `unknown node type: <box>` warning and the text stays in the PDF; empty — 198 projects without handlers unchanged; loading — not applicable

### SC2 — On the documentation site, each confirmed finding on an `.rst` page (R01–R16, N01–N28 in `evidence-codebase.md`) no longer applies: the statement agrees with the code, or it is gone. The section on third-party nodes shows an example that works. N27 is corrected in the text only.: pass
- ✅ T002/AC1: R01-R16 and N01-N28 on `.rst` pages compared one by one with the diff d3476e3c..HEAD, the code and the built HTML; none still applies. The third-party node example works as written; N27 changed in the text only.
- **Surface**: documentation site
- **Check**: `sphinx-build -b html docs/source /tmp/m012-review.JiSa/html`; read the built Configuration, Templates, Output Layout, Builders, Installation, Contributing, Basic and Advanced Examples pages as text (no graphical browser); copied the example of "Third-Party Extension Nodes" into a new project and built the PDF
- **Observed**: success — build with the one known `dot` warning, no stray double backticks, old phrases gone; the box is in the PDF. Own projects also confirm: `override=True` in `conf.py` for a node of another extension, native math, the mapped template (title empty, date none), a definition with neither `template` nor `package`, a package without a function stopping the build, `lang` on the package route, output paths `man/guide.typ` and `sub/a.typ`, embedded font families. Error state — see SC3

### SC3 — The suite builds the corrected examples from the text of the pages with typstpdf, and fails when one stops compiling: the configuration, template, output layout and math examples named in the findings, the two samples of the 0.7.1 guide, and both approaches of `examples/charged-ieee/README.md`.: pass
- ✅ T002/AC2: `tests/test_docs_examples_build_gate.py` takes the blocks from the pages and builds them with typstpdf; recorded Verify passes. Own mutation: with the d3476e3c version of each page put back, the matching tests fail (configuration 12, templates 2, basic 3, advanced 3, changelog guide 2, README 3, output layout 1 failures). E3: `test_a_missing_example_is_an_error` passes for every marked example (missing block, doubled block, renamed section).
- **Surface**: documentation site
- **Check**: gate run in a copy of the tree with one old page at a time; math examples of Basic and Advanced Examples through `test_documents_with_markup`; recorded gate output
- **Observed**: success — integrals and matrices in the PDF, no "infty" or "mathbf" text; both 0.7.1 samples and both README approaches build; error — an example that stops compiling fails the suite

### SC4 — On the API page of the documentation site, the built `api/index.html` contains no `<cite>` element from a typsphinx docstring and no lost backslash (the nine docstrings of R27), and the docstrings of R21–R25 and N29–N31 say what the code does.: pass
- ✅ T001/AC2: freshly built `api/index.html` (full documentation, furo) has 0 `<cite>` elements and no damaged form; all nine docstrings of R27 show their backslash. R21-R25 and N29-N31 read in source: each agrees with the code.

### SC5 — In `CHANGELOG.md` only the errors R17, R19, R20 and the dates of 0.9.0 (2026-08-22) and 0.9.6 (2026-09-22) are corrected in released sections; no other released line changes. `[Unreleased]` names what users notice.: pass
- ✅ T002/AC3: `git diff -U0 d3476e3c HEAD -- CHANGELOG.md` removes 7 lines only: R17 (1), R19 (3), R20 (1), the dates of 0.9.0 and 0.9.6; both new dates equal the commit dates of the tags. `[Unreleased]` names the handlers, the message and the documentation corrections.

### SC6 — Rows 1, 2, 4 and 6–14 of the remediation queue in `DOCS-AUDIT.md` are done as suggested; "Tables and figures" becomes "Tables" in the advanced example.: pass
- ✅ T002/AC4: rows 1, 2, 4 and 6-14 checked in the diff; "Tables" in README, `index.rst` and `chapter2.rst`; the advanced PDF embeds Libertinus Serif; the four examples build with exit 0.

### SC7 — The error message for a missing typst package no longer names the `[pdf]` extra and gives a command that installs the package.: pass
- ✅ T001/AC3: `typsphinx/pdf.py` message has no `[pdf]` and ends in `pip install typst`; the test asserts both (`tests/test_pdf_generation.py`).

## Summary for orchestrator

- blocked findings: none
- repeat offenders: none
- warnings worth a human eye: the incomplete list of places where a node with a handler stops the PDF build (`configuration.rst`)
