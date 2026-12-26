# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Scope — #245, #246, #247 and MyST terms with several definitions; #243, #249 and #250 stay out (INTENT.md Scope).
- Cause of #245 — one slot holds the term and each term overwrites it (evidence-codebase.md, "#245 — one slot holds the term").
- Repair of #245 — one `terms.item` per term, the earlier ones with an empty definition; a line break in one item would indent the second term (evidence-codebase.md, "One `terms.item` per term is the right form").
- Repair of #246 — one sentence with markup, a bullet list only when an item holds more than paragraphs (INTENT.md Scope in, SC3).
- Repair of #247 — one `raw()` with a local `show raw.line` rule that prints the text with `emph` inside; several `raw()` would break templates that box inline code (evidence-codebase.md, "One `raw` with the markup inside is the right form").
- Look of the variable part — italics (INTENT.md Scope in, SC4).
- Output without these constructs stays byte-identical (INTENT.md SC6).

## For the planner

- **Walking skeleton**: one task; all parts edit `typsphinx/translator.py`.
- **Pitfalls → tasks**: earlier terms leak into a nested list unless they are emptied and saved with the container state (T001); the `raw.line` rule runs once per line, so the text must have one line (T001); italics are not visible in extracted text, read the font (T001); break points in table cells must go into the pieces too (T001); a criterion that names containers covers all of them, at a sweep of page positions for notes, LESSONS 002 and 006 (T001).
