# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && ls tests/test_*.py | LC_ALL=C xargs -P 4 -n 25 uv run pytest -q -p no:cacheprovider`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — the repository is ready for the tag v1.0.1

Goal: the version, the release notes and the gates of 1.0.1 are in place, and the package builds and works.
Review depth: full

| Task | Title | Deps | Files |
|------|-------|------|-------|
| T001 | Prepare the 1.0.1 version, changelog section and release gates | — | pyproject.toml, uv.lock, README.md, CHANGELOG.md, tests/test_release_1_0_0_docs_gate.py, tests/test_release_1_0_1_docs_gate.py |

## Surface contract

### CHANGELOG.md section 1.0.1 (GitHub release notes and changelog page) — T001

Criteria: SC3, SC5
Entry: `uv run python scripts/extract_changelog_section.py 1.0.1`, and the changelog page of the documentation built with `sphinx-build -b html docs/source <out>` and as PDF with `-b typstpdf`
States: empty — a version without a section stops the script with an error that names the version; loading — not applicable, static text; error — a warning of the documentation build about the changelog page; success — lead, groups, entries and the documentation line, readable in all three forms
Walkthrough:
1. Run the script and read the notes from the top as a user of 1.0.0 would: the lead says whether to update and what can change.
2. Look for a topic, for example tables, and find its fixes under one heading.
3. Open the changelog page in HTML and the same section in the PDF; headings, code and links are shown correctly.

## Wave 2 — fix wave 1 cycle 1 review findings

Goal: Repair the blocking findings of the wave 1 cycle 1 review without changing source task contracts.
Review depth: full

| Task | Title | Deps | Files |
|------|-------|------|-------|
| T002 | Fix wave 1 cycle 1 review findings in T001 | T001 | CHANGELOG.md, README.md, pyproject.toml, tests/test_release_1_0_0_docs_gate.py, tests/test_release_1_0_1_docs_gate.py, uv.lock |

## Intent coverage

| Criterion | Task | Acceptance |
|-----------|------|------------|
| SC1 | T001 | AC1 |
| SC2 | T001 | AC2 |
| SC3 | T001 | AC3 |
| SC4 | T001 | AC4 |
| SC5 | T001 | AC5 |
| SC6 | T001 | AC6 |
| SC7 | T001 | AC7 |

## Held-out checks

| Edge | Task | Test |
|------|------|------|
| E1 | T001 | tests/test_release_1_0_1_docs_gate.py |
| E2 | T001 | tests/test_release_1_0_1_docs_gate.py |

## Dependency notes

One task: the gates compare the version, the lock, the README and the changelog with each other.
