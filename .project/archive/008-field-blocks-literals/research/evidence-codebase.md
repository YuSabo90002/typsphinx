# Evidence — codebase

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-27
Checks run: all in the assigned sidecar or in scratch copies of `700a17509ee623ea964ef03699f7ba7c86a25071` (called HEAD), `LC_ALL=C`, Python 3.14, Sphinx 9.1.1, docutils 0.22.4, myst-parser 5.2.0, typst-py 0.15.2
- `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked` → succeeded
- Probe BLOCKS: 58 descriptions (single blocks, mixes, paragraphs) x 8 places = 464 projects → HEAD: 237 abort; prototype: 0 abort
- Probe FIELDS: 37 projects (domains, field types, autodoc, napoleon, typehints, MyST) → at HEAD every single field with a block in its paragraph aborts; the 24 rebuilt on the prototype all build
- Probe WRAP: 71 projects with a line end or spaces in a literal or similar → prototype: only `parsed-literal` keeps line ends
- Probe LITERAL: 294 projects (extension-made literals x 14 places) → HEAD: 132 abort; prototype: 0; an earlier set of 266 built completely at `9635b66f`
- Probe PLACES: 22 containers, each with one `:param:` that has text, notes, image, list and admonition → HEAD: 22 abort; prototype: all complete; `typst` writes the same `.typ` as `typstpdf`
- Probe PAGE END: 3 pages x 40 positions → prototype: each note, item and paragraph printed once, 120 of 120
- Probe BYTES: 204 projects (`tests/fixtures`, `tests/roots`, `examples`, `docs/source`), 1002 `.typ` files → 6 differ. 24 projects do not build standalone in either version and were not compared
- Whole suite on the prototype, `ls tests/test_*.py | LC_ALL=C xargs -P 4 -n 25 <sidecar venv>/python -m pytest -q -p no:cacheprovider`, in a clone with history → 3748 passed, 7 skipped, 0 failed
- ruff, black and mypy pass on the prototype. The whole suite was not run on unchanged HEAD

Prototype: `/tmp/m008-inspect/prototype.patch` (applies to HEAD, `translator.py` only, 101 added, 8 removed). Picture: `/tmp/m008-inspect/param.png`.

## Map

- **Stack**: Python >=3.12, Sphinx, docutils, typst-py; uv, tox, black, ruff, mypy. Package version 1.0.0.
- **Entry points**: `sphinx.builders` entry points `typst` and `typstpdf`; `typsphinx/__init__.py` `setup(app)`.
- **Architecture**: `builder.py` writes files and compiles PDFs; `writer.py` writes one content file per document and a wrapper per `typst_documents` entry; `translator.py` (9705 of 15202 package lines) turns nodes into Typst code. Both builders write the same `.typ`.
- **Conventions**: `visit_*`/`depart_*` pairs with state in instance attributes. State that a footnote body can overwrite goes into `_CONTAINER_START` or `_CONTAINER_SLOTS`. Where Typst needs one expression, a "concat context" joins the pieces with `+`. Children can be printed from a copied parent, because other builders use the same document tree. Tests are mostly `tests/test_*_gate.py`. Fixes get an entry under `## [Unreleased]` / `### Fixed` in `CHANGELOG.md`.
- **Maturity**: released 1.0.0; 207 test modules.
- **Recent activity**: M001-M007 were rendering fixes in `translator.py`, unreleased so far.

## Finding: #249 — Sphinx puts blocks into a paragraph, and the field body joins everything with `+`

- **Claim**: For a field with one entry Sphinx makes `field_body > paragraph > [literal_strong, " – ", paragraph, bullet_list, paragraph]`. `visit_field_body` turns on the `+` context for a body with one paragraph, and `visit_paragraph` skips `par()` there. Block visitors do not write `+`, so the code is `text("One of")list({ + text("a") })`. The context also stays on inside the list.
- **Source**: `translator.py` 9145 `visit_field_body`, 1738 `visit_paragraph`; `sphinx/util/docfields.py` `make_field` of `Field`, `GroupedField`, `TypedField`; probe FIELDS.
- **Confidence**: high

| Source | Document tree | HEAD |
|---|---|---|
| One `:param:`, with type in the field or in `:type:`; `:keyword:`, `:ivar:`, `:returns:`, `:rtype:`, `:raises:` | blocks in the paragraph | **abort** |
| Two parameters, two `:raises:` | list, blocks in the paragraph of the item | works |
| C++ `param`, `tparam`, `throws`; C `retval`, `returns`; JS `throws` | blocks in the paragraph | **abort** |
| C and JS `param` | always a list | works |
| Field that the domain does not know, `rst:directive`, `confval`, plain field list | blocks directly in the body | works |
| `:meta:` | removed | nothing printed |
| autodoc docstring, napoleon Google and NumPy, `autodoc_typehints="description"`, sphinx-autodoc-typehints, MyST | as above | **abort** |

- **Why it matters here**: "single" means the shape of the tree, not the number of fields: a C `:param:` works, a C `:returns:` does not.

## Finding: Several paragraphs are joined without a space, silently

- **Claim**: Same cause, but exit 0 and no warning. Confirmed at HEAD.
- **Source**: probes BLOCKS and FIELDS.
- **Confidence**: high

| Description | HEAD | Prototype |
|---|---|---|
| `:param x:` PRE, second | `x – PREsecond` | two paragraphs |
| `:returns:` | `PREsecond` | two paragraphs |
| `:raises E:` | `E – PREsecond` | two paragraphs |
| Three paragraphs | `PREsecondthird em` | three paragraphs |
| Paragraphs with emphasis, literal, bold | `PREem lit secondbold third` | separate, markup kept |
| Paragraphs behind a list | **abort** | separate |
| `versionadded`, `deprecated`, `only`, `container`, `compound`, indented text | joined to the text in front | on their own lines |
| Second paragraph with a target in front of it | joined | separate, link works |

- **Why it matters here**: this changes documents that build today. #249 does not name it, so the criterion should.

## Finding: Nearly every other block aborts, and the prototype prints it

- **Claim**: At HEAD 38 of 58 descriptions abort in a single `:param:`, `:returns:` or `:raises:`, 37 when the block comes first, 46 in a paragraph that an extension fills by hand. With two parameters it is 1 of 58, in an ordinary field 1 of 58.
- **Source**: probe BLOCKS; text order, images and links checked.
- **Confidence**: high

| Kind | HEAD, one parameter | Prototype |
|---|---|---|
| Bullet, enumerated, definition, option, field list, nested lists, `hlist` | abort | as with two parameters |
| Literal block, `code-block` with and without caption, doctest | abort | same |
| Math with and without label, figure, table with and without title, graphviz | abort | same |
| Admonitions with and without title, `seealso`, line block, epigraph, glossary, acks, production list | abort | same |
| Rubric | abort | on its own line; with two parameters HEAD glues it to the text |
| Nested function description | abort | same |
| Target in front of a list, note in a list, several blocks, text after a block | abort | same, links work, note once |
| `image` directive or raw Typst block after text | on the text line | on its own line |
| Comment, raw HTML | nothing printed | the same |
| Topic | docutils error: not allowed here | the same |
| Only an image | dropped by Sphinx before any builder | the same |

The aborts with two parameters and in an ordinary field are a nested function that itself has a single `:param:` with a list. They go away as well.
- **Why it matters here**: the kinds do not need separate handling. One split of the paragraph covers all.

## Finding: The recommended look keeps the first paragraph on the line of the label

- **Claim**: `Parameters: x – One of these values:` with the blocks below, at the left edge of the field.
- **Source**: `/tmp/m008-inspect/param.png`; rendered pages of 18 kinds next to the same kind with two parameters; HTML and LaTeX source written by Sphinx.
- **Confidence**: high

| Look | For | Against |
|---|---|---|
| **First paragraph beside the label, rest below** | one-paragraph descriptions already look like this; LaTeX joins the text the same way | an item with two parameters looks different |
| Everything below the label, as an ordinary field does | same as unknown fields | the name moves when a second paragraph is added |
| A bullet item, as with two parameters | same as two | a list with one item, which Sphinx avoids on purpose |

With two parameters HEAD prints `x –` on one line and `One of` below it. The HTML source has a paragraph inside a paragraph, which browsers also show on two lines; LaTeX prints `x – One of`. The prototype leaves this as it is.
- **Why it matters here**: only the first line is a choice. Width, spacing and order of the blocks match the form with two parameters.

## Finding: The fix is one split of a paragraph that holds blocks

- **Claim**: `visit_paragraph` splits such a paragraph into paragraphs and blocks and prints them in order. In a field body the text in front and the first paragraph stay in the `+` context, and the context is off for the rest.
- **Source**: prototype `_is_block`, `_paragraph_parts`, `_add_field_parts`.
- **Confidence**: high

- An ordinary paragraph with blocks, made by another extension, aborts today (`par({text("PRE")list(...)})`). The same split fixes it. No example from docutils, MyST or a common extension is known; this was not searched widely.
- By reading, no other `+` context (term, link, attribution, field name, production, parameter) is meant to hold blocks.
- With two parameters the split changes 3 of 58 descriptions: an image or raw Typst block now stands on its own line.

Easy to get wrong:
- What counts as a block. `graphviz` and `inheritance_diagram` are inline by class but print blocks. Icon nodes of extensions can be `nodes.General`, a block by class, although they belong in the text. The prototype asks whether the translator class has a visitor for the node and leaves unknown nodes in the line; icons with and without their own Typst visitor are tried.
- The children must keep their parent, because other builders use the same tree.
- A target in front of the first paragraph needs the inline form of the anchor.
- The context has to be on again before the field ends; the gap to the next field depends on it.
- **Why it matters here**: the obvious fix, a `+` in front of each block, would touch many visitors.

## Finding: #250 — a plain literal reaches `raw()` with its line ends

- **Claim**: `visit_literal` writes `node.astext()`; Typst starts a new line at each line end. The markup path already replaces them.
- **Source**: `translator.py` 2571; probe WRAP.
- **Confidence**: high

| Checked | HEAD | Prototype |
|---|---|---|
| Paragraph, list item, table cell, header cell, figure caption, legend, table title, admonition and its title, footnote, citation, definition, glossary, option, rubric, `centered`, attribution, line block, acks, version directive, substitution | break | space |
| `:param:`, `:returns:`, autodoc docstrings | break | space |
| `:samp:`/`:file:` without a variable, `:code:` with and without language, `:kbd:`, `:option:`, `:regexp:`, `:class:`, `:envvar:`, `:token:`, `:download:`, link text of `:py:class:` | break | space |
| **`:program:`, `:command:`, `:mimetype:`, a wrapped `:type:`** (`visit_literal_strong`, `visit_literal_emphasis`) | break | space |
| **Wrapped plain `:caption:` of a code block** (`_code_figure`) | break | space |
| `:samp:` with a variable, `:guilabel:`, `:menuselection:`, `:abbr:`, `:math:`, emphasis, link | space | the same |
| MyST code spans, in a heading, a link and a list | space; the parser does it | the same |
| `parsed-literal` with a literal or `:samp:` over two lines | break | break, as it should |
| CR LF source; U+0085, U+2028 | break | space |
| `x   y` | three spaces | three spaces |
| Tab | spaces, from docutils | the same |
| Spaces in front of the line end | removed by docutils | one space |

A heading cannot wrap in reST; neither can a term. HTML keeps runs of spaces in a literal (non-breaking spaces) and leaves a line end as it is, which a browser shows as a space. The LaTeX source has both unchanged, and TeX prints one space. So replacing only the line end matches HTML.
- **Why it matters here**: the two bold rows are not inline literals by node type; fixing only `visit_literal` leaves them.

## Finding: #250 changes six emitted files of the repository

- **Claim**: 9 lines change, all from a line end to a space.
- **Source**: probe BYTES.
- **Confidence**: high

| File | Lines |
|---|---|
| `tests/fixtures/`: `desc_signature_siblings_render_gate`, `duplicate_include_label_render_gate`, `figure_length_render_gate`, `nested_figure_render_gate`, `params_exclusivity_gate/zero_params_default` | 1 each |
| `docs/source/api/index`, from docstrings of the package | 4 |

The `.rst` pages of `docs/source` have no wrapped literal. `examples` do not change. Parts (a) and (c) change no file, so no fixture covers them.
- **Why it matters here**: the project's own API pages improve, and no test pins these lines.

## Finding: The recursion comes from `raw()` inside a literal, not from notes

- **Claim**: `_add_literal_with_markup` prints the content through a local rule on `raw.line`. A second `raw()` in that content runs the rule again without end. This holds for a literal, `literal_strong`, a link with a literal and raw Typst with code.
- **Source**: `translator.py` 2665; probe LITERAL.
- **Confidence**: high for the literal, medium for "never with notes"

| Extension-made literal holds | `9635b66f` | HEAD | Prototype |
|---|---|---|---|
| A literal, also alone or with the same text | works | **abort** | works |
| Two levels with a plain literal inside | works | **abort** | works |
| Link with a literal; image and literal | text only | **abort** | link and image shown |
| Raw Typst with code | source printed | **abort** | runs |
| A `:samp:`-like literal | works, upright | works, inner part smaller | works, normal size |
| **Note with a literal, `:samp:`, code block, `parsed-literal`, only literals, or another note** | works | **works** | works |
| Formula | source printed | works | works |

The review of the last milestone also names a literal with a note that has a literal. This did not abort in any of 98 projects (7 notes, 14 places). Typst lays out the note outside of the rule. The reviewer's own project was not available.
- **Why it matters here**: a criterion about notes would pass without a change. Keep it as a check, not as the defect.

## Finding: Inside a literal, code has to be `text()`

- **Claim**: The outer `raw()` already sets the font. Writing an inner literal as `text()` removes the recursion and keeps the code of `:samp:` unchanged.
- **Source**: forms compared in plain Typst, probe LITERAL, nine literals rendered with four templates.
- **Confidence**: high

| Form | Aborts | Look |
|---|---|---|
| Rule only for its own text, as the review suggests | **still aborts** when inner and outer text are the same | inner code smaller |
| Rule that switches itself off inside (`show raw.line: it => it.body`) | none | inner code smaller, 64% instead of 80% of the text size |
| **`text()` for the inner code** | none | same size, one box, italics kept |

- Kept: one `raw` for a template that boxes inline code; line breaking; heading and contents page; table header; templates that rebuild from `it.text`.
- Raw Typst inside a literal still needs the second form; the prototype adds it only there.
- Limit: a template that rebuilds from `it.text` drops a note in the literal, and another mark for that note then aborts with `label ... does not exist`. The code for this case is the same as at HEAD.
- **Why it matters here**: the fix proposed in the review is incomplete.

## Finding: Containers, page ends, builders

- **Claim**: Parts (a) and (b) work in every container tried.
- **Source**: probes PLACES and PAGE END.
- **Confidence**: high

Containers: top level; list item (first, later, nested, enumerated); table cell; header cell of a table over several pages; note; titled admonition; figure legend; footnote body; citation body; definition; glossary; block quote; method in a class; field; option; version directive; `container`; the description of a parameter, alone and next to a second one.

- In the repeated header the text and both images are on each page and each note is printed once.
- Page ends: top level, list item, function with a list in a footnote body. No note lost or doubled.
- `typst` writes the broken code without a message; the user sees the abort when compiling.
- PDF/UA and PDF/A export were not tried.
- **Why it matters here**: lessons 002 and 006 ask for this list up front.

## Finding: Other defects near these visitors

- **Claim**: Four things were found that the prototype does not change.
- **Source**: a probe of 10 small projects at HEAD, probe BLOCKS.
- **Confidence**: high

| Construct | Result at HEAD |
|---|---|
| Rubric after text in a list item | glued to the text: `PRERr` |
| Raw Typst block after text in a list item | glued to the text: `PRERAW` |
| Raw Typst block at the end of an ordinary field | glued to the next label: `RAWb: x` |
| Two parameters with several paragraphs | `x –` stands alone on its line |

- **Why it matters here**: nothing is lost and nothing aborts, so these can wait.

## Finding: Tests and CHANGELOG

- **Claim**: No existing assertion has to change.
- **Source**: suite run on the prototype, `grep`.
- **Confidence**: high
- **Why it matters here**:
  - Pinned output that has to stay: `tests/test_field_body_typography_render_gate.py` 475-527 (one parameter without `par()`, two as a list), `tests/test_terms_acks_samp_render_gate.py` 1302-1320 (code of `:samp:`, number of rules).
  - Extend `tests/test_container_markup_render_gate.py` (`INLINE_CONTAINERS` 283 has `param` with inline content only: add blocks), `tests/test_paragraph_soft_newline_render_gate.py` (add literals) and `tests/test_terms_acks_samp_render_gate.py` (literal in literal, boxes at 1282), or put all into one new gate.
  - Missing today: a block or a second paragraph in a single field, wrapped literals, nested literals.
  - `CHANGELOG.md` `[Unreleased]`: no sentence is wrong. "... in field and `:param:` descriptions ..." speaks of inline markup and stays. (a) and (b) are in 1.0.0 and get entries with their issue numbers. (c) was never released and needs no entry. The entry for (a) should say that paragraphs were joined and that page breaks can change.

## Finding: Size and grouping

- **Claim**: All three fit into one deliverable-sized task.
- **Source**: prototype, comments and docstrings included.
- **Confidence**: medium (sizes)

| Part | Added lines, about |
|---|---|
| (a) | 75 |
| (b) | 6 |
| (c) | 20 |

- **Why it matters here**: all parts edit `translator.py`, (a) and (b) also `CHANGELOG.md`, and (b) and (c) edit the same function. Two tasks that run at the same time may not share a file. Suggested: one task, one wave.

Risks:
- The font size of a nested literal has to be checked in a gate; the text is the same with the smaller form.
- Joined text has to be checked with its separator; a check for each word alone passes at HEAD.
- Documents with several paragraphs in a single field get longer, and page breaks move.
- An extension node with a block base class stays in the line; one that prints a block there still aborts, as today.

## Apparent intent

- Inference: the owner wants every construct to survive in every container before the next release — based on M001-M007 and the issues filed from their inspections.
- Inference: the single field was designed for one paragraph of text — based on the docstring of `visit_field_body`, which calls it always exactly one paragraph.

## Open questions for define

- Look of a single field with blocks: first paragraph beside the label, or everything below it? Recommended: beside the label. Descriptions with one paragraph already look like this, and LaTeX does the same.
- Two parameters: also join `x –` and the first paragraph? Recommended: no. It works today, and joining would change existing documents.
- Name the joined paragraphs in the criterion for (a)? Recommended: yes. The defect is silent and has the same cause and fix.
- Include paragraphs with blocks that another extension makes? Recommended: yes. They take the same code path and cost about 3 lines.
- (b): also `:program:`, `:command:`, `:mimetype:`, wrapped types and code captions? Recommended: yes. It is the same visible defect and two more lines.
- Rubric and raw Typst glued to the text in list items and fields: include, or file an issue? Recommended: file an issue. Nothing is lost, and the cause is another one.

## Blocked areas

- The abort with a note in a literal, named in the review, could not be reproduced; its project was not available.
- Windows and macOS: not run.
- Real extensions that put markup into a literal, or blocks into a paragraph: none was at hand; the nodes were made in scratch projects.
