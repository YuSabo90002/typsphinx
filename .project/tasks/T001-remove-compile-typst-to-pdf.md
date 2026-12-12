---
id: T001
title: Remove compile_typst_to_pdf and name v2.0.0 in the typst_package warning
wave: 1
deps: []
status: done
agent: build_T001
base: 669c1a35ff5c2f2c59cc0b4ffd732966d8bf2045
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
- 2026-12-12 — build_T001: removed `compile_typst_to_pdf` (and unused `os`/`tempfile` imports) from `typsphinx/pdf.py`; reworded `compile_typst_file_to_pdf` docstring and the prose mentions in `tests/test_nested_master_render_gate.py` and `tests/fixtures/nested_master_render_gate/conf.py`. The 10 tests in `tests/test_pdf_generation.py` that called it were migrated (none deleted) to a `_compile_content` helper that writes a temp `.typ` and compiles via `compile_typst_file_to_pdf`, keeping `TypstCompilationError`/`_parse_typst_error` coverage. Old-only `typst_package` warning now reads "... still works in 1.x and will be removed in v2.0.0; ..."; gate asserts `v2.0.0` in the single stripped warning line.
- 2026-12-12 — build_T001 Verify: exit 0 — targeted 47 passed; grep empty; ImportError raised; remaining imports OK; full suite 1963 passed / 1 skipped (LC_ALL=C); black 418 unchanged; ruff clean; mypy no issues.
- 2026-12-12 — orchestrator Verify (isolate gsd-path-task/T001): pass, exit 0; output tail:
  ```
  tests/test_typst_lang_gate.py:768
    /home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/task/T001/tests/test_typst_lang_gate.py:768: PytestWarning: fixture 'de_default_build_dir' is wrapped by @staticmethod above @pytest.fixture; place @pytest.fixture above @staticmethod
      @staticmethod
  
  tests/test_user_template_relative_asset_gate.py:91
    /home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/task/T001/tests/test_user_template_relative_asset_gate.py:91: PytestWarning: fixture 'build' is wrapped by @staticmethod above @pytest.fixture; place @pytest.fixture above @staticmethod
      @staticmethod
  
  -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
  =========== 1963 passed, 1 skipped, 27 warnings in 255.87s (0:04:15) ===========
  All checks passed!
  Success: no issues found in 10 source files
  Resolved 95 packages in 0.86ms
  Checked 94 packages in 0.77ms
  Traceback (most recent call last):
    File "<string>", line 1, in <module>
      from typsphinx.pdf import compile_typst_to_pdf
  ImportError: cannot import name 'compile_typst_to_pdf' from 'typsphinx.pdf' (/home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/task/T001/typsphinx/pdf.py)
  All done! ✨ 🍰 ✨
  418 files would be left unchanged.
  ```
