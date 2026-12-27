---
id: T001
title: Run registered node handlers and correct the docstrings
wave: 1
deps: []
status: done
agent: build_T001
base: da5fc16c09b3dcd82527614b263e1192c83c1665
worktree: null
task_branch: null
files:
  - typsphinx/builder.py
  - typsphinx/writer.py
  - typsphinx/translator.py
  - typsphinx/template_engine.py
  - typsphinx/template_registry.py
  - typsphinx/removed_config.py
  - typsphinx/typst_deps.py
  - typsphinx/pdf.py
  - tests/test_custom_node_handlers_gate.py
  - tests/test_api_page_docstrings_gate.py
  - tests/test_pdf_generation.py
  - tests/test_desc_rubric_decoupling_render_gate.py
  - tests/test_field_blocks_literals_render_gate.py
---

# T001 — Run registered node handlers and correct the docstrings

## Context

`TypstWriter.translate()` in `typsphinx/writer.py` builds `TypstTranslator(self.document, self.builder)` itself,
so handlers that an extension registers with `app.add_node(..., typst=...)` never run, although the user guide
describes exactly this. Many docstrings on the API page (`docs/source/api/index.rst`) are badly rendered or
outdated. Read the findings N01, R21 to R27, N29, N30,
N31, N33, T01 and T02 in the codebase evidence of this milestone completely; they name file, line and fact.

Sphinx itself looks handlers up in `registry.translation_handlers` by builder name, then by builder format, for
all nodes at once. `TypstPDFBuilder` has the name `typstpdf` and the format `pdf`, so the lookup of Sphinx is
not enough here.

## Approach

- Put the registered handlers on the translator instance, `typst` first and for the `typstpdf` builder its own handlers over them, per node. The API of Sphinx for this is `registry.translation_handlers`; keep unit tests that build a writer with a mock builder working.
- Some translator methods call `self.visit_emphasis()`, `self.visit_strong()` and others with dummy nodes to write markup for another node. A user's handler for `emphasis` must run only for real `emphasis` nodes; find all these calls and handle them.
- A project without registered handlers must write the same `.typ` files as before. Extensions that register `html` or `latex` only change nothing.
- Docstrings: double backticks for code, no lost backslash, correct facts. Where a version number would age again, leave it out. Internal ids such as `D-07` stay. Change no code besides the lookup and the message in `pdf.py`; comments that repeat a corrected statement are corrected too.
- The message in `check_typst_available()` names a command that works (`pip install typst`), because typst is a normal dependency.
- Tests: small projects built with `sys.executable -m sphinx` in a subprocess, as in the other gates; check the PDF text with pypdf.

## Interface contract

```text
conf.py: app.add_node(NodeClass, typst=(visit, depart_or_None)[, typstpdf=(visit, depart_or_None)])
visit(self, node), depart(self, node): self is the TypstTranslator; raise nodes.SkipNode skips children and depart
builder "typst": typst handlers; builder "typstpdf": per node typstpdf, else typst
a handler writes Typst code-mode text with self.add_text(str), for example rect[...] followed by a line break
```

## Intent coverage

- SC1
- SC4
- SC7

## Acceptance criteria

1. SC1: a test builds a project with its own node and a `typst=` handler with both builders; the output of the handler is in the `.typ` file and in the PDF text, without `unknown node type`. A registered handler for a node that typsphinx knows wins, and dummy nodes do not reach it. The `.typ` files of `docs/source` and of the examples are the same before and after the change of the lookup, apart from the changed docstrings; recorded in the Log.
2. SC4: a test builds the API page and finds no `<cite>` element in the text of typsphinx docstrings and none of the damaged forms of R27. The docstrings of R21 to R25 and N29 to N31 state what the code does.
3. SC7: a test proves that the message has no `[pdf]` and names a command that installs typst.
4. E1: tests prove that `typstpdf` uses its own handler when there is one, and that a node with only a `typst=` handler still works there while another node has a `typstpdf=` handler.
5. E2: tests prove a handler without a depart function, a visit that raises SkipNode, and a node registered for `html` only, which keeps the warning and its text.
6. black, ruff and mypy are clean.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider -n 4 --dist loadfile tests/test_custom_node_handlers_gate.py tests/test_api_page_docstrings_gate.py tests/test_pdf_generation.py tests/test_docstring_rest_census_guard.py tests/test_preview_version_sync.py tests/test_translator.py tests/test_desc_rubric_decoupling_render_gate.py tests/test_desc_content_indent_render_gate.py tests/test_field_blocks_literals_render_gate.py tests/test_removed_config_deprecation_gate.py tests/test_include_ledger_removal_gate.py tests/test_label_existence_guard_unit.py tests/test_template_registry.py tests/test_params_authors_writers.py tests/test_admonitions.py tests/test_authors_pipeline_stage_gate.py tests/test_citation_degradation_gate.py tests/test_document_metadata_render_gate.py tests/test_footnotes.py tests/test_include_edge_derivation_unit.py tests/test_inline_references.py tests/test_line_blocks.py tests/test_multi_master_metadata_no_leak.py tests/test_package_template_routing.py tests/test_topics.py tests/test_typst_elements_pass_through_gate.py tests/test_writer_path_quoting_gate.py
```

Heavy: no

## Log

- 2026-12-28 — planner: created from the approved intent and the codebase evidence; no work done yet.
- 2026-12-28 — build_T001: `TypstWriter._add_registered_handlers()` puts the `typst` handlers and over them, per node, those of the builder's own name on the translator instance (`builder._registry.translation_handlers`; the public `builder.app` is deprecated in Sphinx 9.1). A missing depart becomes a no-op, so the depart of typsphinx or of a base class does not run alone. Builders without Sphinx (mocks) are skipped.
- 2026-12-28 — build_T001: 13 calls `self.visit_*/depart_*()` between translator methods now go through the class (`TypstTranslator.visit_emphasis(self, ...)`): manpage, doctest_block, option_list, description, inline, title_reference, abbreviation. The empty `inline` that carries ids in an acks sentence got a private class. An AST test forbids new `self.visit_*()` calls.
- 2026-12-28 — build_T001: `.typ` before (git archive da5fc16c) and after, same content, `-b typst`: after the lookup change alone, all files of docs/source, examples/basic and examples/advanced identical except `api/index.typ` (the entry of the new method `visit__acks_ids`); with the docstrings only `api/index.typ` differs. examples/charged-ieee approach1 and approach2: identical (final state only).
- 2026-12-28 — build_T001: docstrings: 157 single-backtick spans doubled, R21-R25, R27, N29-N31 corrected; R25 named one broken literal, the page test found three more (`visit_option_group`, `visit_acks`, `visit_doctest_block`), also fixed. An AST comparison without docstrings shows no other code change than the lookup, the class-qualified calls, the acks class and the message in pdf.py.
- 2026-12-28 — build_T001: new tests against the package of the base: 8 failed (5 handler tests, 2 page tests, 1 message test). With the lookup but `self.`-calls: 3 handler tests fail. With Sphinx's all-or-nothing lookup for `typstpdf`: the typstpdf test fails.
- 2026-12-27 — orchestrator Verify (sidecar gsd-path-verify/task-t001-verify): pass, exit 0; output tail:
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
   + typsphinx==1.0.1 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t001-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  439 files would be left unchanged.
  ```
