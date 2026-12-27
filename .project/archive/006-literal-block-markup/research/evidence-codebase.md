# Evidence — codebase

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-26
Checks run: all in the assigned sidecar at `2ede8b1ba75561c991a9ab34475ba8d4a161055d` (called HEAD) or a scratch clone of it; `LC_ALL=C`
- `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked` → succeeded
- Probe KINDS: 43 inline kinds x (`parsed-literal`, code caption) = 86 one-page PDFs → HEAD: 84 build, 2 abort; prototype A: 86 build. Same pages through Sphinx's `html` and `latex` builders
- Probe PLACES: 25 containers x (`parsed-literal`, code caption), each with image, two-line bold, referenced target, footnote, `:ref:`, literal, `:abbr:` → HEAD: 50 abort; A: 50 correct (one note, image present, target link present)
- Probe LOSSES: 37 constructs that hold inline text, most with image, bold, emphasis, link, footnote, `:abbr:` and referenced target → table below
- Probe TYPST: plain Typst with codly 2.0: 21 languages, 20 positions near a page end, wide and tall images, wrapping options, PDF/UA-1, PDF/A-2b, PDF/A-3a, compile time; pages looked at as images
- Probe BYTES: 177 projects (`tests/fixtures`, `examples`, `docs/source`; one more fails by design), 989 `.typ` files, HEAD against A → 1 file differs, the code caption with a citation
- Prototype A, whole suite, `ls tests/test_*.py | LC_ALL=C xargs -P 4 -n 25 pytest -q -p no:cacheprovider` → 1 failure, `test_parsed_literal_children_are_flattened`, which pins the defect. ruff and black pass; mypy reports 1 error in the prototype
- The whole suite was not run on unchanged HEAD

## Map

- **Stack**: Python >=3.12; Sphinx 9.1, docutils 0.22, typst-py 0.15.2 in the sidecar (Python 3.14). uv, tox, black, ruff, mypy. Package version 1.0.0. codly 2.0.0 is pinned in `typst_deps.py`.
- **Entry points**: `sphinx.builders` entry points `typst` and `typstpdf`; `typsphinx/__init__.py` `setup(app)`.
- **Architecture**: `builder.py` writes files and compiles PDFs; `writer.py` writes one content file per document and one wrapper per `typst_documents` entry; `translator.py` (9106 of 14603 package lines) turns nodes into Typst code; `template_engine.py`/`template_registry.py` wrap it. Both builders write the same `.typ`, so the plain `typst` builder has every loss below, and its aborts show when the user compiles.
- **Conventions**: `visit_*`/`depart_*` pairs with state in instance attributes. New state that a footnote body must not see goes into `_CONTAINER_START` or `_CONTAINER_SLOTS`. Everything that writes a label asks `_collect_label` first. Tests are mostly `tests/test_*_gate.py`. Fixes get an entry under `## [Unreleased]` / `### Fixed` in `CHANGELOG.md`.
- **Maturity**: released 1.0.0; 204 test modules.
- **Recent activity**: M001, M002, M004 and M005 were rendering fixes in `translator.py`; they collect unreleased in `CHANGELOG.md`.

## Finding: Every row of the issue still reproduces

- **Claim**: `parsed-literal` and code-block captions are written from `node.astext()`, so everything but the text is dropped without a warning, and a referenced target inside aborts the build.
- **Source**: `visit_literal_block` 2722 (`astext()` at 2811, `SkipNode`), `visit_container` 1532 (`astext()` at 1560); probe KINDS. `code-block`, `literalinclude` and MyST captions share the container path.
- **Confidence**: high

Both places behave the same at HEAD. "Same" means the text is right and only the styling is missing.

| Inline kind | HEAD | Prototype A |
|---|---|---|
| Image by substitution; with link; with size; larger than the line | substitution name (`i`) | image, link, size |
| Image, span or literal with an id (MyST only), referenced | **abort** | image or text, link works |
| Footnote reference, once or twice | digit only, note nowhere in the PDF | mark, note once |
| Citation reference | text, no link | link both ways |
| `:abbr:` | explanation missing | `LIFO (last in, first out)` |
| Strong, emphasis, sub, sup, `:command:`, title reference | same | styled |
| Literal, `:kbd:`, `:guilabel:`, `:menuselection:`, `:envvar:`, `:samp:`, `:file:` | same | same, in the size of the block |
| External link, `:ref:`, `:term:`, `:pep:`, bare URL | text, no link | link |
| `:doc:` | text, no link | link if the page is in the PDF |
| `:download:` | text | text, plus the warning below |
| Inline target | text | text |
| Inline target with a reference to it | **abort**, `label <index:tgt> does not exist` | link works |
| Math | LaTeX source, `a^2` | formula |
| Raw Typst role or substitution | **Typst source printed** | executed |
| Raw HTML substitution | **`<b>HTMLRAW</b>` printed** | left out, as in a paragraph |
| Text substitution | text; its inner markup lost | complete |
| Unknown substitution (`problematic`) | `\|nosuch\|` and docutils' error | same, plus the warning below |
| Markup over several lines | text | styled on each line |

All 84 builds at HEAD exit 0 with no warning from typsphinx. A comment cannot stand inside a line.

Sphinx's HTML and LaTeX writers render all of these in both places. LaTeX prints the footnote and the abbreviation's explanation as A does. The exceptions are not losses: raw content for another format is left out, and LaTeX has no download link. No writer flattens or warns.
- **Why it matters here**: the issue table is right but not complete. Printed raw source and unrendered math are not in it.

## Finding: One more construct loses content, and two lose styling

- **Claim**: Of 37 constructs, only three lose content: `parsed-literal`, code captions and `.. acks::`.
- **Source**: probe LOSSES; all uses of `astext()` in `translator.py`.
- **Confidence**: high

| Construct | Loses |
|---|---|
| `parsed-literal` | everything but text |
| Code captions (`code-block`, `literalinclude`, MyST) | everything but text |
| `.. acks::` (`visit_acks` 6590, `astext()` per item) | the same, with the same abort. Sphinx's LaTeX writer flattens it as well; HTML does not |
| `:samp:`, `:file:` (`visit_literal` 2399) | only the emphasis of the `{variable}` part, everywhere in a document |
| `:option:` strings, production lists, signatures, `:kbd:`, `:menuselection:`, math, citation labels | nothing |
| Headings; titles of admonitions, topics, sidebars, tables; rubrics; figure and Graphviz captions; legends; terms and classifiers; glossary terms; field names; option descriptions; line blocks; attributions; `hlist`; `centered`; `seealso`; version directives | nothing |
| `code` directive, `include` with `:code:`, doctest blocks | nothing; their only child markup is `inline` without an id, which carries no visible content |

- **Why it matters here**: `acks` has the same cause but is not in the issue. A criterion that says "anywhere" would include it.

## Finding: Option (a), codly with placeholders, is sound

- **Claim**: One private-use character per run of markup goes into the `raw()` string, and one show rule around the block puts the rendered markup in its place. Appearance, line numbers, stripes, badge and highlighting stay codly's own.
- **Source**: prototype A, probes KINDS, PLACES, TYPST, BYTES; rendered pages compared with today's blocks.
- **Confidence**: high

```typst
{
let markup = (
{box(image("g.png"))
},
{strong({text("bold")})
},
)
show regex("[\u{100000}-\u{100001}]"): it => markup.at(it.text.to-unicode() - 1048576)
codly.new(raw("a \u{100000} b \u{100001}", block: true), number-enabled: false)
}
```

| Checked | Result |
|---|---|
| Show rule reaches codly's lines | yes, also with a user template that has its own `show raw`, `show raw.line` or `show link` rules |
| Line numbers, highlighted lines, stripes, language badge | unchanged |
| Long line with markup | wraps with today's hanging indent; also with codly's wrap marker, rainbow brackets, indent guides and character highlights |
| Highlighted source | text complete in all 21 languages tried; the rest of the line keeps its colours |
| Markup over several lines | split into one element per line; indentation is kept outside of it |
| Image taller than a line | the row grows |
| Image wider than the rest of the line | moves to the next line at the same indent |
| Image taller than the page | gets a page of its own; what exceeds the page is not shown |
| Page end | rows move whole; the note was printed once in all 20 positions. In 2 of them it stands on the page after its mark |
| Extracted text | the real text, no placeholder character |
| PDF/UA-1, PDF/A-2b, PDF/A-3a | export succeeds |
| Footnote text | normal font and size, not that of the code |
| Characters of the placeholder range in the user's text | kept; the range starts after them. It is in Private Use Area-B, away from icon fonts |
| Compile time | 300 blocks: 3.41 → 3.56 s; one block of 2000 lines with 4000 pieces: 2.06 → 2.18 s; 20 blocks of 200 lines: 4.06 → 4.40 s |

- **Why it matters here**: neither of the two reasons for flattening holds any more: that `raw()` cannot hold content, and that rendering would lose codly's look. Blocks without child markup are byte-identical.

Details that are easy to get wrong:
- One rule with a range and a lookup, not one rule per piece.
- Inside the block, `raw()` shrinks a second time. Literals have to be written as `text()` there, but not in a footnote body.
- Neighbouring markup nodes have to share a placeholder: `` `text <url>`_ `` is a reference followed by a target that closes the bracket which the reference opened.
- A block that holds only left-out content (raw HTML) needs `skip-last-empty: false`. The prototype does not do this and draws a hairline.
- Replacing whole lines through `show raw.line` works too, but drops codly's highlights and hanging indent. Not recommended.

## Finding: Option (b), a hand-built block, works but is the worse choice

- **Claim**: It renders everything, but the block does not look like the others.
- **Source**: rendered next to today's block and option (a).
- **Confidence**: high
- **Why it matters here**: it loses stripes, border, hanging indent, line numbers, badge and highlighting, and does not follow a user's codly settings. To place the markup it needs the same translator code as (a), so it saves only the show rule. No advantage was found.

## Finding: Option (c), a warning only, is small but leaves the loss

- **Claim**: A warning that names the lost kinds, plus the anchors written before the block, removes the aborts and leaves the text as it is.
- **Source**: prototype C, 19 added lines; probe PLACES builds all 50 pages, each with a warning.
- **Confidence**: high
- **Why it matters here**: it is sound as far as it goes and covers the issue's "or the build warns". But builds with `-W` that pass today would fail, and which kinds deserve a warning has to be decided, since bold and links are lost as well.

## Finding: Code captions can use ordinary caption handling

- **Claim**: A caption with markup can go through the normal visitors with `_open_repeated`/`_close_repeated`, as figure captions do. Labels and notes then stand at the end of the figure body.
- **Source**: prototype A; a user template with `outline(target: figure.where(kind: raw))`: list and caption both show image, bold, mark and links; the note is printed once and every label exists once.
- **Confidence**: high
- **Why it matters here**: captions of plain text have to keep `caption: text("...")`. `tests/test_codly2_output_gate.py` 101 pins that form, and the output stays byte-identical.

## Finding: Both work in every container

- **Claim**: With A, all 50 pages of probe PLACES are correct. At HEAD all 50 abort because of the referenced target.
- **Source**: probe PLACES. Containers: paragraph level; list item (first, later, nested); note, titled admonition, topic, sidebar, version directive, `container`, `only`; block quote; definition list, glossary, field list (two forms), option list; function description; figure legend; table cell; header cell of a table over several pages, with and without a caption; footnote body, footnote cited in a term; citation body.
- **Confidence**: high
- **Why it matters here**: lesson 002 asks for containers up front. The list can be used as the criterion.

A header cell repeats the block on each page with the same mark, and the note is printed once, as M005 decided.

## Finding: Two warnings appear where none did

- **Claim**: With A, `:download:` in either place prints `Reference node has empty URL. Link will be rendered as plain text.`, and an unknown substitution prints `unknown node type: <problematic ...>` after docutils' own error.
- **Source**: probe KINDS; both appear at HEAD for the same markup in a paragraph.
- **Confidence**: high
- **Why it matters here**: a build with `-W` that has `:download:` in a `parsed-literal` passes today and would fail. The warning itself is an existing defect: PDF output cannot link a download, and the author can do nothing about it.

## Finding: Raw Typst starts to run

- **Claim**: A raw Typst role in a `parsed-literal` or code caption is executed instead of printed. If it is written as markup (`#strong[x]`), the build aborts.
- **Source**: `the character # is not valid in code`; the translator emits raw content in code mode everywhere (`visit_raw` 1742), so this matches the convention for paragraphs.
- **Confidence**: high
- **Why it matters here**: the only case found that builds today and would abort. It prints Typst source today, so nobody is likely to rely on it.

## Finding: The language of a parsed-literal differs from Sphinx

- **Claim**: With `highlight_language` or `.. highlight::` set, typsphinx highlights a `parsed-literal` with markup and shows the badge; Sphinx's HTML and LaTeX writers do not highlight it.
- **Source**: Sphinx `writers/html5.py` 605 and `writers/latex.py` 2222 (`rawsource != astext()`); rendered page with `.. highlight:: python` and `:linenothreshold:`.
- **Confidence**: high
- **Why it matters here**: A keeps today's highlighting, numbers and badge. Without a language setting there is no difference.

## Finding: Tests and texts to change

- **Claim**: One test fails with A; some texts describe the flattening.
- **Source**: suite run listed at the top; `grep`.
- **Confidence**: high
- **Why it matters here**:
  - Replace `tests/test_translator.py` 1408 `test_parsed_literal_children_are_flattened`.
  - `CHANGELOG.md` 38-42, `[Unreleased]`: remove "except in `parsed-literal` blocks and in the captions of code blocks, which print plain text", and add an entry. Lines 191-192 describe the released 1.0.0 and stay.
  - `translator.py`: docstrings of `visit_literal_block` ("Children are never visited", the caption form) and `visit_Text` 2105, comment at 2167.
  - `tests/test_citation_caption_dangling_label_gate.py` passes, but its docstring explains the skipped caption.
  - `docs/source` does not mention the flattening.
  - Extend `tests/test_repeated_content_render_gate.py` (its `CAPTIONS` and `LISTS_TEMPLATE` do not cover code captions) and `tests/test_container_markup_render_gate.py` (`INLINE_CONTAINERS`). Neither has a `parsed-literal`.
  - Missing today: exact emitted text of a block with markup, markup over several lines, line numbers and a language together with markup, user text with characters of the placeholder range, image count and link targets in code blocks.

## Finding: Size and grouping

- **Claim**: Option (a) for both places fits one deliverable-sized task.
- **Source**: prototype sizes in `translator.py`.
- **Confidence**: medium (sizes)

| Part | Size |
|---|---|
| `parsed-literal`, option (a) | ~110 lines |
| Code captions | ~30 lines |
| Both together, prototype A | 146 added, 5 removed |
| Option (c) for both | 19 added |
| `acks` | ~10 lines, not prototyped |
| No warning for downloads | a few lines, not prototyped |

- **Why it matters here**: both parts edit `translator.py` and share the helper that captures inline nodes, so they cannot run in parallel. Suggested: one task in one wave. If two are wanted, `parsed-literal` first, then captions with a dependency on it.

Risks:
- Splitting markup at line ends copies nodes. Only the first part may keep the ids; otherwise a label exists twice.
- The method relies on Typst applying a text show rule inside codly's lines. A codly update could break it; the PDF gate would show that as a missing image, so it has to count images and not only read text.
- A later visitor that writes `raw()` directly gets the wrong size in a `parsed-literal`.
- Documents with images or footnotes in these places change their footnote numbers and page breaks.

## Apparent intent

- Inference: the owner wants every reST construct to survive in every container before the next release — based on #235-#238 and M001-M005.
- Inference: flattening was accepted for 1.0.0 as a limit of `raw()`, not as a wish — based on the docstring "which is all `raw()` can carry".

## Open questions for define

- Render or warn? Recommended: render with option (a). It keeps the look, all containers work, and Sphinx's other writers render too.
- All markup, or only the lost content (images, footnotes, abbreviations, targets)? Recommended: all. The mechanism is the same, and leaving kinds out needs extra code.
- Code captions in the same milestone? Recommended: yes. It is ~30 lines and the issue's comment names them.
- `.. acks::`: include it or file an issue? Recommended: file an issue. #235 does not name it, it is rare, and Sphinx's LaTeX writer flattens it too.
- Emphasis in `:samp:` and `:file:`: include? Recommended: no, file an issue. It changes text in every document, not only in literal blocks.
- Highlight a `parsed-literal` that has markup when a language is set? Recommended: yes, as today. Following Sphinx would remove colours and the badge from existing documents.
- The download warning: silence it for downloads everywhere? Recommended: yes, a few lines. Otherwise this fix breaks `-W` builds that pass today.

## Blocked areas

- Text copied from a PDF viewer: only pypdf's extracted text was read.
- Languages other than the 21 tried, and user-defined codly themes: not tested.
- Windows and macOS: not run.
