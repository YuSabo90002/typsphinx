# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Scope — #237 with its comments, lists of figures, footnote body state, the space after footnote marks and MyST ids; #235 and #243 stay out (INTENT.md Scope).
- Cause of the failures — a label or note stands inside content that Typst lays out more than once; the kind of label does not matter (evidence-codebase.md, "The label kind does not matter").
- Repair — collect labels and notes while a repeated body is open and write them once next to it: after a heading, before a table, at the end of a figure body (evidence-codebase.md, "One mechanism fixes all repeated bodies").
- Form of the hidden note — inside `place(...)` after a heading or caption, without it before a table; two other forms lose the note silently (evidence-codebase.md, "Two forms of the hidden note").
- Mark on the contents page — kept, same number (INTENT.md SC1).
- Images in captions and legends — `visit_image` skips the anchor for every image in a figure instead of only the figure's own (evidence-codebase.md, legend and caption finding).
- Footnote bodies — the definition list buffers and the admonition title state are not part of the separated state (evidence-codebase.md, footnote body finding).

## For the planner

- **Walking skeleton**: one task; every part edits `typsphinx/translator.py`.
- **Pitfalls → tasks**: "builds" and "at most one note" do not show a lost note, count exactly one (T001); a label site added later brings the defect back, so one helper decides for all sites (T001); a criterion that names containers covers all of them, LESSONS 002 (T001); state for nested tables and figures belongs to the existing push and pop pairs (T001).
