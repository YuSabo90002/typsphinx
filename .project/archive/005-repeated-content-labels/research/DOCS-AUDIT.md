# Docs Audit

Repo root: /home/yuta/Documents/typsphinx
Audited: 2026-12-26
Audited HEAD: 2515f8694161bb38daeacd44c0abc84bf398d23d
Alignment mode: no

## Summary

| Verdict | Count |
|---------|-------|
| verified | 59 |
| stale | 0 |
| aspirational | 2 |
| unverifiable | 0 |
| descriptive docs (no testable claims) | 38 |

Worst drift: CHANGELOG.md (Unreleased) says footnote references and inline targets "can now stand anywhere in a line of text", but a definition-term footnote whose note holds a list, or a referenced inline target in a heading, still aborts the PDF build (open issue #237).

Outside Markdown: the comment at tests/test_codly2_render_gate.py:23 ("CI runs ubuntu/windows/macos") is imprecise now that macOS runs only in macos.yml. Issue #239 is still open on GitHub although its fix is on main.

## Doc: CHANGELOG.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Graphviz diagrams that do not fit are no longer cut off in the PDF"; scaled down with proportions and caption kept, diagrams that fit unchanged | feature | verified | tests/test_graphviz_fit_render_gate.py:228,244,257,411,487 passed in targeted sidecar pytest (4 render-gate modules incl. slow: 517 passed); docs/source/user_guide/diagrams.rst Size section says the same |
| An admonition, captioned table or figure legend with a diagram and too tall for one page "now continues on the next page instead of losing its end" | feature | verified | tests/test_graphviz_fit_render_gate.py:244,285,294,476 (tall_admonition*, tall_table*, tall_legend fixtures) passed in targeted sidecar pytest (4 render-gate modules incl. slow: 517 passed) |
| "A Graphviz diagram without a caption that follows text in a list item or in a figure legend no longer aborts the PDF build" | feature | verified | tests/test_graphviz_fit_render_gate.py:361,376 (wide_list_text, list_siblings, legend) passed in targeted sidecar pytest (4 render-gate modules incl. slow: 517 passed) |
| "Images placed in running text now appear in the PDF"; in list items, headings, captions and field lists the image sits on its text line | feature | verified | tests/test_inline_image_visibility_render_gate.py:222,259 passed in targeted sidecar pytest (4 render-gate modules incl. slow: 517 passed) |
| "A standalone `.. image::` with a `:target:` link no longer aborts the PDF build"; ids after text in field lists/definition terms no longer abort | feature | verified | tests/test_inline_image_visibility_render_gate.py:308 and tests/test_inline_image_separator_render_gate.py:179,195 passed in targeted sidecar pytest (4 render-gate modules incl. slow: 517 passed) |
| "Tables can now hold every kind of content" | feature | aspirational | CHANGELOG.md:30. True for all content probed: 27 constructs built in body cells of a scratch project. Contradicted for labels: a list-table longer than a page with a cited `[Cx]_`, or with an inline target that is referenced elsewhere, in its header row exits 2 with `label ... occurs multiple times in the document` (sidecar repro; open issue #237). Without the reference the target case builds |
| In a table cell, captioned figures and Graphviz diagrams, titled admonitions, definition lists, glossaries, citations, function signatures and a table after list text build; footnote text present, option list in order; footnote in a table caption works; comment-only cell stays empty | feature | verified | tests/test_container_markup_render_gate.py passed in targeted sidecar pytest (4 render-gate modules incl. slow: 517 passed) (CONSTRUCTS x CELL_KINDS; footnote-in-table-caption, cell-without-output cases) |
| "Subscripts, superscripts, footnote references, inline targets, `:index:`, `:envvar:`, `:pep:` and inline raw Typst roles can now stand anywhere in a line of text" | feature | aspirational | CHANGELOG.md:36. The markup itself builds in every container tried (gate product plus 20 further containers in a scratch project), but a footnote in a `parsed-literal` or code caption loses its note text (open issue #235). Contradicted by sidecar repros that exit 2: a footnote first referenced in a definition term whose note holds an option list or definition list (`unexpected comma`); an inline target in a heading that is referenced elsewhere (`label ... occurs multiple times`). Both are in open issue #237 |
| Emphasis, strong and literal text in a field name no longer abort the PDF build | feature | verified | tests/test_container_markup_render_gate.py passed in targeted sidecar pytest (4 render-gate modules incl. slow: 517 passed) (FIELD_NAME_MARKUPS x FIELD_NAME_CONTAINERS) |
| "The text of an inline target ... now appears in the PDF"; `:index:`, `:envvar:` and `:pep:` leave no gap in front of their text | feature | verified | tests/test_container_markup_render_gate.py passed in targeted sidecar pytest (4 render-gate modules incl. slow: 517 passed) (inline-target-* cases, anchors-without-space, :666 test_target_anchor_prints_no_space) |
| "An admonition with a title inside another admonition, a note or a topic no longer replaces the title of the outer one" | feature | verified | tests/test_container_markup_render_gate.py passed in targeted sidecar pytest (4 render-gate modules incl. slow: 517 passed) (titles-* cases) |
| "A list that begins with a nested list, followed by more text in the same item, no longer aborts the PDF build" | feature | verified | tests/test_container_markup_render_gate.py passed in targeted sidecar pytest (4 render-gate modules incl. slow: 517 passed) (block-after-nested-list case) |
| "[1.0.0] - 2026-12-12" is released | status | verified | `gh release list` -> v1.0.0 published 2026-12-12, still Latest; PyPI JSON -> version 1.0.0 |
| `typst_package` renamed to `typst_template_package`; `typst_use_mitex` and `typst_package_imports` removed, each with one warning | config | verified | typsphinx/removed_config.py:47,89; tests/test_removed_config_deprecation_gate.py passed in targeted sidecar pytest (9 modules, not slow: 80 passed) |

## Doc: CLAUDE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "tox  # env_list: py312, py313, py314, lint, type, cov, docs"; docs-html, docs-pdf and linkcheck envs | command | verified | sidecar `tox -l` -> exactly those seven; tox.ini:67,75,92 define the other three envs; the HTML, PDF and linkcheck builds run directly in the sidecar (not through tox) -> all succeeded, typsphinx.pdf produced, no broken links |
| `black --check .`, `ruff check .`, `mypy typsphinx/` | command | verified | sidecar: 427 files unchanged; All checks passed; no issues found in 10 source files |
| `pytest -m "not slow"` | command | verified | sidecar: `pytest -m "not slow"` over 9 targeted modules -> 80 passed; full suite not run here. CI run 51910836710 (PR #242, head 06c1fe94, same tree as this HEAD): success, all 6 test-matrix lanes success, e.g. ubuntu py3.14 2453 passed |
| Architecture module list (builder, writer, translator, template_engine, typst_deps, template_registry, removed_config, pathfmt, pdf) | structure | verified | `ls typsphinx` matches; translator.py is the largest at 8888 lines |
| `finish()` writes `_typsphinx/deps.typ`, then copies used bundles, then warns on dependency drift | feature | verified | typsphinx/builder.py:2548-2551 calls in that order (image copy between the first two) |
| Content files carry the two-line deps preamble and no template; `render_wrapper()` applies the template once per `typst_documents` entry | feature | verified | typsphinx/writer.py:235,266,270; sidecar examples/advanced index.typ (two-line preamble, no template) vs advanced-example.typ |
| "The five Typst Universe `@preview` package versions ... have a single source: `DEFAULT_PACKAGES`" | structure | verified | typsphinx/typst_deps.py:92 DEFAULT_PACKAGES; tests/test_preview_version_sync.py passed in targeted sidecar pytest (9 modules, not slow: 80 passed) |
| `removed_config.py` warns for six removed names and honours the renamed `typst_package` | config | verified | typsphinx/removed_config.py:47-89 (six names plus the rename); tests/test_removed_config_deprecation_gate.py passed in targeted sidecar pytest (9 modules, not slow: 80 passed) |
| User-facing `typst_*` config values are registered in `__init__.py` | config | verified | typsphinx/__init__.py:45-64 |
| `pathfmt.py` has zero typsphinx-internal imports and is used by builder, writer, translator and template_registry | structure | verified | typsphinx/pathfmt.py:43 imports only os; quote_path import at builder.py:23, writer.py:15, translator.py:21, template_registry.py:33 |
| "Most tests are subprocess gates" | structure | verified | 150 of 203 tests/test_*.py files are *gate.py; 141 use sys.executable |
| "`tests/roots/` holds only `test-basic`, which a few tests reach by its explicit path (none takes the `rootdir` fixture)" | structure | verified | `ls tests/roots` -> test-basic only; explicit paths at tests/test_codly2_output_gate.py:57, tests/test_preview_version_sync.py:58, tests/test_target_name_render_gate.py:58; `grep -rn rootdir tests/*.py` matches only the definition at tests/conftest.py:16 |
| "Python 3.12+ is required"; line length 88; `E501` and `N802` ignored | config | verified | pyproject.toml:10 requires-python, :112 and :136 line-length 88, :144 E501, :148 N802 |
| "`tox.ini` pins `tox-uv~=1.35`" | config | verified | tox.ini:17; tests/test_toolchain_config_gate.py passed in targeted sidecar pytest (9 modules, not slow: 80 passed) |
| CI runs an ubuntu/windows x py312/py313/py314 matrix plus lint, type and cov jobs; macOS is not in that matrix | integration | verified | .github/workflows/ci.yml:14-26; job list of CI run 51910836710 (PR #242, head 06c1fe94, same tree as this HEAD): 12 jobs, all success, none on macOS; tests/test_ci_matrix_gate.py passed in targeted sidecar pytest (9 modules, not slow: 80 passed) |
| "`macos.yml` runs the test suite on macOS with py3.14 once a week (Wednesdays) and on manual dispatch only, because a macOS job that never gets a runner would fail the whole CI run" | integration | verified | Prior queue item 2 is fixed. .github/workflows/macos.yml:8-12 (cron `17 3 * * 3`, workflow_dispatch), :20 macos-latest, :40 tox -e py314; tests/test_ci_matrix_gate.py passed in targeted sidecar pytest (9 modules, not slow: 80 passed). Rationale seen in run 51441334633 (from the prior audit: macOS job cancelled without a runner, run failure). The first run, manual 51912174876, was still in progress; no scheduled run exists yet |
| "A weekly `drift.yml` re-resolves latest allowed deps and files an issue on breakage. `release.yml` publishes to PyPI" | integration | verified | .github/workflows/drift.yml:5,48; latest scheduled run 50731259350 (2026-12-21) success; .github/workflows/release.yml:127 publish-pypi job |
| On NixOS seven shims (`uv`, `tox`, `ruff`, `black`, `mypy`, `pytest`, `sphinx-build`) walk up to `.venv/bin/<tool>`; missing tool exits 127; `uv` falls back to nixpkgs | config | verified | static read of flake.nix:82-150 (venvWalk, venvShimOnStop, venvShimNames, uvShim). Not executed: this session's uv is /etc/profiles/per-user/yuta/bin/uv, not the shim |
| Worktree recipe `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev`, then `uv run`, binds to the worktree copy | command | verified | sidecar sync (with --extra docs --locked) exit 0; `uv run python` imports typsphinx 1.0.0 from the sidecar path |

## Doc: README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Python 3.12 or higher", "Sphinx 9.1 or higher (below 10)", "typst-py 0.15.0 or higher (below 0.16)" | config | verified | unchanged: pyproject.toml:10 requires-python >=3.12, :29 sphinx>=9.1,<10, :31 typst>=0.15.0,<0.16 |
| "typsphinx is auto-discovered via entry points" | integration | verified | pyproject.toml:71-73 sphinx.builders entry points; tests/test_entry_points.py passed in targeted sidecar pytest (9 modules, not slow: 80 passed) |
| `pip install typsphinx` | command | verified | PyPI JSON -> typsphinx 1.0.0; install from PyPI itself not run |
| `sphinx-build -b typst` and `sphinx-build -b typstpdf` generate Typst files and PDF | command | verified | sidecar builds of examples/basic and examples/advanced -> .typ files and basic-example.pdf, advanced-example.pdf; no Typst CLI on PATH |
| "LaTeX syntax via mitex, or native Typst math syntax" | feature | verified | tests/test_math_mitex.py and tests/test_math_native.py passed in targeted sidecar pytest (9 modules, not slow: 80 passed) |
| Graphviz diagrams compile "without a Graphviz installation" | feature | verified | tests/test_graphviz_render_gate.py passed including its slow tests (3 modules: 36 passed) on a host without `dot` on PATH |
| Citations and sphinxcontrib-bibtex bibliographies render in the output | feature | verified | tests/test_citation_render_gate.py and tests/test_bibtex_citation_render_gate.py passed in targeted sidecar pytest (3 modules incl. slow: 36 passed) |
| Documentation quick links and the Japanese documentation link | integration | verified | unchanged: curl -> 200 for every readthedocs guide and quick link, including /ja/latest/ |
| "Status: Stable (v1.0.0)" | status | verified | unchanged: pyproject.toml:7 version 1.0.0 and :17 classifier 5 - Production/Stable |

## Doc: examples/advanced/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Project structure with `_typst/custom.typ`, index and two chapters | structure | verified | unchanged: `ls -R examples/advanced` |
| Build generates advanced-example.typ, index.typ, chapter1.typ, chapter2.typ and `_template/typst/custom.typ` | command | verified | sidecar typst build -> exactly those files plus _typsphinx/deps.typ |
| `sphinx-build -b typstpdf . _build/pdf` creates `.typ` and `.pdf` | command | verified | sidecar build -> advanced-example.pdf and the .typ files |
| toctree becomes a compile-time guard inside index.typ | feature | verified | unchanged: sidecar examples/advanced index.typ carries the guarded `context` block with both include() calls |
| important renders as `warning(...)`, seealso as `tip(...)` | feature | verified | typsphinx/translator.py:6787,6807; tests/test_admonitions.py passed in targeted sidecar pytest (9 modules, not slow: 80 passed); `warning(` and `tip(` seen in the sidecar examples/advanced chapter2.typ |
| `typst_elements` accepts only papersize / fontsize / lang; "any other key aborts the build" | config | verified | typsphinx/template_engine.py:112 ELEMENTS_ALLOWLIST and the ExtensionError at :566; scratch build with key foo aborts |

## Doc: examples/basic/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| typst build creates basic-example.typ and index.typ at the root and copies the template to `_template/typst/` | command | verified | sidecar build -> basic-example.typ, index.typ, _template/typst/base.typ (with the bundle README.md) |
| typstpdf build creates both `.typ` and `.pdf` | command | verified | sidecar build -> basic-example.pdf with its .typ files |
| `deps.typ` imports codly, codly-languages, mitex, gentle-clues and diagraph | structure | verified | typsphinx/typst_deps.py:92 DEFAULT_PACKAGES; the five imports read in the sidecar examples/basic _typsphinx/deps.typ |

## Doc: examples/charged-ieee/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Both approaches build with `sphinx-build -b typst -c . source build/typst` and paper.typ then compiles | command | verified | sidecar: both built; paper.typ compiled via typst-py (Typst CLI not installed), 77760-byte PDF each |
| "Both approaches produce identical output when configured correctly" | feature | verified | unchanged: pypdf text of the two sidecar PDFs is equal on both pages; visual identity not compared |
| Approach 2 hardcodes department, organization and location and derives each email from the name | structure | verified | unchanged: examples/charged-ieee/approach2/source/_typst/_template.typ ieee_authors |
| Setting both `typst_template_package` and `typst_template` warns and ignores the package | config | verified | typsphinx/builder.py:2443-2450; scratch build setting both prints that warning and copies the local template |

## Doc: typsphinx/templates/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "copied to `<outdir>/_template/typst/` only when at least one document uses the `"typst"` key and that key resolves to the built-in template" | feature | verified | typsphinx/builder.py:2180 records used keys. Sidecar: examples/basic gets base.typ and README.md; a scratch project whose only document selects key k gets no _template/typst/ |
| With `typst_template` set, "the directory of that template is copied to `<outdir>/_template/typst/` instead" | config | verified | unchanged: scratch build with mine/my.typ -> _template/typst/my.typ only; examples/advanced -> custom.typ only |
| With `_typst/base.typ` present and neither setting used, "the `_typst` directory is copied there instead" | config | verified | scratch build -> _template/typst/ holds the shadow base.typ and its sibling file; typsphinx/template_engine.py:41 |
| With `typst_template_package` set without `typst_template`, "nothing is copied for this key" | config | verified | scratch build and examples/charged-ieee/approach1 -> no _template/ at all |
| `README.md` is "the wheel-content canary for the packaging check in `.github/workflows/ci.yml`" | integration | verified | .github/workflows/ci.yml:159 "Verify wheel carries the template bundle" step targets typsphinx/templates/README.md; Build Package job success in CI run 51910836710 (PR #242, head 06c1fe94, same tree as this HEAD) |
| "Each registered key gets its own `<outdir>/_template/<key>/` directory" | feature | verified | scratch build with key k -> _template/k/my.typ; tests/test_bundle_layout_sweep_gate.py passed in targeted sidecar pytest (9 modules, not slow: 80 passed); package-only keys have nothing to copy |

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

Scope: `.agents/skills/**` are third-party skill bundles. AGENTS.md and WORKFLOW.md describe the installed GSD Path pipeline, a dependency. The myst index.md is fixture input. 49-SHAPES-RED-EVIDENCE.md is a dated capture of a pre-fix tree, not a statement about current behaviour. CHANGELOG.md was checked for Unreleased and the 1.0.0 release only; older entries are release history. README's "Production ready" wording carries an archived `accept-drift` ruling (milestone 001, queue 1) and is not raised again; that number is not reused. Queue items 2, 3, 4 and 5 were fixed in earlier milestones and are retired.

## Alignment (alignment mode only)

- **INTENT success criteria**: n/a (alignment mode no)
- **Done tasks**: n/a
- **SYNTHESIS decisions**: n/a
- **STATE vs frontmatter**: n/a

## User rulings

| Queue # | Ruling | User's words | Planned |
|---------|--------|--------------|---------|
| 2 | fix-code | "全部推奨どおりでOK" (4a: file an issue, #239, and fix setting and wording together later) | T002 |
| 3 | fix-doc | "2a 3a 4a" (4a: fix the two stale statements in this milestone) | T001 |
| 4 | fix-doc | "2a 3a 4a" (4a: fix the two stale statements in this milestone) | T001 |
| 5 | fix-doc | "1a 2a 3a 4a 5a 6a" (4a: fix the wrong statement in typsphinx/templates/README.md in this milestone) | T001 |
| 6 | fix-code | "全部推奨どおりでOK" (the over-broad sentence becomes true through the fixes of this milestone) | T001 |
| 7 | fix-code | "全部推奨どおりでOK" (the over-broad sentence becomes true through the fixes of this milestone) | T001 |

## Remediation queue

| # | Doc | Claim | Verdict | Class | Suggested action |
|---|-----|-------|---------|-------|------------------|
| 6 | CHANGELOG.md | "Tables can now hold every kind of content" | aspirational | fix-code | Fix the repeated-label abort for table header rows in #237, or narrow the sentence before release |
| 7 | CHANGELOG.md | "Subscripts, superscripts, footnote references, inline targets, `:index:`, `:envvar:`, `:pep:` and inline raw Typst roles can now stand anywhere in a line of text" | aspirational | fix-code | Fix the heading-label and definition-term footnote aborts in #237, or narrow the sentence before release |
