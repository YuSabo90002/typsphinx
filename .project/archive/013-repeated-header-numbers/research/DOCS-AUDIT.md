# Docs Audit

Repo root: /home/yuta/Documents/typsphinx
Audited: 2026-12-28
Audited HEAD: b69e5a1f6cab3e8d9f117aa4d5670565b0853893
Alignment mode: no

## Summary

| Verdict | Count |
|---------|-------|
| verified | 75 |
| stale | 1 |
| aspirational | 0 |
| unverifiable | 0 |
| descriptive docs (no testable claims) | 37 |

Worst drift: the [Unreleased] section of CHANGELOG.md does not mention pull request #261, which changes the layout of rubrics and raw Typst blocks in list items.

Scope of the CHANGELOG.md check: all release headings, the link block, all linked numbers, the Unreleased section, and the claims listed below that still describe current behaviour. Other implementation details of old releases were not re-run.

Two claims ruled accept-drift in the audit of M012 (.project/archive/012-docs-corrections/research/DOCS-AUDIT.md, queue rows 3 and 5) are not repeated: the test and coverage figures of old releases in CHANGELOG.md, and the statement in CLAUDE.md that NixOS runs a worktree's interpreter only inside the sandbox.

"Targeted runs" are pytest runs of selected files in the sidecar with `-n 4 --dist loadfile`: 440 passed, and 3622 passed with 6 skipped. "Probe" is a small project built with `python -m sphinx -b typstpdf`, its PDF text read with pypdf.

## Doc: CHANGELOG.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "All notable changes to this project will be documented in this file." | status | stale | [Unreleased] (CHANGELOG.md:8-39) has no entry for pull request #261 (commit ee654766): rubrics and raw Typst blocks directly in a list item now start on a new line. `grep -e '#261' -e '#252' CHANGELOG.md docs/source/changelog.rst` → none; `git diff --stat v1.0.1..HEAD -- typsphinx` includes translator.py. The change is visible in every PDF with such a list item. The other product changes since v1.0.1 have entries |
| 1.0.1, one limit remains: "a captioned figure, table or code block in the header row of a table that is longer than a page is counted again on each page, which shifts the numbers after it" (#243) | status | verified | CHANGELOG.md:97-99. Reproduced at HEAD, 90-row list-table on 3 pages, typstpdf: figure → Figure 1, 2, 3, then Figure 4 after the table; code block → Listing 1-3, then 4; inner table → Table 1-3, then 4. Also a captioned graphviz → Figure 1-3, then 4. #243 is open. The entry does not say that `:numref:` disagrees: it prints Fig. 1 and Fig. 2 while the caption after the table is Figure 4 |
| 1.0.1: the header row can hold targets, footnotes, citations, glossaries, function signatures and named figures, tables and code blocks; a footnote is printed once and its mark keeps its number | feature | verified | probe with 3-page tables: mark 1 on every page, note once on the first page, the next footnote is 2; :term:, :py:func:, citation, target and a figure with :name: all resolve, PDF written; tests/test_repeated_content_render_gate.py passes |
| 1.0.1: table cells can hold every kind of content (#238) | feature | verified | tests/test_container_markup_render_gate.py and test_nested_table_render_gate.py pass; inner figure, table, code block and graphviz probes build. Limit not named there: a rubric after text in a cell starts a new line at top level, but not when the table is in a list item (`Text.Heading`) |
| 1.0.1: with one parameter everything after the first paragraph stands below it; with several, an image directive or a raw Typst block behind text stands on its own line (#249) | feature | verified | probes: one :param: with rubric and raw → separate lines; two with raw after text → `Words.` / `RawA`. A rubric after text is not named in the entry and still runs on there: `Text.Heading` for f(a, b); tests/test_field_blocks_literals_render_gate.py passes |
| 1.0.1: footnotes in headings, multi-term glossary, inline targets, :samp:, parsed-literal and acks markup | feature | verified | one probe document with all of them → every item in the PDF text; test_terms_acks_samp_render_gate.py and test_literal_markup_render_gate.py pass |
| Unreleased: mitex 0.2.8, diagraph 0.3.8, gentle-clues 1.3.3 | config | verified | typsphinx/typst_deps.py DEFAULT_PACKAGES; tests/test_preview_version_sync.py passes |
| Unreleased: gather*, \textperthousand, growing \lVert and \rVert | feature | verified | typstpdf probe → PDF with all three; tests/test_math_norm_render_gate.py passes |
| Unreleased: a template that pins the previous default version gets the template dependency drift warning | feature | verified | probe template pinning mitex 0.2.7 → `template dependency drift: ... but _typsphinx/deps.typ has @preview/mitex:0.2.8` |
| Unreleased: functions registered with app.add_node(..., typst=...) run, typstpdf= replaces them for typstpdf | feature | verified | typsphinx/writer.py _add_registered_handlers(); tests/test_custom_node_handlers_gate.py passes; the linked page has the anchor third-party-extension-nodes |
| Unreleased: the message for a missing typst package says pip install typst | feature | verified | typsphinx/pdf.py:70-74 |
| Unreleased: documentation examples that did not build are corrected | feature | verified | tests/test_docs_examples_build_gate.py passes; both charged-ieee README blocks copied into projects → PDF |
| Release headings carry the release date | status | verified | 28 headings compared with `git log -1 --format=%cs <tag>` and PyPI upload dates: equal within the UTC/JST day boundary |
| Link block: one releases/tag link per version, [Unreleased] compares v1.0.1...HEAD | structure | verified | CHANGELOG.md:1895-1923; every linked tag exists; newest tag is v1.0.1 |
| Issue and pull request numbers linked in the entries match their subject | integration | verified | titles of all linked numbers read with `gh api`; each fits; only #243 is open |
| Planned: index generation, pre-commit hooks, additional template integration | status | verified | not built, as stated: no .pre-commit-config.yaml, only the package in the dev extra (pyproject.toml:44) |
| 1.0.0: typst_package works with a warning; typst_use_mitex and typst_package_imports give one warning each; compile_typst_to_pdf is gone | config | verified | probe conf.py → one warning per name; typsphinx/removed_config.py; test_removed_config_deprecation_gate.py and test_config_naming_cleanup_gate.py pass; typsphinx/pdf.py |
| 0.10.0: every build writes _typsphinx/deps.typ; typst_dependencies; codly 2.0.0 as a module | feature | verified | example builds; test_deps_output_gate.py and test_typst_dependencies_gate.py pass |
| 0.9.8: malformed DOT aborts the PDF build | feature | verified | tests/test_graphviz_malformed_dot_gate.py passes |
| 0.9.7: attestations can be read through PyPI's Integrity API | integration | verified | GET pypi.org/integrity/typsphinx/1.0.1/<file>/provenance → 200 |
| 0.9.0: srcdir/base.typ is no longer used; a template on templates_path or directly in srcdir stops the build | feature | verified | probe with a panicking srcdir/base.typ → builds with the bundled template; test_templates_path_collision_gate.py and test_conf17_prewrite_gate.py pass |
| 0.8.0: a target that escapes the output directory falls back with a warning; a collision is an error | feature | verified | probe '../evil.typ' → evil.typ and warning; test_typst_documents_collision_gate.py passes |
| Dependency floors of 0.1.0b1, 0.2.0, 0.4.4 and 0.5.0 | config | verified | pyproject.toml read at each tag |

## Doc: CLAUDE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "math (mitex/native)" as a test category | structure | verified | CLAUDE.md § Tests; tests/test_math_mitex.py, test_math_native.py; the earlier word fallback is gone |
| pytest, pytest -n 4 --dist loadfile, -m "not slow", --shard 1/2 | command | verified | two targeted runs → 440 passed and 3622 passed, 6 skipped; collection: 5527 tests, 5428 not slow, 3197 in shard 1/2. The full suite was not run here |
| black --check ., ruff check ., mypy typsphinx/ | command | verified | run in the sidecar → all clean |
| tox environments py312-py314, lint, type, cov, docs, docs-html, docs-pdf, linkcheck | command | verified | tox.ini env_list and testenv sections (not run) |
| sphinx-build -b typst and -b typstpdf; builders are found without extensions | command | verified | both run on the examples; README quick start conf.py without extensions → PDF |
| builder.py: finish() writes deps.typ, copies bundles, then warns on drift; TypstPDFBuilder compiles masters | structure | verified | typsphinx/builder.py finish(): _write_dependencies_file, copy_image_files, _copy_used_template_bundles, _warn_template_dependency_drift |
| writer.py: content files have the two-line preamble and no template; render_wrapper() applies the template | structure | verified | probe index.typ starts with the two lines; typsphinx/writer.py. The new _add_registered_handlers() is not mentioned, which contradicts nothing |
| translator.py is the largest module and holds the visit and depart methods | structure | verified | 9982 of 15518 lines; 216 visit_/depart_ methods |
| template_engine.py hard-codes no @preview package version | structure | verified | grep @preview: one docstring example (charged-ieee) in template_engine.py:278 |
| template_registry.py, removed_config.py, pathfmt.py, pdf.py as described | structure | verified | probes: key r → _template/r/, six removed values → six warnings; quote_path imported by exactly builder, writer, translator, template_registry; typsphinx/pdf.py |
| A version bump edits typst_deps.py and the table in templates.rst; Renovate changes both and nothing else | config | verified | .github/renovate.json has one manager per file; test_renovate_config_gate.py passes |
| test_preview_version_sync.py keeps the five specs out of the rest of typsphinx/ and the repository's templates | structure | verified | test passes |
| Listed typst_ config values are registered in __init__.py | config | verified | typsphinx/__init__.py:45-64 |
| Math always renders through mitex except nodes with the typst-native class | feature | verified | probe → `$ sum_(i=0)^n i $` for typst-native; README example uses mi and mitex |
| conftest.py fetches packages before the first test; Most tests are subprocess gates; tests/roots/ holds only test-basic, no test takes rootdir | structure | verified | test_typst_package_fetch_gate.py passes; 163 of 216 test files are *_gate.py; ls tests/roots; grep rootdir finds only conftest.py |
| Python 3.12+, line length 88, E501 and N802 ignored, tox-uv~=1.35 and its rationale in the listed files | config | verified | pyproject.toml; tox.ini:17; test_toolchain_config_gate.py passes |
| CI matrix, Windows shards, weekly macOS, weekly drift.yml with an issue, release.yml to PyPI | integration | verified | .github/workflows/ci.yml, macos.yml, drift.yml, release.yml; test_ci_matrix_gate.py passes; ci.yml also has build and integration jobs that this file does not list |
| Seven shims, exit 127 without .venv, fallback only for uv | config | verified | flake.nix:104-131,146 (read, not run) |
| uv sync --extra dev in a worktree makes a venv of its own with an editable install | command | verified | run in the sidecar; tracebacks show typsphinx loaded from the sidecar path |

## Doc: README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Requirements: Python 3.12, Sphinx 9.1 below 10, typst-py 0.15.0 below 0.16 | config | verified | pyproject.toml requires-python and dependencies |
| The example document builds to Typst and PDF; typsphinx is auto-discovered; no external Typst CLI | command | verified | README rst and conf.py blocks copied into a project → projectnamenotset.pdf, no warning |
| uv sync and uv sync --extra dev | command | verified | `uv sync --extra dev --extra docs` run in the sidecar; plain uv sync is what ci.yml's integration job runs |
| Full support for paragraphs, sections, lists, tables, admonitions | feature | verified | probes, examples and targeted runs build without error. Two layout defects remain: a rubric after text inside a block nested in a list item prints on the same line (rest of #252: container, versionadded, block quote, note, table cell → `Text.Heading`; a raw Typst block in a container too), and #243. Direct children of a list item are right since #261 |
| Images and figures: captions and references | feature | verified | figure probes build and :numref: resolves. Exception: after a multi-page table with a captioned figure in its header, :numref: prints Fig. 2 and the caption Figure 4 (#243) |
| Code blocks, LaTeX and native math, cross-references, templates, multi-document support | feature | verified | advanced example, probes and targeted runs |
| Graphviz diagrams without a Graphviz installation | feature | verified | probe with a digraph → PDF; test_graphviz_*_gate.py pass |
| Bibliographies through sphinxcontrib-bibtex, plain citations | feature | verified | tests/test_bibtex_*_gate.py pass; citation probe resolves |
| Markdown documents are converted | feature | verified | typstpdf build of a Markdown document with myst-parser → PDF |
| Badge, documentation, Japanese and acknowledgement links | integration | verified | GET on every link → 200 |
| Status: Stable (v1.0.1), Python 3.12+, Sphinx 9.1+, Typst 0.15+; MIT license | status | verified | pyproject.toml; newest PyPI release 1.0.1; LICENSE |

## Doc: examples/advanced/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Project structure, Chapter 2: Tables | structure | verified | git ls-files examples/advanced; no figure or image directive in the example, and none claimed any more |
| sphinx-build -b typst writes the five listed files; -b typstpdf writes .typ and .pdf | command | verified | both builds in a copy → all files present, advanced-example.pdf written |
| Guard code shown for the toctree | feature | verified | identical to index.typ of the build |
| List-tables with headers and mathematical content; spanning cells need a grid table | feature | verified | chapter2.rst builds; grid probe → `table.cell(..., colspan: 2)` |
| Math through mitex except the class typst-native; typst_use_mitex removed in v1.0.0 | feature | verified | probe → native Typst math; typsphinx/removed_config.py |
| Custom typography of the custom template | feature | verified | typst.compile_with_warnings on advanced-example.typ → no warning, so the font is found |
| Admonition mapping | feature | verified | tests/test_admonitions.py passes |
| Unknown typst_elements key aborts; papersize, fontsize, lang allowed | config | verified | probe with margin → ExtensionError naming the three keys |

## Doc: examples/basic/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| sphinx-build -b typst writes basic-example.typ, index.typ and _template/typst/; -b typstpdf adds the PDF | command | verified | both builds in a copy → files present |
| typst compile basic-example.typ works on the typst output | command | verified | compiled with typst-py and the output directory as root (no Typst CLI here) |
| Features: formatting, lists, code, math, tables, external links | feature | verified | examples/basic/index.rst; test_examples_basic.py passes |
| deps.typ imports codly, codly-languages, mitex, gentle-clues and diagraph | config | verified | typsphinx/typst_deps.py DEFAULT_PACKAGES |

## Doc: examples/charged-ieee/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Approach 1 "Configuration Example" | config | verified | block copied into a project → PDF in IEEE layout with title, author, abstract and keywords |
| Approach 2 "Custom Template Example" (conf.py and Typst blocks) | config | verified | both blocks copied into a project → PDF |
| Build commands with -c . source build/typst for both approaches | command | verified | both approaches built (typstpdf, copies) → paper.pdf |
| Both approaches produce identical output | feature | verified | extracted text of both PDFs is equal |
| Setting typst_template_package and typst_template warns and uses typst_template | config | verified | probe → that warning, _template/typst/x.typ copied |
| Link to the typsphinx documentation | integration | verified | https://typsphinx.readthedocs.io/ → 200 |

## Doc: tests/fixtures/state_guard_shapes_evidence/49-SHAPES-RED-EVIDENCE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| The recorded shapes are covered by test_state_guard_shapes_gate.py | structure | verified | the test file passes; the recorded output is dated 2026-08-14 and marked as pre-fix |

## Doc: typsphinx/templates/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| The directory is copied to _template/typst/ only for the built-in template under the typst key | feature | verified | probes: default → base.typ and README.md copied; only key r → no _template/typst/ |
| typst_template, _typst/base.typ and typst_template_package replace it as described | feature | verified | probes: the own directory copied; _typst/base.typ and extra.txt copied; package only → no _template/ |
| README.md is the only non-.typ file and the wheel canary of ci.yml | structure | verified | git ls-files typsphinx/templates; ci.yml step Verify wheel carries the template bundle |
| typst_document_templates entry selected by the fifth element, copied to _template/<key>/ | config | verified | probe → _template/r/t.typ |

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

The .agents/skills files are vendored skills, and AGENTS.md and WORKFLOW.md describe the installed GSD Path pipeline. None of them makes a claim about typsphinx itself. The MyST index.md is test input.

## User rulings

| Queue # | Ruling | User's words | Planned |
|---------|--------|--------------|---------|
| 1 | fix-doc | "全部推奨どおりでOK" | T001 |

## Remediation queue

| # | Doc | Claim | Verdict | Class | Suggested action |
|---|-----|-------|---------|-------|------------------|
| 1 | CHANGELOG.md | "All notable changes to this project will be documented in this file." | stale | fix-doc | Add an entry under Unreleased, Fixed, for #261 (#252): a rubric or raw Typst block after text in a list item starts on a new line. Word it for the final scope of M013 |
