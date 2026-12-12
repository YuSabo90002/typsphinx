# Docs Audit

<!-- Written by the docs auditor (/gsd-path-docs-audit or /gsd-path-inspect).
     Every verdict carries evidence; a verdict without evidence is a defect. -->

Repo root: /home/yuta/Documents/typsphinx
Audited: 2026-12-10
Audited HEAD: c7d31fdd05ea047472d220a7681781f7470ab7e1
Alignment mode: no

## Summary

| Verdict | Count |
|---------|-------|
| verified | 58 |
| stale | 1 |
| aspirational | 0 |
| unverifiable | 0 |
| descriptive docs (no testable claims) | 34 |

Worst drift: examples/advanced/README.md's troubleshooting note says toctree nodes become `#include()`, contradicting the same README's own (correct) description of the guarded code-mode `include(...)` the builder actually emits.

## Doc: AGENTS.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Run the first successful interpreter with `-B .gsd-path/status_runtime.py --repo <absolute-root>`" (installed launcher exists) | structure | verified | AGENTS.md:86; `ls .gsd-path` → `runtime.json status_runtime.py` at c7d31fdd |

## Doc: CHANGELOG.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "## [0.10.0] - 2026-11-03" is the latest release | status | verified | CHANGELOG.md:25; pyproject.toml:7 `version = "0.10.0"`; `git tag --list 'v0.10*'` → `v0.10.0` |
| "[Unreleased]: .../compare/v0.10.0...HEAD" and a `[0.10.0]` tag link exist | structure | verified | CHANGELOG.md:1658 and final line `[Unreleased]: ...compare/v0.10.0...HEAD` |
| Unreleased Fixed: "Option lists, definition-list classifiers and productionlists now render ... A node type without a Typst visitor no longer breaks compilation" | feature | verified | translator.py:2953 `visit_classifier`, :2990 `visit_option_list`, :3148 `visit_productionlist`, :6125 `unknown_visit`; `LC_ALL=C uv run pytest tests/test_unhandled_nodes_render_gate.py tests/test_preview_version_sync.py tests/test_toolchain_config_gate.py` → 29 passed |
| "Every build also writes one shared dependencies file, `<outdir>/_typsphinx/deps.typ`" | feature | verified | CHANGELOG.md:30; `sphinx-build -b typst examples/basic <scratch>` → `_typsphinx/deps.typ` present; typst_deps.py:92-97 five `DEFAULT_PACKAGES` incl. `@preview/codly:2.0.0` |
| "Planned for Future Releases: Index generation / Pre-commit hooks" (not yet built) | status | verified | translator.py:6872-6878 `visit_index` raises SkipNode ("we don't generate indices"); `ls .pre-commit-config.yaml` → no such file |

## Doc: CLAUDE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "`black --check .`", "`ruff check .`", "`mypy typsphinx/`" (lint/format/types commands) | command | verified | sidecar `uv run ruff check .` → `All checks passed!`; `uv run black --check .` → `407 files would be left unchanged.`; `uv run mypy typsphinx/` → `Success: no issues found in 10 source files` |
| "`tox` env_list: py312, py313, py314, lint, type, cov, docs" and `docs-html`/`docs-pdf`/`linkcheck` envs | config | verified | tox.ini:2 `env_list = py312, py313, py314, lint, type, cov, docs`; tox.ini:67,75,92 |
| "`pytest -m \"not slow\"`" (slow marker) | config | verified | pyproject.toml:91-93 `--strict-markers`, marker `slow`; used in tests/test_corpus_gate.py |
| Module layout: `__init__.py`, `builder.py`, `writer.py`, `translator.py`, `template_engine.py`, `typst_deps.py`, `template_registry.py`, `removed_config.py`, `pathfmt.py`, `pdf.py` | structure | verified | `ls typsphinx` → exactly these 10 modules plus `templates/` |
| Builders `typst` / `typstpdf` registered and auto-discovered via `sphinx.builders` entry points | integration | verified | builder.py:691,699 `class TypstBuilder`, `name = "typst"`; __init__.py:41-42 `add_builder`; pyproject.toml `[project.entry-points."sphinx.builders"] typst/typstpdf = "typsphinx"` |
| `finish()` uses `_copy_used_template_bundles()`, `_write_dependencies_file()`, `_warn_template_dependency_drift()`; output to `<outdir>/_template/<key>/` | feature | verified | builder.py symbols present (grep); basic example build → `_template/typst/base.typ`, `_template/typst/README.md` |
| Content files get preamble `#import "/_typsphinx/deps.typ": *` + `#show: typsphinx-init`; `TypstWriter.render_wrapper()` applies template | feature | verified | writer.py:235 `translate`, :270 `render_wrapper`; docs/source/user_guide/templates.rst:134-135; templates/base.typ:11 imports `/_typsphinx/deps.typ` |
| "`typst_deps.py` ... single source of the five `@preview` package specs (`DEFAULT_PACKAGES`), `render_default_deps()`, `deps_preamble_lines()`" | structure | verified | typst_deps.py:92-97, :114; `tests/test_preview_version_sync.py` passes (29-passed run above) |
| "`removed_config.py` — `check_config_at_init()`, connected to `config-inited` ... (`typst_template_assets`, `typst_authors`, `typst_toctree_defaults`, `typst_debug`)" | feature | verified | __init__.py:26,74 `app.connect("config-inited", check_config_at_init)`; removed_config.py:11-55 names all four |
| "`template_registry.py` ... `resolve_template_registry()` ... `resolve_registry_key()`" | structure | verified | template_registry.py:213, :494 |
| "`pathfmt.py` — leaf module with zero `typsphinx`-internal imports holding `quote_path()`" | structure | verified | pathfmt.py:43 `import os` only, :46 `def quote_path` |
| "`pdf.py` ... `check_typst_available()`, `get_typst_version()` ... `TypstCompilationError`" | structure | verified | pdf.py:15, :59, :80 |
| Config surface: `typst_documents`, `typst_template`, `typst_template_mapping`, `typst_template_function`, `typst_package`, `typst_package_imports`, `typst_dependencies`, `typst_use_mitex`, `typst_elements`, `typst_document_templates` | config | verified | __init__.py:45-63 `add_config_value` for all ten names |
| "`tox.ini` pins `tox-uv~=1.35`"; `pyproject.toml`'s `dev` extra is the actual pin; gate `test_dev_extra_pins_tox_uv_not_tox_uv_bare` | config | verified | tox.ini:15 `requires = tox-uv~=1.35`; pyproject.toml dev `"tox-uv>=1.35,<2"`; tests/test_toolchain_config_gate.py:268; gate passes (29-passed run) |
| "Line length 88 (black); `E501` is ignored"; "`N802` is ignored in ruff" | config | verified | pyproject.toml:111,135 `line-length = 88`; :143 `E501`; :147 `N802` |
| "CI ... test job on an ubuntu/windows/macos × py312/py313/py314 matrix, plus lint, type and cov jobs"; weekly `drift.yml` files an issue; `release.yml` publishes to PyPI | integration | verified | ci.yml:17-18 matrix; jobs `lint`, `type-check`, `coverage` (also `build`, `integration`); drift.yml:5 `cron: '0 0 * * 1'`, :43 `gh issue list --label drift`; release.yml:127 `publish-pypi` |
| "Most tests are subprocess gates"; "`tests/roots/` holds only `test-basic`"; `conftest.py` provides `sample_doctree` and `temp_sphinx_app`; `sphinx.testing.fixtures` plugin | structure | verified | `ls tests/test_*_gate.py` → 142 of 195 test files; `ls tests/roots` → `test-basic`; conftest.py:12,22,46 |
| NixOS shims: "seven bare commands: `uv`, `tox`, `ruff`, `black`, `mypy`, `pytest` and `sphinx-build`"; shim check `grep -q typsphinx-fhs-run "$(command -v uv)"`; "`uv --version` reports the version `uv.lock` pins" | integration | verified | flake.nix:114-123 six venv shim names + `uvShim` :146; shim grep → `shim-ok`; sidecar `uv --version` → `uv 0.13.6`, uv.lock:1713-1714 `version = "0.13.6"` |
| Worktree recipe `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev` then `uv run ...` | command | verified | ran in sidecar with `--extra dev --extra docs` → rc=0; subsequent `uv run pytest`/`sphinx-build` worked |

## Doc: README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Python 3.12 or higher"; "Sphinx 9.1 or higher (below 10)"; "typst-py 0.15.0 or higher (below 0.16)" | config | verified | pyproject.toml:10 `requires-python = ">=3.12"`; dependencies `sphinx>=9.1,<10`, `typst>=0.15.0,<0.16` |
| "`uv sync`" / "`uv sync --extra dev`" | command | verified | sidecar `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs` → rc=0 |
| "typsphinx is auto-discovered via entry points"; "`typst_use_mitex = True` ... (default: True)" | config | verified | pyproject.toml `[project.entry-points."sphinx.builders"]`; __init__.py:51 `add_config_value("typst_use_mitex", True, ...)` |
| "`sphinx-build -b typst source build/typst`" / "`sphinx-build -b typstpdf source build/pdf`" (Direct PDF via typst-py, no CLI) | command | verified | README example doc (lines 92-115) built in scratch with `-b typstpdf` → `t.pdf`, `t.typ`, `index.typ`; no typst CLI used |
| Example document "will generate ... heading hierarchy ... emphasis ... LaTeX math via mitex ... code blocks with codly" | feature | verified | scratch index.typ:6,14 `heading(depth: 1/2`, :9 `strong`, :11 `emph`, :17 `mi(`, :21 `mitex(`, :26 `codly.new(raw(` |
| "Graphviz diagrams: `.. graphviz::`, `.. digraph::` and `.. graph::` ... without a Graphviz installation" | feature | verified | translator.py:7013-7030 `visit_graphviz` emits diagraph `render`; tests/test_graphviz_render_gate.py present |
| "Bibliographies and citations: ... sphinxcontrib-bibtex `:cite:` / `.. bibliography::`" | feature | verified | tests/test_bibtex_citation_render_gate.py, test_bibtex_multi_bibliography_render_gate.py present; pyproject.toml dev extra `sphinxcontrib-bibtex>=2.7,<3` |
| Documentation quick links (installation, quickstart, user_guide, configuration, output_layout, diagrams, bibliography, examples, api, contributing) | structure | verified | `docs/source/{installation,quickstart,contributing}.rst`, `docs/source/user_guide/{index,configuration,output_layout,diagrams,bibliography}.rst`, `docs/source/{examples,api}/index.rst` all exist (live RTD URLs not fetched) |
| "**Status**: Stable (v0.10.0)" | status | verified | pyproject.toml:7 `version = "0.10.0"`, classifier `Development Status :: 5 - Production/Stable` |

## Doc: WORKFLOW.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Project installs record the selected runtime in `.gsd-path/runtime.json` and keep a stable launcher at `.gsd-path/status_runtime.py`" | structure | verified | `ls .gsd-path` → `runtime.json status_runtime.py`; runtime.json `"schema": "gsd-path/runtime/v1"`, `"version": "1.7.1"` |

## Doc: examples/advanced/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Project structure: `conf.py`, `index.rst`, `chapter1.rst`, `chapter2.rst`, `_typst/custom.typ` | structure | verified | `ls examples/advanced examples/advanced/_typst` → exactly these |
| "`sphinx-build -b typst . _build/typst`" generates `advanced-example.typ`, `index.typ`, `chapter1.typ`, `chapter2.typ`, `_template/typst/custom.typ` | command | verified | `LC_ALL=C uv run sphinx-build -q -E -b typst examples/advanced <scratch>` rc=0 → exactly those files plus `_typsphinx/deps.typ` |
| "`sphinx-build -b typstpdf . _build/pdf`" creates both `.typ` and `.pdf` | command | verified | typstpdf build rc=0 → `advanced-example.pdf` + `.typ` files |
| toctree "generates a Typst compile-time guard ... `if "index#0>chapter1" in state("typsphinx:include-edges", ()).get() { include("chapter1.typ") }`"; wrapper publishes edges | feature | verified | scratch index.typ:40-41 match verbatim; advanced-example.typ:18-19 `#state("typsphinx:include-edges", ()).update(...)`, `#include("index.typ")` |
| Inline math "→ ``mi(`E = mc^2`)`` (emitted in code mode, so no `#` prefix)" | feature | verified | scratch index.typ:108 `mi(\`E = mc^2\`)` |
| Admonitions: note→`info`, warning→`warning`, tip→`tip`, important→`warning(title: "Important")`, seealso→`tip` | feature | verified | translator.py:6559,6567,6575,6582-6587,6607; scratch chapter2.typ:254,261,268,275 and chapter1.typ:124 `title: "Important"` |
| `typst_template = "_typst/custom.typ"`; `typst_elements` allowlisted papersize/fontsize/lang declared by custom.typ | config | verified | examples/advanced/conf.py:62-66,76; _typst/custom.typ:99-102; template_engine.py:101 allowlist |
| "See [Configuration Reference](../../docs/source/user_guide/configuration.rst)" | structure | verified | docs/source/user_guide/configuration.rst exists |
| Troubleshooting: "The Typst builder preserves toctree nodes for conversion to `#include()`." | feature | stale | examples/advanced/README.md:270-273 vs the same README's :116-117 ("a Typst compile-time guard, not an unconditional `#include()`"); scratch index.typ:40-41 emit guarded code-mode `include("chapter1.typ")`, only the wrapper uses `#include("index.typ")` |

## Doc: examples/basic/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Project structure: `conf.py`, `index.rst`, `README.md` | structure | verified | `ls examples/basic` → `README.md conf.py index.rst` |
| "`sphinx-build -b typst . _build/typst`" creates `basic-example.typ` (wrapper) and `index.typ` at root, template copied to `_build/typst/_template/typst/` | command | verified | `LC_ALL=C uv run sphinx-build -q -E -b typst examples/basic <scratch>` rc=0 → `basic-example.typ`, `index.typ`, `_template/typst/base.typ`, `_typsphinx/deps.typ` |
| "`sphinx-build -b typstpdf . _build/pdf`" creates both `.typ` and `.pdf` | command | verified | typstpdf build rc=0 → `basic-example.pdf`, `basic-example.typ`, `index.typ` |
| conf.py contains `extensions = ['typsphinx']`, `typst_documents`, `typst_use_mitex` | config | verified | examples/basic/conf.py:15-16, :30, :40 |

## Doc: examples/charged-ieee/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Two approaches located at `approach1/` and `approach2/` (approach2 custom template in `approach2/source/_typst/`) | structure | verified | `find examples/charged-ieee -type f` → approach1/{conf.py,source/index.rst}, approach2/{conf.py,source/index.rst,source/_typst/_template.typ} |
| Approach 1 config: `typst_template_function = {"name": "ieee", "params": {"title": project, "abstract": ..., "index-terms": ..., "paper-size": "a4", "authors": ieee_authors}}` | config | verified | examples/charged-ieee/approach1/conf.py:50,71-80; :22 `typst_package = "@preview/charged-ieee:0.1.4"` |
| Build: `sphinx-build -b typst -c . source build/typst` then `typst compile paper.typ output.pdf` | command | verified | `uv run sphinx-build -q -E -b typst -c examples/charged-ieee/<a> examples/charged-ieee/<a>/source <scratch>` rc=0 for both approaches → `paper.typ`; `typst.compile('paper.typ', root='.')` via typst-py → `compiled ok` for both (typst CLI not installed; typst-py used as equivalent) |
| Approach 2 template "hardcodes the department, organization and location for every author and derives each email from the author's name" | feature | verified | approach2/source/_typst/_template.typ:5 imports charged-ieee:0.1.4, :30 department, :32 location, :33 `email: lower(name.split(" ").at(0)) + ".doe@mit.edu"` |
| "Setting both `typst_package` and `typst_template` is unsupported: the build warns and ignores `typst_package`" | feature | verified | builder.py:2449 warning text `"'typst_package' will be ignored."` |

## Doc: tests/fixtures/state_guard_shapes_evidence/49-SHAPES-RED-EVIDENCE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "`tests/test_state_guard_shapes_gate.py`'s 'no lost diagnostics' test can assert every warning recorded here is still present post-fix" | integration | verified | tests/test_state_guard_shapes_gate.py:60 reads this file; `LC_ALL=C uv run pytest tests/test_state_guard_shapes_gate.py` → 18 passed |

## Doc: typsphinx/templates/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "every file in it, not just `base.typ`, is copied wholesale to `<outdir>/_template/typst/`" | feature | verified | basic example build → `_template/typst/README.md` and `_template/typst/base.typ` |
| "`README.md` (this file) — the bundle's only non-`.typ` file" | structure | verified | `ls typsphinx/templates` → `README.md base.typ` |
| README is "the wheel-content canary for the packaging check in `.github/workflows/ci.yml`" | integration | verified | ci.yml:150-170 "Verify wheel carries the template bundle", `target = 'typsphinx/templates/README.md'`, `sys.exit(1)` if missing |
| "place a file at `<srcdir>/_typst/base.typ` ... typsphinx finds it automatically" | feature | verified | template_engine.py:41 `TEMPLATE_SEARCH_SUBDIR = "_typst"`; writer.py:389 `search_paths = [os.path.join(srcdir, TEMPLATE_SEARCH_SUBDIR)]` |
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

Scope: the `.agents/skills/**` entries are vendored third-party agent skill bundles (pinned via skills-lock.json); their content describes generic practices and external tools, not this repository's product, so they carry no testable product claims. AGENTS.md and WORKFLOW.md are GSD Path installed-pipeline documents; only their claims about this repository's install (`.gsd-path/` launcher) were audited, and GSD Path source-distribution/pipeline-internal descriptions were treated as dependency scope.

## User rulings

| Queue # | Ruling | User's words | Planned |
|---------|--------|--------------|---------|
| 1 | fix-doc | "5: A" | T002 |

## Remediation queue

| # | Doc | Claim | Verdict | Class | Suggested action |
|---|-----|-------|---------|-------|------------------|
| 1 | examples/advanced/README.md | Troubleshooting: "The Typst builder preserves toctree nodes for conversion to `#include()`." | stale | fix-doc | Reword lines 270-273 to describe the guarded `include(...)` (see same README lines 116-124). |
