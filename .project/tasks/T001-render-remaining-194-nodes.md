---
id: T001
title: Render hlist, sidebar, centered, acks and PEP 695 type parameters, and make the unknown-node warning suppressible
wave: 1
deps: []
status: done
agent: build_T001
base: e89e62d3f85ac15fde2c1d792f9e5e52495a9eba
worktree: null
task_branch: null
files:
  - typsphinx/translator.py
  - tests/test_remaining_nodes_render_gate.py
  - tests/fixtures/remaining_nodes_render_gate
---

# T001 — Render hlist, sidebar, centered, acks and PEP 695 type parameters, and make the unknown-node warning suppressible

## Context

Issue #194's remaining "Additional Context" constructs have no visitor in `typsphinx/translator.py` at c7d31fdd and fall to `unknown_visit` (translator.py:6125-6185), which compiles them thanks to M009's separator fallback but logs `logger.warning(f"unknown node type: {node}")` (:6149, no `type`/`subtype`/`location`, so `suppress_warnings` cannot silence it and `sphinx-build -W` exits 1). Measured rendering (evidence-codebase.md, probes at c7d31fdd):

- `hlist` `:columns: 3` → a single vertical bullet list; 4 warnings for 3 columns (`hlist` + each `hlistcol`). Sphinx's `hlist` directive already splits items into `hlistcol` children (`node["ncolumns"]`); the LaTeX writer uses `multicols`.
- `sidebar` (`.. sidebar:: Side Title` + `:subtitle: Sub` inside section "Title") → `heading(depth: 1, {text("Side Title")})` with no label via `visit_title` (translator.py:1127, which special-cases only tables, admonitions and topics), subtitle as `emph(text("Sub"))`, body loose; the PDF outline gains `3 Side Title` and the following subsection is numbered `3.1` instead of `2.1`.
- `centered` → bare `text("...")`/`emph(...)` statements, neither centered nor bold (Sphinx HTML: centered `<strong>`).
- `acks` → plain bullet list (Sphinx LaTeX `visit_acks`: `', '.join(n.astext() for n in list_items) + '.'`, then SkipNode).
- PEP 695 → `py:function func[T, U: int = str](x: T) -> U` renders `funcTU: int = str(x: T) → U`; `Box[T]` → `BoxT`; `Alias[T]` → `AliasT`: each `desc_type_parameter` emits newline-separated `raw(...)` with no `[`, `]`, `, `. Ordinary parameters use `visit_desc_parameterlist` (:7632) / `visit_desc_parameter` (:7679) emitting `raw("(")`, `raw(", ")`, `raw(")")` inside the signature concat context.

Every content `.typ` body is one code-mode `#{ ... }` block; juxtaposed expressions without a separator are a compile error. Owner rulings (INTENT.md): 6A–10A rendering, 11A warning type/location with unchanged text, 12A byte-identical output for existing nodes, 14A–19A edges, 20A prohibitions, 21A stop and ask if byte-identity cannot be kept.

## Approach

- hlist: `visit_hlist` emits a Typst `grid(columns: <ncolumns>, ...)` (or equivalent column layout) whose each cell is one `hlistcol`'s bullet list in order; `hlistcol` gets its own visitor so no warning fires. Keep the list-item separator protocol (`list_item_needs_separator`) so an hlist inside a bullet-list item compiles. Fewer items than columns still yields `ncolumns` columns.
- sidebar: `visit_sidebar` emits a full-width stroked `block(...)`; the sidebar's `title` renders bold and `subtitle` italic as plain content inside the block, never via `heading(...)`. Route sidebar titles in `visit_title`'s parent dispatch (and subtitle handling) without changing a single byte for table/admonition/topic/section titles. An untitled sidebar is a block with the body only. If byte-identity of any existing title output cannot be kept, stop and report `NEEDS-ORCHESTRATOR` (ruling 21A).
- centered: `align(center, strong({...}))` (or equivalent) with inline children (emphasis, literal) kept and string escaping as for paragraphs.
- acks: emit one paragraph with each list item's `astext()` joined by `, ` plus a trailing `.`, escaped as Typst text; skip the children. Every name, source order, none dropped (judgment-free: SC4 states it).
- PEP 695: `visit_desc_type_parameter_list` / `visit_desc_type_parameter` mirror the parameter-list machinery with `[` / `]` and `, ` separators in signature monospace, keeping `*`/`**` prefixes, bounds and defaults; cover a class with no parameter list, a type alias, and `f[T]()`. Keep every existing signature gate (`tests/test_signature_*_gate.py`, `tests/test_desc_*_gate.py`) green.
- Warning: `logger.warning("unknown node type: %s", node, type="typsphinx", subtype="unknown_node", location=node)` (or f-string with the same text); message text and default visibility unchanged; a node without `line` must not crash (Sphinx location falls back to the docname/source).
- Tests: new subprocess gate `tests/test_remaining_nodes_render_gate.py` with fixtures under `tests/fixtures/remaining_nodes_render_gate/` covering SC1–SC6 edges (E1–E13) — build with `sys.executable -m sphinx`, assert on `index.typ`, pypdf text and outline, and stderr under `LC_ALL=C`. The warning fixture uses a test-only visitor-less node (local extension in the fixture `conf.py`) built with `-b typst`, default / `suppress_warnings=["typsphinx.unknown_node"]` / `["typsphinx"]`, with and without `-W`.
- Do not edit any pre-existing expected-.typ assertion (SC7). Do not touch README/CHANGELOG (T002) or any vetoed node class.

## Interface contract

- None

## Intent coverage

- SC1
- SC2
- SC3
- SC4
- SC5
- SC6
- SC7

## Acceptance criteria

1. SC1: the hlist fixture (7 items `:columns: 3`; 2 items `:columns: 3`; an item with `*emphasis*` and ``literal``; an hlist inside a bullet-list item) builds with `typstpdf` at exit 0 with no `unknown node type` warning for `hlist`/`hlistcol`; `index.typ` shows a 3-column grid whose cells hold Sphinx's `hlistcol` items in order; the PDF text contains every item (E1–E3).
2. SC2: the sidebar fixture (titled with `:subtitle:` inside section "Title" followed by a subsection; untitled; before the first section) builds at exit 0 with no warning for `sidebar`; `index.typ` contains a stroked `block(` for each sidebar, the title bold and subtitle italic, and no `heading(` for the sidebar title; the PDF outline has no "Side Title" entry and the following subsection keeps the number it has without the sidebar; every body word is in the PDF text (E4, E5, N2).
3. SC3: the centered fixture builds at exit 0 with no warning for `centered`; `index.typ` shows `align(center` with `strong(`; inline markup kept; `"`, `\`, `#` shown literally in the PDF text (E6).
4. SC4: the acks fixture builds at exit 0 with no warning for `acks`; PDF text shows `Alice, Bob, Carol.` in source order, a single-name acks shows `Alice.`, and a name with inline markup shows its plain text (E7–E9, N1).
5. SC5: the PEP 695 fixture builds at exit 0 with no warning for `desc_type_parameter_list`/`desc_type_parameter`; PDF text shows `func[T, U: int = str](x: T)`, `Box[T]`, `Alias[T]`, `f[T]()`, `g[*Ts, **P]`, a bound-only `T: int` and a default-only `T = str` parameter (E10, E11).
6. SC6: for the test-only visitor-less node built with `-b typst` under `LC_ALL=C`, stderr shows `unknown node type: ` with the source file and line and `typsphinx.unknown_node`, once per instance; a node without a line logs with the file only and the build does not crash; with `suppress_warnings = ["typsphinx.unknown_node"]` and with `["typsphinx"]` the warning is absent and `-W` exits 0; unsuppressed `-W` exits non-zero (E12, E13, N3).
7. SC7: `git diff c7d31fdd -- tests/` changes no pre-existing expected-.typ assertion; `LC_ALL=C uv run pytest tests/` reports 0 failed; black/ruff/mypy clean; the clean docs PDF build succeeds (E14).

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs && LC_ALL=C uv run pytest tests/test_remaining_nodes_render_gate.py -v && LC_ALL=C uv run pytest tests/ -q && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && rm -rf docs/_build && cd docs && LC_ALL=C uv run sphinx-build -b typstpdf -E source _build/pdf
```

Heavy: yes

## Log

- 2026-12-12 — created by plan (quick lane, orchestrator-written)
- 2026-12-12 — coder build_T001: added visit/depart for hlist/hlistcol (grid(columns: (1fr,) * N, column-gutter: 12pt, list(...), ...)), sidebar (stroked full-width block; title/subtitle routed by sidebar parent at the top of visit_title/visit_subtitle to block(strong/emph({...})), no heading), centered (align(center, strong({...}))), acks (one par of ", "-joined astext() + ".", SkipNode), desc_type_parameter_list/desc_type_parameter (raw("[") ... raw(", ") ... raw("]") in the in_desc_parameter concat context); unknown_visit warning now type="typsphinx", subtype="unknown_node", location=node (falls back to (docname, line) when no source on node/ancestors), text unchanged. Existing title/subtitle paths untouched (sidebar branch is self-contained), so 21A not triggered. New gate tests/test_remaining_nodes_render_gate.py + fixtures (hlist, sidebar, sidebar_control, centered, acks, pep695, warning). First Verify run failed 2 existing gates on my own code (a numeric `em` literal tripped the IND-04 single-em-literal grep; an rST-broken docstring warned in the docs build) — fixed (12pt gutter, docstring reworded). Verify: exit 0 — gate 25 passed; full suite 1953 passed / 1 skipped; black/ruff/mypy clean; clean docs typstpdf build succeeded. No pre-existing test file changed.
- 2026-12-12 — orchestrator Verify (isolate gsd-path-task/T001): pass, exit 0; output tail:
  ```
  writing output... [examples/basic] done
  writing output... [examples/index] done
  writing output... [index] done
  writing output... [installation] done
  writing output... [quickstart] done
  writing output... [user_guide/bibliography] done
  writing output... [user_guide/builders] done
  writing output... [user_guide/configuration] done
  writing output... [user_guide/diagrams] done
  writing output... [user_guide/index] done
  writing output... [user_guide/output_layout] done
  writing output... [user_guide/templates] done
  typst: wrote 1 wrapper file(s) -- compile these: typsphinx.typ
  Compiling 1 master document(s) to PDF...
  Generated PDF: /home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/task/T001/docs/_build/pdf/typsphinx.pdf
  build succeeded.
  Resolved 95 packages in 0.69ms
  Checked 94 packages in 0.46ms
  All done! ✨ 🍰 ✨
  416 files would be left unchanged.
  ```
