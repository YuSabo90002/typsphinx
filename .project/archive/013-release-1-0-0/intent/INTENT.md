# Intent — typsphinx

Lane: quick   <!-- at most two deliverable-sized tasks in one wave (code: compile_typst_to_pdf removal + 2.0.0 warning text; release: version, CHANGELOG, docs, gates); every scope choice ruled by the owner, no RESEARCH or NEEDS-USER items, no cross-wave risk -->

Review panel: off

Finding skeptics: off

Surfaces: CHANGELOG.md (the 1.0.0 section as rendered on GitHub), docs/source/changelog.rst (as built by the docs build), the sphinx-build warning output for a conf.py still setting typst_package

## Summary

Prepare typsphinx 1.0.0, the first stable release and the first release since 0.10.0 (it ships the #194 fixes and the M012 configuration cleanup). The version becomes `1.0.0` in `pyproject.toml`, `uv.lock` and the README status line; CHANGELOG `[Unreleased]` is folded into a `## [1.0.0]` section with a lead paragraph naming the breaking changes, the link block is updated, and `Planned for Future Releases` stays under `[Unreleased]`. The documented deprecation policy is rewritten for SemVer from 1.0.0 (pre-1.0 removals named as the exception) and states that the `typst_package` fallback and the function-name-only package form are removed in 2.0.0; the `typst_package` warning names v2.0.0. The long-deprecated `pdf.compile_typst_to_pdf` is removed. A stable-API scope statement (configuration values, the `typst` / `typstpdf` builders, the `/_typsphinx/deps.typ` contract; Python modules internal) is added, a 0.10.x → 1.0.0 migration guide is written, and the stale charged-ieee approach2 comment is corrected. Tag, PyPI publish, GitHub Release and closing #194 happen after the PR merges and are not success criteria.

## Problem

- Latest release v0.10.0; `[Unreleased]` holds Changed / Removed (M012), Fixed (#194, two entries), Documentation, Planned for Future Releases (`CHANGELOG.md:8-48`). Version is literal only in `pyproject.toml:7`, `uv.lock:1609`, `README.md:163` (evidence-codebase.md).
- Source and docs already say "v1.0.0" (`removed_config.py`, `configuration.rst`, five test files), so the number is fixed. Owner on rc1: "rc1を出して意見募集できる程のユーザー数は居らんし、活躍するのは使用しているライブラリ側のバージョンが上がって実際pdf生成するときだからなあ……別にいきなり正式リリースでも……".
- `tests/test_release_0_10_0_docs_gate.py:88-130,229-233` hard-codes version 0.10.0, the current `[Unreleased]` subsections and the `compare/v0.10.0...HEAD` link, so it fails on any 1.0.0 fold; ten test files read CHANGELOG.md.
- `docs/source/changelog.rst:422-434` Deprecation Policy promises announce → keep one minor → remove next major, but M012 removed `typst_use_mitex` / `typst_package_imports` without prior deprecation, and the `typst_package` warning (`removed_config.py:153-156`) says "will be removed" with no version.
- `typsphinx/pdf.py:159-163` `compile_typst_to_pdf` is "deprecated ... scheduled for removal in v0.7", still published by `docs/source/api/index.rst` (`:members: :undoc-members:`), called only by `tests/test_pdf_generation.py:171-256`.
- `docs/source/api/index.rst` publishes every member of five modules; nothing defines the stable surface.
- No 0.10 → 1.0 migration guide (precedent: 0.8→0.9 and earlier guides in `changelog.rst`).
- `templates.rst:53-63` calls the function-name-only `typst_template_function` form with a package "deprecated" without a removal version.
- `examples/charged-ieee/approach2/conf.py:21-27` says setting `typst_template_package` too "would switch typsphinx to the package-only route"; the code warns and keeps `typst_template` (`builder.py:2442-2450`) (DOCS-AUDIT.md note).

## Users

typsphinx users upgrading from 0.10.x (need the breaking changes and migration steps up front) and new users choosing a stable version; the maintainer, who must be able to tag and publish from the merged tree.

## Success criteria

1. Version 1.0.0: `pyproject.toml` declares `version = "1.0.0"`, `uv.lock` records typsphinx 1.0.0 (`uv lock --check` passes), README's status line reads `Stable (v1.0.0)`, and `uv run python scripts/extract_changelog_section.py 1.0.0` exits 0 with the 1.0.0 section text.
2. CHANGELOG 1.0.0 section: `CHANGELOG.md` has `## [1.0.0] - <YYYY-MM-DD>` directly below `## [Unreleased]`, opening with a lead paragraph that names the breaking changes (the `typst_template_package` rename with fallback, removal of `typst_use_mitex`, `typst_package_imports` and `compile_typst_to_pdf`) and points to the migration guide; it contains every entry that was under `[Unreleased]` at b9310932 except `### Planned for Future Releases`, plus a `### Removed` entry for `compile_typst_to_pdf`; `[Unreleased]` keeps only `### Planned for Future Releases`; the link block has `[Unreleased]: .../compare/v1.0.0...HEAD` and `[1.0.0]: .../releases/tag/v1.0.0` above `[0.10.0]`; no line of an older release section changes.
3. Policy, migration and API scope pages: the built `changelog.html` (from `docs/source/changelog.rst`) shows a Deprecation Policy / Versioning section stating SemVer from 1.0.0 (deprecated features kept until the next major version), naming the 1.0.0 removals as the pre-1.0 exception, and stating that the `typst_package` fallback and the function-name-only package form are removed in 2.0.0; a "Migrating from 0.10.x to 1.0.0" guide covering the rename, the three removals and the #194 fixes; `docs/source/api/index.rst` (built `api/index.html`) states the stable API scope (configuration values, the `typst` / `typstpdf` builders, the `/_typsphinx/deps.typ` contract) and that Python modules are internal; `templates.rst` states the function-name-only form is removed in 2.0.0.
4. Warning names the removal version: a project setting only `typst_package` prints exactly one warning that names both `typst_package` and `typst_template_package` and states the old name is removed in v2.0.0; the both-set warning is unchanged in count (one).
5. `compile_typst_to_pdf` removed: `grep -rn compile_typst_to_pdf typsphinx/ docs/source/` hits nothing except migration or changelog text, and `from typsphinx.pdf import compile_typst_to_pdf` raises ImportError; the remaining `pdf.py` API (`check_typst_available`, `get_typst_version`, the compile path used by `typstpdf`) is unchanged.
6. Example comment: `examples/charged-ieee/approach2/conf.py`'s comment describes what the code does when both `typst_template` and `typst_template_package` are set (a warning, and `typst_template` is used).
7. No regression and gates retargeted: on the final HEAD, `LC_ALL=C uv run pytest tests/` reports 0 failed, including a 1.0.0 release docs gate that checks SC1/SC2, while `tests/test_release_0_10_0_docs_gate.py` no longer pins the current `[Unreleased]` shape or the 0.10.0 version as current (its checks of the historical 0.10.0 section stay); `black --check .`, `ruff check .`, `mypy typsphinx/` are clean and a clean docs PDF build (`rm -rf docs/_build`, `sphinx-build -b typstpdf -E source _build/pdf` in docs/) succeeds.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC1 | adjacency | criterion SC1 | the three literal version sites and the lockfile move together; installed metadata follows |
| E2 | SC2 | ordering | criterion SC2 | 1.0.0 section and link sit between Unreleased and 0.10.0; Planned list stays under Unreleased (owner ruling 6A) |
| E3 | SC3 | empty | criterion SC3 | migration guide present even though CHANGELOG already carries migration lines (owner ruling 5A) |
| E4 | SC4 | boundary | criterion SC4 | only the old-only warning text changes; counts stay old-only 1, both 1, new-only 0, neither 0 |
| E5 | SC5 | empty | criterion SC5 | removal leaves no dangling reference in code or API docs |
| E6 | SC6 | none | dismissed | one comment |
| E7 | SC7 | ordering | criterion SC7 | historical 0.10.0 gate keeps checking its own section, not the moving Unreleased |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | SC2 | rewrite or drop an existing CHANGELOG entry while folding | criterion SC2 | entries move verbatim into 1.0.0; older sections untouched |
| N2 | SC7 | delete a release gate check to make the fold pass | criterion SC7 | the 0.10.0 gate is retargeted to its historical section, not deleted |
| N3 | SC1 | none | dismissed | version bump only |
| N4 | SC3 | none | dismissed | documentation accuracy covered by the criterion |
| N5 | SC4 | none | dismissed | warning text change only |
| N6 | SC5 | none | dismissed | owner ruling 3A authorises the removal |
| N7 | SC6 | none | dismissed | comment only |

## Scope: in

- Version 1.0.0 (owner ruling 1A, rc1 declined).
- Deprecation policy rewrite with 2.0.0 removals for the `typst_package` fallback and the function-name-only form; warning text names v2.0.0 (rulings 2A, 8A).
- Remove `compile_typst_to_pdf` and its tests (ruling 3A).
- Stable API scope statement; API reference kept with an internal-modules note (ruling 4A).
- 0.10.x → 1.0.0 migration guide (ruling 5A).
- `Planned for Future Releases` stays under `[Unreleased]` (ruling 6A).
- 1.0.0 lead paragraph naming breaking changes (ruling 7A).
- Fix the charged-ieee approach2 comment (ruling 9A).
- Release docs gates: new 1.0.0 gate; 0.10.0 gate retargeted.

## Scope: out (vetoes)

- A `1.0.0rc1` pre-release — owner ruling 1 (see Problem).
- Narrowing the API reference — ruling 4A keeps it with a note.
- Removing the `Planned for Future Releases` list, the `Pre-commit hooks` item or the `pre-commit` dev dependency — ruling 6A.
- Removing the function-name-only package form now — ruling 8A (2.0.0).
- README `Typst 0.15+` wording, dependency upper bounds, `@pytest.fixture` / `@staticmethod` warnings — not requested.
- Tag push, PyPI publish, GitHub Release, closing #194 — post-merge maintainer steps.

## Constraints

- Python 3.12+, builtin generics, black line length 88 (CLAUDE.md).
- Tests asserting warning text run under `LC_ALL=C`, colour-safe (M011).
- Worktree executions provision with `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev` (plus `--extra docs` for docs builds) and run via `uv run`; after the version bump run `uv lock` so `uv sync --locked` (CI) passes.
- `@preview` version-sync and toolchain-pin hazards (CLAUDE.md) untouched.
- Release date in the 1.0.0 heading is the date the release task lands; if publication slips to a later day the maintainer may correct it in the release PR before merge.
- Windows proof: push the build HEAD to a throwaway branch (`ci/M013-probe`, never `gsd-path/M013`), dispatch `gh workflow run ci.yml --ref ci/M013-probe`, expect all jobs green before ship, delete the probe branch (LESSONS 001; M011 integrate block).
- Integration is pull-request. After merge, the maintainer tags `v1.0.0` on the merge commit (not on an older commit), approves the `pypi` environment in `release.yml`, and closes #194; none of these are success criteria (LESSONS 001).

## Current state (brownfield only)

- **What exists**: typsphinx at b9310932 (M012 merged), v0.10.0 latest release, classifier already `5 - Production/Stable`; suite 1963 passed / 1 skipped; black/ruff/mypy clean; docs audit 95 verified, empty queue.
- **Must not break**: every older CHANGELOG section, `release.yml` expectations (tag ↔ pyproject, extractor section), the `typstpdf` compile path in `pdf.py`, the M012 fallback semantics.
- **Doc-vs-code rulings**: none open (prior rows 1-2 done in M012 T001); the approach2 comment is ruling 9A.
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- Ten test files read CHANGELOG.md; a fold can break gates that pin section names or counts — the release task must enumerate and own them (LESSONS 004).
- Tag placed on a pre-bump commit fails `release.yml` validation (memory: tag the merge commit).

## Open questions

- none

## Corrections

<!-- Verbatim user corrections from playback and later phases. Append-only. -->
