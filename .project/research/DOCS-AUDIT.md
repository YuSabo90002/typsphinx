# Docs Audit

Repo root: /home/yuta/Documents/typsphinx
Audited: 2026-12-26
Audited HEAD: 4402604ddeebe9da633cd6698a5f213f881d9fe6
Alignment mode: no

## Summary

| Verdict | Count |
|---------|-------|
| verified | 51 |
| stale | 2 |
| aspirational | 0 |
| unverifiable | 0 |
| descriptive docs (no testable claims) | 38 |

Worst drift: CLAUDE.md says a cancelled macOS CI job does not fail the run, but whenever no macOS runner is acquired the run concludes failure (again on 2026-12-23, run 51441334633).

## Doc: CHANGELOG.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Graphviz diagrams that do not fit are no longer cut off in the PDF"; scaled down with proportions and caption kept, diagrams that fit unchanged | feature | verified | tests/test_graphviz_fit_render_gate.py:228,244,257,411,487 passed in targeted sidecar pytest (12 modules, not slow: 273 passed); docs/source/user_guide/diagrams.rst Size section says the same |
| An admonition, captioned table or figure legend with a diagram and too tall for one page "now continues on the next page instead of losing its end" | feature | verified | tests/test_graphviz_fit_render_gate.py:244,285,294,476 (tall_admonition*, tall_table*, tall_legend fixtures) passed in targeted sidecar pytest (12 modules, not slow: 273 passed) |
| "A Graphviz diagram without a caption that follows text in a list item or in a figure legend no longer aborts the PDF build" | feature | verified | tests/test_graphviz_fit_render_gate.py:361,376 (wide_list_text, list_siblings, legend) passed in targeted sidecar pytest (12 modules, not slow: 273 passed) |
| "Images placed in running text now appear in the PDF"; in list items, headings, captions and field lists the image sits on its text line | feature | verified | tests/test_inline_image_visibility_render_gate.py:222,259 passed in targeted sidecar pytest (12 modules, not slow: 273 passed) |
| "A standalone `.. image::` with a `:target:` link no longer aborts the PDF build"; ids after text in field lists/definition terms no longer abort | feature | verified | tests/test_inline_image_visibility_render_gate.py:308 and tests/test_inline_image_separator_render_gate.py:179,195 passed in targeted sidecar pytest (12 modules, not slow: 273 passed) |
| "[1.0.0] - 2026-12-12" is released | status | verified | `gh release list` -> v1.0.0 published 2026-12-12, still Latest; PyPI JSON -> version 1.0.0 |
| `typst_package` renamed to `typst_template_package`; `typst_use_mitex` and `typst_package_imports` removed, each with one warning | config | verified | typsphinx/removed_config.py REMOVED_CONFIG_VALUES and rename handling; tests/test_removed_config_deprecation_gate.py passed in targeted sidecar pytest (12 modules, not slow: 273 passed) |

## Doc: CLAUDE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "tox  # env_list: py312, py313, py314, lint, type, cov, docs"; docs-html, docs-pdf and linkcheck envs | command | verified | sidecar `tox -l` -> exactly those seven; tox.ini:67,75,92 define the other three envs; the env commands for HTML, PDF and linkcheck run directly in the sidecar -> all exit 0, typsphinx.pdf produced |
| `black --check .`, `ruff check .`, `mypy typsphinx/` | command | verified | sidecar: 425 files unchanged; All checks passed; no issues found in 10 source files |
| `pytest -m "not slow"` | command | verified | sidecar: marker works, 273 passed, 13 deselected over 12 targeted modules; full suite not run here. CI run 51443858197 at this HEAD: full suite success on all 7 matrix lanes, e.g. ubuntu py3.14 2137 passed, 32 skipped |
| Architecture module list (builder, writer, translator, template_engine, typst_deps, template_registry, removed_config, pathfmt, pdf) | structure | verified | `ls typsphinx` matches; translator.py is the largest at 8952 lines |
| `finish()` writes `_typsphinx/deps.typ`, then copies used bundles, then warns on dependency drift | feature | verified | typsphinx/builder.py:2548-2551 calls in that order (image copy between the first two) |
| Content files carry the two-line deps preamble and no template; `render_wrapper()` applies the template once per `typst_documents` entry | feature | verified | typsphinx/writer.py:235,266,270; sidecar examples/advanced index.typ (two-line preamble, no template) vs advanced-example.typ |
| "The five Typst Universe `@preview` package versions ... have a single source: `DEFAULT_PACKAGES`" | structure | verified | typsphinx/typst_deps.py:92 DEFAULT_PACKAGES; tests/test_preview_version_sync.py passed |
| `removed_config.py` warns for six removed names and honours the renamed `typst_package` | config | verified | typsphinx/removed_config.py; tests/test_removed_config_deprecation_gate.py passed |
| User-facing `typst_*` config values are registered in `__init__.py` | config | verified | typsphinx/__init__.py:45-64 |
| `pathfmt.py` has zero typsphinx-internal imports and is used by builder, writer, translator and template_registry | structure | verified | typsphinx/pathfmt.py:43 imports only os; quote_path import at builder.py:23, writer.py:15, translator.py:19, template_registry.py:33 |
| "Most tests are subprocess gates" | structure | verified | 148 of 201 tests/test_*.py files are *_gate.py; 139 use sys.executable |
| "`tests/roots/` holds only `test-basic`, which a few tests reach by its explicit path (none takes the `rootdir` fixture)" | structure | verified | prior queue item 3 is fixed. `ls tests/roots` -> test-basic only; explicit paths at tests/test_codly2_output_gate.py:57, tests/test_preview_version_sync.py:58, tests/test_target_name_render_gate.py:58; `grep -rn rootdir tests/*.py` matches only the definition at tests/conftest.py:16 |
| "Python 3.12+ is required"; line length 88; `E501` and `N802` ignored | config | verified | pyproject.toml:10,111,143,147 |
| "`tox.ini` pins `tox-uv~=1.35`" | config | verified | tox.ini:17; tests/test_toolchain_config_gate.py passed |
| CI runs an ubuntu/windows x py312/py313/py314 matrix plus one macOS py3.14 lane, plus lint, type and cov jobs | integration | verified | job list of CI run 51443858197 at this HEAD (13 jobs, all success); .github/workflows/ci.yml; tests/test_ci_matrix_gate.py passed |
| "one non-blocking macOS py3.14 lane (job-level `continue-on-error`, so a failed or cancelled macOS job stays visible but does not fail the run)" | integration | stale | Still contradicted when no runner is assigned; .github/workflows/ci.yml:14-19 unchanged and issue #239 is open. New occurrence since the prior audit: run 51441334633 (2026-12-23, gsd-path/M002): all 12 other jobs success, macOS job cancelled with runner_id 0 and 0 steps, annotation 'The job was not acquired by Runner of type hosted even after multiple attempts', run conclusion failure. Same pattern in 51351929614, 51354657024, 51360104291 and 51367817282. In CI run 51443858197 at this HEAD macOS got a runner and passed, so that run is success. A macOS job that gets a runner and then fails was not observed |
| "A weekly `drift.yml` re-resolves latest allowed deps and files an issue on breakage. `release.yml` publishes to PyPI" | integration | verified | .github/workflows/drift.yml:5,48; latest scheduled run 50731259350 (2026-12-21) success; .github/workflows/release.yml:127 publish-pypi job |
| On NixOS seven shims (`uv`, `tox`, `ruff`, `black`, `mypy`, `pytest`, `sphinx-build`) walk up to `.venv/bin/<tool>`; missing tool exits 127; `uv` falls back to nixpkgs | config | verified | static read of flake.nix:82,108-117,146-148 (venvWalk, venvShimOnStop, venvShimNames, uvShim). Not executed: this session's uv is not the shim |
| Worktree recipe `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev`, then `uv run`, binds to the worktree copy | command | verified | sidecar sync (with --extra docs --locked) exit 0; `uv run python` imports typsphinx 1.0.0 from the sidecar path |

## Doc: README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Python 3.12 or higher", "Sphinx 9.1 or higher (below 10)", "typst-py 0.15.0 or higher (below 0.16)" | config | verified | unchanged: pyproject.toml requires-python >=3.12, sphinx>=9.1,<10, typst>=0.15.0,<0.16 |
| "typsphinx is auto-discovered via entry points" | integration | verified | pyproject.toml sphinx.builders entry points; tests/test_entry_points.py passed in targeted sidecar pytest (12 modules, not slow: 273 passed) |
| `pip install typsphinx` | command | verified | PyPI JSON -> typsphinx 1.0.0; install from PyPI itself not run |
| `sphinx-build -b typst` and `sphinx-build -b typstpdf` generate Typst files and PDF | command | verified | sidecar builds of examples/basic and examples/advanced -> .typ files and basic-example.pdf, advanced-example.pdf; no Typst CLI on PATH |
| "LaTeX syntax via mitex, or native Typst math syntax" | feature | verified | tests/test_math_mitex.py and tests/test_math_native.py passed in a separate sidecar pytest run |
| Graphviz diagrams compile "without a Graphviz installation" | feature | verified | tests/test_graphviz_render_gate.py passed including its slow tests on a host where `dot` cannot be run (docs HTML build warning) |
| Citations and sphinxcontrib-bibtex bibliographies render in the output | feature | verified | tests/test_citation_render_gate.py and tests/test_bibtex_citation_render_gate.py passed in a separate sidecar pytest run |
| Documentation quick links and the Japanese documentation link | integration | verified | unchanged: curl -> 200 for every readthedocs guide and quick link, including /ja/latest/ |
| "Status: Stable (v1.0.0)" | status | verified | unchanged: pyproject.toml version = 1.0.0 and classifier 5 - Production/Stable |

## Doc: examples/advanced/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Project structure with `_typst/custom.typ`, index and two chapters | structure | verified | unchanged: `ls -R examples/advanced` |
| Build generates advanced-example.typ, index.typ, chapter1.typ, chapter2.typ and `_template/typst/custom.typ` | command | verified | sidecar typst build -> exactly those files plus _typsphinx/deps.typ |
| `sphinx-build -b typstpdf . _build/pdf` creates `.typ` and `.pdf` | command | verified | sidecar build -> advanced-example.pdf and the .typ files |
| toctree becomes a compile-time guard inside index.typ | feature | verified | sidecar examples/advanced index.typ carries the guarded `context` block with both include() calls |
| important renders as `warning(...)`, seealso as `tip(...)` | feature | verified | typsphinx/translator.py:6807,6827; tests/test_admonitions.py passed in targeted sidecar pytest (12 modules, not slow: 273 passed) |
| `typst_elements` accepts only papersize / fontsize / lang; "any other key aborts the build" | config | verified | typsphinx/template_engine.py:112 ELEMENTS_ALLOWLIST and the ExtensionError at :566 |

## Doc: examples/basic/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| typst build creates basic-example.typ and index.typ at the root and copies the template to `_template/typst/` | command | verified | sidecar examples/basic build -> basic-example.typ, index.typ, _template/typst/base.typ |
| typstpdf build creates both `.typ` and `.pdf` | command | verified | sidecar build -> basic-example.pdf with its .typ files |
| `deps.typ` imports codly, codly-languages, mitex, gentle-clues and diagraph | structure | verified | typsphinx/typst_deps.py:92 DEFAULT_PACKAGES; the five imports read in the sidecar examples/basic _typsphinx/deps.typ |

## Doc: examples/charged-ieee/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Both approaches build with `sphinx-build -b typst -c . source build/typst` and paper.typ then compiles | command | verified | sidecar: both built; paper.typ compiled via typst-py (Typst CLI not installed), 77760-byte PDF each |
| "Both approaches produce identical output when configured correctly" | feature | verified | pypdf text of the two sidecar PDFs is equal on both pages; visual identity not compared |
| Approach 2 hardcodes department, organization and location and derives each email from the name | structure | verified | unchanged: examples/charged-ieee/approach2/source/_typst/_template.typ ieee_authors |
| Setting both `typst_template_package` and `typst_template` warns and ignores the package | config | verified | typsphinx/builder.py:2443-2450 |

## Doc: typsphinx/templates/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "copied wholesale to `<outdir>/_template/typst/` in every build where at least one document uses the `"typst"` key" | feature | stale | The old 'every build' wording (prior queue item 4) is gone, but using the "typst" key does not by itself copy this directory: the key resolves to typst_template / typst_template_package when set. Sidecar examples/charged-ieee/approach1 (conf.py names "typst" explicitly, package only): no _template/ at all, per the package-alone skip in typsphinx/builder.py _copy_used_template_bundles. examples/advanced (key "typst", own typst_template): _template/typst/ holds only custom.typ. True for examples/basic, which uses the default template |
| `typst_template` or `<srcdir>/_typst/base.typ` overrides the default | config | verified | typsphinx/template_engine.py:41; tests/test_entry_metadata_route_uniformity.py passed in targeted sidecar pytest (12 modules, not slow: 273 passed) |
| This README is the wheel-content canary in ci.yml | integration | verified | .github/workflows/ci.yml:170 'Verify wheel carries the template bundle' step; Build Package job success in CI run 51443858197 at this HEAD |
| Each registered key gets its own `<outdir>/_template/<key>/` directory | feature | verified | tests/test_bundle_layout_sweep_gate.py passed in targeted sidecar pytest (12 modules, not slow: 273 passed); keys carrying only a package have nothing to copy (typsphinx/builder.py package-alone skip) |
| "A build whose documents all select other keys does not get a copy" | feature | verified | typsphinx/builder.py:2180 records only keys of written wrappers and :2424 copies only those; tests/test_bundle_layout_sweep_gate.py passed |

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
- tests/fixtures/inline_image_visibility_render_gate/myst/index.md
- tests/fixtures/state_guard_shapes_evidence/49-SHAPES-RED-EVIDENCE.md

Scope: `.agents/skills/**` are third-party skill bundles. AGENTS.md and WORKFLOW.md describe the installed GSD Path pipeline, a dependency. The myst index.md is fixture input. 49-SHAPES-RED-EVIDENCE.md is a dated capture of a pre-fix tree, not a statement about current behaviour. CHANGELOG.md was checked for Unreleased and the 1.0.0 release only; older entries are release history. README's "Production ready" wording carries an archived `accept-drift` ruling (milestone 001, queue 1) and is not raised again; that number is not reused. Queue items 3 and 4 were changed by T001 of the last milestone and are retired; what remains wrong in the reworded text of item 4 is raised as new item 5.

## Alignment (alignment mode only)

- **INTENT success criteria**: n/a (alignment mode no)
- **Done tasks**: n/a
- **SYNTHESIS decisions**: n/a
- **STATE vs frontmatter**: n/a

## User rulings

| Queue # | Ruling | User's words | Planned |
|---------|--------|--------------|---------|
| 2 | fix-code | "全部推奨どおりでOK" (4a: file an issue, #239, and fix setting and wording together later) | no |
| 3 | fix-doc | "2a 3a 4a" (4a: fix the two stale statements in this milestone) | T001 |
| 4 | fix-doc | "2a 3a 4a" (4a: fix the two stale statements in this milestone) | T001 |
| 5 | fix-doc | "1a 2a 3a 4a 5a 6a" (4a: fix the wrong statement in typsphinx/templates/README.md in this milestone) | T001 |

## Remediation queue

| # | Doc | Claim | Verdict | Class | Suggested action |
|---|-----|-------|---------|-------|------------------|
| 2 | CLAUDE.md | "one non-blocking macOS py3.14 lane (job-level `continue-on-error`, so a failed or cancelled macOS job stays visible but does not fail the run)" | stale | fix-code | Per the existing ruling and issue #239: make an unacquired macOS runner not fail the run (e.g. move the lane to its own workflow), and correct the wording here, in the ci.yml comment and in the tests/test_ci_matrix_gate.py docstring together |
| 5 | typsphinx/templates/README.md | "copied wholesale to `<outdir>/_template/typst/` in every build where at least one document uses the `"typst"` key" | stale | fix-doc | Say the copy happens when the `"typst"` key resolves to this built-in template, i.e. neither `typst_template`, a `_typst/base.typ` shadow nor `typst_template_package` replaces it |
