# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs && LC_ALL=C uv run pytest tests/ && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && rm -rf docs/_build && cd docs && LC_ALL=C uv run sphinx-build -b typstpdf -E source _build/pdf`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — remaining #194 nodes and doc alignment

Goal: hlist, sidebar, centered, acks and PEP 695 type parameters render properly under `typstpdf` without `unknown node type` warnings, the remaining warning is suppressible via `typsphinx.unknown_node`, existing output is unchanged (T001); the advanced example README's toctree note is corrected and CHANGELOG records the fix (T002).
Review depth: full

## Surface contract

### typstpdf / typst builder output (`sphinx-build -b typstpdf` / `-b typst`: emitted .typ, compiled PDF and the build warning output) — T001

Criteria: SC1, SC2, SC3, SC4, SC5, SC6, SC7
Entry: `LC_ALL=C uv run python -m sphinx -b typstpdf -E <fixture srcdir> <fresh outdir>` on the fixtures under `tests/fixtures/remaining_nodes_render_gate/`, then the emitted `<outdir>/index.typ`, the compiled PDF and the build's stderr
States: success — exit 0, no `unknown node type` warning for the five families, `.typ` shows the N-column grid / stroked sidebar block without `heading(` / `align(center` + `strong(` / the `, `-joined acks sentence / `[`…`]` type parameters, PDF text and outline (pypdf) show the content and unchanged numbering; warning fixture — warning printed with location and `[typsphinx.unknown_node]` by default, absent with `suppress_warnings`, `-W` exit 0 only when suppressed; error — a warning for a family node, a sidebar heading/outline entry, renumbered sections, missing or reordered text, missing brackets, or a non-zero exit
Walkthrough:
1. Build the hlist fixture; confirm exit 0, a 3-column grid whose cells hold Sphinx's `hlistcol` items in order, the 2-items/3-columns case, inline markup kept, the hlist-in-list-item case, and every item in the PDF text.
2. Build the sidebar fixture; confirm the stroked block, bold title, italic subtitle, no `heading(` for the sidebar title, no "Side Title" outline entry, the following subsection numbered as without the sidebar, the untitled and before-first-section sidebars, and every body word in the PDF text.
3. Build the centered fixture; confirm `align(center, ...)` with `strong(...)`, inline markup kept, and `"` `\` `#` shown literally.
4. Build the acks fixture; confirm `Alice, Bob, Carol.` in source order, the single-name `Alice.`, and markup dropped to text.
5. Build the PEP 695 fixture; confirm PDF text `func[T, U: int = str](x: T)`, `Box[T]`, `Alias[T]`, `f[T]()`, `g[*Ts, **P]` and the bound-only / default-only parameters.
6. Build the warning fixture (test-only visitor-less node) with `-b typst`: default prints `unknown node type: ` with file:line and `[typsphinx.unknown_node]`, one per instance; a node without a line logs with the file only; `suppress_warnings = ["typsphinx.unknown_node"]` and `["typsphinx"]` each hide it and make `-W` exit 0; unsuppressed `-W` exits non-zero.
7. Check SC7: `git diff c7d31fdd -- tests/` edits no pre-existing expected-.typ assertion; full suite, black/ruff/mypy and the clean docs PDF build pass.

### examples/advanced/README.md (as rendered on GitHub) — T002

Criteria: SC8
Entry: open `examples/advanced/README.md` at `## Troubleshooting` → `toctree` entry (lines 270-273)
States: success — the entry describes the guarded code-mode `include(...)` consistently with lines 116-124 and no longer claims `#include()`; error — the `#include()` claim remains or another line changed
Walkthrough:
1. Read the Troubleshooting toctree entry and compare with lines 116-124.
2. Check `git diff c7d31fdd -- examples/advanced/README.md` changes only that entry.

### CHANGELOG.md — T002

Criteria: SC9
Entry: open `CHANGELOG.md` at `## [Unreleased]` → `### Fixed`
States: success — an added entry naming hlist, sidebar, centered, acks, PEP 695 type parameters (#194), the sidebar-heading fix and `suppress_warnings = ["typsphinx.unknown_node"]`; error — no entry or an existing line changed
Walkthrough:
1. Read `## [Unreleased]` `### Fixed` and find the new entry.
2. Check `git diff c7d31fdd -- CHANGELOG.md` shows only added lines in that section.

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
| SC8 | T002 | AC1 |
| SC9 | T002 | AC2 |

## Dependency notes

- T001 and T002 are independent: disjoint `files`, no shared shapes; both run in parallel.
- DOCS-AUDIT queue #1 (fix-doc, examples/advanced/README.md toctree note) is folded into T002 as SC8.
