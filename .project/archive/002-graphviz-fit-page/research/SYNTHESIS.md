# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Scope — a diagram that does not fit is scaled down to its container and page, a diagram that fits is unchanged, and two stale statements are corrected (INTENT.md SC1–SC6, Scope in/out).
- Rule — the behaviour follows Sphinx's LaTeX `\sphinxsafeincludegraphics`: shrink only, proportions kept, no warning, no minimum size (INTENT.md Problem and Scope out). It goes one step further for captions, which must stay on the page (INTENT.md SC3).
- Cause — `visit_graphviz` emits `render("<dot>")` with no size, and diagraph draws at natural size (INTENT.md Current state).
- Code location — the change is in `typsphinx/translator.py` (evidence-codebase.md Map). `typsphinx/typst_deps.py` stays unchanged, because a project's own `typst_dependencies` file must keep working without new exports (INTENT.md Constraints).

## For the planner

- **Walking skeleton**: one task changes the diagram emission, adds a gate that measures rendered pages, and updates the user guide, the changelog and the two stale statements.
- **Pitfalls → tasks**: compile success does not prove that a diagram is whole (T001); the caption is known only after `visit_graphviz` has run (T001); existing gates count `render("` calls in the emitted file (T001).
