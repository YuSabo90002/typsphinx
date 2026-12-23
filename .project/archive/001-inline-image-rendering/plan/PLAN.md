# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && ls tests/test_*.py | LC_ALL=C xargs -P 4 -n 25 uv run pytest -q -p no:cacheprovider`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — inline images render

Goal: every inline image is visible in the PDF on its text line, linked standalone images compile, and a gate that inspects rendered pages keeps it that way.
Review depth: full

## Surface contract

### typstpdf PDF output — T001

Criteria: SC1, SC2, SC5, SC6, SC7
Entry: `uv run python -m sphinx -b typstpdf <source dir> <output dir>`, then open the PDF named by `typst_documents`
States: empty — a paragraph holding only an image shows the image at the paragraph start; loading — not applicable, the build is a batch command; error — a compile failure exits non-zero and names the Typst error; success — exit 0 and every inline image visible on its text line
Walkthrough:
1. Build a MyST project containing exactly `![](Pixel.svg)`, newline, `テキスト`, with a visible solid-colour SVG, using `-b typstpdf`; the command exits 0.
2. Render the body page to PNG and look at it: the image and the text are both visible on one line.
3. Build a project with one image in each SC2 and SC6 container; render the pages and confirm each image is visible, on its text line for the SC6 containers.
4. Build a page with a linked standalone image followed by a paragraph; the PDF exists, shows the image, and carries a link annotation to the target.
5. Build a paragraph with only an image wider than the page; it is scaled to the text width.

## Wave 2 — fix wave 1 cycle 1 review findings

Goal: Repair the blocking findings of the wave 1 cycle 1 review without changing source task contracts.
Review depth: full

| Task | Title | Deps | Files |
|------|-------|------|-------|
| T002 | Fix wave 1 cycle 1 review findings in T001 | T001 | CHANGELOG.md, tests/fixtures/inline_image_separator_render_gate/goldens, tests/fixtures/inline_image_visibility_render_gate, tests/test_inline_image_separator_render_gate.py, tests/test_inline_image_visibility_render_gate.py, tests/test_release_1_0_0_docs_gate.py, tests/test_translator.py, typsphinx/translator.py |

## Wave 3 — fix wave 1 cycle 2 review findings

Goal: Repair the blocking findings of the wave 1 cycle 2 review without changing source task contracts.
Review depth: full

| Task | Title | Deps | Files |
|------|-------|------|-------|
| T003 | Fix wave 1 cycle 2 review findings in T001 | T001 | CHANGELOG.md, tests/fixtures/inline_image_separator_render_gate/goldens, tests/fixtures/inline_image_visibility_render_gate, tests/test_inline_image_separator_render_gate.py, tests/test_inline_image_visibility_render_gate.py, tests/test_release_1_0_0_docs_gate.py, tests/test_translator.py, typsphinx/translator.py |

## Intent coverage

| Criterion | Task | Acceptance |
|-----------|------|------------|
| SC1 | T001 | AC1 |
| SC2 | T001 | AC2 |
| SC3 | T001 | AC3 |
| SC4 | T001 | AC4 |
| SC5 | T001 | AC5 |
| SC6 | T001 | AC6 |
| SC7 | T001 | AC7 |

## Dependency notes

Single task; no dependencies.
