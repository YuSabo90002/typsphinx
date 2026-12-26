# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Scope — #235: all markup in `parsed-literal` and in code-block captions, and the download warning; #243, #245, #246 and #247 stay out (INTENT.md Scope).
- Cause — `visit_literal_block` and `visit_container` write `astext()` and skip the children (evidence-codebase.md, "Every row of the issue still reproduces").
- Repair of `parsed-literal` — keep codly: one private-use character per run of markup in the `raw()` text and one scoped show rule that puts the rendered markup in its place (evidence-codebase.md, "Option (a), codly with placeholders, is sound").
- Repair of captions — ordinary caption handling with the M005 rules for labels and notes (evidence-codebase.md, "Code captions can use ordinary caption handling").
- Code blocks without markup and captions of plain text stay byte-identical (INTENT.md SC5).
- Highlighting of a `parsed-literal` with a language — kept as today (INTENT.md Scope in).

## For the planner

- **Walking skeleton**: one task; both parts and the warning edit `typsphinx/translator.py`.
- **Pitfalls → tasks**: a missing image is not visible in extracted text, count images (T001); only one piece of split markup may keep the ids (T001); literals shrink twice inside the block but not in a footnote body (T001); a criterion that names containers covers all of them, LESSONS 002 (T001).
