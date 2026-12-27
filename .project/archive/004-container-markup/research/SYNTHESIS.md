# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Scope — #238, #236, inline target text, nested admonition titles and #239; #235 and #237 stay out (INTENT.md Scope).
- Cause of the table-cell failures — two output destinations, `self.body` and `table_cell_content`; giving cells the common buffer removes the whole class (evidence-codebase.md, #238 finding, prototype A).
- Cause of the inline failures — `visit_subscript`, `visit_superscript`, `visit_footnote_reference`, `visit_target`, `visit_raw` and `visit_field_name` skip parts of the three separator protocols (evidence-codebase.md, separator reference, prototype B).
- Target text — `visit_target` drops its children (evidence-codebase.md, #236 finding).
- Admonition titles — a single pending title is overwritten by nesting (evidence-codebase.md, nested admonitions finding, prototype D).
- macOS lane — its own workflow, weekly and on dispatch (INTENT.md SC6); `continue-on-error` cannot cover a runner that is never assigned (evidence-codebase.md, #239 finding).

## For the planner

- **Walking skeleton**: two independent tasks in one wave, one for the translator, one for the CI lane.
- **Pitfalls → tasks**: exit code 0 does not prove that text is present (T001); a criterion that names containers covers all of them, LESSONS 002 (T001); a gate that only checks `ci.yml` leaves the new workflow unchecked (T002).
