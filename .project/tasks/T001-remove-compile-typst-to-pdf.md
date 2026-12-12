---
id: T001
title: Remove compile_typst_to_pdf and name v2.0.0 in the typst_package warning
wave: 1
deps: []
status: pending
agent: null
base: null
worktree: null
task_branch: null
files:
  - typsphinx/pdf.py
  - typsphinx/removed_config.py
  - tests/test_pdf_generation.py
  - tests/test_config_naming_cleanup_gate.py
  - tests/test_nested_master_render_gate.py
  - tests/fixtures/nested_master_render_gate/conf.py
---

# T001 — Remove compile_typst_to_pdf and name v2.0.0 in the typst_package warning

## Context

typsphinx 1.0.0 preparation (INTENT.md, owner rulings 2A, 3A, 8A).

- `typsphinx/pdf.py:155-207` `compile_typst_to_pdf(typst_content, root_dir)` is marked deprecated "scheduled for removal in v0.7" yet still exists; the `typstpdf` builder uses `compile_typst_file_to_pdf` (`pdf.py:110`). Only `tests/test_pdf_generation.py:171-256` calls it; `pdf.py:114` (docstring of `compile_typst_file_to_pdf`), `tests/test_nested_master_render_gate.py:7` and `tests/fixtures/nested_master_render_gate/conf.py:11` mention it in prose. Remove the function and its tests; reword the prose mentions so they no longer name a removed function (describe the current `compile_typst_file_to_pdf` path instead). Keep `check_typst_available`, `get_typst_version`, `compile_typst_file_to_pdf`, `TypstCompilationError` and `_parse_typst_error` unchanged. If a test in `test_pdf_generation.py` exercises `_parse_typst_error` or error wrapping only through `compile_typst_to_pdf`, move that coverage onto `compile_typst_file_to_pdf` (write the content to a temp `.typ`) instead of deleting it.
- `typsphinx/removed_config.py:153-156` old-name-only warning: "'typst_package' was renamed to 'typst_template_package' in v1.0.0. The old name still works in this release, but will be removed; rename ..." Change it to state removal in v2.0.0 (e.g. "... still works in 1.x and will be removed in v2.0.0; rename ..."). The both-set warning (`removed_config.py:146-151`) keeps its meaning; adding the version there is optional. Warning counts must stay: old-only 1, both-set 1, new-only 0, neither 0.
- `tests/test_config_naming_cleanup_gate.py` asserts these warnings; extend its old-only assertion to require `v2.0.0` in the stripped warning line (colour-safe, `LC_ALL=C`).
- Docs, CHANGELOG and release gates are owned by T002 (parallel task); do not edit them.

## Approach

- Delete `compile_typst_to_pdf` and its now-unused imports; no shim, no alias.
- Edit only the declared files.

## Interface contract

- None

## Intent coverage

- SC4
- SC5

## Acceptance criteria

1. SC4: with only `typst_package` set, `-b typst` exits 0 and prints exactly one warning naming `typst_package` and `typst_template_package` and containing `v2.0.0`; both-set prints exactly one warning; new-only and neither print none (E4).
2. SC5: `grep -rn compile_typst_to_pdf typsphinx/ tests/` is empty; `uv run python -c "from typsphinx.pdf import compile_typst_to_pdf"` fails with ImportError; `check_typst_available`, `get_typst_version`, `compile_typst_file_to_pdf` still import (E5).

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs && LC_ALL=C uv run pytest tests/test_config_naming_cleanup_gate.py tests/test_pdf_generation.py tests/test_nested_master_render_gate.py -q -p no:cacheprovider && test -z "$(grep -rn compile_typst_to_pdf typsphinx/ tests/)" && ! uv run python -c "from typsphinx.pdf import compile_typst_to_pdf" && uv run python -c "from typsphinx.pdf import check_typst_available, get_typst_version, compile_typst_file_to_pdf" && grep -n "v2.0.0" typsphinx/removed_config.py && LC_ALL=C uv run pytest tests/ -q -p no:cacheprovider && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/
```

Heavy: yes

## Log

- 2026-12-12 — created by plan (quick lane, orchestrator-written)
