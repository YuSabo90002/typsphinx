---
id: T001
title: Rename typst_package to typst_template_package and remove typst_use_mitex and typst_package_imports
wave: 1
deps: []
status: done
agent: build_T001
base: 957fcbab354d97c4b079c886eb0392c191c9dfee
worktree: null
task_branch: null
files:
  - typsphinx
  - tests
  - tests/test_config_naming_cleanup_gate.py
  - tests/fixtures/config_naming_cleanup_gate
  - docs/source
  - examples
  - README.md
  - CLAUDE.md
  - CHANGELOG.md
---

# T001 — Rename typst_package to typst_template_package and remove typst_use_mitex and typst_package_imports

## Context

Before 1.0.0 the owner ruled three configuration changes (INTENT.md, rulings 1A-5A):

- `typst_package` selects a Typst Universe template package (template route only: `template_engine.py:185-208`, `generate_package_import()` at `template_engine.py:580-604`) but reads like a generic package import. Rename it to `typst_template_package`. Read sites: `__init__.py:54`, `template_registry.py:6,200,487` (synthesized `"typst"` entry: `package=getattr(config, "typst_package", None)`), `writer.py:342-496`, `builder.py:1552,1584,2446-2469` (warning text "Both 'typst_package' and 'typst_template' are ... 'typst_package' will be ignored."), `template_engine.py`. In 1.0.0 the old name must keep working: old only → used, plus exactly one warning naming both names; both set → new wins, exactly one warning naming both; neither → no warning. The `package` key inside `typst_document_templates` entries keeps its name (ruling 3A). Internal Python parameter/attribute names may follow the new name at your discretion.
- `typst_use_mitex`: `False` routes math through `_convert_latex_to_typst` (`translator.py:6400-6512`, a regex-level converter), read at `translator.py:6554-6563` (inline) and `6640-6650` (block). Remove the config value and the converter; math always renders through mitex (`mi(`...`)` inline, `mitex(`...`)` block); nodes with the `typst-native` class keep rendering as native Typst math.
- `typst_package_imports` (`__init__.py:55`, `writer.py:398`, `template_engine.py:268-297,593-596`) replaces the auto-generated `#import "<pkg>": <function>`. Remove it; the import line is always generated from the package and the template function name (or the whole module when no function is named).
- Removed values: add `typst_use_mitex` and `typst_package_imports` to `REMOVED_CONFIG_VALUES` in `typsphinx/removed_config.py` (bespoke messages: mitex is always used / the template function import is generated automatically; say "removed in v1.0.0"). Existing gate: `tests/test_removed_config_deprecation_gate.py`.
- Docs-audit fix-doc (ruling 5A): `examples/advanced/README.md:195-207` says admonitions render as `#info[]` / `#warning[]` / `#tip[]` / `#warning(title: "Important")[]` / via `#tip[]`, but the build emits code-mode `info({...})`, `warning({...})`, `tip({...})` calls (translator.py:6773-6823 mapping); `examples/basic/README.md:119` lists only codly and mitex — the deps.typ packages are codly, codly-languages, mitex, gentle-clues, diagraph (`typst_deps.py:92-97`).
- Out of scope (vetoes): `typst_elements`, `typst_template_mapping`, `typst_dependencies`, `documentclass`, the two template-selection routes, version bump/release, documenting `typst-native`.

## Approach

- Implement the old-name fallback in one place on `config-inited` (e.g. next to `check_config_at_init` in `removed_config.py`, reading the raw `conf.py` namespace as that module already does, or from the registered config values); register `typst_template_package` and do not register `typst_package`, `typst_use_mitex` or `typst_package_imports` (read the old name from the raw namespace); route every former `typst_package` read through the new name. Warnings use `sphinx.util.logging` so they appear once per build on stderr.
- Migrate every test fixture, test and example `conf.py` from `typst_package` to `typst_template_package` (so no fixture emits the new warning unintentionally); remove `typst_use_mitex` / `typst_package_imports` settings from fixtures and examples. Tests whose subject was the removed LaTeX converter or the removed imports list are deleted with the feature; assertions about native-math rendering are kept by switching their input to the `typst-native` class (e.g. the `-D typst_use_mitex=0` variant in `tests/test_inline_math_after_text_render_gate.py`). Do not weaken any other assertion.
- Add a subprocess gate `tests/test_config_naming_cleanup_gate.py` with fixtures under `tests/fixtures/config_naming_cleanup_gate/` (follow the `tests/test_*_gate.py` convention: `sys.executable -m sphinx` into a temp outdir) covering: new name; old name (wrapper `.typ` byte-identical to new name); both set; neither; `typst_use_mitex = False` and `= True`; `typst_package_imports` set; plus a `typst-native` math node. Packages need not be downloaded: assert on `-b typst` output and warnings. Strip ANSI SGR (`\x1b\[[0-9;]*m`) from captured lines before asserting; run under `LC_ALL=C`.
- Prose: update `docs/source/**` (configuration.rst Template Configuration and Math Rendering sections, templates.rst, quickstart.rst, examples pages, output_layout.rst, etc.), `examples/**` READMEs and conf.py files, `README.md`, `CLAUDE.md` (config surface paragraph, math mention, writer/template_engine notes) so the template package setting is `typst_template_package` and neither removed value appears as a usable setting; migration/removal notes may name the old values. Keep historical CHANGELOG entries unchanged.
- `CHANGELOG.md` `[Unreleased]`: add `### Changed` (rename; old name still works with a warning; migration: rename the setting) and `### Removed` (`typst_use_mitex` — math always uses mitex, use the `typst-native` class for native Typst math; `typst_package_imports` — delete the setting, the template function import is automatic) entries. Adjust release/changelog docs gates in `tests/` only where they count Unreleased sections, without weakening their other checks.
- Respect CLAUDE.md hazards: no `@preview` version literal outside `typst_deps.py`; do not touch the tox-uv pin.

## Interface contract

- None

## Intent coverage

- SC1
- SC2
- SC3
- SC4
- SC5
- SC6

## Acceptance criteria

1. SC1: with `typst_template_package` + `typst_template_function` (no `typst_template`), `-b typst` exits 0 and the wrapper `.typ` contains `#import "<package>": <function>` and applies the function; `__init__.py` registers `typst_template_package` and `template_registry.py` synthesizes the `"typst"` entry's package from it (E1).
2. SC2: old-name-only output is byte-identical to SC1's wrapper; warnings naming both `typst_package` and `typst_template_package`: old-only 1, both-set 1 (new value used), new-only 0, neither 0 (E2, N1).
3. SC3: `typst_use_mitex` not registered; setting it to `True` or `False` yields exactly one removed-value warning naming it; math renders `mi(` / `mitex(` either way; a `typst-native` math node renders as native `$...$`; `grep -rn _convert_latex_to_typst typsphinx/` is empty (E3, N2).
4. SC4: `typst_package_imports` not registered; setting it yields exactly one removed-value warning naming it; the import line names the template function regardless of the list (E4).
5. SC5: `grep -rnE 'typst_package\b|typst_use_mitex|typst_package_imports' docs/source examples README.md CLAUDE.md` hits only migration/removal notes; CHANGELOG `[Unreleased]` has the rename and both removals with migration instructions and no changed pre-existing line; the two example README fixes are present (E5).
6. SC6: full suite 0 failed, black/ruff/mypy clean, clean docs PDF build succeeds; `typst_elements` unchanged.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs && LC_ALL=C uv run pytest tests/test_config_naming_cleanup_gate.py tests/test_removed_config_deprecation_gate.py -q -p no:cacheprovider && test -z "$(grep -rn _convert_latex_to_typst typsphinx/)" && ! grep -nE '"typst_package"|"typst_use_mitex"|"typst_package_imports"' typsphinx/__init__.py && grep -n '"typst_template_package"' typsphinx/__init__.py && LC_ALL=C uv run pytest tests/ -q -p no:cacheprovider && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && rm -rf docs/_build && cd docs && LC_ALL=C uv run sphinx-build -b typstpdf -E source _build/pdf
```

Heavy: yes

## Log

- 2026-12-12 — created by plan (quick lane, orchestrator-written)
- 2026-12-12 — build_T001 implementation: registered `typst_template_package` (dropped `typst_package`/`typst_use_mitex`/`typst_package_imports` registrations); `removed_config.py` adds both removed values to REMOVED_CONFIG_VALUES and a RENAMED_CONFIG_VALUES fallback on config-inited (old only -> copied onto new name + 1 warning naming both; both set -> new wins + 1 warning; neither -> none); registry synthesis, builder warnings, writer and TemplateEngine import generation updated (imports list removed; TemplateEngine keeps its internal `typst_package` kwarg/attribute); `_convert_latex_to_typst` and the use_mitex branches deleted from translator. New gate tests/test_config_naming_cleanup_gate.py + fixtures/config_naming_cleanup_gate/. Fixtures/tests/examples migrated to the new name. Deleted tests (subject removed): test_config.py::test_typst_use_mitex_config, ::test_custom_typst_use_mitex_config; test_config_other_options.py::test_typst_package_imports_config_registered, ::test_typst_package_imports_default_none; test_template_engine.py::TestPackageTemplates::test_generate_package_import_with_items; test_math_fallback.py::test_fallback_converts_greek_letters, ::test_fallback_converts_frac, ::test_fallback_converts_sum, ::test_fallback_unsupported_syntax_warning. Native-math assertions moved to `typst-native` inputs (test_math_fallback.py; test_inline_math_after_text_render_gate.py now builds a typst-native variant of the same fixture, native PDF-text golden unchanged and passing). Gates adjusted: test_docs_contract_claims_gate.py (route token renamed, prefix-masking so `typst_template_package` is not read as `typst_template`), test_registry_documentation_gate.py (two phrase-map entries), test_release_0_10_0_docs_gate.py (Unreleased now Changed/Removed/Fixed/Documentation/Planned), test_repr_census_guard.py (four allowlist line numbers shifted by the deleted tests above; same assertions at the new lines, verified by diff). Docs/examples/README/CLAUDE.md/CHANGELOG [Unreleased] updated; example README fixes (admonition code-mode calls, five deps.typ packages) done.
- 2026-12-12 — build_T001 Verify: exit 0 — focused gates 33 passed; full suite 1963 passed, 1 skipped, 0 failed (LC_ALL=C); black/ruff/mypy clean; clean docs typstpdf build succeeded.
- 2026-12-12 — orchestrator Verify (sidecar gsd-path-verify/task-t001-verify): pass, exit 0; output tail:
  ```
   + sphinxcontrib-bibtex==2.7.0
   + sphinxcontrib-devhelp==2.0.0
   + sphinxcontrib-htmlhelp==2.1.0
   + sphinxcontrib-jsmath==1.0.1
   + sphinxcontrib-qthelp==2.0.0
   + sphinxcontrib-serializinghtml==2.0.0
   + tomli-w==1.2.0
   + tox==4.67.19
   + tox-uv==1.37.10
   + tox-uv-bare==1.37.10
   + twine==7.0.0
   + types-docutils==0.23.0.20261122
   + typing-extensions==4.16.0
   + typsphinx==0.10.0 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t001-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  418 files would be left unchanged.
  ```
