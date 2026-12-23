# Docs Audit

Repo root: /home/yuta/Documents/typsphinx
Audited: 2026-12-19
Audited HEAD: e253c439fe1cb9b95e94daa940dc83ea809a4dac
Alignment mode: no

## Summary

| Verdict | Count |
|---------|-------|
| verified | 28 |
| stale | 0 |
| aspirational | 0 |
| unverifiable | 1 |
| descriptive docs (no testable claims) | 38 |

Worst drift: none material; the only non-verified claim is README's "Production ready" status label, which is a judgement the repo cannot prove.

## Doc: README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Python 3.12 or higher" | config | verified | pyproject.toml:10 requires-python = ">=3.12" |
| "Sphinx 9.1 or higher (below 10)" | config | verified | pyproject.toml:29 "sphinx>=9.1,<10" |
| "typst-py 0.15.0 or higher (below 0.16)" | config | verified | pyproject.toml:31 "typst>=0.15.0,<0.16" |
| "typsphinx is auto-discovered via entry points" | integration | verified | pyproject.toml:70-72 sphinx.builders entry points typst/typstpdf |
| "sphinx-build -b typstpdf source build/pdf" generates PDF directly | command | verified | sidecar: `uv run sphinx-build -b typstpdf . /tmp/inspdocs-basic` in examples/basic → basic-example.pdf + .typ emitted |
| "Mathematical expressions: LaTeX syntax via mitex, or native Typst math syntax" | feature | verified | CLAUDE.md config section; typst-native class route; typsphinx/typst_deps.py imports mitex |
| "Code blocks ... Using the codly package" | feature | verified | typsphinx/typst_deps.py:7-11 codly 2.0 |
| "Status: Stable (v1.0.0) - Production ready" | status | unverifiable | version verified pyproject.toml:7 = 1.0.0; "Production ready" is a judgement not checkable from repo |

## Doc: CLAUDE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| tox env_list "py312, py313, py314, lint, type, cov, docs" | config | verified | tox.ini:2 |
| "tox.ini pins tox-uv~=1.35" | config | verified | tox.ini:17 |
| Module list (builder, writer, translator, template_engine, typst_deps, template_registry, removed_config, pathfmt, pdf) | structure | verified | `ls typsphinx/` matches |
| removed_config warns for six removed names + typst_package rename | feature | verified | typsphinx/removed_config.py:11-56 |
| Config values typst_documents/template/template_mapping/template_function/template_package/dependencies/elements/document_templates | config | verified | typsphinx/__init__.py add_config_value calls (incl. :58 typst_template_function) |
| "N802 is ignored in ruff", "E501 is ignored" | config | verified | pyproject.toml:143,147 |
| Gates tests/test_preview_version_sync.py, tests/test_toolchain_config_gate.py exist | structure | verified | `ls` succeeded |
| "tests/roots/ holds only test-basic"; conftest provides sample_doctree, temp_sphinx_app | structure | verified | `ls tests/roots` → test-basic; tests/conftest.py:22,46 |
| CI: ubuntu/windows × py312–314 + one macOS py3.14 lane with job-level continue-on-error, plus lint, type, cov jobs | integration | verified | .github/workflows/ci.yml:19,23-28,71,92,113 |
| drift.yml and release.yml exist | structure | verified | `ls .github/workflows` |

## Doc: examples/basic/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "sphinx-build -b typstpdf . _build/pdf" creates .typ and .pdf | command | verified | sidecar build → basic-example.typ, basic-example.pdf |
| "typst compile _build/typst/basic-example.typ" target name | config | verified | examples/basic/conf.py:30-33 "basic-example.typ" |
| "_typsphinx/deps.typ imports codly, codly-languages, mitex..." | structure | verified | sidecar output contains _typsphinx/; typst_deps.py DEFAULT_PACKAGES |

## Doc: examples/advanced/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "_typst/ ... typst_template points here" | structure | verified | `ls examples/advanced` → _typst/, conf.py |
| "Math is always rendered through the mitex package"; typst_use_mitex removed | feature | verified | typsphinx/removed_config.py:23 |

## Doc: examples/charged-ieee/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| approach1/approach2 each built via "sphinx-build -b typst -c . source build/typst" then "typst compile paper.typ" | command | verified | static: approach1/conf.py:15-16 target "paper"; both approach dirs contain conf.py + source/ (not executed: needs network for @preview/charged-ieee) |
| Approach 1 uses typst_template_package "@preview/charged-ieee" | config | verified | approach1/conf.py:21 |
| Approach 2 uses a local typst_template | config | verified | approach2/conf.py:28 |

## Doc: typsphinx/templates/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Bundle copied to `<outdir>/_template/typst/` | feature | verified | sidecar output contains _template/ |
| `<srcdir>/_typst/base.typ` shadows default | feature | verified | typsphinx/template_engine.py:41 TEMPLATE_SEARCH_SUBDIR = "_typst" |
| README is wheel-content canary in ci.yml | integration | verified | .github/workflows/ci.yml:179 target = 'typsphinx/templates/README.md' |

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
- CHANGELOG.md
- WORKFLOW.md
- tests/fixtures/state_guard_shapes_evidence/49-SHAPES-RED-EVIDENCE.md

Scope: `.agents/skills/**` are installed third-party agent skill bundles and AGENTS.md / WORKFLOW.md describe the installed GSD Path pipeline (dependency claims, out of product scope). CHANGELOG.md is historical release record; 49-SHAPES-RED-EVIDENCE.md is a dated test-fixture evidence capture.

## Alignment (alignment mode only)

- **INTENT success criteria**: n/a (alignment mode false)
- **Done tasks**: n/a
- **SYNTHESIS decisions**: n/a
- **STATE vs frontmatter**: n/a

## User rulings

| Queue # | Ruling | User's words | Planned |
|---------|--------|--------------|---------|
| 1 | accept-drift | "3: a" | n/a (accept-drift) |

## Remediation queue

| # | Doc | Claim | Verdict | Class | Suggested action |
|---|-----|-------|---------|-------|------------------|
| 1 | README.md | "Status: Stable (v1.0.0) - Production ready" | unverifiable | NEEDS-USER | Confirm the status label or soften to "Stable (v1.0.0)"; evidence README.md:163 |
