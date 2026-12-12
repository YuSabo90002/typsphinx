# Docs Audit

<!-- Written by the docs auditor (/gsd-path-docs-audit or /gsd-path-inspect).
     Every verdict carries evidence; a verdict without evidence is a defect. -->

Repo root: /home/yuta/Documents/typsphinx
Audited: 2026-12-12
Audited HEAD: 61f81ecf572fea069b2c73fa35490aa0f07481a0
Alignment mode: no

## Summary

| Verdict | Count |
|---------|-------|
| verified | 60 |
| stale | 0 |
| aspirational | 0 |
| unverifiable | 0 |
| descriptive docs (no testable claims) | 34 |

Worst drift: none found; the one stale claim from the previous audit (examples/advanced/README.md troubleshooting `#include()` wording) was fixed by M010 and now matches the guarded code-mode `include(...)` the builder emits.

## Doc: AGENTS.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Run the first successful interpreter with `-B .gsd-path/status_runtime.py --repo <absolute-root>`" (installed launcher exists) | structure | verified | AGENTS.md plain-prompt re-entry section; sidecar `ls .gsd-path` → `runtime.json status_runtime.py` at 61f81ecf |

## Doc: CHANGELOG.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "## [0.10.0] - 2026-11-03" is the latest release | status | verified | CHANGELOG.md:30; pyproject.toml:7 `version = "0.10.0"`; `git tag --list 'v0.10*'` → `v0.10.0` |
| "[Unreleased]: .../compare/v0.10.0...HEAD" and a `[0.10.0]` tag link exist | structure | verified | CHANGELOG.md:1663 `[0.10.0]: .../releases/tag/v0.10.0`; CHANGELOG.md:1689 `[Unreleased]: .../compare/v0.10.0...HEAD` |
| Unreleased Fixed: "Option lists, definition-list classifiers and productionlists now render ... A node type without a Typst visitor no longer breaks compilation" | feature | verified | sidecar `LC_ALL=C uv run pytest -q tests/test_unhandled_nodes_render_gate.py tests/test_preview_version_sync.py tests/test_toolchain_config_gate.py tests/test_state_guard_shapes_gate.py` → `47 passed` |
| Unreleased Fixed (new since c7d31fdd): "Horizontal lists (`hlist`), sidebars, `centered` text, `acks` and PEP 695 type parameters now render ... the `unknown node type` warning can be silenced with `suppress_warnings = [\"typsphinx.unknown_node\"]`" | feature | verified | translator.py:6196 `visit_hlist`, :6244 `visit_sidebar`, :6267 `visit_centered`, :6299 `visit_acks`, :7977 `visit_desc_type_parameter_list`, :8013 `visit_desc_type_parameter`, :6350-6363 `subtype="unknown_node"`; `LC_ALL=C uv run pytest -q tests/test_remaining_nodes_render_gate.py` → `25 passed` |
| "Every build also writes one shared dependencies file, `<outdir>/_typsphinx/deps.typ`" | feature | verified | `uv run sphinx-build -q -E -b typst examples/basic <scratch>` rc=0 → `_typsphinx/deps.typ` present; typst_deps.py:92 `DEFAULT_PACKAGES` |
| "Planned for Future Releases: Index generation / Pre-commit hooks" (not yet built) | status | verified | CHANGELOG.md:26-27; translator.py:7088-7094 `visit_index` raises SkipNode ("we don't generate indices"); `ls .pre-commit-config.yaml` → no such file |

## Doc: CLAUDE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "`black --check .`", "`ruff check .`", "`mypy typsphinx/`" (lint/format/types commands) | command | verified | sidecar `uv run ruff check .` → `All checks passed!`; `uv run black --check .` → `416 files would be left unchanged.`; `uv run mypy typsphinx/` → `Success: no issues found in 10 source files` |
| "`tox` env_list: py312, py313, py314, lint, type, cov, docs" and `docs-html`/`docs-pdf`/`linkcheck` envs | config | verified | tox.ini:2 `env_list = py312, py313, py314, lint, type, cov, docs`; tox.ini:67,75,92 |
| "`pytest -m \"not slow\"`" (slow marker) | config | verified | pyproject.toml:93 marker `slow: marks tests as slow (deselect with '-m "not slow"')` |
| Module layout: `__init__.py`, `builder.py`, `writer.py`, `translator.py`, `template_engine.py`, `typst_deps.py`, `template_registry.py`, `removed_config.py`, `pathfmt.py`, `pdf.py` | structure | verified | `ls typsphinx` → exactly these 10 modules plus `templates/` (and `__pycache__`) |
| Builders `typst` / `typstpdf` registered and auto-discovered via `sphinx.builders` entry points | integration | verified | builder.py:691,699 `class TypstBuilder` `name = "typst"`; :2698,2709 `TypstPDFBuilder` `name = "typstpdf"`; __init__.py:41-42 `add_builder`; pyproject.toml:71-72 `typst = "typsphinx"`, `typstpdf = "typsphinx"` |
| `finish()` uses `_copy_used_template_bundles()`, `_write_dependencies_file()`, `_warn_template_dependency_drift()`; output to `<outdir>/_template/<key>/` | feature | verified | builder.py:2332, :2611, :2553; basic example build → `_template/typst/base.typ`, `_template/typst/README.md` |
| Content files get preamble `#import "/_typsphinx/deps.typ": *` + `#show: typsphinx-init`; `TypstWriter.render_wrapper()` applies template | feature | verified | writer.py:235 `translate`, :270 `render_wrapper`; typsphinx/templates/base.typ:11 `#import "/_typsphinx/deps.typ": *`; typst_deps.py:133 `deps_preamble_lines` |
| "`typst_deps.py` ... single source of the five `@preview` package specs (`DEFAULT_PACKAGES`), `render_default_deps()`, `deps_preamble_lines()`" | structure | verified | typst_deps.py:92, :114, :133; tests/test_preview_version_sync.py in the 47-passed run |
| "`removed_config.py` — `check_config_at_init()`, connected to `config-inited` ... (`typst_template_assets`, `typst_authors`, `typst_toctree_defaults`, `typst_debug`)" | feature | verified | __init__.py:74 `app.connect("config-inited", check_config_at_init)`; removed_config.py:11-17 names the removed values |
| "`template_registry.py` ... `resolve_template_registry()` ... `resolve_registry_key()`" | structure | verified | template_registry.py:213, :494 |
| "`pathfmt.py` — leaf module with zero `typsphinx`-internal imports holding `quote_path()`" | structure | verified | pathfmt.py:43 `import os` is the only import; :46 `def quote_path` |
| "`pdf.py` ... `check_typst_available()`, `get_typst_version()` ... `TypstCompilationError`" | structure | verified | pdf.py:15, :59, :80 |
| Config surface: `typst_documents`, `typst_template`, `typst_template_mapping`, `typst_template_function`, `typst_package`, `typst_package_imports`, `typst_dependencies`, `typst_use_mitex`, `typst_elements`, `typst_document_templates` | config | verified | __init__.py:45-63 `add_config_value` for all ten names |
| "`tox.ini` pins `tox-uv~=1.35`"; `pyproject.toml`'s `dev` extra is the actual pin; gate `test_dev_extra_pins_tox_uv_not_tox_uv_bare` | config | verified | tox.ini:17 `requires = tox-uv~=1.35`; pyproject.toml:39 `"tox-uv>=1.35,<2"`; tests/test_toolchain_config_gate.py:268; gate in the 47-passed run |
| "Line length 88 (black); `E501` is ignored"; "`N802` is ignored in ruff" | config | verified | pyproject.toml:111,135 `line-length = 88`; :143 `"E501"`; :147 `"N802"` |
| "CI ... test job on an ubuntu/windows/macos × py312/py313/py314 matrix, plus lint, type and cov jobs"; weekly `drift.yml` files an issue; `release.yml` publishes to PyPI | integration | verified | ci.yml:17-18 matrix; jobs `lint` :53, `type-check` :74, `coverage` :95 (also `build`, `integration`); drift.yml:5 `cron: '0 0 * * 1'`, :43 `gh issue list --label drift`; release.yml:127 `publish-pypi` |
| "Most tests are subprocess gates"; "`tests/roots/` holds only `test-basic`"; `conftest.py` provides `sample_doctree` and `temp_sphinx_app`; `sphinx.testing.fixtures` plugin | structure | verified | `ls tests/test_*_gate.py` → 143 of 196 test files; `ls tests/roots` → `test-basic`; conftest.py:12,22,46 |
| NixOS shims: "seven bare commands: `uv`, `tox`, `ruff`, `black`, `mypy`, `pytest` and `sphinx-build`"; shim check `grep -q typsphinx-fhs-run "$(command -v uv)"`; "`uv --version` reports the version `uv.lock` pins" | integration | verified | flake.nix:118-123 six venv shim names + :146 `uvShim`; shim grep → `shim-ok`; sidecar `uv --version` → `uv 0.13.6`; uv.lock:1713-1714 `version = "0.13.6"` |
| Worktree recipe `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev` then `uv run ...` | command | verified | ran in sidecar with `--extra dev --extra docs` → rc=0; subsequent `uv run pytest` / `uv run sphinx-build` worked |

## Doc: README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Python 3.12 or higher"; "Sphinx 9.1 or higher (below 10)"; "typst-py 0.15.0 or higher (below 0.16)" | config | verified | pyproject.toml:10 `requires-python = ">=3.12"`; :29 `sphinx>=9.1,<10`; :31 `typst>=0.15.0,<0.16` |
| "`uv sync`" / "`uv sync --extra dev`" | command | verified | README.md:54,57; sidecar `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs` → rc=0 |
| "typsphinx is auto-discovered via entry points"; "`typst_use_mitex = True` ... (default: True)" | config | verified | pyproject.toml:71-72 entry points; __init__.py:51 `add_config_value("typst_use_mitex", True, ...)`; README conf.py snippet (lines 67-74, extensions commented out) builds fine |
| "`sphinx-build -b typst source build/typst`" / "`sphinx-build -b typstpdf source build/pdf`" (Direct PDF via typst-py, no CLI) | command | verified | README.md:81,84; README example (lines 92-115) + conf (67-74) built in scratch with `uv run sphinx-build -q -E -b typstpdf` rc=0 → `projectnamenotset.pdf`, `.typ`, `index.typ`; no typst CLI used |
| Example document "will generate ... heading hierarchy ... emphasis ... LaTeX math via mitex ... code blocks with codly" | feature | verified | scratch index.typ:6,14 `heading(depth: 1/2`, :9 `strong`, :11 `emph`, :17 `mi(`, :21 `mitex(`, :26 `codly` + `raw(` |
| "Graphviz diagrams: `.. graphviz::`, `.. digraph::` and `.. graph::` ... without a Graphviz installation" | feature | verified | README.md:29; translator.py:7229 `visit_graphviz`; tests/test_graphviz_render_gate.py present |
| "Bibliographies and citations: ... sphinxcontrib-bibtex `:cite:` / `.. bibliography::`" | feature | verified | README.md:30; tests/test_bibtex_citation_render_gate.py present; pyproject.toml:54 `sphinxcontrib-bibtex>=2.7,<3` |
| Documentation quick links (installation, quickstart, user_guide, configuration, output_layout, diagrams, bibliography, examples, api, contributing) | structure | verified | `docs/source/{installation,quickstart,contributing}.rst`, `docs/source/user_guide/{index,configuration,output_layout,diagrams,bibliography}.rst`, `docs/source/{examples,api}/index.rst` all exist (live RTD URLs not fetched) |
| "**Status**: Stable (v0.10.0)" | status | verified | README.md:166; pyproject.toml:7 `version = "0.10.0"`, :17 `Development Status :: 5 - Production/Stable` |

## Doc: WORKFLOW.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Project installs record the selected runtime in `.gsd-path/runtime.json` and keep a stable launcher at `.gsd-path/status_runtime.py`" | structure | verified | sidecar `ls .gsd-path` → `runtime.json status_runtime.py`; runtime.json:4 `"version": "1.7.1"` |

## Doc: examples/advanced/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Project structure: `conf.py`, `index.rst`, `chapter1.rst`, `chapter2.rst`, `_typst/custom.typ` | structure | verified | `ls examples/advanced examples/advanced/_typst` → exactly these plus README.md |
| "`sphinx-build -b typst . _build/typst`" generates `advanced-example.typ`, `index.typ`, `chapter1.typ`, `chapter2.typ`, `_template/typst/custom.typ` | command | verified | `LC_ALL=C uv run sphinx-build -q -E -b typst examples/advanced <scratch>` rc=0 → exactly those files plus `_typsphinx/deps.typ` |
| "`sphinx-build -b typstpdf . _build/pdf`" creates both `.typ` and `.pdf` | command | verified | typstpdf build rc=0 → `advanced-example.pdf` + `advanced-example.typ`, `index.typ`, `chapter1.typ`, `chapter2.typ` |
| toctree "generates a Typst compile-time guard ... `if \"index#0>chapter1\" in state(\"typsphinx:include-edges\", ()).get() { include(\"chapter1.typ\") }`"; wrapper publishes edges | feature | verified | scratch index.typ:40-41 match verbatim; advanced-example.typ:18 `#state("typsphinx:include-edges", ()).update(("index#0>chapter1", "index#0>chapter2",))`, :19 `#include("index.typ")` |
| Inline math "→ ``mi(`E = mc^2`)`` (emitted in code mode, so no `#` prefix)" | feature | verified | scratch index.typ:108 `mi(\`E = mc^2\`)` |
| Admonitions: note→`info`, warning→`warning`, tip→`tip`, important→`warning(title: "Important")`, seealso→`tip` | feature | verified | translator.py:6773 `visit_note`, :6781 `visit_warning`, :6789 `visit_tip`, :6797-6798 `visit_important` (`#warning(title: "Important")`), :6817 `visit_seealso`; scratch chapter2.typ:254 `info(`, :261,268 `warning(`, :275 `tip(`; chapter1.typ contains `title: "Important"` |
| `typst_template = "_typst/custom.typ"`; `typst_elements` allowlisted papersize/fontsize/lang | config | verified | examples/advanced/conf.py:62-65 `typst_elements` papersize/fontsize/lang, :76 `typst_template = "_typst/custom.typ"`; build rc=0 |
| "See [Configuration Reference](../../docs/source/user_guide/configuration.rst)" | structure | verified | docs/source/user_guide/configuration.rst exists |
| Troubleshooting: "The Typst builder converts each toctree into guarded code-mode `include(...)` calls, as shown under [Multi-Document Organization](#1-multi-document-organization)." | feature | verified | examples/advanced/README.md:270-274 (changed since c7d31fdd); heading at :103 `### 1. Multi-Document Organization` (anchor target); scratch index.typ:40-41 guarded `include("chapter1.typ")` |

## Doc: examples/basic/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Project structure: `conf.py`, `index.rst`, `README.md` | structure | verified | `ls examples/basic` → `README.md conf.py index.rst` |
| "`sphinx-build -b typst . _build/typst`" creates `basic-example.typ` (wrapper) and `index.typ` at root, template copied to `_build/typst/_template/typst/` | command | verified | `LC_ALL=C uv run sphinx-build -q -E -b typst examples/basic <scratch>` rc=0 → `basic-example.typ`, `index.typ`, `_template/typst/base.typ`, `_template/typst/README.md`, `_typsphinx/deps.typ` |
| "`sphinx-build -b typstpdf . _build/pdf`" creates both `.typ` and `.pdf` | command | verified | typstpdf build rc=0 → `basic-example.pdf`, `basic-example.typ`, `index.typ` |
| conf.py contains `extensions = ['typsphinx']`, `typst_documents`, `typst_use_mitex` | config | verified | examples/basic/conf.py:15, :30, :40 |

## Doc: examples/charged-ieee/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Two approaches located at `approach1/` and `approach2/` (approach2 custom template in `approach2/source/_typst/`) | structure | verified | `find examples/charged-ieee -type f` → approach1/{conf.py,source/index.rst}, approach2/{conf.py,source/index.rst,source/_typst/_template.typ} |
| Approach 1 config: `typst_template_function = {"name": "ieee", "params": {... "index-terms": ..., "paper-size": "a4", ...}}` with `typst_package = "@preview/charged-ieee:0.1.4"` | config | verified | examples/charged-ieee/approach1/conf.py:22, :72, :76-77 |
| Build: `sphinx-build -b typst -c . source build/typst` then `typst compile paper.typ output.pdf` | command | verified | `LC_ALL=C uv run sphinx-build -q -E -b typst -c examples/charged-ieee/<a> examples/charged-ieee/<a>/source <scratch>` rc=0 for approach1 and approach2; `typst.compile('paper.typ', output='o.pdf', root='.')` via typst-py → `compiled ok` for both (typst CLI not installed; typst-py used as equivalent) |
| Approach 2 template "hardcodes the department, organization and location for every author and derives each email from the author's name" | feature | verified | approach2/source/_typst/_template.typ:5 imports `charged-ieee:0.1.4`, :30 `department`, :32 `location`, :33 `email: lower(name.split(" ").at(0)) + ".doe@mit.edu"` |
| "Setting both `typst_package` and `typst_template` is unsupported: the build warns and ignores `typst_package`" | feature | verified | builder.py:2449 warning text `"'typst_package' will be ignored."` |

## Doc: tests/fixtures/state_guard_shapes_evidence/49-SHAPES-RED-EVIDENCE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "`tests/test_state_guard_shapes_gate.py`'s 'no lost diagnostics' test can assert every warning recorded here is still present post-fix" | integration | verified | tests/test_state_guard_shapes_gate.py:17 references this file; gate included in the `47 passed` pytest run |

## Doc: typsphinx/templates/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "every file in it, not just `base.typ`, is copied wholesale to `<outdir>/_template/typst/`" | feature | verified | basic example build → `_template/typst/README.md` and `_template/typst/base.typ` |
| "`README.md` (this file) — the bundle's only non-`.typ` file" | structure | verified | `ls typsphinx/templates` → `README.md base.typ` |
| README is "the wheel-content canary for the packaging check in `.github/workflows/ci.yml`" | integration | verified | ci.yml:162 `target = 'typsphinx/templates/README.md'`, :170 `sys.exit(1)` if missing |
| "place a file at `<srcdir>/_typst/base.typ` ... typsphinx finds it automatically" | feature | verified | template_engine.py:41 `TEMPLATE_SEARCH_SUBDIR = "_typst"`; writer.py:389 `search_paths = [os.path.join(str(self.builder.srcdir), TEMPLATE_SEARCH_SUBDIR)]` |
| Own bundle via `typst_document_templates` selected by the fifth element of `typst_documents` | config | verified | __init__.py:63 `typst_document_templates`; template_registry.py:494 `resolve_registry_key` |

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

Scope: the `.agents/skills/**` entries are vendored third-party agent skill bundles (pinned via skills-lock.json); they describe generic practices and external tools, not this repository's product, so they carry no testable product claims. AGENTS.md and WORKFLOW.md are GSD Path installed-pipeline documents; only their claims about this repository's install (`.gsd-path/` launcher) were audited, and GSD Path source-distribution and pipeline-internal descriptions were treated as dependency scope.

## User rulings

| Queue # | Ruling | User's words | Planned |
|---------|--------|--------------|---------|

## Remediation queue

| # | Doc | Claim | Verdict | Class | Suggested action |
|---|-----|-------|---------|-------|------------------|
