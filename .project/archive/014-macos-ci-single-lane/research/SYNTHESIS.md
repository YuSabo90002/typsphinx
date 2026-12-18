# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Scope — macOS test lanes reduced to one `Test Python 3.14 on macos-latest` job kept inside the existing `test` matrix (removed combinations via the matrix), job-level `continue-on-error: true` for macOS only, runner label `macos-latest`, no CHANGELOG entry, no branch-protection change, one new local gate test pinning the matrix (INTENT.md Scope in/out; Corrections C1–C3).
- Matrix location — the CI test matrix is defined only in `.github/workflows/ci.yml:11-56` (`os` × `python-version`, `include` maps python-version → `tox-env`, `fail-fast: false`, no `continue-on-error`); 15 jobs per run today (evidence-codebase.md Finding "The CI matrix shape is encoded in exactly one executable place").
- No existing test parses the matrix; only `tests/test_readme_structure_gate.py:74` reads `ci.yml` (README badge) (evidence-codebase.md Finding "No test, gate, or script parses the CI matrix").
- Required checks on `main` — `Test Python 3.12 on ubuntu-latest`, `Test Python 3.13 on ubuntu-latest`, `Lint and Format Check`, `Type Check`, `Code Coverage`, `Build Package`; none macOS (evidence-codebase.md Finding "Branch protection requires only ubuntu test lanes").
- Prose sites in the SC4 search space — `CLAUDE.md:88` and the FORCE_COLOR comment at `.github/workflows/ci.yml:41-44` (evidence-codebase.md Finding "Prose that describes the current matrix shape"; INTENT.md E4).
- YAML parsing — PyYAML 6.0.3 is present in the `dev` environment transitively (pybtex via sphinxcontrib-bibtex, plus myst-parser/pre-commit) per `uv.lock`; no dependency change is in scope (plan measurement).

## For the planner

Walking skeleton: one task edits `ci.yml` and `CLAUDE.md` and adds `tests/test_ci_matrix_gate.py`; the gate test passes locally, the full suite and lint stay green, then a `workflow_dispatch` probe run proves SC6 on the GitHub Actions run page.
