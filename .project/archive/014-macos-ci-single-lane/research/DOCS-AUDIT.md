# Docs Audit

Repo root: /home/yuta/Documents/typsphinx
Audited: 2026-12-19
Audited HEAD: d3d7b3088db5b8ca8fe99b1869459c3cf5324eb9
Alignment mode: no

## Summary

| Verdict | Count |
|---------|-------|
| verified | 24 |
| stale | 0 |
| aspirational | 0 |
| unverifiable | 0 |
| descriptive docs (no testable claims) | 37 |

Worst drift: none found — every audited product claim matched the code at the audited HEAD.

## Doc: CLAUDE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Builders are auto-discovered via `sphinx.builders` entry points" | config | verified | pyproject.toml:70-72 declares typst/typstpdf under sphinx.builders |
| "env_list: py312, py313, py314, lint, type, cov, docs" | config | verified | tox.ini:2 |
| "`tox.ini` pins `tox-uv~=1.35`" | config | verified | tox.ini:17 `requires = tox-uv~=1.35` |
| "single source of the five `@preview` package specs (`DEFAULT_PACKAGES`)" | structure | verified | typsphinx/typst_deps.py:93-97 lists codly, codly-languages, mitex, gentle-clues, diagraph |
| "warns once, by name, for each removed config value ... honours the renamed `typst_package`" | feature | verified | typsphinx/removed_config.py:48-89 names all six removed values and maps typst_package→typst_template_package |
| "Module layout: builder, writer, translator, template_engine, typst_deps, template_registry, removed_config, pathfmt, pdf" | structure | verified | `ls typsphinx` → exactly these modules plus __init__.py and templates/ |

## Doc: README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Python 3.12 or higher" | config | verified | pyproject.toml:10 `requires-python = ">=3.12"` |
| "Sphinx 9.1 or higher (below 10)" | config | verified | pyproject.toml:29 `sphinx>=9.1,<10` |
| "typst-py 0.15.0 or higher (below 0.16)" | config | verified | pyproject.toml:31 `typst>=0.15.0,<0.16` |
| "Status: Stable (v1.0.0)" | status | verified | pyproject.toml:7 `version = "1.0.0"`; CHANGELOG.md `## [1.0.0] - 2026-12-12` |
| "typsphinx is auto-discovered via entry points" | feature | verified | pyproject.toml:70-72 |
| "`sphinx-build -b typst source build/typst`" | command | verified | sidecar: `uv run sphinx-build -b typst examples/basic <tmp>` → basic-example.typ, index.typ, _typsphinx/, _template/ |

## Doc: CHANGELOG.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "`typst_package` is renamed to `typst_template_package` (the old name still works, with a warning)" | feature | verified | typsphinx/removed_config.py:89 |
| "`typst_use_mitex` and `typst_package_imports` are removed" | feature | verified | typsphinx/removed_config.py:72-78 warn-only entries |
| "1.0.0 - 2026-12-12" release version | status | verified | pyproject.toml:7 |

## Doc: examples/basic/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "`sphinx-build -b typst . _build/typst`" | command | verified | sidecar build of examples/basic succeeded (only html_static_path warning) |
| "two files at the root of `_build/typst/`: `basic-example.typ` ... and `index.typ`" | structure | verified | sidecar output listing: basic-example.typ, index.typ (+ _template/, _typsphinx/ dirs) |
| "`_typsphinx/deps.typ` imports codly, codly-languages, mitex, ..." | feature | verified | typsphinx/typst_deps.py:93-97; sidecar output contains _typsphinx/ |

## Doc: examples/advanced/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "`sphinx-build -b typst . _build/typst`" generates advanced-example.typ, index.typ, chapter1.typ, chapter2.typ | command | verified | sidecar build output: advanced-example.typ, chapter1.typ, chapter2.typ, index.typ |
| "`_build/typst/_template/typst/custom.typ` - Template bundle copied wholesale" | structure | verified | sidecar output: _template/typst/custom.typ |
| "`typst_template = \"_typst/custom.typ\"`" enabled in conf.py | config | verified | examples/advanced/conf.py:71 |

## Doc: examples/charged-ieee/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "`cd approach1` / `sphinx-build -b typst -c . source build/typst` / `typst compile paper.typ`" | command | verified | sidecar build in approach1 → paper.typ, index.typ, _typsphinx/ (typst CLI step not run) |
| "Location: `approach1/` ... `approach2/`" with approach2 custom template | structure | verified | `ls -R examples/charged-ieee` → approach1/{conf.py,source}, approach2/source/_typst/_template.typ |

## Doc: typsphinx/templates/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "`README.md` ... is the bundle's only non-`.typ` file ... wheel-content canary" | structure | verified | `ls typsphinx/templates` → README.md, base.typ; .github/workflows/ci.yml:167 targets typsphinx/templates/README.md |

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
- tests/fixtures/state_guard_shapes_evidence/49-SHAPES-RED-EVIDENCE.md

The `.agents/skills/` files are vendored third-party agent skills, and AGENTS.md / WORKFLOW.md describe the installed GSD Path dependency's pipeline; both are outside this product's scope. The fixture evidence file is a recorded test artifact.

## User rulings

| Queue # | Ruling | User's words | Planned |
|---------|--------|--------------|---------|

## Remediation queue

| # | Doc | Claim | Verdict | Class | Suggested action |
|---|-----|-------|---------|-------|------------------|
