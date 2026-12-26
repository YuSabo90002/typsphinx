---
id: T001
title: Print all glossary terms, the markup of acks lists and the variable part of samp and file
wave: 1
deps: []
status: done
agent: build_T001
base: e1ebe9f13a033f7e76bc5eef6b5e380db2799ae2
worktree: null
task_branch: null
files:
  - typsphinx/translator.py
  - tests/test_terms_acks_samp_render_gate.py
  - tests/test_remaining_nodes_render_gate.py
  - tests/test_container_markup_render_gate.py
  - tests/test_repeated_content_render_gate.py
  - tests/test_literal_markup_render_gate.py
  - tests/test_translator.py
  - CHANGELOG.md
---

# T001 — Print all glossary terms, the markup of acks lists and the variable part of samp and file

## Context

Three constructs lose content without a warning. `depart_term` stores the term in one slot, so in a
glossary entry with several terms each term replaces the one before it (#245). `visit_acks` joins
`item.astext()`, so notes, images, links and styles of the items are missing (#246). `visit_literal`
writes `raw(node.astext())` and skips the emphasis child of `:samp:` and `:file:` (#247). References
to lost targets abort the build. A MyST term with several definitions keeps only the first one, in
the same place as #245. The codebase evidence in this milestone's research folder holds the results
per case, the rejected forms with their reasons, and the traps; read it completely. A prototype of
all four parts is described there (92 lines added); it is a starting point and not reviewed code.

## Approach

- Terms: keep the earlier terms of an item and write one `terms.item` per term, the earlier ones with an empty definition. A line break inside one item indents the second term. Empty the earlier terms when a definition starts, and keep them with the state that a footnote body or a nested list separates (`_CONTAINER_SLOTS`), or a nested list repeats them and writes a label twice.
- MyST: a further definition of the same term is added to the entry before it as its own paragraph or block.
- Acks: one sentence through the normal inline rendering (`_capture_inline`), items joined by `, ` and closed with `.`. If an item holds something other than paragraphs, print the bullet list through the normal visitors. Leave out empty items and comments. Labels of the list, its items and paragraphs, and targets in front of an item, must be written. A list of plain names keeps today's emitted text exactly. A node without a bullet list, which another extension could build, must not crash the build.
- `:samp:` and `:file:`: keep one `raw()` with the full text and a local `show raw.line` rule that prints the text with its markup. The rule runs once per line, so line ends in the text become spaces. The break points that `visit_literal` adds in tables and in front of leading punctuation go into the pieces too. Inside a `parsed-literal` or a code caption use the existing slices, not a new `raw()`. A literal without child markup keeps today's emitted text exactly.
- Do not change the doctree in a way that another builder or a second visit could see.
- Repeated content (headings, headers of long tables, captions) and footnote bodies follow the existing rules for labels and notes (`_collect_label`, `_inner_notes`); do not add a second mechanism.
- The bundled template, `typsphinx/typst_deps.py` and the names in `deps.typ` stay as they are. Emitted files must work with a user's template and a user's `deps.typ`.
- Out of scope: #249 (blocks in a single `:param:`, `:returns:`, `:raises:`), #250 (a literal without markup that wraps in the source), #243, and keeping terms and definition on one page.
- `tests/test_terms_acks_samp_render_gate.py`, new, in the way of `tests/test_literal_markup_render_gate.py` and `tests/test_nested_footnote_render_gate.py` (many small cases in few parallel Sphinx builds, a failing combination named in its message):
  - Generate the cases from lists: the constructs and kinds of markup of SC1 to SC4, and the places of SC5 x glossary, acks and `:samp:`.
  - Count images and notes exactly, resolve links to their pages and to the line of their target, compare the text in order. For italics read the font of the characters in the PDF, for the variable part and for the rest.
  - Pin the emitted text of an entry with two terms, of an acks sentence with markup, and of a `:samp:` literal.
  - Notes near the end of a page: a sweep of positions, one per page in one document, not a single position.
  - No `dot`, no network beyond the `@preview` packages the other gates use, explicit utf-8, no path separator or locale assumption. Cases that need MyST skip without `myst-parser`; everything else runs with only the `dev` extra. Keep the file under a minute on this machine.
- Change the assertion of `TestAcks::test_single_paragraph_sentences` that pins the lost markup. Extend the lists of the existing container, repeated content and literal gates where that fits their structure. Name every changed assertion in the task Log.
- Correct the docstrings that describe the flattening.
- Compare before and after for SC6 with a `git archive` of 9635b66f73726bc9a4e9357ef40377c90ffc6deb in a temporary directory, over all projects under `tests/fixtures`, `tests/roots`, `examples` and `docs/source`. Look at rendered pages for SC1, SC3 and SC4.
- `CHANGELOG.md`: four entries under `## [Unreleased]`, `### Fixed`, in the words of a user. Do not change entries of released versions.

## Interface contract

- None

## Intent coverage

- SC1
- SC2
- SC3
- SC4
- SC5
- SC6
- SC7

## Acceptance criteria

1. SC1: the gate proves for entries with several terms, also with `:sorted:`, with an index key and in MyST `{glossary}`, that every term is printed on its own line at the left edge, in order, above one definition, and that a `:term:` reference to each leads to the line of that term; and for each kind of markup of SC1 in an earlier term that text, images, notes and links are correct.
2. SC2: the gate proves that a MyST term with several definitions shows all of them in order, with and without the `glossary` class.
3. SC3: the gate proves each kind of markup of SC3 in an acks item, the sentence form, and the bullet list for an item with a nested list.
4. SC4: the gate proves that the variable part has an italic font and the rest of the literal has the font of today, in each place SC4 names; that the extracted text is that of the literal; and that a template that boxes inline code draws one box per literal. The Log records a comparison of rendered pages before and after for the part that is not variable.
5. SC5: the gate proves a glossary entry with several terms, an acks list and a `:samp:` literal, the first two with an image, a note and a referenced target, in each place that SC5 names.
6. SC6: the Log records that the `.typ` files of all fixture projects, the examples and the documentation are byte-identical before and after, and names each file that differs with its reason; only files with the constructs of SC1 to SC4 may differ.
7. SC7: `CHANGELOG.md` has the four entries.
8. E1: a test proves that a note cited in several terms of an entry and in its definition is printed once, with the same number at each place.
9. E2: a test proves that an entry with several terms and no definition shows all its terms.
10. E3: a test proves that a glossary in the definition of another glossary's entry, and an option list whose description holds a glossary, keep their own terms and print none twice.
11. E4: a test proves that two MyST terms after each other with two definitions each keep them apart and in order.
12. E5: a test proves that an empty acks item leaves no stray comma and that a comment in an item is not printed.
13. E6: a test proves that an acks list with one item prints it with a period, and that an item with two paragraphs stays in the sentence.
14. E7: a test proves the variable part first, last, as the whole text and several times in a literal, and that escaped braces are printed as braces and are not italic.
15. E8: a test proves that quotes, backslashes, `#`, `$` and Japanese text, inside and outside of the variable part, are in the PDF unchanged.
16. E9: a test proves that a literal with a variable part that is longer than a line, and one that wraps in the source, is printed once; the Log records that its line breaks equal those of the same literal without markup.
17. E10: a test proves at a sweep of positions near the end of a page that a note cited in a glossary term and one cited in an acks item are printed exactly once.
18. The new gate fails against the base `typsphinx/translator.py`; the Log records how many cases failed.
19. black, ruff and mypy are clean.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check typsphinx tests && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_terms_acks_samp_render_gate.py tests/test_remaining_nodes_render_gate.py tests/test_container_markup_render_gate.py tests/test_repeated_content_render_gate.py tests/test_literal_markup_render_gate.py tests/test_nested_footnote_render_gate.py tests/test_deflist_definition_multiblock_render_gate.py tests/test_deflist_nested_definition_render_gate.py tests/test_deflist_term_concat_render_gate.py tests/test_deflist_term_inline_children_gate.py tests/test_inline_literal_overflow_render_gate.py tests/test_translator.py
```

Heavy: no

## Log

- 2026-12-26 — created by plan (quick lane)
- 2026-12-27 — build_T001: implemented, `ready`.
  - Change (`typsphinx/translator.py`): the earlier terms of an item are kept in `_earlier_terms` and written as `terms.item` with an empty definition; a definition takes the terms with it, so a nested list or a footnote body starts without any (both slots are in `_CONTAINER_START`, because `visit_term` reads them first). A definition without a term is joined to the entry before it with `parbreak()`, which holds for inline raw Typst too. An item without a definition node, from an extension, prints its terms. `visit_acks` builds one flat list of inline nodes and renders it with `_capture_inline`; the ids of the list, items, paragraphs and targets become anchors at their place in the sentence. With more than paragraphs the bullet list is walked through a shallow copy without the empty items. `visit_literal` with markup writes one `raw()` with a local `show raw.line` rule; the pieces come from a copy, because break points, line ends and tabs (MyST) have to change in them and the doctree is shared. No change to the template, `deps.typ` or `typst_deps.py`.
  - Checks: whole suite 3 x 4 processes, 0 failed, 7 skipped (before the last additions to the new gate, which Verify covers). New gate: 273 passed in 10 s; 239 passed and 34 skipped without `myst-parser`; also passed with `LC_ALL=C`. black, ruff, mypy clean.
  - Base translator (9635b66f, same `typsphinx/` as the task base): 247 of the 273 tests of the new gate fail; also 14 of the container, 5 of the repeated content, 6 of the literal and 1 of the remaining nodes gate.
  - SC6: `typst` builder with both versions over the 204 projects in `tests/fixtures`, `tests/roots`, `examples` and `docs/source`: 1003 `.typ` files each. One differs, `tests/fixtures/remaining_nodes_render_gate/acks/index.typ`: `par({text("Dave Smith, Eve.")})` is now `par({emph({text("Dave")})`, `text(" Smith, ")`, `raw("Eve")`, `text(".")})`, because the source has emphasis and a literal there. The fixtures that must fail to build stop with the same errors in both. `examples/charged-ieee/approach1` and `approach2` keep `conf.py` outside of the source folder and were built with `-c`: 7 more files, identical.
  - SC4, rendered before and after: a document with 62 `:samp:`/`:file:` literals in every place of `SAMP_PLACES` (without acks, glossary and classifier, whose content differed before), a long literal over four lines, a narrow cell and MyST, with the default template and one that boxes, colours, sizes `raw` and justifies. With the `emph()` taken out of the new `.typ` files all 12 pages are pixel-identical to the pages of the base, so size, colour, line breaks and boxes are unchanged and only the slope differs. PDF bookmarks are equal. pypdf shows a zero-width space at the break points of italic text in a cell; it depends on the font which break points it shows, also before.
  - E9: the gate compares lines, size, colour and font of literals with and without a variable part (text, special characters, over several lines, without spaces, term, rubric, cell, link, template rules); equal except for the oblique font.
  - Looked at pages: an entry with three terms, one longer than a line; acks sentence with image and note; acks as list; `:samp:` in heading, captions, cells, terms, titles, parameter, footnote.
  - Changed assertions: `TestAcks::test_single_paragraph_sentences` (the sentence above). Extended lists: container gate (`samp`, `earlier-glossary-term`, `acks-item`), repeated content gate (`glossary` has an entry with two terms, new `acks`), literal gate (`samp`).
  - Cannot be written: a target between the terms of a reST glossary (Sphinx reads a line that begins with `..` as a comment); an entry without a definition in the middle of a glossary without a warning (`glossary terms must not be separated by empty lines`); `:term:` to a term with an automatic footnote number (the number is not known when the glossary is read; the gate uses the other terms); a directive with content on the line of an option (`-a  .. glossary::`, docutils: `Content block expected` or `Unexpected indentation`); a target at the column of the bullets in acks (it ends the list, and Sphinx rejects the directive), it has to stand inside the item before.
  - Known limits: in a classifier and inside emphasis the variable part is upright, because Typst toggles. A `:ref:` to a heading prints the title without markup, as Sphinx gives it. A template rule that replaces `raw.line` does not apply to literals with a variable part.
  - Verify command: 1761 passed, black, ruff and mypy clean.
- 2026-12-26 — orchestrator Verify (sidecar gsd-path-verify/task-t001-verify): pass, exit 0; output tail:
  ```
   + sphinxcontrib-devhelp==2.0.0
   + sphinxcontrib-htmlhelp==2.1.0
   + sphinxcontrib-jsmath==1.0.1
   + sphinxcontrib-qthelp==2.0.0
   + sphinxcontrib-serializinghtml==2.0.0
   + sphinxext-opengraph==0.13.0
   + tomli-w==1.2.0
   + tox==4.68.3
   + tox-uv==1.38.0
   + tox-uv-bare==1.38.0
   + twine==7.0.0
   + types-docutils==0.23.0.20261122
   + typing-extensions==4.16.0
   + typsphinx==1.0.0 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t001-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  424 files would be left unchanged.
  ```
