# Docs Audit

<!-- Written by the docs auditor (/gsd-path-docs-audit or /gsd-path-inspect).
     Every verdict carries evidence; a verdict without evidence is a defect. -->

Repo root: /home/yuta/Documents/typsphinx
Audited: 2026-12-12
Audited HEAD: b931093225d074b5a0a1d687435120f1561b3f73
Alignment mode: no

## Summary

| Verdict | Count |
|---------|-------|
| verified | 95 |
| stale | 0 |
| aspirational | 0 |
| unverifiable | 0 |
| descriptive docs (no testable claims) | 36 |

Worst drift: none in the audited docs; the only residual inconsistency is a non-inventoried code comment (examples/charged-ieee/approach2/conf.py:21-27 says setting `typst_template_package` alongside `typst_template` switches to the package-only route, while builder.py:2442-2450 warns and honours `typst_template`), which examples/charged-ieee/README.md:163-164 already describes correctly.

Commands were run only in the verify sidecar at HEAD b9310932, provisioned with `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs` (shim check `grep -q typsphinx-fhs-run "$(command -v uv)"` passed), all via `uv run` under `LC_ALL=C`, build output directed to a scratch directory outside the sidecar; `git status --short` stayed empty apart from this file. "sidecar" below means that checkout. The changed set since db1109fe covers six of the eight claim-bearing docs plus typsphinx/__init__.py, builder.py, removed_config.py, template_engine.py, template_registry.py, translator.py and writer.py, so every claim below was re-verified; no row is carried. Prior queue rows 1-2 (examples/advanced/README.md admonitions; examples/basic/README.md package list) were re-verified against the current files and are now `verified`.

## Doc: CHANGELOG.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "`typst_package` is renamed to `typst_template_package` ... a `conf.py` setting only `typst_package` builds exactly as before and prints one warning naming both names; one setting both uses `typst_template_package` and prints one warning" (Unreleased, Changed) | config | verified | __init__.py:56 registers only `typst_template_package`; removed_config.py:87-90 `RENAMED_CONFIG_VALUES`; sidecar `pytest tests/test_config_naming_cleanup_gate.py` passed incl. `test_old_name_is_byte_identical_and_warns_once`, `test_both_set_uses_new_name_and_warns_once` |
| "The `package` key inside `typst_document_templates` entries keeps its name" | config | verified | template_registry.py:371, :475 `definition.get("package")` |
| "`typst_use_mitex`: math is now always rendered through mitex ... Setting it prints one warning naming it and no longer changes the output ... give a math node the `typst-native` class" (Unreleased, Removed) | config | verified | removed_config.py:72-77; translator.py:6437-6441, :6517-6520 `typst-native` class check; gate tests `test_removed_value_warns_once_and_math_uses_mitex`, `test_math_output_identical_with_and_without_removed_value`, `test_converter_is_gone` passed |
| "`typst_package_imports`: the template package import (`#import \"<package>\": <function>`, or the whole module when no function is named) is always generated ... Setting it prints one warning" | config | verified | template_engine.py:577-599 `generate_package_import`; removed_config.py:78-83; gate tests `test_removed_value_warns_once_and_import_is_generated`, `test_whole_module_import_without_function` passed |
| "Option lists, definition-list classifiers and productionlists now render" (Unreleased) | feature | verified | translator.py:3046 `visit_option_list`, :3009 `visit_classifier`, :3204 `visit_productionlist` |
| "Horizontal lists (`hlist`), sidebars, `centered` text, `acks` and PEP 695 type parameters now render" | feature | verified | translator.py:6196 `visit_hlist`, :6244 `visit_sidebar`, :6267 `visit_centered`, :6299 `visit_acks`, :7887 `visit_desc_type_parameter` |
| "the `unknown node type` warning can be silenced with `suppress_warnings = [\"typsphinx.unknown_node\"]`" | config | verified | translator.py:6328 `unknown_visit`; :6361 `unknown node type: {node}` with `subtype="unknown_node"` (:6363) |
| "README simplified: configuration, advanced usage and development details moved to the manual" | status | verified | README.md has only a minimal conf.py snippet (lines 60-72) and links to the manual (lines 125-136) |
| "Planned for Future Releases: Index generation, Pre-commit hooks" (listed as not yet shipped) | status | verified | translator.py:6962-6968 `visit_index` raises `nodes.SkipNode`; no `.pre-commit-config.yaml` at repo root — both still unbuilt, consistent with "planned" |
| "Every `typst` and `typstpdf` build writes [`<outdir>/_typsphinx/deps.typ`] ... imports the five Typst Universe packages ... defines `typsphinx-init`" (0.10.0) | feature | verified | sidecar `sphinx-build -b typst` on examples/basic → `_typsphinx/deps.typ` with five `@preview` imports and `#let typsphinx-init(body)` |
| "Every content file and every wrapper now starts with `#import \"/_typsphinx/deps.typ\": *` and `#show: typsphinx-init`" | feature | verified | built examples/basic `index.typ` lines 1-2 and examples/advanced `advanced-example.typ` lines 1-2 |
| "New `typst_dependencies` configuration value ... an empty, non-string or missing value stops the build with a `typst_dependencies:` error" | config | verified | __init__.py:49 registers it; builder.py:2664, :2669, :2675, :2680 `typst_dependencies:` error messages |
| "Template dependency drift warning ... (`template dependency drift: ...`)" | feature | verified | builder.py:2553 `_warn_template_dependency_drift`, message at :2606 |
| "Python 3.14 support ... classifier, ... CI test matrix ... and tox (`py314`)" | config | verified | pyproject.toml:23 classifier 3.14; tox.ini:2 env_list includes py314; .github/workflows/ci.yml:18 python-version includes '3.14' |
| "Every code block is now one code-mode `codly.new(raw(...), ...)` expression" | feature | verified | built examples/basic index.typ contains 3 `codly.new(raw(` occurrences; advanced chapter2.typ:148 sample |
| "`/_typsphinx/deps.typ` exports `codly` as a module ... `#import \"@preview/codly:2.0.0\" as codly`" | feature | verified | generated deps.typ line 3; typst_deps.py:93 |
| "The five package versions have a single source ... `typsphinx/typst_deps.py`" | structure | verified | typst_deps.py:92 `DEFAULT_PACKAGES`; sidecar `pytest tests/test_preview_version_sync.py` passed |
| "The repository's own templates no longer pin package versions" | structure | verified | grep for `@preview/` specs of codly, mitex, gentle-clues, diagraph in docs/source/_typst and examples → no hits; tests/test_preview_version_sync.py passed |
| "Hand compiles of `-b typst` output need the output directory as the compile root" | feature | verified | content files import root-absolute `/_typsphinx/deps.typ`; typst-py compile of examples/basic wrapper with root=outdir → 83205-byte PDF |
| Release headings 0.1.0b1 … 0.10.0 each have a link-reference line and a git tag; "`typst_template_assets` ... removed (CONF-19)", "`typst_authors` ... removed (CONF-10)" (lines 592, 747) | status | verified | loop over 26 `## [x.y.z]` headings: every `v<ver>` tag resolves and every `[ver]:` link line exists; CHANGELOG.md:1709 `[Unreleased]` compares `v0.10.0...HEAD`; removed_config.py:48-61 warns for both names, neither registered in __init__.py:45-63 |

## Doc: CLAUDE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "`setup(app)` registers both builders and all `typst_*` config values" | structure | verified | typsphinx/__init__.py:41-63 |
| "Builders are auto-discovered via `sphinx.builders` entry points (declared in `pyproject.toml`)" | integration | verified | pyproject.toml `[project.entry-points."sphinx.builders"]`; sidecar `pytest tests/test_entry_points.py` passed |
| "`finish()` writes `<outdir>/_typsphinx/deps.typ` ... copies each used key's whole template bundle ... warns on template dependency drift" | structure | verified | builder.py:2532 `finish`, :2548 `_write_dependencies_file()`, :2549 `copy_image_files()`, :2550 `_copy_used_template_bundles()`, :2551 `_warn_template_dependency_drift(...)` |
| "`TypstPDFBuilder` (`name=\"typstpdf\"`) subclasses it" | structure | verified | builder.py:2698 `class TypstPDFBuilder(TypstBuilder)`, :2721 `finish` |
| "`TypstWriter.translate()` ... `TypstWriter.render_wrapper()`" | structure | verified | writer.py:235 `translate`, :270 `render_wrapper`; writer.py:28 imports `deps_preamble_lines` |
| "`TypstTranslator` ... `N802` is ignored in ruff" | config | verified | pyproject.toml:147 "N802" in ruff ignore |
| "`TemplateEngine` ... generates the optional `typst_template_package` import (always `#import \"<package>\": <function>`, or the whole module when no function is named) ... hard-codes no `@preview` package version" | structure | verified | template_engine.py:577-599 `generate_package_import`; `grep -n '@preview' typsphinx/template_engine.py` → no hits |
| "`typst_deps.py` — ... `DEFAULT_PACKAGES`, `render_default_deps()`, `deps_preamble_lines()`, and the comment-stripping pin scanner" | structure | verified | typst_deps.py:92, :114, :133, :150 `strip_typst_comments`, :218 `extract_preview_versions` |
| "`template_registry.py` — `resolve_template_registry()`, synthesizing the built-in `\"typst\"` key from the global `typst_template` / `typst_template_package` / `typst_template_function` values ... validates ... `resolve_registry_key()`" | structure | verified | template_registry.py:213 `resolve_template_registry`, :487 `package=getattr(config, "typst_template_package", None)`, :139 `_violates_conf17`, :494 `resolve_registry_key`; sidecar gate test `test_registry_synthesizes_typst_entry_from_new_name` passed |
| "`removed_config.py` — `check_config_at_init()`, connected to `config-inited` ... (`typst_template_assets`, `typst_authors`, `typst_toctree_defaults`, `typst_debug`, `typst_use_mitex`, `typst_package_imports`) ... honours the renamed `typst_package` ... with one warning naming both names" | structure | verified | __init__.py:75 `app.connect("config-inited", check_config_at_init)`; removed_config.py:47-83 six names, :87-90 rename map, `_apply_renamed_config_values`; gate tests passed |
| "`pathfmt.py` — leaf module ... `quote_path()` used ... by `builder.py`, `writer.py`, `translator.py` and `template_registry.py`" | structure | verified | pathfmt.py:43 imports only `os`; `from typsphinx.pathfmt import quote_path` at builder.py:23, writer.py:15, translator.py:19, template_registry.py:33 |
| "`pdf.py` — `check_typst_available()`, `get_typst_version()`, ... `TypstCompilationError`" | structure | verified | pdf.py:15, :59, :80 |
| "`templates/base.typ` import that file by the root-absolute path `/_typsphinx/deps.typ`" | structure | verified | typsphinx/templates/base.typ:11 |
| "`tests/test_preview_version_sync.py` asserts no five-package spec literal ..." | structure | verified | sidecar `pytest tests/test_preview_version_sync.py` passed |
| "`/_typsphinx/deps.typ`, its exported names and `typsphinx-init` are a public contract documented in `docs/source/user_guide/templates.rst`" | structure | verified | docs/source/user_guide/templates.rst:124-134 "Package Dependencies (``deps.typ``)" |
| "tox ... env_list: py312, py313, py314, lint, type, cov, docs" and `docs-html`, `docs-pdf`, `linkcheck` envs | command | verified | tox.ini:2 env_list; `[testenv:docs-html]` :67, `[testenv:docs-pdf]` :75, `[testenv:docs]` :83, `[testenv:linkcheck]` :92 |
| "`black --check .`", "`ruff check .`", "`mypy typsphinx/`" (match CI) | command | verified | sidecar: black → "418 files would be left unchanged."; ruff → "All checks passed!"; mypy → "Success: no issues found in 10 source files"; CI jobs `lint` (ci.yml:58), `type-check` (:79) |
| "`pytest -m \"not slow\"`" (slow marker registered) | command | verified | pyproject.toml:93 `slow` marker; sidecar `pytest --collect-only -q -m "not slow"` → 1865/1964 collected (99 deselected) |
| "`sphinx-build -b typst source build/typst`" / "`sphinx-build -b typstpdf source build/pdf`" | command | verified | sidecar builds of examples/basic and examples/advanced with both builders exit 0; typstpdf emitted `.pdf` |
| "`tox.ini` pins `tox-uv~=1.35`" and pin-sync list (pyproject dev extra, tox.ini, flake.nix, gate test) | config | verified | tox.ini:17 `requires = tox-uv~=1.35`; pyproject.toml:39 `tox-uv>=1.35,<2`; flake.nix:46 comment; sidecar `pytest tests/test_toolchain_config_gate.py` passed |
| "Python 3.12+ is required" | config | verified | pyproject.toml:10 `requires-python = ">=3.12"` |
| "Line length 88 (black); `E501` is ignored in ruff" | config | verified | pyproject.toml:111 `line-length = 88`; :143 "E501" |
| "`tests/roots/` holds only `test-basic`"; "`conftest.py` also provides `sample_doctree` and `temp_sphinx_app` fixtures"; `sphinx.testing.fixtures` loaded | structure | verified | `ls tests/roots` → test-basic; tests/conftest.py:12, :22, :46 |
| "CI ... ubuntu/windows/macos × py312/py313/py314 matrix, plus lint, type and cov jobs" | integration | verified | ci.yml:18 matrix; jobs `lint` (:58), `type-check` (:79), `coverage` (:100) |
| "A weekly `drift.yml` re-resolves latest allowed deps and files an issue on breakage. `release.yml` publishes to PyPI." | integration | verified | drift.yml:5 cron `0 0 * * 1`, :43-48 `gh issue comment/create`; release.yml:127 `publish-pypi` |
| "PATH carries seven bare commands: `uv`, `tox`, `ruff`, `black`, `mypy`, `pytest` and `sphinx-build` ... `typsphinx-fhs-run` ... a `typsphinx-shim:` line ... exits 127" | integration | verified | flake.nix:21 (uv + six `venvShimNames`), :66, :89, :111-112, :117, :148; host `grep -q typsphinx-fhs-run "$(command -v uv)"` succeeded |
| "Once `.venv` exists, `uv --version` reports the version `uv.lock` pins" | command | verified | sidecar `uv --version` → 0.13.6; uv.lock `name = "uv"` version 0.13.6 |
| "No manual `ln -sf` or `patchelf` step ... those two words appear in this sentence and nowhere else in this file" | structure | verified | `grep -n "ln -sf\|patchelf" CLAUDE.md` → only line 98 |
| Worktree recipe "`env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev`" then `uv run pytest` | command | verified | used to provision this sidecar (with `--extra docs`); subsequent `uv run pytest` runs passed |
| Configuration surface: `typst_template_package` "renamed from `typst_package` in v1.0.0 — the old name still works with a warning"; "Math always renders through mitex ... only a math node with the `typst-native` class is written as native Typst math — `typst_use_mitex` and `typst_package_imports` were removed in v1.0.0" | config | verified | __init__.py:45-63 registers neither removed name; removed_config.py:72-83 messages say "removed in v1.0.0"; translator.py:6437-6441; CHANGELOG.md Unreleased records the same changes (pyproject.toml:7 version still 0.10.0, so v1.0.0 is the upcoming release) |

## Doc: README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Requirements "Python 3.12 or higher", "Sphinx 9.1 or higher (below 10)", "typst-py 0.15.0 or higher (below 0.16)" | config | verified | pyproject.toml:10 `requires-python = ">=3.12"`, :29 `sphinx>=9.1,<10`, :31 `typst>=0.15.0,<0.16` |
| "`pip install typsphinx`" (From PyPI) | integration | verified | `curl https://pypi.org/pypi/typsphinx/json` → latest version 0.10.0 |
| "`uv sync`" / "`uv sync --extra dev`" | command | verified | pyproject.toml defines `dev` extra; sidecar `uv sync --extra dev --extra docs` exit 0 |
| "typsphinx is auto-discovered via entry points. Adding to extensions list is optional" | integration | verified | pyproject.toml sphinx.builders entry points; tests/test_entry_points.py passed |
| "`sphinx-build -b typst source build/typst`" / "`sphinx-build -b typstpdf source build/pdf`" | command | verified | sidecar builds of examples/basic (both builders) exit 0, produced .typ and .pdf |
| "Code blocks with syntax highlighting: Using the codly package, with line numbers and highlighted lines" | feature | verified | built advanced chapter2.typ:148 `codly.new(raw(...), number-enabled: false)` |
| "Mathematical expressions: LaTeX syntax via mitex, or native Typst math syntax" | feature | verified | built advanced chapter1.typ has 9 `mi(` calls; translator.py:6437-6441 writes `typst-native`-class math as native Typst |
| "Direct PDF generation: Self-contained PDF generation via typst-py (no external Typst CLI required)" | feature | verified | sidecar typstpdf builds produced basic-example.pdf and advanced-example.pdf; `which typst` → not found |
| "Multi-document support ... toctree integration using `#include()`" | feature | verified | built advanced-example.typ ends `#include("index.typ")`; index.typ:38-41 guarded `include("chapter1.typ")` |
| "Graphviz diagrams ... without a Graphviz installation ([guide])" / "Bibliographies and citations ... ([guide])" | feature | verified | tests/test_graphviz_render_gate.py, tests/test_bibtex_citation_render_gate.py exist; docs/source/user_guide/diagrams.rst, bibliography.rst exist; guide URLs → HTTP 200 |
| Documentation links (installation, quickstart, user_guide, configuration, output_layout, examples, api, contributing; Japanese `/ja/latest/`) | integration | verified | curl -L of all eight `/en/latest/` pages and `/ja/latest/` → 200 |
| "Status: Stable (v0.10.0) - Production ready"; "Python: 3.12+ \| Sphinx: 9.1+ \| Typst: 0.15+" | status | verified | pyproject.toml:7 version 0.10.0, :17 "Development Status :: 5 - Production/Stable"; deps as above |
| Acknowledged packages mitex, codly, gentle-clues, diagraph, typst-py | integration | verified | typst_deps.py:92-97; pyproject.toml:31 `typst` dependency |

## Doc: examples/advanced/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Project structure: conf.py, index.rst, chapter1.rst, chapter2.rst, `_typst/custom.typ`, README.md | structure | verified | `ls examples/advanced` and `ls examples/advanced/_typst` |
| "`sphinx-build -b typst . _build/typst`" generates advanced-example.typ, index.typ, chapter1.typ, chapter2.typ, `_template/typst/custom.typ` | command | verified | sidecar build → exactly those files plus `_typsphinx/deps.typ` |
| "The wrapper ... includes the master's content file, `index.typ`. The chapter includes live inside that content file" | feature | verified | built advanced-example.typ ends `#include("index.typ")`; chapter includes at index.typ:38-41 |
| toctree "generates a Typst compile-time guard" with the shown `context { set heading(offset: ...) if "index#0>chapter1" in state(...)... }` block | feature | verified | built index.typ:38-41 matches; wrapper line 18 `#state("typsphinx:include-edges", ()).update(("index#0>chapter1", "index#0>chapter2",))` |
| "`sphinx-build -b typstpdf . _build/pdf`" creates `.typ` and `.pdf` | command | verified | sidecar build → advanced-example.pdf + .typ files |
| "The custom template is already enabled in `conf.py` by: `typst_template = \"_typst/custom.typ\"`" | config | verified | examples/advanced/conf.py sets `typst_template = "_typst/custom.typ"` |
| Inline math "`:math:` → ``mi(`E = mc^2`)`` (emitted in code mode, so no `#` prefix)" | feature | verified | built index.typ:108 ``mi(`E = mc^2`)`` |
| "`typst_elements` ... Allowlisted keys only (papersize / fontsize / lang); any other key aborts the build" | config | verified | template_engine.py:101-115 allowlist; built wrapper lines 10-12 `lang: "en", papersize: "a4", fontsize: 11pt` |
| Admonitions "note ... (rendered as info({...}, title: \"Note\"))", "warning ... warning({...}, title: \"Warning\")", "tip ... tip({...}, title: \"Tip\")", "important ... warning({...}, title: \"Important\")", "seealso ... tip({...}, title: \"See also\")" | feature | verified | lines 194-207; built chapter2.typ:254-278 `info({...}, title: "Note")`, `warning({...}, title: "Warning")`, `warning({...}, title: "Important")`, `tip({...}, title: "Tip")`; translator.py:6691-6697 `visit_seealso` → `_visit_admonition(node, "tip")` |
| "See [Configuration Reference](../../docs/source/user_guide/configuration.rst)" | structure | verified | docs/source/user_guide/configuration.rst exists |
| "`typst_template_package = '@preview/charged-ieee:0.1.4'`" / "`typst_template_function = 'ieee'`" with "the template function named by typst_template_function is imported from it automatically" (commented examples) | config | verified | __init__.py:56-59 registers both; sidecar build of examples/charged-ieee/approach1 → paper.typ line 1 `#import "@preview/charged-ieee:0.1.4": ieee`; template_engine.py:592-596 |
| "Math is always rendered through the mitex package, which the generated `_typsphinx/deps.typ` imports ... (The `typst_use_mitex` setting was removed in v1.0.0 -- delete it ...)" | feature | verified | generated deps.typ line 5 `#import "@preview/mitex:0.2.7": mi, mitex`; removed_config.py:72-77 |

## Doc: examples/basic/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Prerequisites "Python 3.12 or higher", "Sphinx 9.1 or higher (below 10)" | config | verified | pyproject.toml:10 requires-python, :29 `sphinx>=9.1,<10` |
| "`sphinx-build -b typst . _build/typst`" creates `basic-example.typ` and `index.typ` at the root, template copied to `_template/typst/` | command | verified | sidecar build → basic-example.typ, index.typ, `_template/typst/base.typ`, `_template/typst/README.md`, `_typsphinx/deps.typ` |
| "`sphinx-build -b typstpdf . _build/pdf`" creates both `.typ` and `.pdf` | command | verified | sidecar build → basic-example.pdf, basic-example.typ, index.typ |
| "`typst compile _build/typst/basic-example.typ output.pdf`" (manual compile) | command | verified | no Typst CLI on PATH; equivalent typst-py `typst.compile(basic-example.typ, root=<its dir>)` (the CLI's default root) → 83205-byte PDF |
| Project structure `conf.py`, `index.rst`, `README.md` | structure | verified | `ls examples/basic` |
| conf.py contains "`extensions = ['typsphinx']`", "`typst_documents`" | config | verified | examples/basic/conf.py:15 `extensions`, :30 `typst_documents` |
| Troubleshooting "the generated `_typsphinx/deps.typ` imports codly, codly-languages, mitex, gentle-clues and diagraph from Typst Universe" | integration | verified | lines 118-120; generated deps.typ lines 3-7 import exactly those five `@preview` packages |
| Example tests | status | verified | sidecar `pytest tests/test_examples_basic.py` passed |

## Doc: examples/charged-ieee/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Approach 1 "Configuration-Based" in `approach1/`, `typst_template_function` dict with `name: ieee` and `params` incl. `authors` | config | verified | examples/charged-ieee/approach1/conf.py:71-80 `typst_template_function`; :22 `typst_template_package = "@preview/charged-ieee:0.1.4"`; README lines 44-55 |
| Approach 2 custom template importing `@preview/charged-ieee:0.1.4` and defining `project(...)` | structure | verified | approach2/source/_typst/_template.typ:5-7 |
| "`sphinx-build -b typst -c . source build/typst`" then "`typst compile paper.typ output.pdf`" (both approaches) | command | verified | sidecar builds of approach1 and approach2 exit 0 → `paper.typ`; no Typst CLI on PATH, typst-py compile of each `paper.typ` with root=its dir → 77760-byte PDF each |
| "Both approaches produce identical output when configured correctly" | feature | verified | sidecar `pytest tests/test_examples_charged_ieee_gate.py` passed incl. `test_both_approaches_render_identical_abstract` |
| Approach 2 "hardcodes the department, organization and location for every author and derives each email from the author's name" | structure | verified | approach2/source/_typst/_template.typ:28-34 |
| "Setting both `typst_template_package` and `typst_template` is unsupported: the build warns and ignores `typst_template_package`, honouring `typst_template`" | feature | verified | builder.py:2442-2450 warning "'typst_template' will be honoured and 'typst_template_package' will be ignored." (note: examples/charged-ieee/approach2/conf.py:21-27, not an inventoried doc, comments the opposite — that setting both switches to the package-only route) |

## Doc: tests/fixtures/state_guard_shapes_evidence/49-SHAPES-RED-EVIDENCE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Sections 1-7 name fixtures `state_guard_self_and_url_gate` … `state_guard_substring_key_gate` | structure | verified | section headings at lines 31-582; all seven directories exist under tests/fixtures/ |
| "`tests/test_state_guard_shapes_gate.py`'s 'no lost diagnostics' test can assert every warning recorded here is still present post-fix" | integration | verified | tests/test_state_guard_shapes_gate.py:60 reads this file, :68 section order; sidecar `pytest tests/test_state_guard_shapes_gate.py` passed |

## Doc: typsphinx/templates/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "every file in it, not just `base.typ`, is copied wholesale to `<outdir>/_template/typst/` on every build" | feature | verified | sidecar examples/basic build → `_template/typst/base.typ` and `_template/typst/README.md` |
| "`base.typ` — the default template ... overridable ... `typst_template` ... or `<srcdir>/_typst/base.typ`" | config | verified | __init__.py:46 `typst_template`; builder.py:2461 search path `path.join(str(self.srcdir), TEMPLATE_SEARCH_SUBDIR)` |
| "`README.md` ... is also the wheel-content canary for the packaging check in `.github/workflows/ci.yml`" | integration | verified | ci.yml:158-176 "Verify wheel carries the template bundle" checks `typsphinx/templates/README.md`; pyproject.toml:84 `templates/**/*` |
| "Register your own bundle with a `typst_document_templates` entry naming a `template` (or a Typst Universe `package`) ... fifth element ... `<outdir>/_template/<key>/`" | config | verified | __init__.py:64 `typst_document_templates`; template_registry.py:371 `package` key, :494 `resolve_registry_key`; builder.py:2332 `_copy_used_template_bundles` |

## Descriptive docs

- .agents/skills/async-python-patterns/SKILL.md
- .agents/skills/async-python-patterns/references/details.md
- .agents/skills/code-review-excellence/SKILL.md
- .agents/skills/deployment-pipeline-design/SKILL.md
- .agents/skills/deployment-pipeline-design/references/advanced-strategies.md
- .agents/skills/deployment-pipeline-design/references/details.md
- .agents/skills/docx/SKILL.md
- .agents/skills/error-handling-patterns/SKILL.md
- .agents/skills/error-handling-patterns/references/details.md
- .agents/skills/find-skills/SKILL.md
- .agents/skills/git-advanced-workflows/SKILL.md
- .agents/skills/git-advanced-workflows/references/details.md
- .agents/skills/github-actions-templates/SKILL.md
- .agents/skills/pdf/SKILL.md
- .agents/skills/pdf/forms.md
- .agents/skills/pdf/reference.md
- .agents/skills/pptx/SKILL.md
- .agents/skills/python-performance-optimization/SKILL.md
- .agents/skills/python-performance-optimization/references/advanced-patterns.md
- .agents/skills/python-performance-optimization/references/details.md
- .agents/skills/python-testing-patterns/SKILL.md
- .agents/skills/python-testing-patterns/references/advanced-patterns.md
- .agents/skills/python-testing-patterns/references/details.md
- .agents/skills/secrets-management/SKILL.md
- .agents/skills/skill-creator/SKILL.md
- .agents/skills/skill-creator/agents/analyzer.md
- .agents/skills/skill-creator/agents/comparator.md
- .agents/skills/skill-creator/agents/grader.md
- .agents/skills/skill-creator/references/schemas.md
- .agents/skills/sql-code-review/SKILL.md
- .agents/skills/sql-optimization/SKILL.md
- .agents/skills/uv-package-manager/SKILL.md
- .agents/skills/uv-package-manager/references/advanced-patterns.md
- .agents/skills/xlsx/SKILL.md
- AGENTS.md
- WORKFLOW.md

Scope: the `.agents/skills/` files are vendored, generic agent skills (pyproject.toml's black/ruff exclude comments call `.agents` "upstream Anthropic skill scripts"); they make no claims about typsphinx. AGENTS.md and WORKFLOW.md describe the installed GSD Path pipeline (its operating rules, distribution layout and phase SOP); in this application those are dependency claims, and neither makes a claim about typsphinx's commands, configuration or integrations.

## Alignment (alignment mode only)

- **INTENT success criteria**: n/a (alignment mode: no)
- **Done tasks**: n/a
- **SYNTHESIS decisions**: n/a
- **STATE vs frontmatter**: n/a

## User rulings

| Queue # | Ruling | User's words | Planned |
|---------|--------|--------------|---------|
| 1 | fix-doc | "5: A" (fix both stale example READMEs in M012) | T001 |
| 2 | fix-doc | "5: A" (fix both stale example READMEs in M012) | T001 |

## Remediation queue

| # | Doc | Claim | Verdict | Class | Suggested action |
|---|-----|-------|---------|-------|------------------|
