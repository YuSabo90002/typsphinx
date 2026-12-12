# Intent — typsphinx

Lane: quick   <!-- two deliverable-sized tasks in one wave (code+tests, then docs/examples/CHANGELOG on disjoint files); every naming and compatibility choice ruled by the owner, no RESEARCH or NEEDS-USER items, no cross-wave risk -->

Review panel: off

Finding skeptics: off

Surfaces: conf.py configuration values with the sphinx-build warning output (`sphinx-build -b typst` / `-b typstpdf` on a project setting them), docs/source/user_guide/configuration.rst (as built by the docs build)

## Summary

Before the 1.0.0 release (next milestone, M013), fix the three configuration values the owner judged broken. `typst_package` is renamed to `typst_template_package`, because it selects a Typst Universe template package and the old name reads like a generic package import; the old name keeps working in 1.0.0 with a warning that names the new one. `typst_use_mitex` is removed, because mitex is the only practical way to render math (the `False` route is a regex-level LaTeX-to-Typst converter that handles only a few commands); math always goes through mitex, and the per-node `typst-native` class stays. `typst_package_imports` is removed, because the template function import is already generated automatically and the list can only break it. Both removed values join `removed_config.py` and warn by name. Documentation, examples and CHANGELOG `[Unreleased]` are updated with migration notes, and the two stale example READMEs from the docs audit are fixed. No release or version bump in this milestone.

## Problem

- `typst_package` is used only as the template-source route: `template_engine.py:185-208` picks it only when no `typst_template` path is set, and `generate_package_import()` (`template_engine.py:580-604`) imports the template function from it; dependency packages are a separate mechanism (`deps.typ`, `typst_dependencies`). Owner: "typst_packageはtypst-universeからテンプレートタイプのプロジェクトをひっぱってテンプレートにする用であり、名称的に、Universeからパッケージを導入するような名前になっており、テンプレート用であることがわかりにくい".
- `typst_use_mitex = False` routes math through `_convert_latex_to_typst` (`translator.py:6400-6512`): string replacement of Greek letters and regex rewrites of `\frac`/`\sum`/`\int`/`\prod`/`\sqrt`/`\infty`; nested braces and most commands are not handled, and `configuration.rst:455` wrongly says math "is passed directly as Typst math syntax". Owner: "typst_use_mitexはそもそもmitexを使う以外数式を扱う方法が無いのだから選択肢を出すべきじゃないんじゃないか".
- `typst_package_imports` replaces the auto-generated `#import "<pkg>": <function>` with a user list; omitting the function name breaks the compile, other imported names have no use, and it is a single global value applied to every registry entry (`writer.py:398`). Owner: "typst_package_importsって使うのか?".
- Docs audit (DOCS-AUDIT.md queue rows 1-2): `examples/advanced/README.md:195-207` says admonitions render as `#info[]`/`#warning[]`/`#tip[]` but the build emits code-mode `info({...})` calls; `examples/basic/README.md:119` lists only codly and mitex of the five deps.typ packages.

## Users

typsphinx users writing `conf.py` (current users migrating to 1.0.0, new users reading the configuration reference); maintainers preparing the 1.0.0 API freeze.

## Success criteria

1. New name: a project setting `typst_template_package` (with `typst_template_function`, no `typst_template`) builds with `sphinx-build -b typst` and its wrapper `.typ` imports the template function from that package and applies it, byte-identical to the wrapper the same project produced with `typst_package` before this milestone; `typst_template_package` is the name registered and read by the template route, including inside the `"typst"` registry entry synthesis.
2. Old name still works with a warning: a project setting only `typst_package` builds with output byte-identical to SC1 and prints exactly one warning that names both `typst_package` and `typst_template_package`; a project setting both builds using `typst_template_package` and prints exactly one warning naming both; a project setting neither prints no such warning.
3. `typst_use_mitex` removed: it is no longer registered; a project setting it (to `True` or `False`) builds and prints exactly one warning naming `typst_use_mitex` as removed; inline and block math render through mitex (`mi(...)` / `mitex(...)`) regardless of that setting, math nodes with the `typst-native` class still render as native Typst math, and `_convert_latex_to_typst` no longer exists in `typsphinx/`.
4. `typst_package_imports` removed: it is no longer registered; a project setting it builds and prints exactly one warning naming `typst_package_imports` as removed; the package import line is always generated from the package and the template function name (`#import "<package>": <function>`, or the whole module when no function is named), whatever the removed value held.
5. Documentation surfaces: in `docs/source/` (built HTML of `user_guide/configuration.rst`), `examples/`, `README.md` and `CLAUDE.md`, the template package setting is documented only as `typst_template_package`, and neither `typst_use_mitex` nor `typst_package_imports` is presented as a usable setting (search space: `grep -rnE 'typst_package\b|typst_use_mitex|typst_package_imports'` over those paths; check: every remaining hit is a migration or removal note; absent result: no hit that shows the old names as current configuration). `CHANGELOG.md` `[Unreleased]` has entries for the rename (with the old-name warning) and both removals, each with a migration instruction. `examples/advanced/README.md` describes admonitions as the code-mode `info(...)`/`warning(...)`/`tip(...)` calls the build emits, and `examples/basic/README.md` names all five deps.typ packages (codly, codly-languages, mitex, gentle-clues, diagraph) or points to deps.typ.
6. No regression: on the final HEAD, `LC_ALL=C uv run pytest tests/` reports 0 failed, `black --check .`, `ruff check .` and `mypy typsphinx/` are clean, and a clean docs PDF build (`rm -rf docs/_build` first, `sphinx-build -b typstpdf -E source _build/pdf` in docs/) succeeds; `typst_elements` and every other configuration value keep their current names and behaviour.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC1 | adjacency | criterion SC1 | the new name behaves exactly like the old one, including the synthesized `"typst"` registry entry (owner ruling 1A) |
| E2 | SC2 | adjacency | criterion SC2 | old only, both set (new wins), neither set — warning counts 1, 1, 0 (owner ruling 2A) |
| E3 | SC3 | boundary | criterion SC3 | removed value set to `True` and to `False` both only warn; `typst-native` class path unchanged (owner ruling 2A) |
| E4 | SC4 | boundary | criterion SC4 | removed list set with and without the function name; import line unaffected |
| E5 | SC5 | empty | criterion SC5 | historical CHANGELOG entries and migration notes may keep the old names; nothing presents them as current |
| E6 | SC6 | none | dismissed | regression checks; no data shape |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | SC2 | silently change a current user build: an old `typst_package` project must not lose its template | criterion SC2 | owner ruling 2A: the renamed value keeps working in 1.0.0 with a warning |
| N2 | SC3 | silently ignore a removed value | criterion SC3 | owner ruling 2A: each removed value warns by name through removed_config.py |
| N3 | SC4 | none | dismissed | covered by N2 |
| N4 | SC1 | none | dismissed | rename only |
| N5 | SC5 | none | dismissed | documentation accuracy covered by the criterion itself |
| N6 | SC6 | none | dismissed | regression checks |

## Scope: in

- Rename `typst_package` → `typst_template_package` with an old-name fallback warning (owner rulings 1A, 2A).
- Remove `typst_use_mitex` and the `_convert_latex_to_typst` fallback; keep the `typst-native` class (owner ruling 2A).
- Remove `typst_package_imports` (owner ruling 2A).
- Tests, docs, examples, README, CLAUDE.md and CHANGELOG `[Unreleased]` for the above (owner ruling 4A).
- fix-doc for DOCS-AUDIT queue rows 1-2 (owner ruling 5A).

## Scope: out (vetoes)

- `typst_elements` changes — owner: "ああいやこいつは残すわ".
- The `package` key inside `typst_document_templates` keeps its name — owner ruling 3A.
- Other naming candidates offered (two template-selection routes, `typst_template_mapping`, `typst_dependencies`, `documentclass`) — owner: "いや、それはいいや".
- Version bump, 1.0.0 release, tag, PyPI publish, closing #194 — owner ruling 4A (next milestone).
- Documenting the `typst-native` class (not requested).

## Constraints

- Python 3.12+, builtin generics, black line length 88 (CLAUDE.md).
- Tests asserting warning text run under `LC_ALL=C`; warning-line assertions must be colour-safe (M011).
- Worktree executions provision with `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev` (plus `--extra docs` for docs builds) and run via `uv run` (CLAUDE.md).
- `@preview` version-sync and toolchain-pin hazards (CLAUDE.md): do not pin package versions outside `typst_deps.py`; do not touch the tox-uv pin.
- Windows proof: during build, after the tasks land, push the build HEAD to a throwaway branch (e.g. `ci/M012-probe`, never `gsd-path/M012`, which would block PR integration) and dispatch `gh workflow run ci.yml --ref ci/M012-probe`; all test jobs are expected green before ship; delete the probe branch afterwards. Observed outside final review, not a criterion (LESSONS 001).
- Integration is pull-request; PR checks and merge are not success criteria (LESSONS 001).

## Current state (brownfield only)

- **What exists**: typsphinx at db1109fe (M011 merged, v0.10.0 released, #194 fixes unreleased). Ten registered config values (`__init__.py`); `removed_config.py` warns by name for four removed values; `test_removed_config_deprecation_gate.py` covers it. Suite 1955 passed / 1 skipped; black/ruff/mypy clean.
- **Must not break**: every other config value, the `"typst"` registry synthesis byte-identity for untouched `conf.py`, the `typst-native` class, deps.typ contract.
- **Doc-vs-code rulings**: queue rows 1-2 → fix-doc (owner ruling 5A).
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- `typst_package` appears in about 60 files (many test fixtures); fixtures left on the old name would emit the new warning and could break warning-count assertions.
- Removing `typst_use_mitex` from fixtures that set it to `False` changes their math output; affected assertions must be updated, not weakened.

## Open questions

- none

## Corrections

<!-- Verbatim user corrections from playback and later phases. Append-only. -->
- C1 2026-12-12: "1" — owner approved together with the plan. Surfaces wording — `CHANGELOG.md` removed as a separate surface because SC5 covers both the docs and the CHANGELOG and the plan gate allows one surface per criterion; the CHANGELOG check stays in SC5 and is walked through under the configuration.rst surface. Meaning unchanged.
