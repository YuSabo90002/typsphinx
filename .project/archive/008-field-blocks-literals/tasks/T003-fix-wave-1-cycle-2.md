---
id: T003
title: Fix wave 1 cycle 2 review findings in T001
wave: 3
deps: [T001]
status: done
agent: build_T003
base: ed782b7d32ff0bbc68d177ffbadc437f4122bdf3
worktree: null
task_branch: null
files:
  - CHANGELOG.md
  - tests/test_container_markup_render_gate.py
  - tests/test_field_blocks_literals_render_gate.py
  - tests/test_literal_markup_render_gate.py
  - tests/test_paragraph_soft_newline_render_gate.py
  - tests/test_terms_acks_samp_render_gate.py
  - tests/test_translator.py
  - typsphinx/translator.py
---

# T003 — Fix wave 1 cycle 2 review findings in T001

## Context

Repair task created from the wave 1 cycle 2 review of T001.
The failed criteria and every reviewer observation are recorded verbatim under Review findings.
The source task contracts are unchanged; read them and .project/intent/INTENT.md before editing.

## Approach

- Fix only what the Review findings name, inside the listed files; do not change the source
  tasks' acceptance criteria or interface contracts.
- Re-run the source tasks' Verify commands after the fix and record the result in the Log.

## Interface contract

- None

## Intent coverage

- None

## Acceptance criteria

1. A paragraph of another extension that holds blocks is correct in the PDF outside of fields as well.

## Verify

```bash
set -e
(
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check typsphinx tests && uv run ruff check . && uv run mypy typsphinx/ && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_field_blocks_literals_render_gate.py tests/test_field_body_typography_render_gate.py tests/test_container_markup_render_gate.py tests/test_paragraph_soft_newline_render_gate.py tests/test_terms_acks_samp_render_gate.py tests/test_literal_markup_render_gate.py tests/test_repeated_content_render_gate.py tests/test_nested_footnote_render_gate.py tests/test_inline_literal_overflow_render_gate.py tests/test_translator.py
)
```

Heavy: no

## Review findings

### sc3
Criterion: A paragraph of another extension that holds blocks is correct in the PDF outside of fields as well.
- A paragraph of another extension that holds blocks is correct in the PDF outside of fields as well. — found: a paragraph with a link that holds a block aborts the build with `RecursionError: maximum recursion depth exceeded`; no `.typ` file and no PDF is written. This is a regression of the repair. Probes: an extension paragraph of text, a `reference` with a literal block, a container, a figure or a list, and text again (four documents); and plain reST with `see |dia|_ now`, where `|dia|` is a `graphviz` diagram and `dia` a link target, at paragraph level, alone, and in a `:param:`. All eight builds exit 2 now. All eight exit 0 with the code of cycle 1 (32c94313), with all text in order; the four reST documents and two of the four extension documents also build at 700a17509ee623ea964ef03699f7ba7c86a25071. Cause: `typsphinx/translator.py:2045`, `_add_part` wraps every `nodes.reference` in a new paragraph. `_paragraph_parts` also returns a reference that is itself a block (`_is_block` is true for a node that holds one), so `visit_paragraph` splits the new paragraph into the same reference and `_add_part` wraps it again without end. fix: in `_add_part`, wrap an image or a reference only if it is not a block itself, for example `isinstance(part, (nodes.image, nodes.reference)) and not self._is_block(part)`. Tried in a temporary copy: all eight documents build, and their `.typ` files equal those of cycle 1. Add to `tests/test_field_blocks_literals_render_gate.py` a linked diagram (`|dia|_`) at paragraph level and in a single `:param:` with a second paragraph, and an extension paragraph with a link that holds a block, each with its text and link target

## Log

- 2026-12-26 — created by dispatch_driver.py fix-tasks from wave 1 cycle 2
- 2026-12-27 — implemented by coder. Uncommitted in the primary worktree.
  - Changed, `typsphinx/translator.py`:
    - `_add_part` wraps an image or a link in a paragraph only if it is not a block itself. Every paragraph that the code makes now holds no block, so none is split again.
    - Neighbours found by a random probe, all in documents with blocks in a paragraph, or built by 700a17509ee623ea964ef03699f7ba7c86a25071 and aborted (or an image lost) since the split:
      - The body of a link that holds a block is written as a code block (`_enter_link_body`). Before, only a body of one expression worked; a list, a container with two paragraphs, a rubric or text beside the block aborted.
      - The children of a plain `inline` node that holds a block are separated.
      - Emphasis in emphasis and strong in strong restore the right state (one stack in place of single slots). Reachable from MyST: a single `:param:` with `**a __b__ c**` in its second paragraph built at 700a1750 and aborted with the split; at paragraph level it aborted at 700a1750 too.
      - An `image` in a node of another extension within `par()` is boxed; Typst dropped it.
  - Changed, `tests/test_field_blocks_literals_render_gate.py`: 23 new cases (`linked-diagram-*`, `filled-linked-*`, `filled-inlined-*`, `filled-bold-*`, `bold-in-bold-in-second-paragraph`, `image-in-an-unknown-node`, `myst-nested-emphasis`), each with text, and link target where it has one; 1594 tests, 49 s, no `dot` needed. No existing assertion changed. `CHANGELOG.md` and the other gates are not edited.
  - Fails before the repair: on the code of T002 the RecursionError stops all builds of the gate, 1588 of 1594. With only the one condition in `_add_part` 9 still fail: `filled-linked-list`, `-container`, `-rubric`, `-text`, `filled-inlined-text`, `bold-in-bold-in-second-paragraph`, `image-in-an-unknown-node`, `myst-nested-emphasis`, `test_builds_print_no_warning`.
  - Checks on the final code: full suite (LC_ALL=C) 5379 passed, 7 skipped, 0 failed; `black --check .`, `ruff check .`, `mypy typsphinx/` clean.
  - Byte comparison with 578b75e6, 204 projects, 1003 `.typ` files each (180 build in both): no difference.
  - Random probe, 3000 documents with fresh seeds in the final run (nested inlines, links, images, raw, containers, notes, targets, extension nodes, diagrams; paragraph, list item, single `:param:` and `:returns:`, note, table cell): no exception in the translator; 2960 correct, against 1198 at 700a1750; no document is worse than at 700a1750.
  - Limits, in the other 40 documents, not changed because 700a1750 has them as well. By reading, reST and MyST make only the first one, from a linked substitution of raw HTML:
    - A link with nothing printed in it (only a comment, an index entry or raw HTML): `missing argument: body`.
    - Links within links: two in one link are not separated, and Typst itself can crash on nested links around blocks (`expected link ancestor in logical tree`).
    - A target as the last node of a link: `unclosed delimiter`.
    - An image in an extension node within emphasis or strong within a paragraph is not drawn.
  - Verify command (dispatch_driver.py verify): pass, exit 0, 3380 passed.
- 2026-12-27 — orchestrator request: `CHANGELOG.md` has one entry for nested emphasis and strong in MyST. Checked: v1.0.0 aborts with `unclosed delimiter`, the final code builds. No entry for links with blocks: a linked diagram builds with v1.0.0, and the #249 entry covers paragraphs filled by extensions. This replaces the note above that `CHANGELOG.md` is not edited.
- 2026-12-26 — orchestrator Verify (sidecar gsd-path-verify/task-t003-verify): pass, exit 0; output tail:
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
   + typsphinx==1.0.0 (from file:///home/yuta/.gsd-path/projects/4018706f853274cd7713143cf7ba094e230867e5ad2bfc5891d0cd69027eb98b/4b529697c911aff5766d6b9c03f122ba2ed9565d87a00e2f51ea62f3fd0642ec/verify/task-t003-verify)
   + typst==0.15.2
   + urllib3==2.7.0
   + uv==0.13.6
   + virtualenv==21.5.1
  All done! ✨ 🍰 ✨
  425 files would be left unchanged.
  ```
