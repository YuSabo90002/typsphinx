---
id: T001
title: Print blocks in single fields, wrapped inline literals and nested literals
wave: 1
deps: []
status: done
agent: build_T001
base: 017336b952658bf63cd744de8346faf9e60f53a4
worktree: null
task_branch: null
files:
  - typsphinx/translator.py
  - tests/test_field_blocks_literals_render_gate.py
  - tests/test_container_markup_render_gate.py
  - tests/test_paragraph_soft_newline_render_gate.py
  - tests/test_terms_acks_samp_render_gate.py
  - tests/test_literal_markup_render_gate.py
  - tests/test_translator.py
  - CHANGELOG.md
---

# T001 — Print blocks in single fields, wrapped inline literals and nested literals

## Context

For a field with one entry Sphinx makes `field_body > paragraph > [name, " – ", paragraph, list, ..]`.
`visit_field_body` joins the content of a body with one paragraph with `+`, and block visitors write no
`+`, so the PDF build aborts; several paragraphs are joined without a space (#249). `visit_literal` and
the strong and emphasized literals pass line ends to `raw()`, which breaks the line (#250). The local
`show raw.line` rule of `_add_literal_with_markup` also applies to a `raw()` in its own content, so a
literal in a literal aborts. The codebase evidence in this milestone's research folder holds the results
per case, the rejected forms with their reasons, and the traps; read it completely. A prototype of all
parts is described there (101 lines added); it is a starting point and not reviewed code.

## Approach

- Fields: split a paragraph that holds blocks into paragraphs and blocks, in `visit_paragraph`, and visit the parts in source order. In a field body the text in front and the first paragraph stay in the line of the label; the `+` context is off for the rest and on again before the field ends, because the gap to the next field depends on it. Do not write a `+` in front of each block visitor.
- The same split applies to a paragraph with blocks outside of fields (SC3).
- What counts as a block: `graphviz` and `inheritance_diagram` are inline by class but print blocks; icon nodes of extensions can be blocks by class but belong in the text. Nodes that typsphinx does not know stay in the line.
- Do not change the document tree in a way that another builder or a second visit could see. The visitors look at the parent of a node, so parts keep a correct parent.
- A target in front of the first paragraph, and ids on paragraphs, must be written; repeated content and footnote bodies follow the existing rules (`_collect_label`, `_inner_notes`). Separate new state in a footnote body like the state next to it.
- Line ends: replace them with one space where the text of a literal is written: `visit_literal`, the strong and emphasized literals, and a plain caption of a code block. A `parsed-literal`, code blocks and runs of spaces stay. The break points added in tables stay as they are.
- Literals in literals: write inner code as `text()` inside the one outer `raw()`, so that a template that boxes inline code draws one box and the size is right. Raw Typst inside a literal needs the rule that switches the outer one off. The emitted form of `:samp:` and `:file:` does not change.
- The bundled template, `typsphinx/typst_deps.py` and the names in `deps.typ` stay as they are. Emitted files must work with a user's template and a user's `deps.typ`.
- Out of scope: the look of two or more parameters (`x –` alone on its line), #252 (rubric or raw Typst glued to the text in a list item), #243.
- `tests/test_field_blocks_literals_render_gate.py`, new, in the way of `tests/test_terms_acks_samp_render_gate.py` (many small cases in few parallel Sphinx builds, a failing combination named in its message):
  - Generate the cases from lists: the fields of SC1 x the kinds of blocks of SC1, the literals of SC4, and the places of SC6 x both.
  - Check the text with its separators; a check for each word alone passes with joined paragraphs. Count images and notes exactly and resolve links to their targets. Read the font size of inner code, and count boxes.
  - Pin the emitted text of a single `:param:` with text and a list, of a wrapped literal, and of a literal in a literal.
  - Notes near the end of a page: a sweep of positions, one per page in one document.
  - No `dot`, no network beyond the `@preview` packages the other gates use, explicit utf-8, no path separator or locale assumption. Write the CR LF case with explicit bytes. Cases that need MyST skip without `myst-parser`; everything else runs with only the `dev` extra. Keep the file under a minute on this machine.
- Extend the lists of the existing container, soft newline and literal gates where that fits their structure. Name every changed assertion in the task Log.
- Correct the docstrings that say a field body holds exactly one paragraph.
- Compare before and after for SC7 with a `git archive` of 700a17509ee623ea964ef03699f7ba7c86a25071 in a temporary directory, over all projects under `tests/fixtures`, `tests/roots`, `examples` and `docs/source`. Look at rendered pages for SC1, SC2 and SC5.
- `CHANGELOG.md`: two entries under `## [Unreleased]`, `### Fixed`, in the words of a user. The first says that paragraphs were joined and that page breaks can change. Do not change entries of released versions.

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
- SC8

## Acceptance criteria

1. SC1: the gate proves for each field and each kind of block that SC1 names that the build succeeds without a new warning and that text, images, notes and links are complete and in order; also in MyST, for a C++, a C and a JavaScript field that Sphinx builds the same way, and for Google and NumPy docstrings through autodoc.
2. SC2: the gate proves that several paragraphs are separate, that the name and the first paragraph stand on the line of the label, and that the other parts begin below at the left edge of the field.
3. SC3: the gate proves a paragraph that an extension fills with text, a list and text again, outside of a field.
4. SC4: the gate proves a space for every literal that SC4 names, and that a `parsed-literal`, a code block and several spaces in a literal are unchanged.
5. SC5: the gate proves for each content that SC5 names that the build succeeds, that nothing is missing, that inner and outer code have one font size, and that a template with boxes draws one box.
6. SC6: the gate proves a single `:param:` with a list, an image, a note and a second paragraph, and a wrapped literal, in each place that SC6 names.
7. SC7: the Log records the comparison of the `.typ` files of all fixture projects, the examples and the documentation, and names each file that differs with its reason; only line ends in literals may differ. A test pins the image and raw Typst exception and the unchanged form of two parameters.
8. SC8: `CHANGELOG.md` has the two entries.
9. E1: a test proves a `:param:` and a `:returns:` that begin with a block.
10. E2: a test proves that the label of the next field starts on its own line after a list, a code block and a table.
11. E3: a test proves that a comment and raw HTML in a description leave no gap and no text, and that a referenced target in front of a block and in front of a paragraph works.
12. E4: a test proves paragraphs that begin or end with emphasis, literal, strong or a link.
13. E5: a test proves that an inline node of an extension, with and without its own Typst visitor and also with a block base class, stays in the line of text.
14. E6: a test proves CR LF, several line ends in one literal, and a line end next to other spaces.
15. E7: a test proves an inner literal with the same text as the outer one, as the only content, with a further literal inside, and a note in a literal whose text holds a literal.
16. E8: a test proves at a sweep of positions near the end of a page that a note cited in such a description is printed exactly once.
17. The new gate fails against the base `typsphinx/translator.py`; the Log records how many cases failed.
18. black, ruff and mypy are clean.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check typsphinx tests && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_field_blocks_literals_render_gate.py tests/test_field_body_typography_render_gate.py tests/test_container_markup_render_gate.py tests/test_paragraph_soft_newline_render_gate.py tests/test_terms_acks_samp_render_gate.py tests/test_literal_markup_render_gate.py tests/test_repeated_content_render_gate.py tests/test_nested_footnote_render_gate.py tests/test_inline_literal_overflow_render_gate.py tests/test_translator.py
```

Heavy: no

## Log

- 2026-12-27 — created by plan (quick lane)
- 2026-12-27 — implemented by coder. Uncommitted in the primary worktree.
  - Changed, `typsphinx/translator.py`:
    - `visit_paragraph` splits a paragraph that holds blocks (`_paragraph_parts`). In the body of a lone field, `_add_field_parts` writes the text in front and the first paragraph on the line of the label and the rest below it as statements. Elsewhere (several parameters, paragraphs filled by extensions) every part is a statement of its own. The document tree is not changed. Hidden nodes stay in source order.
    - A class counts as a block if typsphinx itself prints it as one. Nodes of other extensions stay in the line unless they hold a block.
    - Line ends in inline literals, `:program:`/`:command:`/`:mimetype:`, wrapped types and plain code captions are one space.
    - A literal in a literal prints its code with `text()` in the outer `raw`. If raw Typst or an extension node is inside, a `show raw` rule in the literal does the same.
  - Changed, tests: new `tests/test_field_blocks_literals_render_gate.py` (1429 cases, 42 s). Additions to three existing gates: place `single-param` (literal markup), three field containers (container markup), one method (soft newline). No existing assertion was changed. `test_translator.py` and `test_terms_acks_samp_render_gate.py` are not edited; the latter picks up `single-param`. `CHANGELOG.md` has two entries.
  - Fails on the base translator: 1287 of the 1429 new cases. With the whole list in one project one aborted compile affects only its own document. In the extended gates 39 cases fail on base (container 31, literal 4, terms 3, soft newline 1).
  - Checks on the final code: full suite (LC_ALL=C) 5214 passed, 7 skipped, 0 failed; the new and three extended gates without myst-parser 2194 passed, 88 skipped; no `dot` on this machine; `black --check .`, `ruff check .`, `mypy typsphinx/` clean. 960 random nested documents: 5 with a lost word, each has an `admonition` without content, which docutils refuses (source error).
  - SC7, base against new, all 204 `conf.py` projects of tests, examples and docs: 180 build in both, 24 (config-error fixtures and the like) fail in both; 1003 `.typ` files each. Six files differ: fixtures `desc_signature_siblings_render_gate`, `duplicate_include_label_render_gate`, `figure_length_render_gate`, `nested_figure_render_gate`, `params_exclusivity_gate/zero_params_default` (one literal each: line end -> space) and `docs/source/api/index` (literals: line end -> space; the other lines are the changed docstrings of the translator, which autodoc prints). Examples: none.
  - 1114 generated documents (two parameters, one-paragraph fields, literals without a line end), base against new: differences only where the base aborted, in code captions with a line end, and where an `image` directive or raw Typst follows text in one of several parameters. The latter now stands on its own line; before it was glued to the text.
  - Pages looked at: the first paragraph is beside the label; list, code, table, image, rubric and later paragraphs are below it at the left edge; two parameters look as before; three paragraphs are separate; wrapped literals run on in one line, `parsed-literal` keeps its lines; nested literals have one box and one size.
  - Limits, all outside typsphinx or as before:
    - Sphinx drops the description of a lone `:param:` that has no text at all (only an image or diagram) before any builder sees it.
    - A description of only raw Typst or an image cannot be told from a role in a paragraph and stays on the label line.
    - Raw Typst between words of a paragraph without any block belongs to the line; Typst's `par()` drops block content such as `rect` in it.
    - Napoleon itself joins a `Raises:` description with blocks into one paragraph (same in HTML), so autodoc has no such cases in the gate.
    - Docutils refuses `topic` in a description, and a glossary term cannot go over a line end in reST (covered through a substitution).
    - typsphinx ignores `app.add_node(..., typst=...)`; the test extension sets its visitors on `TypstTranslator`.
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
  425 files would be left unchanged.
  ```
