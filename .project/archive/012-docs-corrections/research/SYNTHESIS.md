# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Custom nodes — typsphinx honours `app.add_node(..., typst=...)` instead of dropping the section; `typstpdf` uses `typstpdf=` per node and falls back to `typst=` (INTENT.md SC1, E1; evidence-codebase.md N01).
- Fonts — the documentation says that a font must be installed; no `font_paths` (INTENT.md Scope: out; R01).
- Deprecated package form — only the text changes, no warning (INTENT.md Scope: out; N27).
- Examples — a gate builds them from the text of the pages (INTENT.md SC3).
- Released changelog sections — only the named errors change (INTENT.md SC5; DOCS-AUDIT.md rows 1 and 2).
- Internal ids in docstrings stay (INTENT.md Scope: out; N32). Ids in user pages go, except inside the quoted build message (N09).

## For the planner

- **Walking skeleton**: the handler lookup with its test comes first, because the documented example needs it; then the pages, examples and the gate that builds them.
- **Pitfalls → tasks**: translator methods call `visit_emphasis` and others with dummy nodes, so a registered handler must not be reached through them (T001); gates pin documentation text, see finding T01 (T002); a corrected example must be built, not only read (T002); an example gate that finds nothing must fail (T002).
