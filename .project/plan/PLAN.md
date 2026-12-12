# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && LC_ALL=C uv run pytest tests/ && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && uv run python scripts/extract_changelog_section.py 1.0.0 && rm -rf docs/_build && cd docs && LC_ALL=C uv run sphinx-build -b typstpdf -E source _build/pdf`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — 1.0.0 release preparation

Goal: `compile_typst_to_pdf` is removed and the `typst_package` warning names v2.0.0 (T001); the version is 1.0.0, CHANGELOG is folded into a 1.0.0 section, the policy, migration guide and API scope are documented, the approach2 comment is fixed and the release gates are retargeted (T002).
Review depth: full

## Surface contract

### CHANGELOG.md (the 1.0.0 section as rendered on GitHub) — T002

Criteria: SC2
Entry: open `CHANGELOG.md` at `## [Unreleased]` and `## [1.0.0] - <date>`, and the link block at the end
States: success — Unreleased holds only `### Planned for Future Releases`; 1.0.0 opens with a lead paragraph naming the rename and the three removals and pointing to the migration guide, then the moved entries plus the `compile_typst_to_pdf` removal; links `[Unreleased]` compare v1.0.0...HEAD and `[1.0.0]` tag above `[0.10.0]`; error — a missing or reworded moved entry, a changed older section, or wrong links
Walkthrough:
1. Read `## [Unreleased]` and `## [1.0.0]`, comparing the moved entries with `git show b9310932:CHANGELOG.md`.
2. Run `git diff b9310932 -- CHANGELOG.md` and confirm older sections are unchanged.
3. Read the link block; run `uv run python scripts/extract_changelog_section.py 1.0.0`.

### docs/source/changelog.rst (as built by the docs build) — T002

Criteria: SC3
Entry: `rm -rf docs/_build && cd docs && LC_ALL=C uv run sphinx-build -b html source _build/html`, then open `_build/html/changelog.html`, `_build/html/api/index.html` and `_build/html/user_guide/templates.html`
States: success — the policy section states SemVer from 1.0.0, the pre-1.0 exception and the 2.0.0 removals; a "Migrating from 0.10.x to 1.0.0" guide covers the rename, three removals and #194 fixes; the API page states the stable scope and that Python modules are internal; templates page names 2.0.0 for the function-name-only form; error — any of these missing or contradicting the code
Walkthrough:
1. Build the HTML docs and read the policy and migration sections of changelog.html.
2. Read the scope note on api/index.html and the deprecation note on templates.html.

### the sphinx-build warning output for a conf.py still setting typst_package — T001

Criteria: SC4
Entry: `LC_ALL=C uv run python -m sphinx -b typst -E <fixture with only typst_package> <fresh outdir>` and its stderr
States: success — exit 0 and exactly one warning naming `typst_package` and `typst_template_package` and stating removal in v2.0.0; both-set still one warning; error — no version, a second warning, or non-zero exit
Walkthrough:
1. Build the old-name-only fixture of `tests/fixtures/config_naming_cleanup_gate/` and read the warning.
2. Build the both-set fixture and count its warnings.

## Intent coverage

| Criterion | Task | Acceptance |
|-----------|------|------------|
| SC1 | T002 | AC1 |
| SC2 | T002 | AC2 |
| SC3 | T002 | AC3 |
| SC4 | T001 | AC1 |
| SC5 | T001 | AC2 |
| SC6 | T002 | AC4 |
| SC7 | T002 | AC5 |

## Dependency notes

- T001 and T002 are independent (disjoint files) and run in parallel worktrees.
- After both land, the orchestrator pushes the build HEAD to `ci/M013-probe`, dispatches `gh workflow run ci.yml --ref ci/M013-probe`, expects all jobs green, and deletes the probe branch (INTENT.md Constraints).
