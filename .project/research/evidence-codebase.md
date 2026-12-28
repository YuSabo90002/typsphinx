# Evidence — codebase

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-28 (HEAD b69e5a1f6cab3e8d9f117aa4d5670565b0853893; all line numbers are at this commit)
Checks run (all in the verify sidecar):
- `uv sync --extra dev --extra docs` → ok (CPython 3.14.4, Sphinx 9.1.1, docutils 0.22.4, typst-py 0.15.2, pypdf 7.3.1)
- `LC_ALL=C uv run pytest -q -n 4 --dist loadfile` on test_translator, test_repeated_content_render_gate, test_container_markup_render_gate, test_desc_rubric_decoupling_render_gate, test_list_item_nested_block_render_gate, test_nested_table_render_gate, test_table_in_list_item_render_gate, test_remaining_nodes_render_gate → 1014 passed, 18 s
- `ruff check typsphinx tests`, `black --check typsphinx tests`, `mypy typsphinx/` → clean
- Full suite not run (instructed)
- Scratch projects built with `python -m sphinx -b typstpdf`, PDF text read with pypdf. Unless noted, tables have 90–100 body rows. "Probe" below means these builds.

## Map

- **Stack**: Python ≥3.12; sphinx ≥9.1,<10; docutils ≥0.21,<0.23; typst ≥0.15,<0.16; version 1.0.1; setuptools, uv, tox. Default Typst packages in `typsphinx/typst_deps.py` (codly 2.0.0, codly-languages 0.1.10, mitex 0.2.8, gentle-clues 1.3.3, diagraph 0.3.8).
- **Entry points**: Sphinx builders `typst` and `typstpdf`; `typsphinx/__init__.py` `setup()`.
- **Architecture**: doctree → `TypstTranslator` (`translator.py`, 9982 lines) → content `.typ` per document; one wrapper `.typ` per `typst_documents` entry applies the template and `#include`s the content; `pdf.py` compiles the wrapper. Output is Typst code mode inside `#{ ... }`; nested parts are captured by swapping `self.body`. Both defects live in `translator.py` only.
- **Conventions**: black 88, ruff, mypy; visitor pairs `visit_*`/`depart_*`; state in instance flags with save/restore; Sphinx-project gates in `tests/test_*_gate.py`, unit tests in `tests/test_translator.py`; changelog entries in user words under `## [Unreleased]`, with issue links; commit subjects `T00N: ...` or `fix: ...`.
- **Maturity**: mature; 163 `*gate.py` test files; CI for PR #261 passed (`gh pr checks 261`); the CI run on `main` for its merge was still in progress when read.
- **Recent activity**: last 100 commits are 2026-12-26 to 28 (M005–M012 and PR #261); most-touched product files are `translator.py` and `CHANGELOG.md`.

# Part (a): numbered things in a repeated table header (#243)

## Finding: #243 reproduces for figures and for captioned code

- **Claim**: With 90 body rows and the bundled template (table on 3 pages), the header shows `Figure 1/2/3: In the header` and the next figure is `Figure 4: After the table`. The same for code: `Listing 1/2/3`, then `Listing 4`. No warning.
- **Source**: probe `i_fig`, `i_code`. Emitted Typst (`:name: hf` on the figure):

  ```typst
  [#metadata(none)<index:hf>]
  table(
    columns: (50fr, 50fr),
    table.header(
      {[#figure(
    image("g.png"),
    caption: {text("In the header")}
  )]},
      {par({text("two")})},
    ),
    {par({text("row")})},
    ...
  )

  [#figure(
    image("g.png"),
    caption: {text("After the table")}
  ) <index:af>]
  ```

  Code cell: `{figure(codly.new(raw("x = 1", block: true, lang: "python"), number-enabled: false), caption: text("In the header"), kind: raw)},`
- **Confidence**: high
- **Why it matters here**: the shift is (pages − 1) per header figure. A header with two figures on 5 pages printed 1,2 / 3,4 / … / 9,10, then 11.

## Finding: References disagree with the printed numbers

- **Claim**: `:numref:` and `:eq:` text is static and comes from Sphinx. In the probe it says `Fig. 1 Fig. 2` (figures) and `Listing 1 Listing 2` (code), while the PDF prints Figure 4 / Listing 4 after the table.
- **Source**: probe `i_fig`, `i_code`: `link(<index:af>, text("Fig. 2"))`
- **Confidence**: high
- **Why it matters here**: Sphinx's own number (each header item counted once) is an observable target for a criterion.

## Finding: What is and is not affected (measured)

- **Claim**: Anything that steps a Typst counter in the header is affected; typsphinx itself produces three such counters (figure kinds image, table, raw).

  | Header content | Printed in header, per page | Next item after table | Affected |
  |---|---|---|---|
  | captioned figure (also with legend, inside a note, with a footnote in the caption) | Figure 1…5 | Figure 6 | yes |
  | figure without caption | nothing visible | Figure 6 | yes, invisible |
  | captioned `graphviz` | Figure 1…6 | Figure 7 | yes |
  | captioned code block | Listing 1…5 | Listing 6 | yes |
  | nested captioned table | Table 1…5 | Table 6 | yes |
  | nested table without caption | – | Table 1 | no |
  | nested table whose own header has the figure | Figure 1…3 (3 pages) | Figure 4 | yes |
  | `math` with `:label:`, bundled template | no number printed | no number printed | no |
  | same, template with `set math.equation(numbering: "(1)")` | (1)(2)(3) | (4), while `:eq:` prints (2) | yes |
  | raw Typst `math.equation(numbering: …)` | (1)…(5) | (6) | yes |
  | raw Typst `counter("u").step()` | 1…4 | 5 | yes |
  | raw Typst `heading(numbering: "1.")` | 1.…5. | 6. | yes; the contents list shows it 5 times |
  | footnote | mark 1 on each page, note once | 2 | no (fixed in M005) |
  | enumerated list, rubric, `todo` | same on each page | – | no |

  No reST heading can stand in a cell; `topic` in a cell is rejected by docutils, so it was not measured.
- **Source**: probe project `a` (25 documents, 20 × 15 cm pages, mostly 5 pages per table), `i_eq`, `i_eqdef`, `x_nest`
- **Confidence**: high
- **Why it matters here**: the issue names figures and code only. The 1.0.1 changelog (`CHANGELOG.md:103`) already names "figure, table or code block". Equations and raw Typst depend on user template or user code.

## Finding: Lists of figures also show the header item once per page

- **Claim**: With a user template that prints `outline(target: figure.where(kind: …))`, a header figure on 5 pages is listed 5 times (`Figure 1 HdrFig … 1`, `Figure 2 HdrFig … 2`, …). Same for the lists of tables and of code blocks.
- **Source**: probe project `a`
- **Confidence**: high
- **Why it matters here**: not in the issue text. Correct numbers alone do not say what the list shows; the criterion must say it or exclude it. The bundled template prints no such list (`templates/base.typ`).

## Finding: Table shapes and routes that reach the defect

- **Claim**: All of these are affected: `list-table`, grid table, two header rows, a table inside a body cell that itself spans pages (`x_nestbody`: 1,2,3 then 4), a figure in a document that is included later (`x_mdoc`: Figure 4 in the second document), several long tables in a row (`x_dup`: 1–3, 4–6, then 7), and a table that contains a Graphviz diagram. Not affected: a figure in a body row, a one-page table.
- **Source**: probes `a/grid`, `i_two`, `x_nestbody`, `x_mdoc`, `x_dup`, `a/dgtable`, `a/bodyfig`, `a/short`
- **Confidence**: high
- **Why it matters here**: there are two emission routes for the header. Plain: `depart_table`, `translator.py:5613` (`table.header(` + one cell per line). With a diagram anywhere in the table: `_table_with_diagram_room`, `translator.py:8472`, binds the header cells to `typsphinx-header`, uses them in `measure(...)` and then emits `table.header(repeat: typsphinx-repeat, ..typsphinx-header)`.

## Finding: A captioned outer table is affected only if the template makes figures breakable

- **Claim**: A captioned table is emitted as `figure(table(…), caption: …, kind: table)`. With the bundled template the figure does not break: the header prints once, so the numbers are right, but 100 rows overflow one page. With `show figure: set block(breakable: true)` it breaks and shows Figure 1/2/3, then Figure 4; the outer table stays Table 1 and the next is Table 2.
- **Source**: probes `a/captable`, `i_capbreak`
- **Confidence**: high
- **Why it matters here**: a test of a captioned long table needs a template with breakable figures. The overflow is separate, existing behaviour.

## Finding: Where numbers come from

- **Claim**: typsphinx writes no counter code. All numbers are Typst's automatic `figure` numbers: `depart_figure` (`translator.py:4313`; `[#figure(…)]`, optional `<label>`, optional `block(width: …)`), `_fitted_captioned_diagram` (captioned graphviz, inside the same `figure(`), `_code_figure` (`:3406`, `kind: raw`), `depart_table` (`:5556`, `kind: table`). `visit_math_block` (`:7622`) emits `mitex(...)` or `$ … $` with a metadata anchor and no number.
- **Source**: the lines named; no `counter(` in emitted code under `typsphinx/`
- **Confidence**: high
- **Why it matters here**: there is no central place that numbers things. `_open_repeated`/`_collected` is the only existing "are we in repeated content" state.

## Finding: Typst already counts uncaptioned figures, unlike Sphinx

- **Claim**: One uncaptioned figure followed by a captioned one, no table: the PDF prints `Figure 2: After the table`, while `:numref:` says `Fig. 1`.
- **Source**: probe `x_nocap`
- **Confidence**: high
- **Why it matters here**: a separate mismatch that also exists without tables. It must not be mistaken for a failed fix of #243 when a probe header holds an uncaptioned figure.

## Finding: How #237 (M005) was solved

- **Claim**: Content that Typst lays out repeatedly is bracketed by `_open_repeated()` / `_close_repeated()` (`translator.py:1093`, `:1103`; block comment above them). In between, every label writer asks `_collect_label()` (`:1119`) and notes go to the same list. The collected labels and notes are written once outside, by `_collected_code()` (`:1158`), as `[#metadata(none)<label>]` and as `show footnote: none` + `footnote`. The header opens in `visit_thead` (`:5806`) and closes in `depart_thead`, into `_header_labels`; `depart_table` writes them directly before the table (`before_table=True`, no `place()`), so that they are on the page where the table starts. Nested repeated content hands its list to the outer one. Section titles, table captions and figure/code captions use the same bracket.
- **Source**: `translator.py:1053-1190, 5806-5830, 5613-5650`; `.project/archive/005-repeated-content-labels/`
- **Confidence**: high
- **Why it matters here**: `self._collected is not None` is true in the header, but also in headings and captions, so it does not mean "header" by itself; `in_thead` is reset for a nested table (`visit_table`) although that table is still in repeated content. In the header, a figure's own label is not on the figure but on metadata before the table. M005 INTENT.md:113 put #243 out of scope deliberately.

## Finding: Tests that touch the header output

- **Claim**: `table.header` text is asserted in `tests/test_container_markup_render_gate.py`, `test_nested_table_render_gate.py`, `test_table_in_list_item_render_gate.py` and `test_translator.py`. `test_repeated_content_render_gate.py` builds header tables on 1 and 3 pages with `list-table`, grid and MyST, and has `test_nothing_is_written_next_to_content_without_labels`, which pins that a header without labels gets nothing beside the table (`"{\ntable(" not in code`). A search for `Figure/Listing/Table <digit>` in the repeated-content, container-markup, graphviz-fit and literal-markup gates found no pinned header number.
- **Source**: grep over `tests/`
- **Confidence**: medium (grep, not a trial change)
- **Why it matters here**: extra code beside or inside every header would change pinned bytes; the repeated-content gate has the helpers to reuse.

# Part (b): rubric and raw Typst blocks on the same line (rest of #252)

## Finding: The remainder reproduces in a container in a list item

- **Claim**: The PDF prints `A3 inner.` and `A3HEAD` at the same height (y = 725.2 for both) and `After.Raw content`. The two direct-child cases of the issue print on their own lines.
- **Source**: probe `x_a3`. Emitted:

  ```typst
  text("A3 inner.")

  strong({text("A3HEAD")})

  linebreak()

  parbreak()

  text("After.")
  [Raw content]
  ```

  Direct child of the list item, after PR #261: `text("Text in an item.")`, `parbreak()`, `strong({text("Heading")})`.
- **Confidence**: high
- **Why it matters here**: the only difference is the `parbreak()`.

## Finding: The rule in PR #261 is `isinstance(node.parent, nodes.list_item)`

- **Claim**: `_start_list_item_block` (`translator.py:1218`) is called from `visit_rubric` (`:9572`, before the anchors) and `visit_raw` (`:2167`, only for non-empty Typst). It calls `_emit_forced_break("parbreak()")` if the parent is a `list_item` and `list_item_needs_separator` is set. Its comment says why it is limited: inline raw roles use the same separator machinery.
- **Source**: `translator.py:1218-1223`; commit ee654766
- **Confidence**: high
- **Why it matters here**: a raw role or raw substitution in a paragraph must stay in the line. Measured today, in a container in a list item: `A ROLE b em SUB c` on one line, correct (probe `x_inl`).

## Finding: The defect is in every wrapper, not only `container`

- **Claim**: Body `AAA. / rubric HEAD / BBB. / raw typst RAWX / CCC` in each wrapper. "Joined" means the PDF prints `AAA.HEAD` and `BBB.RAWX`.

  | Wrapper | At top level | In a list item |
  |---|---|---|
  | none (direct child), `only`, `rst-class` with content, nested list item, footnote body | own lines | own lines |
  | `container`, container in container, `compound` | own lines | **joined** |
  | `py:function`/`py:class` description | own lines | **joined** |
  | block quote, `epigraph` | own lines | **joined** |
  | `note`, `admonition` | own lines | **joined** |
  | `versionadded` with body | own lines | **joined** |
  | definition list, field list, option list, glossary | own lines | **joined** |
  | table cell | own lines | **joined** |
  | figure legend | **joined** | **joined** |
  | custom node without a handler (`unknown_visit`) | **joined** | **joined** |
  | custom node with registered pass-through `typst=` functions | own lines | **joined** |
  | custom node derived from `nodes.inline` that holds blocks | build aborts (see below) | **joined** |

  `topic` and `sidebar` are rejected by docutils inside a list item; at top level both print on own lines.
- **Source**: probe project `b` (documents `top`, `li`), probe `z` (`rst-class`)
- **Confidence**: high
- **Why it matters here**: a fix or a criterion that names only `container` leaves the same defect in about ten other constructs (compare the first lesson in `.project/LESSONS.md`). Figure legends and handler-less custom nodes have it outside of lists too.

## Finding: Why it happens in all of them

- **Claim**: `visit_paragraph` writes `par({…})` normally, but plain `text(…)` with a `parbreak()` *before* it whenever `in_list_item` is true (`translator.py:1841`), and `depart_paragraph` then only sets `list_item_needs_separator` (`:1883`). `in_list_item` stays true for everything below a list item: no wrapper resets it. `strong({…})` and `[…]` are inline for Typst, and a source newline is no break, so they join the text. `visit_legend` (`:4500`) and `unknown_visit` (`:7527`) set `in_list_item = True` themselves, hence the defect outside of lists. Emphasis, strong, titles, references, rubrics and sidebar headings also set it for their inline children (`:1478, 1492, 1681, 2650, 2743, 7172, 7345, 8796, 9626`), where a parbreak would be wrong.
- **Source**: lines named
- **Confidence**: high
- **Why it matters here**: `in_list_item` means "separate siblings by newline", not "is in a list item". Alone it does not tell a block from an inline position. `visit_container` (`:1717`) and `visit_compound` (`:1692`) are pure pass-through; `container` only handles anchors and `literal-block-wrapper`. `only` nodes never reach the translator with their children nested: the children become direct children of the item (measured: works).

## Finding: The wrapper can also stand between text and rubric

- **Claim**: `PRE.` as a paragraph in the item, then a container whose *first* child is the rubric or the raw block, also joins: `PRE.HEAD`, `PRE.RAWX`. A container that ends before a rubric in the item is fine (`AAA.` / `HEAD`).
- **Source**: probe `b`, cases `compoundfirst`, `rawfirst`, `wrapped`
- **Confidence**: high
- **Why it matters here**: the block before the rubric need not be its sibling.

## Finding: Variants of the rubric in a container

- **Claim**: Also joined there: a rubric with a target in front (`AAA. HEAD`; the anchor adds a space), and a rubric after an `index` directive, a comment or a raw HTML block. All these are fine as direct children of the item.
- **Source**: probe `b`, documents `bdirect`, `bcont`
- **Confidence**: high
- **Why it matters here**: nodes that print nothing stand between text and rubric.

## Finding: No other block type tested has the defect

- **Claim**: After text in a list item, both as a direct child and in a container, these start a new line: `centered`, math, `hlist`, line block, field list, option list, `seealso`, code block, production list, `acks`, `versionadded`, definition list, table, an `image` directive (image position read from the PDF), and a paragraph that holds only a raw substitution or starts with a raw role.
- **Source**: probe `b`, documents `bdirect`, `bcont`; probe `z` (image)
- **Confidence**: high
- **Why it matters here**: the scope is rubric and raw only. `contents` and transitions were not measured.

## Finding: Helpers that already decide "block or inline"

- **Claim**: `_is_inline(node)` (`translator.py:6016`) says whether an image or raw node stands in a line of text, from the document tree, with exceptions for references and `versionmodified`; `visit_raw` already uses it (`:2175`). `_begins_with_text(node)` (`:2081`) finds a rubric or raw block at the start of a container/compound and is used only for split field paragraphs, which emit `parbreak()` themselves (`:2053`, `:2065`).
- **Source**: lines named
- **Confidence**: high
- **Why it matters here**: `_is_inline` and the split-field path already touch the same nodes; a changed rule can produce a second `parbreak()` there.

## Finding: Pinned output for this path

- **Claim**: PR #261 changed `tests/fixtures/desc_rubric_decoupling_render_gate/golden.typ` (one extra `parbreak()` before the anchored rubric in a list item) and added the unit test `test_list_item_block_after_text` in `tests/test_translator.py` (direct children only, asserts Typst text, no PDF). There is no PDF gate for #252.
- **Source**: `git show ee654766 -- tests`
- **Confidence**: high
- **Why it matters here**: `test_rubric_strong_nesting_render_gate.py`, `test_container_markup_render_gate.py` and `test_field_blocks_literals_render_gate.py` also cover rubrics or raw blocks in wrappers and are the likely places for changed bytes (by topic, not tried).

## Finding: Separate defect: inline-derived custom node with blocks aborts at top level

- **Claim**: A custom node class derived from `nodes.inline`, without a typst handler, that holds a raw Typst block followed by a paragraph emits `[RAWX]par({text("CCC end")})` and the build stops with `expected semicolon or line break`.
- **Source**: probe `b`, case `unkinl` at top level
- **Confidence**: high
- **Why it matters here**: rare and not part of #252; noted so that it is not mistaken for a regression.

# Part (c): changelog

## Finding: Nothing in the changelog covers #261 yet

- **Claim**: `## [Unreleased]` (`CHANGELOG.md:8-40`) has the package updates, custom node functions, the install message and documentation corrections. It has no entry for #252/#261 and none for #243. The released 1.0.1 section states the limit of #243 (`CHANGELOG.md:103-105`: "One limit remains: a captioned figure, table or code block in the header row …").
- **Source**: `CHANGELOG.md:8-40, 103-105`
- **Confidence**: high
- **Why it matters here**: PR #261 is an outside contribution (frp769), merged without an entry. #252 is closed on GitHub although the container case remains; #243 is open. Several tests read `CHANGELOG.md` (`test_changelog_extraction.py`, `test_changelog_page_gate.py`, `test_release_1_0_1_docs_gate.py`), so the 1.0.1 text should be expected to be pinned.

## Apparent intent

- Printed numbers should match Sphinx's numbers and references — based on #243's expected behaviour and `:numref:` text taken from Sphinx.
- One mechanism per class of problem rather than one per construct — based on M005's `_open_repeated` and the "names no container covers all" lesson.

## Open questions for define

- (a) Scope: only what typsphinx numbers itself (figures incl. uncaptioned and graphviz, captioned code, nested captioned tables), or also equations numbered by a user template? And raw Typst counters/headings, which are the user's own code?
- (a) Should a list of figures/tables/code in a user template show a header item once? Today it is listed once per page.
- (a) The number on repeated pages: the same number on every page is what the issue expects. Confirm for all kinds.
- (b) Scope: every wrapper in the table above, including figure legends and handler-less custom nodes outside of lists, or only wrappers in list items?
- Uncaptioned figures being counted by Typst but not by Sphinx (`x_nocap`): in scope, new issue, or leave?
- #252 is closed: track the rest under a new issue, or only in the changelog?

## Blocked areas

- `topic` in a table cell, `topic`/`sidebar` in a list item — rejected by docutils, so nothing to measure.
- Full test suite — not run, as instructed.
