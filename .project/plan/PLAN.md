# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs && LC_ALL=C uv run pytest tests/ && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && rm -rf docs/_build && cd docs && LC_ALL=C uv run sphinx-build -b typstpdf -E source _build/pdf`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — configuration naming cleanup

Goal: `typst_package` becomes `typst_template_package` with an old-name fallback warning, `typst_use_mitex` and `typst_package_imports` are removed with by-name warnings, and docs, examples, README, CLAUDE.md and CHANGELOG describe the new surface; the two stale example READMEs are fixed (T001).
Review depth: full

## Surface contract

### conf.py configuration values with the sphinx-build warning output (`sphinx-build -b typst` / `-b typstpdf` on a project setting them) — T001

Criteria: SC1, SC2, SC3, SC4, SC6
Entry: `LC_ALL=C uv run python -m sphinx -b typst -E <fixture srcdir> <fresh outdir>` on the new gate fixtures (new name, old name, both, neither, `typst_use_mitex = False`, `typst_use_mitex = True`, `typst_package_imports` set), then the emitted wrapper/content `.typ` and stderr
States: success — exit 0, wrapper `.typ` identical across new-name and old-name fixtures with `#import "<package>": <function>`, exactly one warning naming both `typst_package` and `typst_template_package` for old-only and both-set, none for new-only and neither, exactly one removed-value warning naming `typst_use_mitex` / `typst_package_imports`, math emitted as `mi(` / `mitex(` regardless of the removed value and `typst-native` math as `$...$`; error — differing wrapper output, wrong warning count or text, native conversion output, or non-zero exit
Walkthrough:
1. Build the new-name fixture and the old-name fixture; diff their wrapper `.typ`; count warnings naming both names (0 and 1).
2. Build the both-set fixture; confirm the new name wins in the import line and exactly one warning.
3. Build the `typst_use_mitex = False` fixture; confirm one removed-value warning and `mi(` / `mitex(` math; confirm a `typst-native` math node renders as `$...$`.
4. Build the `typst_package_imports` fixture; confirm one removed-value warning and the import line naming the template function.
5. Check SC6: full suite, black/ruff/mypy and the clean docs PDF build pass; `typst_elements` unchanged.

### docs/source/user_guide/configuration.rst (as built by the docs build) — T001

Criteria: SC5
Entry: `rm -rf docs/_build && cd docs && LC_ALL=C uv run sphinx-build -b html source _build/html`, then open `_build/html/user_guide/configuration.html`
States: success — the template package setting is documented as `typst_template_package` with a note that `typst_package` still works with a warning, the math section states math always uses mitex (no `typst_use_mitex` option), no `typst_package_imports` option is shown, and CHANGELOG `[Unreleased]` carries the three migration entries; error — an old name shown as a current setting, or a missing or altered CHANGELOG entry
Walkthrough:
1. Build the HTML docs and read the Template Configuration and Math Rendering sections of configuration.html.
2. Run `grep -rnE 'typst_package\b|typst_use_mitex|typst_package_imports' docs/source examples README.md CLAUDE.md` and confirm each hit is a migration or removal note.
3. Read `examples/advanced/README.md` admonition lines and `examples/basic/README.md` troubleshooting line for the fix-doc corrections.
4. Open `CHANGELOG.md` at `## [Unreleased]`: find the rename and both removals with migration instructions; `git diff db1109fe -- CHANGELOG.md` shows only added lines inside `[Unreleased]`.

## Intent coverage

| Criterion | Task | Acceptance |
|-----------|------|------------|
| SC1 | T001 | AC1 |
| SC2 | T001 | AC2 |
| SC3 | T001 | AC3 |
| SC4 | T001 | AC4 |
| SC5 | T001 | AC5 |
| SC6 | T001 | AC6 |

## Dependency notes

- Single task: code, tests, fixtures and prose move together because docs and examples are built by the test suite.
- After T001 lands, the orchestrator pushes the build HEAD to `ci/M012-probe`, dispatches `gh workflow run ci.yml --ref ci/M012-probe`, expects all jobs green, and deletes the probe branch (INTENT.md Constraints).
