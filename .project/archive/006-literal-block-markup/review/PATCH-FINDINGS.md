# Patch Findings

Reviewed HEAD: ae256961f586b0a99c8b4f7e6220d7d3d5d0f1e4
State: ship/blocked

## Findings

### P001 — Notes cited in a footnote body can be missing near the end of a page

- **Source**: `.project/review/FINAL.md`
- **Locator**: SC3
- **Evidence**: When a footnote body holds a block with a note and the footnote is cited near the end of a page, the notes of the block are missing from the PDF without a warning. The criterion names the footnote body, asks that every note is printed exactly once, and E5 extends this to the end of a page. Reproduction: `.. raw:: typst` with `block(height: 500pt)[f]`, then `holder [#hold]_`, and a note `[#hold]` that holds `holder text`, a `parsed-literal` with an image, `[#p]_`, bold text and a target, and a `code-block` whose caption holds the same with `[#c]_`: neither inner note is printed (at 480pt only one). Origin: Typst 0.15.2 itself drops a footnote inside a footnote there (plain Typst without typsphinx: 12 of 130 positions), and a note cited in a plain paragraph of a footnote body is lost in the same way, at 2ede8b1ba75561c991a9ab34475ba8d4a161055d too. So this milestone did not introduce the defect, and no intent line excepts it
- **Fix direction**: Emit the notes cited in a footnote body behind the outer footnote in the main text, and only refer to them inside: `#footnote[... #footnote(<a>) ...]#place({show footnote: none; [#footnote[...]<a>]})`, the form that captions already use. In plain Typst it lost no note at 130 of 130 positions where the nested form lost 12. Add a gate case with a block in a footnote body at several positions near the end of a page. Alternatively the user can except nested notes at the end of a page through a correction of the intent
