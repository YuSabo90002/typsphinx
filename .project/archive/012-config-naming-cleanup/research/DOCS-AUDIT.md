# Docs Audit

<!-- Written by the docs auditor (/gsd-path-docs-audit or /gsd-path-inspect).
     Every verdict carries evidence; a verdict without evidence is a defect. -->

Repo root: /home/yuta/Documents/typsphinx
Audited: 2026-12-12
Audited HEAD: db1109fe9e70d4354c57b46e277ec7ecd95d695e
Alignment mode: no

## Summary

| Verdict | Count |
|---------|-------|
| verified | 89 |
| stale | 2 |
| aspirational | 0 |
| unverifiable | 0 |
| descriptive docs (no testable claims) | 36 |

Worst drift: examples/advanced/README.md:195-207 says admonitions render as markup-mode `#info[]` / `#warning[]` / `#tip[]`, but the translator emits code-mode `info({...})` / `warning({...})` / `tip({...})` calls (no `#`, no trailing content block).

Commands were run only in the verify sidecar at HEAD db1109fe, provisioned with `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs` (shim check `grep -q typsphinx-fhs-run "$(command -v uv)"` passed), all via `uv run` under `LC_ALL=C`, build output directed to a scratch directory outside the sidecar; `git status --short` stayed empty apart from this file. "sidecar" below means that checkout.

## Doc: CHANGELOG.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Option lists, definition-list classifiers and productionlists now render" (Unreleased) | feature | verified | typsphinx/translator.py defines `visit_option_list`, `visit_classifier`, `visit_productionlist` (grep count 1 each) |
| "Horizontal lists (`hlist`), sidebars, `centered` text, `acks` and PEP 695 type parameters now render" | feature | verified | translator.py defines `visit_hlist`, `visit_sidebar`, `visit_centered`, `visit_acks`, `visit_desc_type_parameter` |
| "the `unknown node type` warning can be silenced with `suppress_warnings = [\"typsphinx.unknown_node\"]`" | config | verified | translator.py:6328 `unknown_visit`; :6361 logs `unknown node type: {node}` with `subtype="unknown_node"` (:6363) |
| "README simplified: configuration, advanced usage and development details moved to the manual" | status | verified | README.md (167 lines) has only a minimal conf.py snippet and links to the manual; commit 28d0e7d9 "Rewrite README.md to the approved shape" |
| "Planned for Future Releases: Index generation, Pre-commit hooks" (listed as not yet shipped) | status | verified | translator.py:7088-7094 `visit_index` raises SkipNode ("we don't generate indices"); no `.pre-commit-config.yaml` at repo root — both still unbuilt, consistent with "planned" |
| "Every `typst` and `typstpdf` build writes [`<outdir>/_typsphinx/deps.typ`] ... imports the five Typst Universe packages ... defines `typsphinx-init`" (0.10.0) | feature | verified | sidecar `sphinx-build -b typst` on examples/basic → `_typsphinx/deps.typ` with five `@preview` imports and `#let typsphinx-init(body)` |
| "Every content file and every wrapper now starts with `#import \"/_typsphinx/deps.typ\": *` and `#show: typsphinx-init`" | feature | verified | built examples/basic `index.typ` lines 1-2 and examples/advanced `advanced-example.typ` lines 1-2 |
| "New `typst_dependencies` configuration value ... an empty, non-string or missing value stops the build with a `typst_dependencies:` error" | config | verified | typsphinx/__init__.py:49 registers it; builder.py:2664,2669 `typst_dependencies:` error messages |
| "Template dependency drift warning ... (`template dependency drift: ...`)" | feature | verified | builder.py:2553 `_warn_template_dependency_drift`, message at :2606 |
| "Python 3.14 support ... classifier, ... CI test matrix ... and tox (`py314`)" | config | verified | pyproject.toml classifiers list 3.14; tox.ini env_list includes py314; .github/workflows/ci.yml:18 python-version includes '3.14' |
| "Every code block is now one code-mode `codly.new(raw(...), ...)` expression" | feature | verified | built examples/basic index.typ contains 3 `codly.new(raw(` occurrences; advanced chapter2.typ:277 sample |
| "`/_typsphinx/deps.typ` exports `codly` as a module ... `#import \"@preview/codly:2.0.0\" as codly`" | feature | verified | generated deps.typ line 3; typst_deps.py:93 |
| "The five package versions have a single source ... `typsphinx/typst_deps.py`" | structure | verified | typst_deps.py:92-97 `DEFAULT_PACKAGES`; sidecar `pytest tests/test_preview_version_sync.py` → 7 passed |
| "The repository's own templates no longer pin package versions" | structure | verified | grep for `@preview` specs of codly, mitex, gentle-clues, diagraph in docs/source/_typst and examples → no hits; tests/test_preview_version_sync.py passed (fixture hits are deliberate dependency-override fixtures) |
| "Hand compiles of `-b typst` output need the output directory as the compile root" | feature | verified | content files import root-absolute `/_typsphinx/deps.typ`; typst-py compile of examples/basic wrapper with root=outdir succeeded (83205-byte PDF) |
| Release headings 0.1.0b1 … 0.10.0 each have a link-reference line and a git tag | status | verified | loop over `## [x.y.z]` headings: every `v<ver>` tag resolves and every `[ver]:` link line exists; `[Unreleased]` compares `v0.10.0...HEAD` |
| "the `typst_template_assets` config value is removed (CONF-19)"; "the `typst_authors` config value is removed (CONF-10)" (historical entries, lines 572, 727) | config | verified | typsphinx/removed_config.py:40-54 warns for both names; neither is registered in __init__.py:45-63 |

## Doc: CLAUDE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "`setup(app)` registers both builders and all `typst_*` config values" | structure | verified | typsphinx/__init__.py:41-63 |
| "Builders are auto-discovered via `sphinx.builders` entry points (declared in `pyproject.toml`)" | integration | verified | pyproject.toml `[project.entry-points."sphinx.builders"]` typst/typstpdf; sidecar `pytest tests/test_entry_points.py` → 2 passed |
| "`finish()` writes `<outdir>/_typsphinx/deps.typ` ... copies each used key's whole template bundle ... warns on template dependency drift" | structure | verified | builder.py:2532-2551 calls `_write_dependencies_file`, `copy_image_files`, `_copy_used_template_bundles`, `_warn_template_dependency_drift` in that order |
| "`TypstPDFBuilder` (`name=\"typstpdf\"`) subclasses it" | structure | verified | builder.py:2698 `class TypstPDFBuilder(TypstBuilder)`, :2721 `finish` |
| "`TypstWriter.translate()` ... `TypstWriter.render_wrapper()`" | structure | verified | writer.py:235 `translate`, :270 `render_wrapper`; writer.py:28 imports `deps_preamble_lines` |
| "`TypstTranslator` ... `N802` is ignored in ruff" | config | verified | pyproject.toml `[tool.ruff.lint] ignore` includes "N802" |
| "`TemplateEngine` ... hard-codes no `@preview` package version" | structure | verified | only `@preview` in template_engine.py is a docstring example at :279 (charged-ieee) |
| "`typst_deps.py` — ... `DEFAULT_PACKAGES`, `render_default_deps()`, `deps_preamble_lines()`, and the comment-stripping pin scanner" | structure | verified | typst_deps.py:92, :114, :133, :150 `strip_typst_comments`, :218 `extract_preview_versions` |
| "`template_registry.py` — `resolve_template_registry()` ... validates ... single path segment, no Windows reserved names, no case collisions ... `resolve_registry_key()`" | structure | verified | template_registry.py:70, :81, :118 separator check, :139 `_violates_conf17`, :213, :494 |
| "`removed_config.py` — `check_config_at_init()`, connected to `config-inited` ... (`typst_template_assets`, `typst_authors`, `typst_toctree_defaults`, `typst_debug`)" | structure | verified | __init__.py:74; removed_config.py:40-67 |
| "`pathfmt.py` — leaf module ... `quote_path()` used ... by `builder.py`, `writer.py`, `translator.py` and `template_registry.py`" | structure | verified | pathfmt.py imports only `os` (:43); `from typsphinx.pathfmt import quote_path` in writer.py:15, translator.py:19, template_registry.py:33, builder.py |
| "`pdf.py` — `check_typst_available()`, `get_typst_version()`, ... `TypstCompilationError`" | structure | verified | pdf.py:15, :59, :80 |
| "`templates/base.typ` import that file by the root-absolute path `/_typsphinx/deps.typ`" | structure | verified | typsphinx/templates/base.typ:11 |
| "`tests/test_preview_version_sync.py` asserts no five-package spec literal ..." | structure | verified | sidecar `pytest tests/test_preview_version_sync.py` → 7 passed |
| "`/_typsphinx/deps.typ`, its exported names and `typsphinx-init` are a public contract documented in `docs/source/user_guide/templates.rst`" | structure | verified | docs/source/user_guide/templates.rst:124-137 |
| "tox ... env_list: py312, py313, py314, lint, type, cov, docs" and `docs-html`, `docs-pdf`, `linkcheck` envs | command | verified | tox.ini line 2 env_list; `[testenv:docs-html]`, `[testenv:docs-pdf]`, `[testenv:docs]`, `[testenv:linkcheck]` sections |
| "`black --check .`", "`ruff check .`", "`mypy typsphinx/`" (match CI) | command | verified | sidecar: black → "416 files would be left unchanged."; ruff → "All checks passed!"; mypy → "Success: no issues found in 10 source files"; CI runs them via `tox -e lint`/`tox -e type` (ci.yml:77, :98; tox.ini lint/type envs) |
| "`pytest -m \"not slow\"`" (slow marker registered) | command | verified | pyproject.toml markers define `slow`; sidecar `pytest --collect-only -q -m "not slow"` → 1857/1956 collected (99 deselected) |
| "`sphinx-build -b typst source build/typst`" / "`sphinx-build -b typstpdf source build/pdf`" | command | verified | sidecar builds of examples/basic and examples/advanced with both builders succeeded; typstpdf emitted `.pdf` |
| "`tox.ini` pins `tox-uv~=1.35`" and pin-sync list (pyproject dev extra, tox.ini, flake.nix, gate test) | config | verified | tox.ini `requires = tox-uv~=1.35`; pyproject dev `tox-uv>=1.35,<2`; flake.nix:46 comment; tests/test_toolchain_config_gate.py:269; sidecar `pytest tests/test_toolchain_config_gate.py` → 4 passed |
| "Python 3.12+ is required" | config | verified | pyproject.toml `requires-python = ">=3.12"` |
| "Line length 88 (black); `E501` is ignored in ruff" | config | verified | pyproject.toml `[tool.black] line-length = 88`; ruff ignore "E501" |
| "`tests/roots/` holds only `test-basic`"; "`conftest.py` also provides `sample_doctree` and `temp_sphinx_app` fixtures"; `sphinx.testing.fixtures` loaded | structure | verified | `ls tests/roots` → test-basic; tests/conftest.py:12, :22, :46 |
| "CI ... ubuntu/windows/macos × py312/py313/py314 matrix, plus lint, type and cov jobs" | integration | verified | ci.yml:17-18 matrix; jobs `lint`, `type-check` (:78), `coverage` (:100) |
| "A weekly `drift.yml` re-resolves latest allowed deps and files an issue on breakage. `release.yml` publishes to PyPI." | integration | verified | drift.yml:5 cron `0 0 * * 1`, :37-48 `gh issue create/comment`; release.yml:127 `publish-pypi` |
| "PATH carries seven bare commands: `uv`, `tox`, `ruff`, `black`, `mypy`, `pytest` and `sphinx-build` ... `typsphinx-fhs-run` ... a `typsphinx-shim:` line ... exits 127" | integration | verified | flake.nix:21 (uv + six `venvShimNames`), :66, :89, :111-112, :119-123, :146; host `grep -q typsphinx-fhs-run "$(command -v uv)"` succeeded |
| "Once `.venv` exists, `uv --version` reports the version `uv.lock` pins" | command | verified | sidecar `uv --version` → 0.13.6; uv.lock `name = "uv"` version 0.13.6 |
| "No manual `ln -sf` or `patchelf` step ... those two words appear in this sentence and nowhere else in this file" | structure | verified | `grep -n "ln -sf\|patchelf" CLAUDE.md` → only line 98 |
| Worktree recipe "`env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev`" then `uv run pytest` | command | verified | used to provision this sidecar (with `--extra docs`); subsequent `uv run pytest` runs passed |

## Doc: README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Requirements "Python 3.12 or higher", "Sphinx 9.1 or higher (below 10)", "typst-py 0.15.0 or higher (below 0.16)" | config | verified | pyproject.toml `requires-python = ">=3.12"`, `sphinx>=9.1,<10`, `typst>=0.15.0,<0.16` |
| "`pip install typsphinx`" (From PyPI) | integration | verified | `curl https://pypi.org/pypi/typsphinx/json` → 200, latest version 0.10.0 |
| "`uv sync`" / "`uv sync --extra dev`" | command | verified | pyproject.toml defines `dev` extra; sidecar `uv sync --extra dev --extra docs` exit 0 |
| "typsphinx is auto-discovered via entry points. Adding to extensions list is optional" | integration | verified | pyproject.toml sphinx.builders entry points; tests/test_entry_points.py passed |
| "`typst_use_mitex = True  # Use mitex for LaTeX math (default: True)`" | config | verified | __init__.py:51 default True |
| "`sphinx-build -b typst source build/typst`" / "`sphinx-build -b typstpdf source build/pdf`" | command | verified | sidecar builds of examples/basic (both builders) produced .typ and .pdf |
| "Code blocks with syntax highlighting: Using the codly package, with line numbers and highlighted lines" | feature | verified | codly.new emission with `number-enabled` / `highlighted` (CHANGELOG 0.10.0; built chapter2.typ:277 `number-enabled: false`) |
| "Mathematical expressions: LaTeX syntax via mitex, or native Typst math syntax" | feature | verified | built chapter1.typ emits `mi(...)`; `typst_use_mitex` config toggles (__init__.py:51) |
| "Direct PDF generation: Self-contained PDF generation via typst-py (no external Typst CLI required)" | feature | verified | sidecar typstpdf build produced basic-example.pdf and advanced-example.pdf with no `typst` binary on PATH (`which typst` → none) |
| "Multi-document support ... toctree integration using `#include()`" | feature | verified | built advanced index.typ:38-41 guarded `include("chapter1.typ")` |
| "Graphviz diagrams ... without a Graphviz installation ([guide])" / "Bibliographies and citations ... ([guide])" | feature | verified | tests/test_graphviz_render_gate.py, tests/test_bibtex_citation_render_gate.py exist; docs/source/user_guide/diagrams.rst, bibliography.rst exist; RTD guide URLs → HTTP 200 |
| Documentation links (installation, quickstart, user_guide, configuration, output_layout, examples, api, contributing; Japanese `/ja/latest/`) | integration | verified | docs/source has installation.rst, quickstart.rst, user_guide/, examples/, api/, contributing.rst; curl of ja/latest, output_layout, api, examples → 200 |
| "Status: Stable (v0.10.0) - Production ready"; "Python: 3.12+ \| Sphinx: 9.1+ \| Typst: 0.15+" | status | verified | pyproject.toml version 0.10.0, classifier "Development Status :: 5 - Production/Stable"; deps as above |
| Acknowledged packages mitex, codly, gentle-clues, diagraph, typst-py | integration | verified | typst_deps.py:92-97; pyproject.toml `typst` dependency |

## Doc: examples/advanced/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Project structure: conf.py, index.rst, chapter1.rst, chapter2.rst, `_typst/custom.typ`, README.md | structure | verified | `ls examples/advanced` and `ls examples/advanced/_typst` |
| "`sphinx-build -b typst . _build/typst`" generates advanced-example.typ, index.typ, chapter1.typ, chapter2.typ, `_template/typst/custom.typ` | command | verified | sidecar build → exactly those files plus `_typsphinx/deps.typ` |
| "The wrapper ... includes the master's content file, `index.typ`. The chapter includes live inside that content file" | feature | verified | built advanced-example.typ ends `#include("index.typ")`; chapter includes at index.typ:38-41 |
| toctree "generates a Typst compile-time guard" with the shown `context { set heading(offset: ...) if "index#0>chapter1" in state(...)... }` block | feature | verified | built index.typ:38-41 matches verbatim; wrapper publishes `#state("typsphinx:include-edges", ()).update(("index#0>chapter1", "index#0>chapter2",))` |
| "`sphinx-build -b typstpdf . _build/pdf`" creates `.typ` and `.pdf` | command | verified | sidecar build → advanced-example.pdf + .typ files |
| "The custom template is already enabled in `conf.py` by: `typst_template = \"_typst/custom.typ\"`" | config | verified | examples/advanced/conf.py sets `typst_template = "_typst/custom.typ"` |
| Inline math "`:math:` → ``mi(`E = mc^2`)`` (emitted in code mode, so no `#` prefix)" | feature | verified | built index.typ:108 ``mi(`E = mc^2`)`` |
| "`typst_elements` ... Allowlisted keys only (papersize / fontsize / lang); any other key aborts the build" | config | verified | template_engine.py:101-115 allowlist; :526 unknown-key handling; wrapper emits `lang: "en", papersize: "a4", fontsize: 11pt` |
| Admonitions "note ... (rendered as #info[])", "warning ... (rendered as #warning[])", "tip ... (rendered as #tip[])", "important ... (rendered as #warning(title: \"Important\")[])", "seealso ... (rendered through #tip[] ...)" | feature | stale | lines 195-207; translator.py:6773-6823 maps note→info, warning/important→warning, tip/seealso→tip (mapping correct), but built chapter2.typ:254-275 shows code-mode `info({par(...)})`, `warning({...})`, `tip({...})`, not markup `#info[]` |
| "See [Configuration Reference](../../docs/source/user_guide/configuration.rst)" | structure | verified | docs/source/user_guide/configuration.rst exists |
| "`typst_package = '@preview/charged-ieee:0.1.4'`" / "`typst_package_imports = ['ieee']`" (commented examples) | config | verified | __init__.py:54-55 registers both; examples/charged-ieee/approach1/conf.py uses the same package spec |

## Doc: examples/basic/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Prerequisites "Python 3.12 or higher", "Sphinx 9.1 or higher (below 10)" | config | verified | pyproject.toml requires-python and `sphinx>=9.1,<10` |
| "`sphinx-build -b typst . _build/typst`" creates `basic-example.typ` and `index.typ` at the root, template copied to `_template/typst/` | command | verified | sidecar build → basic-example.typ, index.typ, `_template/typst/base.typ`, `_template/typst/README.md`, `_typsphinx/deps.typ` |
| "`sphinx-build -b typstpdf . _build/pdf`" creates both `.typ` and `.pdf` | command | verified | sidecar build → basic-example.pdf, basic-example.typ, index.typ |
| "`typst compile _build/typst/basic-example.typ output.pdf`" (manual compile) | command | verified | no Typst CLI on PATH; equivalent typst-py `typst.compile(basic-example.typ, root=<its dir>)` (the CLI's default root) → 83205-byte PDF |
| Project structure `conf.py`, `index.rst`, `README.md` | structure | verified | `ls examples/basic` |
| conf.py contains "`extensions = ['typsphinx']`", "`typst_documents`", "`typst_use_mitex`" | config | verified | examples/basic/conf.py |
| Troubleshooting "Required Typst packages (codly, mitex) are available" | integration | stale | line 119; the build imports five packages via deps.typ (codly, codly-languages, mitex, gentle-clues, diagraph — typst_deps.py:92-97), so the list is incomplete |
| Example tests | status | verified | sidecar `pytest tests/test_examples_basic.py` → 15 passed |

## Doc: examples/charged-ieee/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Approach 1 "Configuration-Based" in `approach1/`, `typst_template_function` dict with `name: ieee` and `params` incl. `authors` | config | verified | examples/charged-ieee/approach1/conf.py:50-80 (`ieee_authors`, `typst_template_function` with the five listed params); `typst_package = "@preview/charged-ieee:0.1.4"` at :22 |
| Approach 2 custom template importing `@preview/charged-ieee:0.1.4` and defining `project(...)` | structure | verified | approach2/source/_typst/_template.typ:5-7 |
| "`sphinx-build -b typst -c . source build/typst`" then "`typst compile paper.typ output.pdf`" (both approaches) | command | verified | sidecar builds of approach1 and approach2 → `paper.typ`; no Typst CLI on PATH, typst-py compile of each `paper.typ` with root=its dir → 77760-byte PDF each |
| "Both approaches produce identical output when configured correctly" | feature | verified | sidecar `pytest tests/test_examples_charged_ieee_gate.py` → 4 passed incl. `test_both_approaches_render_identical_abstract` |
| Approach 2 "hardcodes the department, organization and location for every author and derives each email from the author's name" | structure | verified | approach2/source/_typst/_template.typ:30-33 |
| "Setting both `typst_package` and `typst_template` is unsupported: the build warns and ignores `typst_package`, honouring `typst_template`" | feature | verified | builder.py:2442-2450 warning "'typst_template' will be honoured and 'typst_package' will be ignored." (note: examples/charged-ieee/approach2/conf.py:23-26, not an inventoried doc, comments the opposite — that setting both switches to the package-only route) |

## Doc: tests/fixtures/state_guard_shapes_evidence/49-SHAPES-RED-EVIDENCE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Sections 1-7 name fixtures `state_guard_self_and_url_gate` … `state_guard_substring_key_gate` | structure | verified | all seven directories exist under tests/fixtures/ |
| "`tests/test_state_guard_shapes_gate.py`'s 'no lost diagnostics' test can assert every warning recorded here is still present post-fix" | integration | verified | tests/test_state_guard_shapes_gate.py:60 reads this file, :68-69 zips sections; sidecar `pytest tests/test_state_guard_shapes_gate.py` → 18 passed |

## Doc: typsphinx/templates/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "every file in it, not just `base.typ`, is copied wholesale to `<outdir>/_template/typst/` on every build" | feature | verified | sidecar examples/basic build → `_template/typst/base.typ` and `_template/typst/README.md` |
| "`base.typ` — the default template ... overridable ... `typst_template` ... or `<srcdir>/_typst/base.typ`" | config | verified | __init__.py:46 `typst_template`; builder.py search path `path.join(srcdir, TEMPLATE_SEARCH_SUBDIR)` (:2460) |
| "`README.md` ... is also the wheel-content canary for the packaging check in `.github/workflows/ci.yml`" | integration | verified | ci.yml `build` job (:134) wheel-content check; pyproject.toml package-data comment `templates/**/*` |
| "Register your own bundle with a `typst_document_templates` entry ... select it per document via the fifth element ... `<outdir>/_template/<key>/`" | config | verified | __init__.py:63; template_registry.py:494 `resolve_registry_key`; builder.py `_copy_used_template_bundles` (:2332) |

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
| 1 | fix-doc | "5: A" (fix both stale example READMEs in M012) | no |
| 2 | fix-doc | "5: A" (fix both stale example READMEs in M012) | no |

## Remediation queue

| # | Doc | Claim | Verdict | Class | Suggested action |
|---|-----|-------|---------|-------|------------------|
| 1 | examples/advanced/README.md | Admonitions "note ... (rendered as #info[])", "warning ... (rendered as #warning[])", "tip ... (rendered as #tip[])", "important ... (rendered as #warning(title: \"Important\")[])", "seealso ... (rendered through #tip[] ...)" | stale | fix-doc | Describe the code-mode calls actually emitted (`info(...)`, `warning(..., title: ...)`, `tip(...)`), matching the README's own note on code-mode math |
| 2 | examples/basic/README.md | Troubleshooting "Required Typst packages (codly, mitex) are available" | stale | fix-doc | List all five packages imported by `_typsphinx/deps.typ` (codly, codly-languages, mitex, gentle-clues, diagraph) or point to deps.typ |
