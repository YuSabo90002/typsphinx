# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Scope — every inline image is visible and on its text line; linked standalone images compile; unlinked standalone images and figure images keep byte-identical `.typ` (INTENT.md SC1–SC7, Scope in/out).
- Cause — `visit_image` emits a bare `image(...)`, which Typst treats as a block and ignores inside `par({...})` with only a warning; HEAD, 0.9.8 and 0.10.0 also emit no separator after a standalone `link(..., image(...))` (INTENT.md Problem, measured on e253c439).
- Measured candidate — `box(image(...))` is visible in `par`, in `link` and at percentage widths, scales an over-wide image to fit, and gives no warning on typst 0.13 to 0.15 (INTENT.md Constraints).
- Code location — node conversion lives in `typsphinx/translator.py`; `pdf.py` stays unchanged because surfacing Typst warnings is out of scope (evidence-codebase.md Finding "translator.py is the single 8.6k-line hotspot"; INTENT.md Scope out).
- MyST coverage — `myst-parser` is only in the `docs` extra and no CI lane runs pytest with it (evidence-codebase.md Finding "27 docs-dependent tests never run in any CI lane"; INTENT.md Constraints).

## For the planner

- **Walking skeleton**: one task changes the image and reference visitors, adds a gate that checks rendered pages, updates the one golden that pins the old inline form, and adds the changelog entries.
- **Pitfalls → tasks**: a linked image has a `reference` parent, so inline must be decided past reference ancestors (T001); compile success does not prove visibility (T001).
