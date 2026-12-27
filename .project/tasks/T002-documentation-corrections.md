---
id: T002
title: Correct the documentation and build its examples in the suite
wave: 1
deps: [T001]
status: done
agent: build_T002
base: f7d02166dc85592395a19f5e828d3cd86b524e90
worktree: null
task_branch: null
files:
  - docs/source/index.rst
  - docs/source/installation.rst
  - docs/source/contributing.rst
  - docs/source/changelog.rst
  - docs/source/examples/index.rst
  - docs/source/examples/basic.rst
  - docs/source/examples/advanced.rst
  - docs/source/user_guide/builders.rst
  - docs/source/user_guide/configuration.rst
  - docs/source/user_guide/diagrams.rst
  - docs/source/user_guide/output_layout.rst
  - docs/source/user_guide/templates.rst
  - CHANGELOG.md
  - CLAUDE.md
  - examples/advanced/README.md
  - examples/advanced/index.rst
  - examples/advanced/chapter2.rst
  - examples/advanced/_typst/custom.typ
  - examples/basic/README.md
  - examples/charged-ieee/README.md
  - tests/test_docs_examples_build_gate.py
  - tests/test_docs_contract_claims_gate.py
  - tests/test_advanced_example_abstract_gate.py
---

# T002 — Correct the documentation and build its examples in the suite

## Context

The codebase evidence and the documentation audit in this milestone's research folder name every error with
line, wrong text and checked fact. Read both completely, with finding T01: it lists the tests that pin text of
each page. This task covers R01 to R17, R19, R20, N01 to N28 and the rows 1, 2, 4 and 6 to 14 of the audit's
remediation queue. R18 is refuted and stays.

Line numbers are those of commit d3476e3c.

## Approach

- Write for users, in short and simple sentences. The text is translated into Japanese afterwards, so change only what is wrong or unclear and keep section titles where they are right.
- Build every example that you touch before you write it down. Where an example needs a template of its own or another setting, show it or say so.
- Fonts (R01): a font must be installed on the system and is named by its family; the bundle carries images and other files. No promise about fonts in the bundle.
- Third-party nodes (N01): one small complete example with a node of its own, tested, and what a handler must write, following the Interface contract. If mermaid stays as an example, its code must work.
- Per-file configuration (R06) becomes the real per-document templates with a link; the BibTeX example (R07) becomes honest plain citations with a link to the bibliography page.
- Deprecated package form: the pages recommend the dict form (N02); the policy says that this form gives no warning today (N27).
- Contributing: no Discussions, no code of conduct, no OpenSpec, no coverage number (N22, N23, R16).
- `CHANGELOG.md`: in released sections only R17, R19, R20 and the two dates. Under `[Unreleased]`, for users: registered node handlers now run, also in projects that had registered them without effect; the corrected error message; the documentation corrections in one line. Keep the planned items and the existing entry.
- "Tables and figures" becomes "Tables" in the README, `index.rst` and `chapter2.rst` of the advanced example.
- The gate `tests/test_docs_examples_build_gate.py` takes the code blocks out of the pages by section title or another stable anchor, writes a small project per example and builds it with typstpdf. It checks the exit code, warnings, and for examples that printed wrong text the text of the PDF. Put several examples into one test run where that saves time.

## Interface contract

```text
conf.py: app.add_node(NodeClass, typst=(visit, depart_or_None)[, typstpdf=(visit, depart_or_None)])
visit(self, node), depart(self, node): self is the TypstTranslator; raise nodes.SkipNode skips children and depart
builder "typst": typst handlers; builder "typstpdf": per node typstpdf, else typst
a handler writes Typst code-mode text with self.add_text(str), for example rect[...] followed by a line break
```

## Intent coverage

- SC2
- SC3
- SC5
- SC6

## Acceptance criteria

1. SC2: a table in the Log lists each finding R01 to R17 and N01 to N28 that concerns an `.rst` page with the new state. The HTML and the PDF of the documentation build with no warning beyond those at the base.
2. SC3: `tests/test_docs_examples_build_gate.py` builds these from the text of the pages: the configuration examples of N01 to N05 and N07, the template examples of N12 and N13 and the Academic template, the output layout example, the math examples of N16, the figure of N18, the minimal project of N19, both samples of N26, and both approaches of `examples/charged-ieee/README.md`. Each of these fails when its old text is put back; recorded in the Log.
3. SC5: `git diff` of `CHANGELOG.md` shows in released sections only R17, R19, R20 and the dates 2026-08-22 (0.9.0) and 2026-09-22 (0.9.6). `[Unreleased]` names the handlers and the message.
4. SC6: the rows 1, 2, 4 and 6 to 14 are done; the four examples build with typstpdf, and "Custom typography" uses a font that Typst brings along.
5. E3: a test proves that the gate fails when a marked example is missing from its page.
6. The new gate takes at most 60 seconds with one worker; the time is in the Log.
7. black, ruff and mypy are clean.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider -n 4 --dist loadfile tests/test_docs_examples_build_gate.py tests/test_docs_contract_claims_gate.py tests/test_advanced_example_abstract_gate.py tests/test_registry_documentation_gate.py tests/test_deps_contract_docs_gate.py tests/test_authors_pipeline_stage_gate.py tests/test_output_layout_docs_gate.py tests/test_hand_compile_root_gate.py tests/test_quickstart_docs_gate.py tests/test_graphviz_docs_gate.py tests/test_bibliography_docs_gate.py tests/test_bundle_layout_sweep_gate.py tests/test_docs_template_layout_gate.py tests/test_readthedocs_config.py tests/test_codly2_output_gate.py tests/test_renovate_config_gate.py tests/test_changelog_page_gate.py tests/test_changelog_extraction.py tests/test_release_0_9_8_docs_gate.py tests/test_release_0_10_0_docs_gate.py tests/test_release_1_0_0_docs_gate.py tests/test_release_1_0_1_docs_gate.py
```

Heavy: no

## Log

- 2026-12-28 — planner: created from the approved intent, the codebase evidence and the documentation audit; no work done yet.
- 2026-12-28 — build_T002: done; every example that changed was built first. State of the findings on `.rst` pages:

  | Finding | New state |
  |---------|-----------|
  | R01 | A font is named by family and must be installed on the system; no font file in the bundle tree; same note in configuration.rst |
  | R02 | Lines re-wrapped; templates.rst in place, the paragraph in configuration.rst is new (R14) |
  | R03 | "One short" gone: without `params` also `authors`, `date` and `lang` are passed |
  | R04 | Sentence says which parameters typsphinx does not know and which the template does not declare; sample unchanged |
  | R05 | `uv sync --extra dev --extra docs`; the documentation tools come from the `docs` extra |
  | R06 | "Conditional Content" is now "Per-Document Templates" with `typst_document_templates` and a link |
  | R07 | Plain citations, link to the bibliography page; template with the empty References page gone |
  | R08 | The fifth element names `"typst"`; an entry without one uses the same key |
  | R09 | Place follows target and docname; nine files only if no name contains a directory |
  | R10 | Either `template` or `package`; neither = default template (built) |
  | R11 | Advice: a subdirectory of its own, for example `_typst/`; quoted messages unchanged |
  | R12 | Exception named; new section "Native Typst Math" with a built example |
  | R13 | Paragraph deleted |
  | R14 | Rewritten: no default mapping with a package |
  | R15 | TypstPDFBuilder stands at builder.py; the three missing modules are in the tree |
  | R16 | OpenSpec gone; feature request form named |
  | R17 | CHANGELOG.md span repaired (with R19, R20 and the two dates) |
  | N01 | Own node with directive, HTML and Typst functions; rules for the output; mermaid gone |
  | N02 | Dict form with `params` |
  | N03 | A package needs a function; the registry example has one |
  | N04 | `typst_template` and a complete template shown; the four other parameters named |
  | N05 | Uses charged-ieee; the default template takes names only |
  | N06 | Use a wrapping template through `typst_template`; no `typst_elements["lang"]` for a package |
  | N07 | `typst_elements` gone from the example, with the reason |
  | N08 | Sentence deleted |
  | N09 | Ids gone, except in the quoted message |
  | N10 | Both entries name `"typst"` |
  | N11 | All output files named; packages are downloaded in the first build (built without network and cache: `failed to download package`) |
  | N12 | Images and font stand in the template function; top-level content does not reach the document |
  | N13 | Title and author in `params` |
  | N14 | No nested markup |
  | N15 | "indexes" gone |
  | N16 | Single backslashes on both pages |
  | N17 | LaTeX through mitex; link to native math |
  | N18 | Caption without number, no `:align:` |
  | N19 | Tree, `index.rst` and `usage.rst` agree; no missing document |
  | N20 | Sentence deleted |
  | N21 | Section deleted |
  | N22 | Number deleted |
  | N23 | Discussions and code of conduct deleted |
  | N24 | `par({text("Hello")})` |
  | N25 | 0.7.1 is silent, from 0.9.0 a warning |
  | N26 | Both samples name a template of the reader; no `fontsize`, with the reason; authors as strings in the second |
  | N27 | Policy and list say that this form gives no warning |
  | N28 | No roles in comments |

- 2026-12-28 — build_T002: queue rows 1, 2, 4, 6-14 done. The four examples build with typstpdf, exit 0; examples/basic prints one old warning (`html_static_path entry '_static' does not exist`, conf.py unchanged and outside the files), the others none; the advanced example compiles without a Typst font warning and embeds Libertinus Serif. The label `figures-section` of chapter2.rst is now `tables-section`.
- 2026-12-28 — build_T002: documentation, clean builds: base html 1 warning (no `dot` binary), typstpdf 0; now the same.
- 2026-12-28 — build_T002: old text put back, one block at a time, in a copy of the tree; the test of the example fails each time. N01: unknown directive (the old text had no such node); N02 `unexpected argument: toctree_maxdepth`; N03 title missing; N04 `unexpected argument: doc_title`; N05 and N26 sample 1 `expected string, found dictionary`; N07 `typst_elements` beside `params`; N12 `unresolved import`; N13 "Paper Title"; R06 author missing; N16 "infty" and "mathbf" in the PDF; N18 double number; N19 nonexisting documents; N26 sample 2 `unexpected argument: subtitle`; approach 1 `ieee_abstract` not defined; approach 2 `unexpected argument: date`; R08 and N10: sentence on the fifth element.
- 2026-12-28 — build_T002: the Academic template is built, but its sample was right before and only the sentence (R04) changed, so there is no old block that could fail.
- 2026-12-28 — build_T002: E3: `test_a_missing_example_is_an_error` removes, doubles and renames each of the marked examples. New gate: 55 tests, about 8.5 s with one worker.
- 2026-12-28 — build_T002: small errors corrected on the way: the dict form under "Template Function" had no package and no title; the commented package setting in examples/advanced/README.md used the deprecated form. Not corrected, outside the files: the commented settings in examples/advanced/conf.py (the mapping without the note, and the deprecated package form).
- 2026-12-28 — build_T002: limits of a handler, built and named on the page: a node beside other text in a link, or in the term of a definition list, stops the PDF build (`expected comma`).
- 2026-12-28 — build_T002: Verify through dispatch_driver.py: exit 0; 284 passed, 6 skipped; black, ruff and mypy clean.
- 2026-12-27 — orchestrator Verify (sidecar gsd-path-verify/task-t002-verify): pass, exit 0; output tail:
  ```
   + sphinxcontrib-devhelp==2.0.0
   + sphinxcontrib-htmlhelp==2.1.0
   + sphinxcontrib-jsmath==1.0.1
   + sphinxcontrib-qthelp==2.0.0
   + sphinxcontrib-serializinghtml==2.0.0
   + sphinxext-opengraph==0.13.0
   + tomli-w==1.2.0
   + tox==4.71.1
   + tox-uv==1.40.1
   + tox-uv-bare==1.40.1
   + twine==7.0.0
   + types-docutils==0.23.0.20261122
   + typing-extensions==4.16.0
   + typsphinx==1.0.1 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t002-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  440 files would be left unchanged.
  ```
