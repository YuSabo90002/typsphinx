---
id: T001
title: Run registered node handlers and correct the docstrings
wave: 1
deps: []
status: pending
agent: null
base: null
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
