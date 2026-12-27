# Docs Audit

Repo root: /home/yuta/Documents/typsphinx
Audited: 2026-12-27
Audited HEAD: d3476e3c4dac4190ffaa46087621ac97062dc701
Alignment mode: no

## Summary

| Verdict | Count |
|---------|-------|
| verified | 84 |
| stale | 8 |
| aspirational | 4 |
| unverifiable | 2 |
| descriptive docs (no testable claims) | 37 |

Worst drift: both code examples in examples/charged-ieee/README.md abort the PDF build when they are copied as shown.

Scope of the CHANGELOG.md check: every release heading, the link block at the end, every linked issue or pull request number, the Unreleased section, and the claims that still describe current behaviour in the entries listed. Older implementation details were read but not re-run at their tags.

## Doc: CHANGELOG.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "## [0.9.0] - 2026-08-17" | status | stale | CHANGELOG.md release heading; tag v0.9.0 commit date 2026-08-22, GitHub release published 2026-08-22T07:46Z, PyPI upload 2026-08-22T09:54Z |
| "## [0.9.6] - 2026-09-20" | status | stale | CHANGELOG.md release heading; tag v0.9.6 commit date 2026-09-22, GitHub release published 2026-09-22T13:00Z, PyPI upload 2026-09-22T13:46Z |
| "317 tests with 94% code coverage", "All tests passing across Python 3.9, 3.10, 3.11, 3.12" (0.2.0) | status | unverifiable | `git grep 'def test_' v0.2.0 -- tests` → 317 lines, so the test count holds; the coverage figure and the pass result need a v0.2.0 environment on four Python versions, not built here. The 0.1.0b1 and 0.4.0 entries carry figures of the same kind |
| All other release headings carry the release date | status | verified | compared all 28 headings with `git log -1 --format=%cs <tag>` and PyPI upload times; the others agree within the UTC/JST day boundary |
| Link block: one releases/tag link per version, [Unreleased] compares v1.0.1...HEAD | structure | verified | every vX tag in the link block resolves with `git rev-parse refs/tags/<tag>`; newest tag is v1.0.1 |
| Unreleased: mitex 0.2.8, diagraph 0.3.8 (with Graphviz 16.1.0), gentle-clues 1.3.3 | config | verified | typsphinx/typst_deps.py DEFAULT_PACKAGES; diagraph 0.3.8 package README line 54 names Graphviz 16.1.0 |
| Unreleased: gather* and \textperthousand no longer abort the PDF build; \lVert and \rVert are one growing double bar | feature | verified | typstpdf build of a probe with all of them → PDF written; tests/test_math_norm_render_gate.py passes in the full suite |
| Unreleased: a template that pins the previous default version gets the template dependency drift warning | feature | verified | probe template pinning mitex 0.2.7 → WARNING: template dependency drift ... has @preview/mitex:0.2.8 |
| Unreleased is complete for product changes since v1.0.1 | status | verified | `git diff --stat v1.0.1..HEAD -- typsphinx docs examples` → only typst_deps.py, diagrams.rst, templates.rst |
| Planned: index generation, pre-commit hooks, additional template integration | status | verified | still not built, as stated: no .pre-commit-config.yaml (only the pre-commit package in the dev extra, pyproject.toml:44) |
| 1.0.1: footnotes in headings, multi-term glossary, inline targets, :samp:, parsed-literal and acks markup, lists in a single :param: work in the PDF | feature | verified | typstpdf build of one document with all of them → PDF text holds every item; full suite in the sidecar: `uv run pytest -n 6 --dist loadfile -q` → 5278 passed, 185 skipped, exit 0 |
| 1.0.1: a captioned figure in a repeated header row is counted on each page (#243) | status | verified | `gh api .../issues/243` → open |
| Issue and pull request numbers linked in the entries match their subject | integration | verified | titles of all 33 linked numbers read with `gh api`; each fits its entry |
| 1.0.0: typst_package still works with one warning until 2.0.0; typst_use_mitex and typst_package_imports give one warning each | config | verified | probe builds; typsphinx/removed_config.py REMOVED_CONFIG_VALUES and RENAMED_CONFIG_VALUES |
| 1.0.0: compile_typst_to_pdf, deprecated since 0.6.2, is gone | feature | verified | typsphinx/pdf.py has only compile_typst_file_to_pdf; the pdf.py of tag v0.6.2 is the first with a deprecation, v0.6.1 has none |
| 0.10.0: every build writes _typsphinx/deps.typ; typst_dependencies, drift warning, codly 2.0.0 as a module | feature | verified | example builds write the file; typsphinx/typst_deps.py; typsphinx/builder.py finish() |
| 0.9.8: malformed DOT aborts the PDF build with Graphviz's diagnostic; inheritance-diagram stays a placeholder with one warning | feature | verified | probe builds: ExtensionError with `syntax error in line 1 near ';'`; one warning `inheritance diagram is not supported in Typst output` |
| 0.9.7: attestations can be read through PyPI's Integrity API | integration | verified | GET pypi.org/integrity/typsphinx/1.0.1/<file>/provenance → 200 |
| 0.9.0: srcdir/base.typ is no longer used, without a build-time warning; a template on templates_path or directly in srcdir stops the build | feature | verified | probe builds: old route → bundled template and no warning; the other two → ExtensionError before writing |
| 0.8.0: a target with a directory is honoured, one that escapes the output directory falls back with a warning, index.typ for index is an error | feature | verified | probe builds: sub/m.pdf written; '../evil.typ' → evil.typ with a warning; collision → ExtensionError |
| Dependency floors of 0.1.0b1, 0.2.0, 0.4.4 and 0.5.0 | config | verified | pyproject.toml read at each tag |

## Doc: CLAUDE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "math (mitex/native/fallback)" as a test category | structure | stale | The LaTeX fallback converter was removed in 1.0.0. tests/test_math_fallback.py now has five tests: three for native math and two that mitex is always used. At v0.10.0 the file still tested the converter |
| "a worktree's `.venv` is built on a generic-linux interpreter that NixOS runs only inside the sandbox" | integration | unverifiable | The sidecar .venv uses uv-managed CPython 3.14.4 and ran the full suite although `grep -q typsphinx-fhs-run "$(command -v uv)"` failed. But this session itself runs inside another sandbox with a normal /lib64 loader, so the result does not settle the claim. Needed: the same run in a plain NixOS shell |
| pytest, pytest -n 4 --dist loadfile, -m "not slow", --shard 1/2 | command | verified | full suite in the sidecar: `uv run pytest -n 6 --dist loadfile -q` → 5278 passed, 185 skipped, exit 0; collection: not slow 5364 of 5463, shard 1/2 3190 of 5463 |
| black --check ., ruff check ., mypy typsphinx/ | command | verified | all three run in the sidecar → clean |
| tox env_list py312, py313, py314, lint, type, cov, docs; docs-html, docs-pdf, linkcheck environments | command | verified | tox.ini env_list and testenv sections; furo at docs/source/conf.py:72. The environments were not run |
| sphinx-build -b typst and -b typstpdf | command | verified | both run on the examples and probes |
| Builders are found through entry points without extensions | feature | verified | typstpdf build of a conf.py without extensions → PDF; pyproject.toml sphinx.builders |
| builder.py: finish() writes deps.typ, copies used bundles, then warns on drift; TypstPDFBuilder compiles masters | structure | verified | typsphinx/builder.py:2548-2551 and :2698-2766 |
| writer.py: content files have the two-line preamble and no template; render_wrapper() applies the template | structure | verified | index.typ and basic-example.typ of the basic example; typsphinx/writer.py |
| translator.py is the largest module and holds the visit and depart methods | structure | verified | 9953 of 15450 lines; 215 visit_/depart_ methods |
| template_engine.py hard-codes no @preview package version of the five | structure | verified | grep @preview: only a charged-ieee docstring example |
| template_registry.py: key and template checks, resolve_registry_key(), absent fifth element = typst | structure | verified | typsphinx/template_registry.py key-shape cases, _violates_conf17(), resolve_registry_key(); probe with key r → _template/r/ |
| removed_config.py warns once by name for six removed values and honours typst_package | config | verified | probe conf.py with all six → six warnings; renamed probe → one warning |
| pathfmt.py is a leaf, used by builder, writer, translator and template_registry | structure | verified | grep of quote_path imports: exactly these four |
| pdf.py: check_typst_available(), get_typst_version(), TypstCompilationError | structure | verified | typsphinx/pdf.py |
| Version bump edits typst_deps.py and the table in templates.rst; Renovate changes both | config | verified | versions agree in both files; .github/renovate.json has one manager per file; tests/test_renovate_config_gate.py passes |
| test_preview_version_sync.py covers typsphinx/, docs/source/_typst/, examples/ and the template fixtures | structure | verified | tests/test_preview_version_sync.py:21,53-67 |
| Listed typst_ config values are registered in __init__.py | config | verified | typsphinx/__init__.py add_config_value calls |
| conftest.py fetches the packages before the first test and warns once without a network | structure | verified | tests/conftest.py pytest_sessionstart, fetch_typst_packages |
| Most tests are subprocess gates; tests/roots/ holds only test-basic, no test takes rootdir | structure | verified | 160 of 213 test files are *_gate.py, 145 of them use subprocess; ls tests/roots; grep rootdir finds only conftest.py |
| Python 3.12+, line length 88, E501 and N802 ignored, tox-uv~=1.35 | config | verified | pyproject.toml; tox.ini requires |
| The tox-uv rationale is repeated in pyproject.toml, tox.ini, flake.nix, this file and the toolchain gate | structure | verified | grep tox-uv: all five files; in flake.nix only the header (line 46) names it |
| CI matrix, Windows shards, macOS weekly on Wednesdays, drift.yml weekly with an issue, release.yml to PyPI | integration | verified | .github/workflows/ci.yml, macos.yml, drift.yml, release.yml:82,142; ci.yml also has build and integration jobs that this file does not list |
| Seven shims, exit 127 without .venv, fallback only for uv | config | verified | flake.nix venvShimNames, venvShimOnStop, uvShim (read, not run) |
| uv sync --extra dev in a worktree makes a venv of its own with an editable install | command | verified | run in the sidecar → typsphinx==1.0.1 from the sidecar path |

## Doc: README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Requirements: Python 3.12, Sphinx 9.1 below 10, typst-py 0.15.0 below 0.16 | config | verified | pyproject.toml requires-python and dependencies |
| typsphinx is auto-discovered; the extensions entry is optional | config | verified | typstpdf build with the Quick Start conf.py (everything commented out) → PDF |
| The example document builds to Typst and PDF with headings, emphasis, mitex math and codly code | command | verified | README rst block copied into a project → projectnamenotset.pdf, no warning |
| uv sync and uv sync --extra dev | command | verified | uv sync --extra dev run in the sidecar; the dev extra is in pyproject.toml. Plain uv sync is what ci.yml's integration job runs |
| PDF generation without an external Typst CLI | feature | verified | typstpdf builds passed with no typst on PATH |
| Multiple Typst files with toctree integration using #include() | feature | verified | advanced example: chapter files, include(...) in index.typ, #include in the wrapper |
| Tables, admonitions, code blocks, images, cross-references, native Typst math | feature | verified | example and probe builds; full suite in the sidecar: `uv run pytest -n 6 --dist loadfile -q` → 5278 passed, 185 skipped, exit 0 |
| Graphviz diagrams without a Graphviz installation | feature | verified | probe with a digraph → PDF through diagraph's plugin; typsphinx calls no dot binary |
| Bibliographies through sphinxcontrib-bibtex, plain citations | feature | verified | tests/test_bibtex_*_gate.py pass in the full suite |
| Markdown documents are converted | feature | verified | typstpdf build of a Markdown document with myst-parser → PDF; the MyST tests pass with the docs extra installed |
| Badge, documentation, Japanese and acknowledgement links | integration | verified | GET on every link → 200 |
| Status: Stable (v1.0.1), Python 3.12+, Sphinx 9.1+, Typst 0.15+ | status | verified | pyproject.toml version and classifier; newest PyPI release 1.0.1 |
| LICENSE is MIT; CHANGELOG.md has the history | structure | verified | both files exist; pyproject.toml license |

## Doc: examples/advanced/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Tables and figures" as a demonstrated capability | feature | aspirational | No figure or image directive in examples/advanced/*.rst (grep figure::, image:: → none), and `git log -S'figure::' -- examples/advanced` is empty. The words figures-section label a section on tables. index.rst:11 and chapter2.rst:4 make the same claim |
| "Chapter 2: Figures and tables" (Project Structure) | structure | aspirational | examples/advanced/chapter2.rst has tables, lists, references, code and admonitions, but no figure; its own title is "Figures and Tables" |
| "Supports list-tables with headers, spanning, and mathematical content" | feature | aspirational | A list-table cannot span cells: docutils has no option for it and rejects rows of unequal length (probe → docutils error). typsphinx supports spanning in grid tables (probe → table.cell(..., colspan: 2)). The example has no spanning cell |
| "Math is always rendered through the mitex package" | feature | stale | typsphinx/translator.py:7561 and :7642: a math node with the class typst-native is written as native Typst math (probe → $ sum_(i=0)^n i $). README.md and CLAUDE.md name this exception |
| "Custom typography" (provided by the custom template) | feature | stale | examples/advanced/_typst/custom.typ:124 asks for the font "Linux Libertine"; typst.compile_with_warnings → `unknown font family: linux libertine`, so the PDF uses a fallback font unless the reader has it installed. Typst ships "Libertinus Serif". Paragraph and heading settings do work |
| Project structure tree | structure | verified | git ls-files examples/advanced |
| sphinx-build -b typst writes the five listed files | command | verified | build succeeded; all five files present, plus _typsphinx/deps.typ, which the list does not name |
| sphinx-build -b typstpdf writes .typ and .pdf | command | verified | build succeeded, advanced-example.pdf written |
| Guard code shown for the toctree | feature | verified | identical to index.typ lines 38-42 of the build |
| Inline math becomes mi(...) without a # prefix | feature | verified | index.typ line 108 of the build |
| Admonition mapping (info, warning, tip, Important, See also) | feature | verified | chapter2.typ of this example and index.typ of the basic example |
| Unknown typst_elements key aborts; papersize, fontsize, lang allowed; custom.typ declares all three | config | verified | probe with margin → ExtensionError naming the three keys; custom.typ project() parameters |
| conf.py options shown under Configuration Options | config | verified | examples/advanced/conf.py |
| Title page, coloured headings, page header and numbering, contents | feature | verified | examples/advanced/_typst/custom.typ |
| typst_use_mitex was removed in v1.0.0 | status | verified | typsphinx/removed_config.py |
| Link to docs/source/user_guide/configuration.rst | structure | verified | file exists |

## Doc: examples/basic/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Cross-references and links" under Features Demonstrated | feature | aspirational | examples/basic/index.rst has no :ref:, :doc:, label or other cross-reference; it has only three external links |
| sphinx-build -b typst writes basic-example.typ, index.typ and _template/typst/ | command | verified | build succeeded; files present, plus _typsphinx/deps.typ, named under Troubleshooting only |
| sphinx-build -b typstpdf writes .typ and .pdf | command | verified | build succeeded, basic-example.pdf written |
| typst compile basic-example.typ works on the typst output | command | verified | no Typst CLI here; the same file compiled with typst-py and the output directory as root, the CLI's default for this path |
| Text formatting, lists, code, math and tables are demonstrated | feature | verified | examples/basic/index.rst |
| Project structure, conf.py settings, requirements | structure | verified | git ls-files examples/basic; conf.py; pyproject.toml |
| deps.typ imports codly, codly-languages, mitex, gentle-clues and diagraph | config | verified | typsphinx/typst_deps.py DEFAULT_PACKAGES |

## Doc: examples/charged-ieee/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Approach 1 "Configuration Example" (conf.py block) | config | stale | The block never sets typst_template_package. Copied into a project it fails: `TypstError: unresolved import` (the bundled base.typ has no ieee). With typst_template_package = "@preview/charged-ieee:0.1.4" added, the same block builds. approach1/conf.py sets it |
| Approach 2 "Custom Template Example" (Typst block) | config | stale | project(title, authors, body) lacks the parameters typsphinx passes. Used as typst_template it fails: `TypstError: unexpected argument: date`. approach2/source/_typst/_template.typ declares all nine and builds |
| "[typsphinx Documentation](https://github.com/YuSabo90002/typsphinx)" | integration | stale | The link goes to the repository, not to the documentation; the other two example READMEs use https://typsphinx.readthedocs.io/ |
| Build commands with -c . source build/typst for both approaches | command | verified | both built with typst and typstpdf; paper.typ of each also compiled with typst-py and build/typst as root (no CLI here) |
| Both approaches produce identical output | feature | verified | extracted text of both PDFs equal, first page as PNG equal |
| Approach 2 hardcodes department, organization, location and derives the e-mail from the name | structure | verified | approach2/source/_typst/_template.typ |
| Setting typst_template_package and typst_template warns and uses typst_template | config | verified | probe → one warning with that text, PDF from the template |

## Doc: tests/fixtures/state_guard_shapes_evidence/49-SHAPES-RED-EVIDENCE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Seven state_guard fixtures named in the sections | structure | verified | all seven directories exist under tests/fixtures/ |
| test_state_guard_shapes_gate.py checks the recorded warning baseline | structure | verified | test_warning_baseline_preserved, line 810; passes in the full suite |
| Recorded output shows the tree before the fix (codly 1.3.0, three unguarded includes) | status | verified | dated 2026-08-14 and marked as pre-fix; the self and URL entries are no longer emitted: test_self_and_external_url_produce_no_guard passes |

## Doc: typsphinx/templates/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| The whole directory is copied to _template/typst/, only when the typst key uses the built-in template | feature | verified | basic example → base.typ and README.md copied; probe with only key r → no _template/typst/ |
| typst_template set: that directory is copied instead | feature | verified | advanced example → _template/typst/custom.typ only |
| _typst/base.typ in srcdir is used and its directory copied | feature | verified | probe → base.typ and extra.txt copied |
| typst_template_package without typst_template: nothing is copied | feature | verified | approach1 build has no _template/; same with a _typst/base.typ present |
| README.md is the only non-.typ file and the wheel canary of ci.yml | structure | verified | git ls-files typsphinx/templates; .github/workflows/ci.yml step Verify wheel carries the template bundle |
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
| 1 | fix-doc | "全部推奨どおりでOK" | T002 |
| 2 | fix-doc | "全部推奨どおりでOK" | T002 |
| 3 | accept-drift | "全部推奨どおりでOK" | n/a (accept-drift) |
| 4 | fix-doc | "全部推奨どおりでOK" | T002 |
| 5 | accept-drift | "全部推奨どおりでOK" | n/a (accept-drift) |
| 6 | fix-doc | "全部推奨どおりでOK" | T002 |
| 7 | fix-doc | "全部推奨どおりでOK" | T002 |
| 8 | fix-doc | "全部推奨どおりでOK" | T002 |
| 9 | fix-doc | "全部推奨どおりでOK" | T002 |
| 10 | fix-code | "全部推奨どおりでOK" | T002 |
| 11 | fix-doc | "全部推奨どおりでOK" | T002 |
| 12 | fix-doc | "全部推奨どおりでOK" | T002 |
| 13 | fix-doc | "全部推奨どおりでOK" | T002 |
| 14 | fix-doc | "全部推奨どおりでOK" | T002 |

## Remediation queue

| # | Doc | Claim | Verdict | Class | Suggested action |
|---|-----|-------|---------|-------|------------------|
| 1 | CHANGELOG.md | "## [0.9.0] - 2026-08-17" | stale | fix-doc | Change the date of the 0.9.0 heading to 2026-08-22 |
| 2 | CHANGELOG.md | "## [0.9.6] - 2026-09-20" | stale | fix-doc | Change the date of the 0.9.6 heading to 2026-09-22 |
| 3 | CHANGELOG.md | "317 tests with 94% code coverage", "All tests passing across Python 3.9, 3.10, 3.11, 3.12" (0.2.0) | unverifiable | NEEDS-USER | Historical record; recommended: leave as it is (accept-drift) |
| 4 | CLAUDE.md | "math (mitex/native/fallback)" as a test category | stale | fix-doc | Write "math (mitex/native)" in § Tests; renaming tests/test_math_fallback.py is optional |
| 5 | CLAUDE.md | "a worktree's `.venv` is built on a generic-linux interpreter that NixOS runs only inside the sandbox" | unverifiable | NEEDS-USER | Try .venv/bin/python -V of a worktree in a plain shell without the shims; recommended: no change unless it starts |
| 6 | examples/advanced/README.md | "Tables and figures" as a demonstrated capability | aspirational | NEEDS-USER | Recommended: write "Tables" here and in index.rst and chapter2.rst; or add a real figure to chapter2.rst |
| 7 | examples/advanced/README.md | "Chapter 2: Figures and tables" (Project Structure) | aspirational | NEEDS-USER | Decide together with the row above; the chapter title in chapter2.rst must follow |
| 8 | examples/advanced/README.md | "Supports list-tables with headers, spanning, and mathematical content" | aspirational | fix-doc | Drop "spanning", or say that grid tables support it |
| 9 | examples/advanced/README.md | "Math is always rendered through the mitex package" | stale | fix-doc | Add the exception: except math with the typst-native class |
| 10 | examples/advanced/README.md | "Custom typography" (provided by the custom template) | stale | fix-code | Use "Libertinus Serif" in custom.typ, as docs/source/_typst/custom_template.typ:85 does |
| 11 | examples/basic/README.md | "Cross-references and links" under Features Demonstrated | aspirational | fix-doc | Write "External links", or add a :ref: to index.rst |
| 12 | examples/charged-ieee/README.md | Approach 1 "Configuration Example" (conf.py block) | stale | fix-doc | Add the typst_template_package line to the block |
| 13 | examples/charged-ieee/README.md | Approach 2 "Custom Template Example" (Typst block) | stale | fix-doc | Declare the full parameter list in the block, as in _template.typ |
| 14 | examples/charged-ieee/README.md | "[typsphinx Documentation](https://github.com/YuSabo90002/typsphinx)" | stale | fix-doc | Link to https://typsphinx.readthedocs.io/ |
