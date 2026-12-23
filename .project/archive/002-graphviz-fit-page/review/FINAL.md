# Final Review — typsphinx

Reviewed HEAD: cb8b8aa3bdad4b96843cfa2c9774099421a1f65e
Overall verdict: pass

## Success criteria

### SC1 — In the PDF, a diagram whose natural width is larger than the text width is shown whole: every node is visible, its width is at most the text width, and its proportions are unchanged.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: walkthrough steps 1 and 2: `uv run python -m sphinx -E -b typstpdf /tmp/rf.Rzp6/src /tmp/rf.Rzp6/out` on an own project with 12 long-labelled nodes on one rank, the first magenta and the last cyan; pages rendered to PNG with typst-py, viewed and measured
- **Observed**: exit 0, no Typst warnings. All 12 nodes are visible, from x=72.4 to x=523.1 pt inside the text area (70.9 to 524.4 pt). The first node measures 2.85:1 against 2.83:1 at natural size, equal within a pixel. The translator of 19e35fab shows four nodes and cuts the fifth at the page edge. Other states of the surface: a one-node digraph is drawn at its natural size, pixel-identical to 19e35fab; malformed DOT exits 2 with `Diagraph error: syntax error in line 1`. E1 (SC4), E5 and N1 (SC5) are covered there.
- **Reference**: typsphinx/translator.py:7233, .project/review/wave-1.cycle3.md
- **Finding**: none
- **Fix direction**: none

### SC2 — In the PDF, a too-wide diagram is also shown whole, within the width of its container, in each of these places: with a `:caption:`, in a bullet list item, in a block quote, in an admonition, and in a `list-table` cell.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: walkthrough step 3: `uv run python -m sphinx -E -b typstpdf /tmp/rf.Rzp6/src /tmp/rf.Rzp6/out` with the same diagram in one document per container, text before and after it; pages rendered to PNG, viewed and measured
- **Observed**: exit 0, no Typst warnings. All 12 nodes are visible in every container: caption x=72.4 to 523.1, list item 81.6 to 523.1, quote 83.3 to 512.1, note 84.3 to 512.1 inside its frame, table cell 303.3 to 518.8 inside its borders. The text around each diagram keeps its order. E2 holds.
- **Reference**: typsphinx/translator.py:7233, .project/review/wave-1.cycle3.md
- **Finding**: none
- **Fix direction**: none

### SC3 — In the PDF, a diagram whose natural height is larger than the text height is shown whole on one page, with its proportions unchanged. When it has a `:caption:`, including one that wraps to three lines, the diagram and the whole caption are inside the text area of that same page.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: walkthrough step 4: `uv run python -m sphinx -E -b typstpdf /tmp/rf.Rzp6/src /tmp/rf.Rzp6/out` with a chain of 26 nodes, once plain and once with a caption that wraps to three lines; pages rendered to PNG, viewed and measured, caption positions read with pypdf
- **Observed**: exit 0, no Typst warnings. All 26 nodes are on one page in both documents: plain y=72.7 to 769.2 pt, captioned y=72.5 to 726.3 pt, in a text area of about 70.9 to 771 pt. First and last node have the same size, and their ratio (1.52) is the natural one (1.51) within a pixel. All three caption lines are below the chain on the same page; the last baseline is at the lower edge of the text area (70.9 pt from the page bottom). With 19e35fab the last node is not visible on any page. E3 and N2 hold. Tall diagrams in admonitions, tables, legends and with own clue functions were checked in wave review cycle 3.
- **Reference**: typsphinx/translator.py:7352, .project/review/wave-1.cycle3.md
- **Finding**: none
- **Fix direction**: none

### SC4 — In the PDF, a diagram that fits, including one whose natural size equals the available width or height, has the same size and position as before this milestone. It is never enlarged.

- **Verdict**: met
- **Surface**: typstpdf PDF output
- **Check**: walkthrough step 5: `PYTHONPATH=/tmp/rf.Rzp6/base python -m sphinx -E -b typstpdf /tmp/rf.Rzp6/src /tmp/rf.Rzp6/outbase` with a package copy holding `git show 19e35fab:typsphinx/translator.py`, and the same source with the reviewed HEAD; a small `a -> b` diagram, plain and captioned, and a one-node digraph; all pages compared pixel by pixel with Pillow
- **Observed**: all three pages of both documents are identical, so size and position are unchanged and nothing is enlarged. The exact-width and exact-height cases, and fitting diagrams in containers at many page positions and under template rules, were compared in wave review cycle 3: identical to the version before the milestone, except one bullet-edge pixel of 1 level in list items. E1 and E4 hold. Known non-blocking limits from that review: a template with a global `#set place(float: true)` does not compile when a container holds a diagram, and one that puts an inset or stroke on every block shifts a fitting diagram. That review found that a global rule like the first also breaks other `place` calls, that the second already distorts every diagram in the version before the milestone, and that no page under an ordinary template changes. They do not fail the criterion. The title bar left on the previous page and the longer compile time are outside the criteria.
- **Reference**: .project/review/wave-1.cycle3.md, tests/test_graphviz_fit_render_gate.py
- **Finding**: none
- **Fix direction**: none

### SC5 — `docs/source/user_guide/diagrams.rst` says that a diagram that does not fit is scaled down, that a very large one therefore gets very small text, and that no warning is given. `CHANGELOG.md` has an entry for the change under `## [Unreleased]`.

- **Verdict**: met
- **Check**: `sed -n 50,80p docs/source/user_guide/diagrams.rst; sed -n 5,25p CHANGELOG.md`
- **Observed**: the Size section says that such a diagram is "scaled down until it fits", that "a very large diagram gets very small text, possibly too small to read", and "No warning is given". `### Fixed` under `## [Unreleased]` has the entry. Both match the behaviour seen in the PDFs. E5 and N1 hold.
- **Reference**: docs/source/user_guide/diagrams.rst:57, CHANGELOG.md:11
- **Finding**: none
- **Fix direction**: none

### SC6 — The two stale statements are correct: `CLAUDE.md` no longer says that tests take the `rootdir` fixture to reach `test-basic`, and `typsphinx/templates/README.md` says that the built-in bundle is copied only in builds that use it.

- **Verdict**: met
- **Check**: `sed -n 78,82p CLAUDE.md; cat typsphinx/templates/README.md; grep -rn rootdir tests/*.py`
- **Observed**: CLAUDE.md says a few tests reach `test-basic` by its explicit path and "none takes the `rootdir` fixture"; the search finds only the definition in tests/conftest.py:16. The README says the bundle is copied "in every build where at least one document uses the `"typst"` key" and that other builds do not get a copy.
- **Reference**: CLAUDE.md:80, typsphinx/templates/README.md:3
- **Finding**: none
- **Fix direction**: none
