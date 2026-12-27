---
id: T002
title: Correct the documentation and build its examples in the suite
wave: 1
deps: [T001]
status: pending
agent: null
base: null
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
