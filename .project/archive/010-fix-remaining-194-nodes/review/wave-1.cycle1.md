# Review — wave 1, cycle 1

Reviewed HEAD: 41eb4ea40331d4a6d8349861a8795212db10480e
Review scope: final

Wave verdict: pass
Cycle: 1
Depth: full
Tasks reviewed: 2

Inspection mode: reconstructed product. The supplied verify sidecar is at reviewed HEAD 41eb4ea4; `git diff --stat 1d204686 41eb4ea4` and `git diff --stat a2c0357e 41eb4ea4 -- <T002 files>` show both tasks' file blobs at HEAD equal their landing commits (only `.project/build/verify-ledger.jsonl` differs). Task Verify evidence is the orchestrator's isolated run at base e89e62d3 + the task patch (task Logs; `.git/gsd-path/dispatch/gsd-path-M010/T001/manual-2026-12-12T102038+0000/verify.json`; `.project/build/verify-ledger.jsonl` for T002).

## T001 — Render hlist, sidebar, centered, acks and PEP 695 type parameters, and make the unknown-node warning suppressible: pass

- ✅ Landing 1d204686f2905dbb7913bc496849292132b12dc4, recorded base e89e62d3f85ac15fde2c1d792f9e5e52495a9eba (commit parent is a2c0357e after serial landing; T001 and T002 file sets are disjoint so base + `1d204686^..1d204686` patch is the reviewed product). Changed paths: `typsphinx/translator.py`, `tests/test_remaining_nodes_render_gate.py`, `tests/fixtures/remaining_nodes_render_gate/**`, and the task file (frontmatter status/agent/base + appended Log only) — all within `files`.
- ✅ T001/AC1 — isolated Verify: `tests/test_remaining_nodes_render_gate.py` 25 passed (TestHlist); reviewer walk of hlist fixture: exit 0, 0 warnings, 3/2/2 grid in hlistcol order, 2-of-3 grid, markup kept, nested-in-list compiles, all items in PDF text (see SC1).
- ✅ T001/AC2 — isolated Verify gate pass (TestSidebar); reviewer walk: 3 stroked `block(` sidebars, `block(strong(` title / `block(emph(` subtitle, no sidebar `heading(`, outline identical to sidebar_control, every body word in PDF text (see SC2).
- ✅ T001/AC3 — isolated Verify gate pass (TestCentered); reviewer walk: `align(center, strong({...}))`, markup kept, `"` `\` `#` literal in PDF text (see SC3).
- ✅ T001/AC4 — isolated Verify gate pass (TestAcks); reviewer walk: PDF lines `Alice, Bob, Carol.`, `Alice.`, `Dave Smith, Eve.` (see SC4).
- ✅ T001/AC5 — isolated Verify gate pass (TestPep695TypeParameters); reviewer walk: PDF text shows all seven signatures incl. bound-only/default-only (see SC5).
- ✅ T001/AC6 — isolated Verify gate pass (TestUnknownNodeWarningSuppressible); reviewer walk: located typed warnings, file-only for lineless node, both suppress values give `-W` exit 0, unsuppressed `-W` exit 1 (see SC6).
- ✅ T001/AC7 — isolated Verify exit 0: full suite `1953 passed, 1 skipped`, black `416 files would be left unchanged`, ruff `All checks passed!`, mypy `Success: no issues found in 10 source files`, clean docs typstpdf `build succeeded.`; T001 modifies no pre-existing test file (see SC7).
- ✅ T001/IF1 — Interface contract `None`; no cross-task shape exchanged.

Warnings (non-blocking):
- none

Contract violations (blocking):
- none

## T002 — Fix the advanced example README toctree note and extend the CHANGELOG Fixed entry: pass

- ✅ Landing a2c0357eaa0d094a1dbc4198a9d4a6b3da06506a, parent = recorded base e89e62d3f85ac15fde2c1d792f9e5e52495a9eba. Changed paths: `CHANGELOG.md`, `examples/advanced/README.md`, `tests/test_release_0_10_0_docs_gate.py`, `tests/test_release_0_9_8_docs_gate.py`, and the task file (frontmatter + appended Log only) — all within `files`.
- ✅ T002/AC1 — README entry rewritten to guarded code-mode `include(...)` (README.md:270-274), diff from c7d31fdd limited to the entry; `test_audit_m010_advanced_readme_toctree_entry_describes_guarded_include` PASSED in isolated Verify (ledger, exit 0, 57 passed); `! grep -F 'conversion to `#include()`'` step passed.
- ✅ T002/AC2 — CHANGELOG additions-only second `### Fixed` entry; `test_unreleased_fixed_records_m010_constructs` and `test_unreleased_holds_only_planned_for_future_releases` PASSED in isolated Verify; `grep -F 'typsphinx.unknown_node' CHANGELOG.md` matched.
- ✅ T002/IF1 — Interface contract `None`.

Warnings (non-blocking):
- `test_unreleased_fixed_records_issue_194` count assertion changed 1 → 2 (CHANGELOG entry count, not emitted .typ); authorized by the task Approach ("Keep the existing subsection-set assertion as is" — the subsection-set test is unchanged).

Contract violations (blocking):
- none

## Intent coverage

### SC1 — hlist (surface: typstpdf output): a fixture document with `.. hlist::` `:columns: 3` (7 items, uneven split) builds with `sphinx-build -b typstpdf` at exit status 0 and no `unknown node type` warning for `hlist` or `hlistcol`. The emitted .typ renders the hlist as a 3-column grid whose each cell is a bullet list holding exactly the items Sphinx put into that `hlistcol`, in order. The fixture also contains an hlist with fewer items than columns (2 items, `:columns: 3`), which still emits a 3-column grid and compiles; an hlist item containing `*emphasis*` and ``literal`` keeping that markup; and an hlist placed inside a bullet-list item, which compiles. The extracted PDF text (pypdf) contains every item.: pass
- ✅ Walked at reviewed HEAD: hlist fixture exit 0, 0 `unknown node type` / 0 WARNING lines; `index.typ:10` `grid(columns: (1fr,) * 3, column-gutter: 12pt, list(alpha, beta, gamma), list(delta, epsilon), list(zeta, eta))` = Sphinx's 3/2/2 `hlistcol` split in order (E3); 2-item case `index.typ:42` 3-column grid with trailing empty `list()` (E1); `emph({text("emphasis")})` + `raw("literal")` kept and hlist inside bullet-list item `index.typ:71` compiles (E2); pypdf text contains alpha..eta, first-of-two, second-of-two, plain-item, `item with emphasis and literal`, nested-one..three. Recorded isolated Verify (T001 Log / dispatch verify.json): gate 25 passed. N4 dismissed.
- **Surface**: typstpdf / typst builder output (`sphinx-build -b typstpdf` / `-b typst`: emitted .typ, compiled PDF and the build warning output)
- **Check**: `LC_ALL=C uv run python -m sphinx -b typstpdf -E tests/fixtures/remaining_nodes_render_gate/hlist <scratch>/hlist` then pypdf text/outline of `master.pdf` and `index.typ`
- **Observed**: exit 0, no warnings; 3-column grid with cells alpha/beta/gamma, delta/epsilon, zeta/eta; 2-of-3 grid compiles with empty third cell; inline markup kept; nested-in-list-item grid compiles; every item in PDF text.

### SC2 — sidebar (surface: typstpdf output): a fixture with `.. sidebar:: Side Title` + `:subtitle: Sub` placed inside section "Title" and followed by a subsection builds with `typstpdf` at exit status 0 and no `unknown node type` warning for `sidebar`. The sidebar is emitted as a full-width bordered block (a stroked `block`); its title is bold and its subtitle italic, neither emitted as `heading(...)`; the PDF outline contains no "Side Title" entry and the following subsection keeps its correct number (`2.1`-style numbering unchanged versus the same document without the sidebar). Every word of the sidebar body appears in the extracted PDF text. The fixture also contains a sidebar without a title (rendered as a bordered block with the body only) and a sidebar placed before the first section; both compile.: pass
- ✅ Walked at reviewed HEAD: sidebar fixture exit 0, 0 warnings; `index.typ:6,18,33` three `block(width: 100%, stroke: 0.5pt, inset: 8pt, radius: 2pt, {` blocks; title `block(strong({text("Side Title")}))` (:19), subtitle `block(emph({text("Sub")}))` (:20); `heading(` lines only for Intro/Title/Subsection/Last. PDF outline `2 Intro, 3 Title, 3.1 Subsection, 4 Last` identical to sidebar_control (no sidebar) build and no `Side Title` entry; body words, untitled (E4) and before-first-section (E5) sidebar bodies all in PDF text (N2). The `3.1` rather than `2.1` comes from the template's numbered `1 Contents` heading and is identical in the control build, which is the criterion's comparison.
- **Surface**: typstpdf / typst builder output (`sphinx-build -b typstpdf` / `-b typst`: emitted .typ, compiled PDF and the build warning output)
- **Check**: `LC_ALL=C uv run python -m sphinx -b typstpdf -E tests/fixtures/remaining_nodes_render_gate/sidebar <scratch>/sidebar` then pypdf text/outline of `master.pdf` and `index.typ` and the same for `sidebar_control`
- **Observed**: exit 0 both; stroked block per sidebar, bold title / italic subtitle, no heading; outlines identical, subsection `3.1` in both; every body word in PDF text.

### SC3 — centered (surface: typstpdf output): a fixture with `.. centered::` builds with `typstpdf` at exit status 0 and no `unknown node type` warning for `centered`. The text is emitted center-aligned and bold (`align(center, ...)` containing `strong(...)`). A centered line containing `*emphasis*` and ``literal`` keeps that markup, and one containing `"`, `\` and `#` compiles and shows those characters literally in the PDF text.: pass
- ✅ Walked at reviewed HEAD: centered fixture exit 0, 0 warnings; `index.typ:8` `align(center, strong({text("Plain centered line")}))`; :10 keeps `emph(...)` and `raw("literal")`; :16 `text("Specials \"quoted\" back\\slash and #hash")`; PDF text `Specials "quoted" back\slash and #hash` (E6). N5 dismissed.
- **Surface**: typstpdf / typst builder output (`sphinx-build -b typstpdf` / `-b typst`: emitted .typ, compiled PDF and the build warning output)
- **Check**: `LC_ALL=C uv run python -m sphinx -b typstpdf -E tests/fixtures/remaining_nodes_render_gate/centered <scratch>/centered` then pypdf text/outline of `master.pdf` and `index.typ`
- **Observed**: exit 0; align(center, strong(...)) for all three; markup kept; quote, backslash and hash shown literally in PDF text.

### SC4 — acks (surface: typstpdf output): a fixture with `.. acks::` listing names builds with `typstpdf` at exit status 0 and no `unknown node type` warning for `acks`. The names are emitted as a single paragraph joined by `, ` and ending with `.` (e.g. `Alice, Bob, Carol.`), every name present and in source order, none dropped or reordered; a single-name acks renders as `Alice.`; inline markup inside a name is dropped and only its text kept (as Sphinx's LaTeX writer does). The PDF text shows the sentence exactly.: pass
- ✅ Walked at reviewed HEAD: acks fixture exit 0, 0 warnings; `index.typ:8` `par({text("Alice, Bob, Carol.")})`, :12 `par({text("Alice.")})` (E8), :16 `par({text("Dave Smith, Eve.")})` from `*Dave* Smith` / ``` ``Eve`` ``` (E9); PDF text lines `Alice, Bob, Carol.`, `Alice.`, `Dave Smith, Eve.` with every name in source order (E7, N1).
- **Surface**: typstpdf / typst builder output (`sphinx-build -b typstpdf` / `-b typst`: emitted .typ, compiled PDF and the build warning output)
- **Check**: `LC_ALL=C uv run python -m sphinx -b typstpdf -E tests/fixtures/remaining_nodes_render_gate/acks <scratch>/acks` then pypdf text/outline of `master.pdf` and `index.typ`
- **Observed**: exit 0; one sentence per acks, `Alice, Bob, Carol.` / `Alice.` / `Dave Smith, Eve.` exactly in PDF text.

### SC5 — PEP 695 type parameters (surface: typstpdf output): a fixture with `py:function func[T, U: int = str](x: T) -> U`, `py:class Box[T]`, `py:type Alias[T]`, `py:function f[T]()`, `py:function g[*Ts, **P](...)`, and type parameters with only a bound (`T: int`) and only a default (`T = str`) builds with `typstpdf` at exit status 0 and no `unknown node type` warning for `desc_type_parameter_list` or `desc_type_parameter`. Type parameters are emitted in signature monospace with `[`, `]` and `, ` delimiters, keeping `*`/`**` prefixes, bounds and defaults, through the same mechanism as the ordinary parameter list; the PDF text shows `func[T, U: int = str](x: T)`, `Box[T]`, `Alias[T]`, `f[T]()` and `g[*Ts, **P]`.: pass
- ✅ Walked at reviewed HEAD: pep695 fixture exit 0, 0 warnings; PDF text `func[T, U: int = str](x: T) → U`, `class Box[T]`, `type Alias[T]`, `f[T]()`, `g[*Ts, **P](...)`, `bound_only[T: int](x: T)`, `default_only[T = str](x: T)` (E10, E11); `index.typ` emits `raw("[") + ... + raw(", ") + ... + raw("]")` in the `in_desc_parameter` concat context (`visit_desc_type_parameter_list`, translator.py diff of 1d204686), mirroring `visit_desc_parameterlist`. Recorded isolated full suite (incl. signature gates) 1953 passed / 1 skipped. N6 dismissed.
- **Surface**: typstpdf / typst builder output (`sphinx-build -b typstpdf` / `-b typst`: emitted .typ, compiled PDF and the build warning output)
- **Check**: `LC_ALL=C uv run python -m sphinx -b typstpdf -E tests/fixtures/remaining_nodes_render_gate/pep695 <scratch>/pep695` then pypdf text/outline of `master.pdf` and `index.typ`
- **Observed**: exit 0; all seven signatures with brackets, `, ` separators, `*`/`**`, bound and default in PDF text.

### SC6 — Suppressible warning (surface: typstpdf / typst build warning output): for a test-only visitor-less node, `unknown_visit` still logs a warning whose text starts with `unknown node type: ` (message text unchanged) and now carries the Sphinx warning type `typsphinx` / subtype `unknown_node` and the node's location (source file and line; a node without a line number logs with the file only and does not crash). Without configuration the warning is printed as before, once per visitor-less node instance. With `suppress_warnings = ["typsphinx.unknown_node"]`, and separately with `suppress_warnings = ["typsphinx"]`, the warning is not printed and a `sphinx-build -W -b typst` build of that fixture exits 0; without suppression the same `-W` build exits non-zero.: pass
- ✅ Walked at reviewed HEAD with `-b typst` on `warning` fixture: default exit 0 with exactly 3 lines `index.rst:6: WARNING: unknown node type: <warn_block>located-text</warn_block> [typsphinx.unknown_node]`, `index.rst:10: ...again-text...`, `index.rst: WARNING: ...unlocated-text...` (file only, no crash, E12; one per instance, default printed, E13/N3); `-W` unsuppressed exit 1; `-W -D suppress_warnings=typsphinx.unknown_node` exit 0 with 0 lines; `-W -D suppress_warnings=typsphinx` exit 0 with 0 lines; also `suppress_warnings = ["typsphinx.unknown_node"]` appended to a copied conf.py: `-W` exit 0, 0 lines. Code: translator.py `unknown_visit` keeps `f"unknown node type: {node}"` with `type="typsphinx", subtype="unknown_node", location=...`.
- **Surface**: typstpdf / typst builder output (`sphinx-build -b typstpdf` / `-b typst`: emitted .typ, compiled PDF and the build warning output)
- **Check**: `LC_ALL=C uv run python -m sphinx -b typst -E [-W] [-D suppress_warnings=...] tests/fixtures/remaining_nodes_render_gate/warning <scratch>/w*` plus a conf.py-suppress copy
- **Observed**: default: 3 located `[typsphinx.unknown_node]` warnings, exit 0; unsuppressed -W exit 1; both suppress values (and conf.py form) hide the warning and -W exits 0.

### SC7 — No regression (surface: typstpdf output): output for nodes that already have visitors is byte-identical to c7d31fdd — no existing test's expected .typ string is edited (search space: `git diff c7d31fdd -- tests/` limited to pre-existing test files; check: no changed or removed assertion line about emitted .typ output; absent result: the diff touches existing test files only to add new tests or imports). On the final HEAD, `LC_ALL=C uv run pytest tests/` reports 0 failed, `black --check .`, `ruff check .`, `mypy typsphinx/` are clean, and a clean docs PDF build (`rm -rf docs/_build` first, `sphinx-build -b typstpdf -E source _build/pdf` in docs/) succeeds.: pass
- ✅ `git diff c7d31fdd 41eb4ea4 -- tests/`: only pre-existing files modified are `tests/test_release_0_10_0_docs_gate.py` and `tests/test_release_0_9_8_docs_gate.py`; the only removed lines are a docstring line, a test docstring and `assert len(entries) == 1` (CHANGELOG `### Fixed` entry count, now 2) — none is an assertion about emitted .typ output; no existing expected-.typ string edited (E14). Recorded isolated T001 Verify (base e89e62d3 + T001 patch): full suite 1953 passed / 1 skipped, black 416 unchanged, ruff `All checks passed!`, mypy `Success: no issues found in 10 source files`, clean docs `typstpdf` build `build succeeded.`; T002 isolated Verify 57 passed, black/ruff clean on tests. Landing files are disjoint; at reviewed HEAD I re-ran only the not-yet-combined CHANGELOG/README-reading tests plus both changed docs gates and the new gate: 95 passed. The full final-HEAD project Verify run is owned by ship's `prepare-final`. N7 dismissed.
- **Surface**: typstpdf / typst builder output (`sphinx-build -b typstpdf` / `-b typst`: emitted .typ, compiled PDF and the build warning output)
- **Check**: `git diff c7d31fdd 41eb4ea4 -- tests/`; recorded T001/T002 isolated Verify; at HEAD `LC_ALL=C uv run pytest -q` over the 6 CHANGELOG/README-reading tests + both release docs gates + the new gate
- **Observed**: no pre-existing .typ assertion changed; recorded suite/lint/type/docs pass; 95 passed at HEAD for the combined-file tests.

### SC8 — Example README (surface: examples/advanced/README.md): the Troubleshooting entry at lines 270-273 no longer claims toctree nodes become `#include()`; it describes the guarded code-mode `include(...)` the builder emits, consistent with the same README's lines 116-124; no other README line changes.: pass
- ✅ `examples/advanced/README.md:270-274`: heading `### toctree Not Generating include()`, body says the builder `converts each toctree into guarded code-mode `include(...)` calls, as shown under [Multi-Document Organization](#1-multi-document-organization)` (anchor matches `### 1. Multi-Document Organization` at :103, consistent with :116-124); `git diff c7d31fdd 41eb4ea4 -- examples/advanced/README.md` changes only the entry's heading and sentence lines; `conversion to `#include()`` absent. E15/N8 dismissed.
- **Surface**: examples/advanced/README.md (as rendered on GitHub)
- **Check**: read `## Troubleshooting` toctree entry vs lines 116-124; `git diff c7d31fdd 41eb4ea4 -- examples/advanced/README.md`
- **Observed**: entry describes guarded code-mode `include(...)` with an in-page link to the matching section; diff touches only that entry (heading + 2 body lines).

### SC9 — CHANGELOG (surface: CHANGELOG.md): the existing `## [Unreleased]` `### Fixed` section gains an entry stating that hlist, sidebar, centered, acks and PEP 695 type parameters now render in Typst/PDF output (referencing #194), that the sidebar title no longer becomes a numbered heading, and that the `unknown node type` warning can be silenced with `suppress_warnings = ["typsphinx.unknown_node"]`; every existing CHANGELOG line is unchanged.: pass
- ✅ `git diff c7d31fdd 41eb4ea4 -- CHANGELOG.md` shows only 5 added lines after the existing #194 entry in `## [Unreleased]` `### Fixed`: names `hlist`, sidebars, `centered`, `acks`, PEP 695 type parameters, #194 link, `A sidebar title no longer becomes a numbered heading`, `suppress_warnings = ["typsphinx.unknown_node"]`; no removed line. E16/N9 dismissed.
- **Surface**: CHANGELOG.md
- **Check**: read `## [Unreleased]` `### Fixed`; `git diff c7d31fdd 41eb4ea4 -- CHANGELOG.md`
- **Observed**: new second Fixed entry with all required content; diff is additions only.

## Summary for orchestrator

- blocked findings: none
- repeat offenders: none
- warnings worth a human eye: SC7's final-HEAD full suite/lint/docs build is covered here by per-task isolated runs plus a HEAD re-run of the cross-task CHANGELOG/README-reading tests (95 passed); ship's `prepare-final` project Verify is the full-HEAD run.
