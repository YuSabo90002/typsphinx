# Evidence — codebase

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-26
Checks run: all in the assigned sidecar or scratch copies of `9635b66f73726bc9a4e9357ef40377c90ffc6deb` (called HEAD), `LC_ALL=C`, Python 3.14, Sphinx 9.1.1, docutils 0.22.4, myst-parser 5.2.0, typst-py 0.15.2
- `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked` → succeeded
- Probe TERMS: 21 projects with terms and definitions → HEAD: 8 abort, 10 more lose content; prototype: all correct
- Probe ACKS: 19 projects, some also through Sphinx's `html` and `latex` builders → HEAD: 3 abort; prototype: all build
- Probe SAMP: 20 projects, plus plain Typst for the forms, 8 template rules and the picture
- Probe PLACES: 21 containers x (glossary, acks, samp paragraph), each with image, note and referenced target → HEAD: none of 63 correct; prototype: 61 correct, 2 abort for a separate reason (`:param:`, below)
- Probe PAGE END: 5 pages with notes x 40 positions → prototype: each note printed once, 200 of 200
- Probe SIBLINGS: 19 constructs with bold, note, image, target and link, 16 others, 22 block kinds in field descriptions
- Probe BYTES: 203 projects (`tests/fixtures`, `examples`, `docs/source`), 999 `.typ` files, HEAD against prototype → 1 file differs, `remaining_nodes_render_gate/acks`
- Whole suite on the prototype, `ls tests/test_*.py | LC_ALL=C xargs -P 4 -n 25 uv run pytest -q -p no:cacheprovider` → 4 failures. `TestAcks::test_single_paragraph_sentences` pins the defect. The other 3 compare release dates with `git log` and fail only because the scratch copy has no history; those files pass in the sidecar at HEAD (58 passed, together with `test_remaining_nodes_render_gate.py`)
- ruff, black and mypy pass on the prototype. The whole suite was not run on unchanged HEAD

Prototype: `/tmp/m007-inspect/prototype.patch` (applies to HEAD, `translator.py` only, 92 added, 26 removed). Picture: `/tmp/m007-inspect/samp.png`.

## Map

- **Stack**: Python >=3.12, Sphinx, docutils, typst-py; uv, tox, black, ruff, mypy. Package version 1.0.0.
- **Entry points**: `sphinx.builders` entry points `typst` and `typstpdf`; `typsphinx/__init__.py` `setup(app)`.
- **Architecture**: `builder.py` writes files and compiles PDFs; `writer.py` writes one content file per document and a wrapper per `typst_documents` entry; `translator.py` (9553 of 15050 package lines) turns nodes into Typst code. Both builders write the same `.typ`.
- **Conventions**: `visit_*`/`depart_*` pairs with state in instance attributes. State that a footnote body can overwrite goes into `_CONTAINER_START` or `_CONTAINER_SLOTS`. Everything that writes a label asks `_collect_label` first. `_capture_inline` (3095) renders inline nodes on their own. Tests are mostly `tests/test_*_gate.py`. Fixes get an entry under `## [Unreleased]` / `### Fixed` in `CHANGELOG.md`.
- **Maturity**: released 1.0.0; 206 test modules.
- **Recent activity**: M001-M006 were rendering fixes in `translator.py`, unreleased so far.

## Finding: #245 — one slot holds the term, and each term overwrites it

- **Claim**: `depart_term` stores the term in `current_term_buffer`; the next term replaces it before `visit_definition` pairs it. The labels, notes, images and links of the earlier terms go with it.
- **Source**: `translator.py` 3482 `visit_term`, 3505 `depart_term`, 3547 `visit_definition`, 3571 `depart_definition`; probe TERMS.
- **Confidence**: high

| Source | HEAD | Prototype |
|---|---|---|
| Glossary, several terms; also `:sorted:`, `term : key`, MyST `{glossary}` | last term only, exit 0, no warning | all terms |
| `:term:` to an earlier term | **abort**, label does not exist | link to the line of that term |
| Earlier term with a note, note not cited elsewhere | note missing | printed once |
| The same note in every term and in the definition | **abort**, label of the note does not exist | one note, a mark at each place |
| Earlier term with target, referenced | **abort** | link works |
| Earlier term with image, link, citation, `:index:`, emphasis, literal | missing | shown |
| Entries without a definition | last term only | all terms |
| Glossary in a glossary, or in a footnote cited in a term | **abort** with a reference | correct |
| **MyST: one term with several definitions**, also with `{.glossary}` | **only the first definition, exit 0, no warning** | all definitions |
| Plain definition list in reST; classifiers | correct | unchanged |

Several terms per item come only from the two glossary directives. docutils 0.22 allows `((term, classifier*)+, definition)` in its content model, but its reST parser does not write it, and neither does the MyST deflist. A classifier in a glossary line is an index key; Sphinx does not print it in any builder.

Sphinx's HTML writes one `<dt>` per term and LaTeX one `\sphinxlineitem` per term, each with its own anchor. Both show each term on its own line above the definition.
- **Why it matters here**: the MyST loss has the same place and size as the issue but is not in it.

## Finding: One `terms.item` per term is the right form for #245

- **Claim**: Earlier terms become items with an empty definition. The page shows the terms directly below each other at the left edge, like HTML.
- **Source**: rendered forms, probe TERMS; the term labels stay as they are.
- **Confidence**: high

| Form | Look |
|---|---|
| `terms.item(t1, {}), terms.item(t2, {..})` | terms at the left edge, long terms wrap with the usual indent |
| `t1 + linebreak() + t2` in one item | **second term is indented like the definition** |
| The same with a negative space | right look, more code |

At a page end the first form can leave the first term or terms on the page before (5 of 30 positions tried), where the third form moves all of them. Today a single term can already be separated from its definition (4 of 30).
- **Why it matters here**: the obvious form, a line break in the term, looks wrong because Typst uses a hanging indent.

## Finding: #246 — `visit_acks` prints `astext()` of each item

- **Claim**: Sphinx's directive accepts exactly one bullet list and wraps it in `addnodes.acks`. `visit_acks` joins `item.astext()` with `, `, adds `.` and skips the children.
- **Source**: `translator.py` 7029; probe ACKS.
- **Confidence**: high

| In an item | HEAD | Prototype |
|---|---|---|
| Strong, emphasis, literal, sub | plain text | styled |
| Link, `:ref:`, citation | text, no link | link |
| Note, once or twice | digit only, note missing | mark, note once |
| Note cited in acks and in text | note printed from the text | the same, links from both |
| Image | substitution name (`img`) | image |
| `:abbr:` | explanation missing | shown |
| Math | LaTeX source (`x^2`) | formula |
| Raw Typst substitution | **source printed** | runs, as in a paragraph |
| Inline target; target before the item; MyST span with id, referenced | **abort** | link works |
| Comment | **its text is printed** | left out |
| Several paragraphs | "Ann more text, Bob." | the same, with markup |
| Nested list | "Ann Sub1 Sub2, Bob." | printed as a list |
| Empty item | ", Bob." | "Bob." |
| Name that ends in a dot | "Bob Jr.." | the same; Sphinx's LaTeX has it too |
| Plain names | "Ann, Bob." | byte-identical |

HTML prints a normal bullet list with all markup. LaTeX, text, man and Texinfo print one sentence from `astext()`; LaTeX loses markup too, although it prints the text of a note inside the sentence.
- **Why it matters here**: Sphinx has no paged output that shows acks correctly, so the form is a decision. The sentence with markup keeps the look of existing documents.

## Finding: #247 — the emphasis node arrives and `visit_literal` drops it

- **Claim**: Sphinx's `EmphasizedLiteral` role gives `literal(role=samp|file)` with `Text` and `emphasis` children. `visit_literal` writes `raw(node.astext())` and skips the children. Escaped braces are already resolved by Sphinx.
- **Source**: `translator.py` 2568; `sphinx/roles.py` `EmphasizedLiteral`; probe SAMP.
- **Confidence**: high

| Checked | Result |
|---|---|
| Heading, contents page, caption, table title, cell, link text, `:ref:` text, substitution, terms, classifier, admonition title, field name and body, rubric, `centered`, topic, sidebar, attribution, line block, footnote, acks, option description, MyST | no emphasis at HEAD; italic in the prototype |
| `parsed-literal` and code captions | italic in the prototype. With the italics taken out, the page is pixel-identical to HEAD for `python`, `bash`, `html`, `c` and no language |
| Several variables; variable first, last or alone; nested and escaped braces | correct, the same split as HTML |
| `:kbd:`, `:option:`, `:regexp:`, `:code:` and similar | text only, nothing lost |
| `:guilabel:`, `:menuselection:`, `:command:`, `:program:`, `:mimetype:` | not literals; unchanged |
| Tokens of a `code` role with a language | plain inline nodes, unchanged |
| Literals of other extensions with links or images inside | same code path, not tried with a real extension |

- **Why it matters here**: Sphinx itself puts markup into a literal only for these two roles.

## Finding: One `raw` with the markup inside is the right form for #247

- **Claim**: A rule that is local to the literal prints the markup in the place of the line, so the literal stays one `raw` element.
- **Source**: `/tmp/m007-inspect/samp.png`; probe SAMP.
- **Confidence**: high

```typst
{
show raw.line: _ => {
text("print ")
emph({text("name")})
}
raw("print name")
}
```

| Form | Default template | Template that boxes inline code | Copied text |
|---|---|---|---|
| **One `raw`, markup inside** | italic visible | one box, same width as today | same |
| `raw() + emph(raw()) + raw()` | the same | **three boxes with gaps** | extra spaces (`name .txt`) |
| Bold instead of italic | clear, but not visible in headings and terms | one box | same |
| Underline | clear everywhere, looks like a link | one box | same |
| Marks `‹name›` | clear with every font | one box | marks are copied too |

| Checked for the recommended form | Result |
|---|---|
| Font | DejaVu Sans Mono Oblique and Bold Oblique are embedded in typst-py, so no system font is needed and CI has them |
| Plain part against today, long literal over three lines | pixel-identical; also with rules that set box, colour, size, font, highlight, or justified text |
| Template rule that rebuilds the literal from `it.text` | works, no italics |
| Template rule on `raw.line` | not applied to these literals |
| Mono font without an italic face; Japanese variable | text correct, no visible italics |
| Literal inside emphasis (MyST) or a classifier | variable upright, the rest italic: Typst toggles |
| Link around it (MyST) | one link area per piece, same address |

Easy to get wrong:
- The rule runs once per line, so line ends in the text have to become spaces; otherwise the content is printed several times.
- In tables, the break points after `.` and `_` have to go into the pieces too. In a narrow column the prototype wraps as today.
- In a `parsed-literal` the existing slices have to be used, not a new `raw()`.
- **Why it matters here**: splitting is the obvious choice and breaks a common template rule.

## Finding: A block in a single `:param:` description aborts the build

- **Claim**: When a function has one `:param:`, or a `:returns:` or `:raises:`, and its description holds a list, code block, note, table, figure, definition list, math, line block or similar, the PDF build fails with `expected semicolon or line break`. 16 of 22 block kinds tried abort. Two parameters or an ordinary field work.
- **Source**: probe SIBLINGS; the same at tag `v1.0.0`. Sphinx moves the blocks into the paragraph of the field, and `visit_field_body` (8993) joins everything there with `+`: `text("pre")list({ + text("a") })`.
- **Confidence**: high
- **Why it matters here**: the most important extra finding. Such docstrings are common with autodoc, and no open issue names it. It also causes the only 2 failures of the prototype in probe PLACES. Not prototyped.

```rst
.. py:function:: f(x)

   :param x: One of

      * a
      * b
```

## Finding: Other losses near these visitors

- **Claim**: Apart from the three issues, four things were found; the rest is complete.
- **Source**: probe SIBLINGS.
- **Confidence**: high

| Construct | Result at HEAD |
|---|---|
| Blocks in a single `:param:`, `:returns:`, `:raises:` | abort, see above |
| MyST term with several definitions | later definitions missing, no warning |
| A literal that wraps in the source, ` ``x⏎y`` ` | **hard line break in the PDF**; HTML shows a space. `:samp:` without a variable too |
| Comment in acks | printed |
| `hlist`, `centered`, `seealso`, rubric, option descriptions and strings, `deprecated`, classifier, term, field name, topic, attribution, line block, epigraph, compound, container, `only`, table title | nothing lost |
| Production lists, `option`, `confval`, `envvar`, `describe`, `:guilabel:`, `:kbd:`, equation reference | nothing lost |

- **Why it matters here**: whether these belong to the milestone is the owner's decision.

## Finding: Containers, page ends, builders

- **Claim**: With the prototype all three work in every container tried, except a single `:param:`.
- **Source**: probes PLACES and PAGE END.
- **Confidence**: high

Containers: top level; list item (first, later, nested); table cell; header cell of a table over several pages; note; titled admonition; topic; sidebar; version directive; figure legend; footnote body; citation body; field list; definition list, plain and nested; definition of a glossary entry with two terms; block quote; option description.

- In a repeated table header at HEAD, the lost terms do not abort the build: their labels are written before the table, so a reference is a link to a place where the term is missing.
- Page ends: acks, glossary, samp paragraph, footnote body with acks and glossary, repeated header with acks and glossary. No note was lost or doubled.
- `typst` builder: the same content file as `typstpdf` in the 5 cases compared. At HEAD the losses are the same; the aborts show when the user compiles.
- PDF/UA-1, PDF/A-2b and PDF/A-3a export succeeds for the same 5 pages.
- **Why it matters here**: lessons 002 and 006 ask for containers and page positions up front; this list can be the criterion.

## Finding: Tests, CHANGELOG and documents

- **Claim**: One existing assertion changes, and no page of the project's own documents changes.
- **Source**: suite run, `grep`, probe BYTES.
- **Confidence**: high
- **Why it matters here**:
  - Change `tests/test_remaining_nodes_render_gate.py` 332-337: `par({text("Dave Smith, Eve.")})` has emphasis and a literal in the source. Two other pinned sentences and the PDF text stay.
  - Extend `tests/test_container_markup_render_gate.py` (`INLINE_CONTAINERS` 282: add an earlier glossary term and an acks item; markup: `:samp:`), `tests/test_repeated_content_render_gate.py` (glossary has one term per entry there) and `tests/test_literal_markup_render_gate.py` (`:samp:` in a block).
  - Missing today: several terms, `:samp:`/`:file:`, acks with notes or targets, MyST with several definitions, a template that boxes inline code.
  - `CHANGELOG.md` `[Unreleased]`: no sentence is wrong. "Tables can now hold ... glossaries" and "The header row ... can now hold ... glossaries" are true only for entries with one term until #245 is fixed. The released `acks` entry (137) stays. New entries go under `### Fixed`.
  - Docstring of `visit_acks` describes the flattening.
  - Uses of `:samp:`, `:file:`, `glossary` and `acks` in `docs/source` and `examples`: 0 each. In `tests/fixtures`: 6 `glossary`, 3 `acks`, no `:samp:` or `:file:`.

## Finding: Size and grouping

- **Claim**: All three fit into one deliverable-sized task.
- **Source**: prototype.
- **Confidence**: medium (sizes)

| Part | Added lines, about |
|---|---|
| #245 | 15 |
| MyST, several definitions | 6 |
| #246 | 40 |
| #247 | 30 |

- **Why it matters here**: all parts edit `translator.py`, one test gate and `CHANGELOG.md`. Two tasks in the same wave may not share a file, so splitting would need two waves. Suggested: one task, one wave.

Risks:
- `_earlier_terms` has to be emptied when a definition starts. Without that, an option list whose description holds a glossary repeated its terms, which gave a duplicate label. It also belongs in `_CONTAINER_SLOTS`.
- A gate for `:samp:` has to look at the font of the variable; the text does not change.
- Documents with notes or images in these places get other footnote numbers and page breaks. Raw Typst in acks starts to run.
- The prototype expects a list in every `acks` node, which Sphinx's directive guarantees; HEAD also accepts one without.

## Apparent intent

- Inference: the owner wants every construct to survive in every container before the next release — based on M001-M006 and the issues filed from their inspections.
- Inference: the acks sentence was copied from Sphinx's LaTeX writer, not chosen for its loss — based on the docstring of `visit_acks`.

## Open questions for define

- Form of acks: sentence with markup, or a bullet list as in HTML? Recommended: sentence, and a list only when an item holds more than paragraphs. Existing documents keep their look.
- `:samp:`/`:file:`: italics, or a mark that is visible with every font? Recommended: italics. It matches HTML and LaTeX and works with the default font; a template can restyle it.
- MyST terms with several definitions: include? Recommended: yes. Same function, about 6 lines, and text is lost without a warning.
- Blocks in a single `:param:`: include, or file an issue? Recommended: file an issue and take it next. It is the more serious defect, but it has another cause and no prototype yet.
- Literals that wrap in the source: include, or file an issue? Recommended: file an issue. It changes literals without markup, which this milestone otherwise leaves byte-identical.
- Keep all terms of an entry on one page? Recommended: no. Today a term can already be separated from its definition.

## Blocked areas

- Copying from a PDF viewer: only pypdf's extracted text was read.
- Windows and macOS: not run.
- Literals with child markup made by third-party extensions: none was at hand.
