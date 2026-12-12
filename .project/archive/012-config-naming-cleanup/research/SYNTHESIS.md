# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Scope — rename `typst_package` → `typst_template_package` with old-name fallback warning; remove `typst_use_mitex` (and `_convert_latex_to_typst`) and `typst_package_imports` via removed_config.py; keep `typst_elements`, the registry `package` key and the `typst-native` class; docs/examples/CHANGELOG updated; README fix-doc rows 1-2; no release (INTENT.md Scope; owner rulings 1A-5A).
- Removal mechanism — `removed_config.py` `REMOVED_CONFIG_VALUES` + `check_config_at_init` on `config-inited` reading `config._raw_config` already warns once by name for removed values (`typsphinx/removed_config.py`; `tests/test_removed_config_deprecation_gate.py`) (evidence-codebase.md Map; plan measurement).
- Read sites of `typst_package` — `template_registry.py:487` (synthesized `"typst"` entry), `writer.py:342-496`, `builder.py:1552,1584,2446-2469` (incl. the "Both 'typst_package' and 'typst_template'" warning text), `template_engine.py:185-297,580-604`, `__init__.py:54` (plan measurement).
- `typst_use_mitex` read sites — `translator.py:6554-6563,6640-6650`; converter `translator.py:6400-6512`; tests setting it: test_config.py, test_math_fallback.py, test_deflist_term_inline_children_gate.py, test_nested_toctree_paths.py, test_translator_path_quoting_gate.py, test_inline_math_after_text_render_gate.py (`-D typst_use_mitex=0` native variant), fixtures integration_math_figures, preview_smoke, inline_math_after_text_render_gate (plan measurement).
- `typst_package_imports` read sites — `writer.py:398`, `template_engine.py:268-297,593-596`; tests test_template_engine.py, test_template_registry.py, test_config_other_options.py; `examples/advanced/conf.py:94-97` (plan measurement).
- About 60 files mention `typst_package` (16 under docs/source, examples, README.md); docs and examples are exercised by tests (docs PDF build, test_integration_advanced, docs-contract and release docs gates), so code, tests, fixtures and prose move together in one task (plan measurement).
- Windows proof via throwaway branch `ci/M012-probe`, never the bound branch (INTENT.md Constraints; M011 integrate block).

## For the planner

- **Wave-1 blockers**: none.
- **Walking skeleton**: T001 does the rename, both removals, fixture/test migration and prose in one coherent slice; a new gate builds fixtures setting the new name, the old name, both, neither, and each removed value, asserting output identity and warning counts.
- **Pitfalls → tasks**: tests covering the removed LaTeX converter are deleted with it, but native-math rendering assertions move to `typst-native` class inputs rather than disappearing; warning assertions colour-safe and `LC_ALL=C`; no literal triple-backtick in Verify (LESSONS 004).
