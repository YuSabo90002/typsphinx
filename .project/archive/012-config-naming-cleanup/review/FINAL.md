# Final Review — reused full wave

Reviewed HEAD: 894f537fd3c33c83217d8e96750293b1d4e666f6
Overall verdict: pass
Source review: .project/review/wave-1.cycle1.md
Source commit: e45af4f65a6574a4d1e0cfcb71669ee015a64ed5

## Success criteria

### SC1 — New name: a project setting `typst_template_package` (with `typst_template_function`, no `typst_template`) builds with `sphinx-build -b typst` and its wrapper `.typ` imports the template function from that package and applies it, byte-identical to the wrapper the same project produced with `typst_package` before this milestone; `typst_template_package` is the name registered and read by the template route, including inside the `"typst"` registry entry synthesis.

- **Verdict**: met
- **Check**: Walkthrough step 1: `LC_ALL=C uv run python -m sphinx -b typst -E <new-name src> <out>` at HEAD and the same project with `typst_package` at base 957fcbab; `cmp` the two `manual.typ`.
- **Observed**: both exit 0; wrappers byte-identical; import + `#show: ieee.with(` present; no rename warning on the new-name build.
- **Reference**: .project/review/wave-1.cycle1.md — SC1; evidence: Pre-milestone build (base 957fcbab package tree extracted with `git archive`, loaded first on `sys.path`, `typsphinx.__file__` confirmed from the base copy) with `typst_package` produced a `manual.typ` that is `cmp`-identical to the HEAD build with `typst_template_package`; wrapper imports `#import "@preview/charged-ieee:0.1.4": ieee` and applies `#show: ieee.with(`. Registration `__init__.py`; synthesis `template_registry.py:487`. E1 cited.
- **Finding**: none
- **Fix direction**: none
- **Surface**: conf.py configuration values with the sphinx-build warning output (`sphinx-build -b typst` / `-b typstpdf` on a project setting them)

### SC2 — Old name still works with a warning: a project setting only `typst_package` builds with output byte-identical to SC1 and prints exactly one warning that names both `typst_package` and `typst_template_package`; a project setting both builds using `typst_template_package` and prints exactly one warning naming both; a project setting neither prints no such warning.

- **Verdict**: met
- **Check**: Walkthrough steps 1–2: build old-only, both-set (`typst_package = "@preview/charged-ieee:0.0.1"`, `typst_template_package = "@preview/charged-ieee:0.1.4"`) and neither fixtures under `LC_ALL=C`; diff wrappers; count ANSI-stripped WARNING lines naming both names.
- **Observed**: old-only: `WARNING: 'typst_package' was renamed to 'typst_template_package' in v1.0.0. ...` (1); both-set: `WARNING: Both 'typst_package' and 'typst_template_package' are set; 'typst_template_package' is used ...` (1), import line uses `0.1.4`; neither: no warnings; all exit 0.
- **Reference**: .project/review/wave-1.cycle1.md — SC2; evidence: HEAD old-only `manual.typ`/`index.typ` `cmp`-identical to new-only; WARNING lines naming both names: old-only 1, both-set 1, neither 0. E2 and N1 cited (old project keeps its template).
- **Finding**: none
- **Fix direction**: none
- **Surface**: conf.py configuration values with the sphinx-build warning output (`sphinx-build -b typst` / `-b typstpdf` on a project setting them)

### SC3 — `typst_use_mitex` removed: it is no longer registered; a project setting it (to `True` or `False`) builds and prints exactly one warning naming `typst_use_mitex` as removed; inline and block math render through mitex (`mi(...)` / `mitex(...)`) regardless of that setting, math nodes with the `typst-native` class still render as native Typst math, and `_convert_latex_to_typst` no longer exists in `typsphinx/`.

- **Verdict**: met
- **Check**: Walkthrough step 3: build the fixture with `typst_use_mitex = False` and `= True`; inspect stderr and `index.typ`; `grep -rn _convert_latex_to_typst typsphinx/`.
- **Observed**: exit 0 both; one `WARNING: 'typst_use_mitex' was removed in v1.0.0 and is now ignored. ...` each; mitex/native math as listed; grep rc=1.
- **Reference**: .project/review/wave-1.cycle1.md — SC3; evidence: Registration removed; `True` and `False` builds each print exactly one removed-value warning; `index.typ` math `mi(`E = m c^2`)`, `mitex(`\frac{a}{b} = c`)`, native `$a + b$`, `$ x = y $`; output identical to the no-setting build; converter grep empty. E3 and N2 cited (removed value warns by name, not silently ignored).
- **Finding**: none
- **Fix direction**: none
- **Surface**: conf.py configuration values with the sphinx-build warning output (`sphinx-build -b typst` / `-b typstpdf` on a project setting them)

### SC4 — `typst_package_imports` removed: it is no longer registered; a project setting it builds and prints exactly one warning naming `typst_package_imports` as removed; the package import line is always generated from the package and the template function name (`#import "<package>": <function>`, or the whole module when no function is named), whatever the removed value held.

- **Verdict**: met
- **Check**: Walkthrough step 4: build the fixture with `typst_template_package`, `typst_template_function = "ieee"`, `typst_package_imports = ['conference']`; inspect stderr and `manual.typ` line 1.
- **Observed**: exit 0; one `WARNING: 'typst_package_imports' was removed in v1.0.0 and is now ignored. ...`; import line names `ieee` only.
- **Reference**: .project/review/wave-1.cycle1.md — SC4; evidence: Registration removed; build with `typst_package_imports = ['conference']` prints one removed-value warning and wrapper import `#import "@preview/charged-ieee:0.1.4": ieee` with no `conference`; with/without-function and whole-module cases are gate tests in the recorded passing suite (`1963 passed`). E4 cited.
- **Finding**: none
- **Fix direction**: none
- **Surface**: conf.py configuration values with the sphinx-build warning output (`sphinx-build -b typst` / `-b typstpdf` on a project setting them)

### SC5 — Documentation surfaces: in `docs/source/` (built HTML of `user_guide/configuration.rst`), `examples/`, `README.md` and `CLAUDE.md`, the template package setting is documented only as `typst_template_package`, and neither `typst_use_mitex` nor `typst_package_imports` is presented as a usable setting (search space: `grep -rnE 'typst_package\b|typst_use_mitex|typst_package_imports'` over those paths; check: every remaining hit is a migration or removal note; absent result: no hit that shows the old names as current configuration). `CHANGELOG.md` `[Unreleased]` has entries for the rename (with the old-name warning) and both removals, each with a migration instruction. `examples/advanced/README.md` describes admonitions as the code-mode `info(...)`/`warning(...)`/`tip(...)` calls the build emits, and `examples/basic/README.md` names all five deps.typ packages (codly, codly-languages, mitex, gentle-clues, diagraph) or points to deps.typ.

- **Verdict**: met
- **Check**: Walkthrough steps 1–4: `rm -rf docs/_build && cd docs && LC_ALL=C uv run sphinx-build -b html source _build/html`, read Template Package / Math Rendering / removed-values sections of `_build/html/user_guide/configuration.html`; run the SC5 grep; read both example READMEs; read CHANGELOG `[Unreleased]` and `git diff db1109fe -- CHANGELOG.md`.
- **Observed**: HTML build exit 0, 0 WARNING lines; sections as described; no old name presented as current configuration; CHANGELOG additions only.
- **Reference**: .project/review/wave-1.cycle1.md — SC5; evidence: Built `user_guide/configuration.html`: Template Package section shows `typst_template_package = "@preview/charged-ieee:0.1.4"` with a note "Before v1.0.0 this setting was named typst_package ... still works ... prints a warning naming both names" and "The typst_package_imports setting was removed in v1.0.0"; Math Rendering → mitex Support says "Math is always rendered ... through the mitex package ... No configuration is needed" plus a removal note for `typst_use_mitex`; removed-values table lists both with v1.0.0. Source grep: all 10 hits are migration/removal notes or the historical 0.9.0 migration guide (E5). CHANGELOG `[Unreleased]` `### Changed` (rename, old-name warning, "Migration: rename ...") and `### Removed` (`typst_use_mitex` "Migration: delete the setting; ... `typst-native` class"; `typst_package_imports` "Migration: delete the setting"); `git diff db1109fe` shows only added lines inside `[Unreleased]`. `examples/advanced/README.md:194-207` now says `info({...}, title: "Note")`, `warning({...}, title: "Warning")`, `tip({...}, title: "Tip")`, `warning({...}, title: "Important")`, `tip({...}, title: "See also")` — a sidecar `-b typst` build of those five admonitions emitted exactly these calls; `examples/basic/README.md:118-120` names codly, codly-languages, mitex, gentle-clues and diagraph via `_typsphinx/deps.typ`.
- **Finding**: none
- **Fix direction**: none
- **Surface**: docs/source/user_guide/configuration.rst (as built by the docs build)

### SC6 — No regression: on the final HEAD, `LC_ALL=C uv run pytest tests/` reports 0 failed, `black --check .`, `ruff check .` and `mypy typsphinx/` are clean, and a clean docs PDF build (`rm -rf docs/_build` first, `sphinx-build -b typstpdf -E source _build/pdf` in docs/) succeeds; `typst_elements` and every other configuration value keep their current names and behaviour.

- **Verdict**: met
- **Check**: Walkthrough step 5: recorded orchestrator Verify output (full suite, black/ruff/mypy, clean docs typstpdf build) plus the `__init__.py` registration diff.
- **Observed**: all recorded checks pass; `typst_elements` and other registrations unchanged.
- **Reference**: .project/review/wave-1.cycle1.md — SC6; evidence: Recorded orchestrator isolated Verify for T001 (product tree = reviewed HEAD's product tree): `1963 passed, 1 skipped` under LC_ALL=C, black "418 files would be left unchanged", ruff "All checks passed!", mypy "Success: no issues found in 10 source files", clean typstpdf docs build "build succeeded"; ledger result `pass`. `__init__.py` diff touches only the three named values; `typst_elements` line unchanged. E6/N6 dismissed in INTENT.
- **Finding**: none
- **Fix direction**: none
- **Surface**: conf.py configuration values with the sphinx-build warning output (`sphinx-build -b typst` / `-b typstpdf` on a project setting them)
