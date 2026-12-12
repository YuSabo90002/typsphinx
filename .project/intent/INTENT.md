# Intent — typsphinx

Lane: quick   <!-- two deliverable-sized tasks in one wave (T1: translator visitors for hlist / sidebar / centered / acks / PEP 695 type parameters + suppressible unknown-node warning + gate tests; T2: examples/advanced/README.md troubleshooting fix-doc + CHANGELOG Fixed entry); every rendering and scope choice ruled by the owner (rulings 1–21), no RESEARCH or NEEDS-USER items; the two tasks share no file and carry no cross-wave risk -->

Review panel: off

Finding skeptics: off

Surfaces: typstpdf / typst builder output (`sphinx-build -b typstpdf` / `-b typst`: emitted .typ, compiled PDF and the build warning output), examples/advanced/README.md (as rendered on GitHub), CHANGELOG.md

## Summary

After M009 (merge c7d31fdd), the five construct families named in issue #194's Additional Context — `hlist`, `sidebar`, `centered`, `acks` and PEP 695 type parameters — still have no Typst visitor: they compile, but each logs an unsuppressible `unknown node type` warning (so `-W` builds fail) and renders wrongly. `sidebar` even turns its title into a numbered depth-1 heading that corrupts the outline and section numbering, and PEP 695 signatures lose their brackets and commas (`Box[T]` → `BoxT`). M010 adds dedicated visitors that render all five properly (hlist as an N-column grid of lists, sidebar as a full-width bordered block with a non-heading bold title, centered as centered bold text, acks as one comma-separated sentence, type parameters as `name[T, U: int = str]` in signature monospace) and gives the remaining `unknown node type` warning the Sphinx type `typsphinx.unknown_node` plus a location so `suppress_warnings` can silence it, keeping its text and default visibility. Existing output for already-supported nodes stays byte-identical. The stale toctree troubleshooting note in examples/advanced/README.md is corrected and CHANGELOG `[Unreleased]` `### Fixed` is extended. No release in this milestone; whether to close #194 is decided after merge.

## Problem

- The five families have no `visit_*` method (evidence-codebase.md, finding 1); each instance logs `unknown node type: <full pseudo-XML>` (hlist: 4 warnings for 3 columns).
- `sidebar`: `.. sidebar:: Side Title` inside section "Title" emits `heading(depth: 1, {text("Side Title")})`; the PDF outline gains a chapter `3 Side Title` and the following subsection is numbered `3.1` instead of `2.1` (finding 2).
- PEP 695: `func[T, U: int = str](x: T) -> U` renders as `funcTU: int = str(x: T) → U`; `Box[T]` as `BoxT`; `Alias[T]` as `AliasT` (finding 3).
- `hlist :columns: 3` renders as one vertical list; `centered` text is neither centered nor bold; `acks` is a plain bullet list (finding 4).
- `logger.warning(f"unknown node type: {node}")` (translator.py:6149) has no `type`/`subtype`/`location`: `suppress_warnings` cannot silence it and `sphinx-build -W` exits 1 on any visitor-less node (finding 5).
- DOCS-AUDIT queue #1: examples/advanced/README.md:270-273 says toctree nodes become `#include()`, contradicting the same README's lines 116-124 and the real guarded code-mode `include(...)` output.

## Users

Sphinx users building PDF/Typst output with typsphinx whose sources use hlist, sidebar, centered or acks directives or autodoc of Python 3.12+ generic code (PEP 695), including the #194 reporter; users running `sphinx-build -W` in CI; readers of the advanced example README.

## Success criteria

1. hlist (surface: typstpdf output): a fixture document with `.. hlist::` `:columns: 3` (7 items, uneven split) builds with `sphinx-build -b typstpdf` at exit status 0 and no `unknown node type` warning for `hlist` or `hlistcol`. The emitted .typ renders the hlist as a 3-column grid whose each cell is a bullet list holding exactly the items Sphinx put into that `hlistcol`, in order. The fixture also contains an hlist with fewer items than columns (2 items, `:columns: 3`), which still emits a 3-column grid and compiles; an hlist item containing `*emphasis*` and ``literal`` keeping that markup; and an hlist placed inside a bullet-list item, which compiles. The extracted PDF text (pypdf) contains every item.
2. sidebar (surface: typstpdf output): a fixture with `.. sidebar:: Side Title` + `:subtitle: Sub` placed inside section "Title" and followed by a subsection builds with `typstpdf` at exit status 0 and no `unknown node type` warning for `sidebar`. The sidebar is emitted as a full-width bordered block (a stroked `block`); its title is bold and its subtitle italic, neither emitted as `heading(...)`; the PDF outline contains no "Side Title" entry and the following subsection keeps its correct number (`2.1`-style numbering unchanged versus the same document without the sidebar). Every word of the sidebar body appears in the extracted PDF text. The fixture also contains a sidebar without a title (rendered as a bordered block with the body only) and a sidebar placed before the first section; both compile.
3. centered (surface: typstpdf output): a fixture with `.. centered::` builds with `typstpdf` at exit status 0 and no `unknown node type` warning for `centered`. The text is emitted center-aligned and bold (`align(center, ...)` containing `strong(...)`). A centered line containing `*emphasis*` and ``literal`` keeps that markup, and one containing `"`, `\` and `#` compiles and shows those characters literally in the PDF text.
4. acks (surface: typstpdf output): a fixture with `.. acks::` listing names builds with `typstpdf` at exit status 0 and no `unknown node type` warning for `acks`. The names are emitted as a single paragraph joined by `, ` and ending with `.` (e.g. `Alice, Bob, Carol.`), every name present and in source order, none dropped or reordered; a single-name acks renders as `Alice.`; inline markup inside a name is dropped and only its text kept (as Sphinx's LaTeX writer does). The PDF text shows the sentence exactly.
5. PEP 695 type parameters (surface: typstpdf output): a fixture with `py:function func[T, U: int = str](x: T) -> U`, `py:class Box[T]`, `py:type Alias[T]`, `py:function f[T]()`, `py:function g[*Ts, **P](...)`, and type parameters with only a bound (`T: int`) and only a default (`T = str`) builds with `typstpdf` at exit status 0 and no `unknown node type` warning for `desc_type_parameter_list` or `desc_type_parameter`. Type parameters are emitted in signature monospace with `[`, `]` and `, ` delimiters, keeping `*`/`**` prefixes, bounds and defaults, through the same mechanism as the ordinary parameter list; the PDF text shows `func[T, U: int = str](x: T)`, `Box[T]`, `Alias[T]`, `f[T]()` and `g[*Ts, **P]`.
6. Suppressible warning (surface: typstpdf / typst build warning output): for a test-only visitor-less node, `unknown_visit` still logs a warning whose text starts with `unknown node type: ` (message text unchanged) and now carries the Sphinx warning type `typsphinx` / subtype `unknown_node` and the node's location (source file and line; a node without a line number logs with the file only and does not crash). Without configuration the warning is printed as before, once per visitor-less node instance. With `suppress_warnings = ["typsphinx.unknown_node"]`, and separately with `suppress_warnings = ["typsphinx"]`, the warning is not printed and a `sphinx-build -W -b typst` build of that fixture exits 0; without suppression the same `-W` build exits non-zero.
7. No regression (surface: typstpdf output): output for nodes that already have visitors is byte-identical to c7d31fdd — no existing test's expected .typ string is edited (search space: `git diff c7d31fdd -- tests/` limited to pre-existing test files; check: no changed or removed assertion line about emitted .typ output; absent result: the diff touches existing test files only to add new tests or imports). On the final HEAD, `LC_ALL=C uv run pytest tests/` reports 0 failed, `black --check .`, `ruff check .`, `mypy typsphinx/` are clean, and a clean docs PDF build (`rm -rf docs/_build` first, `sphinx-build -b typstpdf -E source _build/pdf` in docs/) succeeds.
8. Example README (surface: examples/advanced/README.md): the Troubleshooting entry at lines 270-273 no longer claims toctree nodes become `#include()`; it describes the guarded code-mode `include(...)` the builder emits, consistent with the same README's lines 116-124; no other README line changes.
9. CHANGELOG (surface: CHANGELOG.md): the existing `## [Unreleased]` `### Fixed` section gains an entry stating that hlist, sidebar, centered, acks and PEP 695 type parameters now render in Typst/PDF output (referencing #194), that the sidebar title no longer becomes a numbered heading, and that the `unknown node type` warning can be silenced with `suppress_warnings = ["typsphinx.unknown_node"]`; every existing CHANGELOG line is unchanged.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC1 | empty | criterion SC1 | fewer items than columns (2 items, 3 columns) still emits an N-column grid and compiles (owner ruling 14A) |
| E2 | SC1 | adjacency | criterion SC1 | inline markup inside items kept; hlist nested in a bullet-list item compiles (owner ruling 14A) |
| E3 | SC1 | ordering | criterion SC1 | each column holds exactly Sphinx's `hlistcol` items in order (owner ruling 6A) |
| E4 | SC2 | empty | criterion SC2 | untitled sidebar → bordered block with body only (owner ruling 15A) |
| E5 | SC2 | boundary | criterion SC2 | sidebar before the first section compiles; following section numbering unchanged (owner rulings 7A, 15A) |
| E6 | SC3 | encoding | criterion SC3 | `"`, `\`, `#` and inline markup inside centered text compile and show literally (owner ruling 16A) |
| E7 | SC4 | ordering | criterion SC4 | names keep source order (owner ruling 17A) |
| E8 | SC4 | empty | criterion SC4 | single name renders as `Alice.` (owner ruling 17A) |
| E9 | SC4 | encoding | criterion SC4 | inline markup inside a name dropped, text kept, as Sphinx LaTeX does (owner ruling 17A) |
| E10 | SC5 | empty | criterion SC5 | class with no parameter list (`Box[T]`), type alias (`Alias[T]`), empty parameter list after type parameters (`f[T]()`) (owner ruling 18A) |
| E11 | SC5 | adjacency | criterion SC5 | bound-only, default-only, `*Ts` and `**P` type parameters keep their syntax and `, ` separators (owner ruling 18A) |
| E12 | SC6 | empty | criterion SC6 | node without a line number logs with the file only and does not crash (owner ruling 19A) |
| E13 | SC6 | idempotency | criterion SC6 | one warning per visitor-less node instance, as today; default (no config) still prints it; `typsphinx` alone also suppresses (owner ruling 19A) |
| E14 | SC7 | boundary | criterion SC7 | output may change only for the five families and the warning metadata; existing expected .typ untouched; docs PDF must build (owner ruling 12A); if byte-identity cannot be kept, stop and ask (owner ruling 21A) |
| E15 | SC8 | none | dismissed | fixed README text; no data shape |
| E16 | SC9 | none | dismissed | fixed CHANGELOG entry; no data shape |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | SC4 | drop or reorder an acknowledged person's name | criterion SC4 | owner ruling 20A: every name present, source order |
| N2 | SC2 | drop sidebar body content from the PDF | criterion SC2 | owner ruling 20A: every word of the body in the PDF text |
| N3 | SC6 | hide unsupported-node warnings from users who did not opt in | criterion SC6 | owner ruling 20A: suppression only via the user's own `suppress_warnings`; default prints the warning |
| N4 | SC1 | none | dismissed | layout of horizontal lists; content preservation already stated in SC1; no values, safety, privacy, fairness or transparency stake |
| N5 | SC3 | none | dismissed | layout of centered text; no person-facing stake beyond SC3 |
| N6 | SC5 | none | dismissed | signature rendering; no values, safety, privacy, fairness or transparency stake |
| N7 | SC7 | none | dismissed | regression and tooling checks; no person-facing stake beyond the output pinned by SC7 |
| N8 | SC8 | none | dismissed | fixed README wording |
| N9 | SC9 | none | dismissed | fixed CHANGELOG entry |

## Scope: in

- Dedicated visitors for `hlist`/`hlistcol`, `sidebar`, `centered`, `acks`, `desc_type_parameter_list`/`desc_type_parameter`, rendering as ruled in SC1–SC5 (owner rulings 1A, 6A–10A, 14A–18A).
- `unknown_visit` warning gains `type="typsphinx"`, `subtype="unknown_node"` and `location`; message text and default visibility unchanged (owner rulings 2A, 11A, 19A).
- Subprocess gate tests with fixtures under `tests/fixtures/` for SC1–SC6.
- examples/advanced/README.md:270-273 troubleshooting fix (DOCS-AUDIT #1; owner ruling 5A `fix-doc`).
- CHANGELOG `[Unreleased]` `### Fixed` entry extension (owner ruling 13A).

## Scope: out (vetoes)

- The other visitor-less node classes from the census (`header`/`footer`, `docinfo` fields, `problematic`, `meta`, etc.) — owner ruling 3A.
- Version bump / release — owner ruling 4A: release stays a separate milestone.
- Closing #194 within the milestone — owner ruling 1A: decided after merge; the PR body uses `Refs #194`.
- Removing, downgrading or rewording the `unknown node type` warning — owner rulings 2A, 11A (M009 ruling 7A stands).
- A user-guide page/section on suppressing the warning — owner ruling 13A (CHANGELOG only).
- A floated / right-aligned sidebar — owner ruling 7A.
- Do not break: byte-identical output for every node that already has a visitor (owner ruling 12A; if impossible, stop and ask, ruling 21A); the `/_typsphinx/deps.typ` public contract and `@preview` single-source rule (CLAUDE.md).

## Constraints

- Python 3.12+, builtin generics, black line length 88, ruff `N802` visitor naming (CLAUDE.md).
- New integration tests follow the subprocess-gate convention (`tests/test_*_gate.py` building a fixture with `sys.executable -m sphinx`); PDF text checks use pypdf (dev extra).
- Tests asserting warning text are run under `LC_ALL=C` (CI runs in English).
- Worktree executions provision with `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev` and run via `uv run` (CLAUDE.md).
- Integration is pull-request (STATE); the PR body uses `Refs #194`, not a closing keyword. PR checks, merge and issue updates are not success criteria (LESSONS 001).
- Folded DOCS-AUDIT ruling #1 gets its task id in place of `planned: no` when the task is written (LESSONS 006).

## Current state (brownfield only)

- **What exists**: typsphinx 0.10.0 (unreleased M009 fix in CHANGELOG `[Unreleased]`), a Sphinx extension (Python ≥3.12, Sphinx ≥9.1,<10, docutils ≥0.21,<0.23, typst-py ≥0.15,<0.16) with `typst`/`typstpdf` builders; builder → writer → translator (translator.py, 8435 lines, 104 visit / 97 depart) → template engine; each content `.typ` body is one code-mode `#{ ... }` block. Suite 1928 passed / 1 skipped on CPython 3.14; black/ruff/mypy clean; CI ubuntu/windows/macos × 3.12–3.14. M009 added option list / classifier / productionlist visitors and the `unknown_visit` separator fallback (translator.py:6125-6185).
- **Must not break**: output of every node that already has a visitor (byte-identical; ruling 12A); the `unknown node type` warning text and default visibility (rulings 2A, 11A); the `deps.typ` contract.
- **Doc-vs-code rulings**: DOCS-AUDIT #1 examples/advanced/README.md:270-273 toctree `#include()` note → fix-doc ("5: A").
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- The sidebar title fix touches `visit_title`'s parent dispatch (translator.py:1127), shared by tables, admonitions and topics; byte-identity tests guard those (ruling 21A: stop and ask if it cannot be kept).
- Type-parameter emission must coexist with the existing signature machinery (`visit_desc_parameterlist`, SIG-0x gates, `test_signature_*_gate.py`), including the `desc_optional` and multi-line signature paths.
- hlist inside a list item must respect the list-item separator protocol (`list_item_needs_separator`).

## Open questions

- none

## Corrections

<!-- Verbatim user corrections from playback and later phases. Append-only. -->
- C1 2026-12-12: "1" — owner approved the plan together with the wording-only Surfaces fix made at plan time: `and the build's warning output` → `and the build warning output` (the apostrophe was parsed as a quote by the plan gate, merging the three surfaces into one; meaning unchanged).
