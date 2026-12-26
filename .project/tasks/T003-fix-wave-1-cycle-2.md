---
id: T003
title: Fix wave 1 cycle 2 review findings in T001
wave: 3
deps: [T001]
status: pending
agent: null
base: null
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
