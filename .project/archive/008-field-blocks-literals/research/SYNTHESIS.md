# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Scope — #249 with joined paragraphs and paragraphs of other extensions, #250 with the related roles and code captions, and literals inside literals; #243 and #252 stay out (INTENT.md Scope).
- Cause of #249 — Sphinx puts the blocks of a lone field into one paragraph, and the field body joins everything with `+` (evidence-codebase.md, "#249 — Sphinx puts blocks into a paragraph").
- Repair of #249 — split a paragraph that holds blocks into paragraphs and blocks in `visit_paragraph` (evidence-codebase.md, "The fix is one split of a paragraph that holds blocks").
- Look — the first paragraph beside the label, the rest below at the left edge of the field (INTENT.md SC2, Scope in).
- Repair of #250 — replace line ends with a space where the text of a literal is written (evidence-codebase.md, "#250 — a plain literal reaches `raw()` with its line ends").
- Repair of nested literals — inner code is written as `text()`; raw Typst inside a literal gets a rule that switches the outer one off. The rule that the review of milestone 007 suggested still aborts when both texts are equal (evidence-codebase.md, "Inside a literal, code has to be `text()`").
- Output without these constructs stays byte-identical, with the exceptions named in INTENT.md SC7.

## For the planner

- **Walking skeleton**: one task; all parts edit `typsphinx/translator.py`.
- **Pitfalls → tasks**: what counts as a block, `graphviz` against icon nodes (T001); the `+` context has to be on again before the field ends (T001); joined text needs a check of the separator, not of each word (T001); the size of inner code is not visible in extracted text (T001); a criterion that names containers covers all of them, at a sweep of page positions for notes, LESSONS 002 and 006 (T001).
