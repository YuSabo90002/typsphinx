# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/ && ls tests/test_*.py | LC_ALL=C xargs -P 4 -n 25 uv run pytest -q -p no:cacheprovider`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — documentation pages carry share metadata

Goal: a Read the Docs build of the documentation, in either language, gives every content page complete Open Graph tags and a share image that exists.
Review depth: full

## Surface contract

### documentation site — T001

Criteria: SC1, SC2, SC3
Entry: `READTHEDOCS=True READTHEDOCS_CANONICAL_URL=https://typsphinx.readthedocs.io/en/latest/ READTHEDOCS_LANGUAGE=en uv run python -m sphinx -b html docs/source <output dir>`, then the page source of `<output dir>/index.html`
States: empty — generated pages such as `genindex.html` carry no `og:` tag; loading — not applicable, the pages are static; error — a missing image leaves the tag in place without a warning, and the gate fails; success — every content page has the tags and the image opens
Walkthrough:
1. Run the entry command; it exits 0.
2. Read the head of `index.html`, `user_guide/configuration.html` and `api/index.html`: all tags of SC1 are present, and `og:url` is the page's own absolute URL.
3. Take the path of `og:image` below the base URL, open that file in the output directory, and look at it: 1200x630, white, the wordmark, the line and the two cards, nothing cut off or overlapping.
4. Repeat the build with `READTHEDOCS_LANGUAGE=ja` and the `/ja/latest/` base URL; `og:url` and `og:image` are below that base.
5. Open `genindex.html` and `search.html`: no `og:` tag.

## Intent coverage

| Criterion | Task | Acceptance |
|-----------|------|------------|
| SC1 | T001 | AC1 |
| SC2 | T001 | AC2 |
| SC3 | T001 | AC3 |
| SC4 | T001 | AC4 |
| SC5 | T001 | AC5 |

## Held-out checks

| Edge | Task | Test |
|------|------|------|
| E1 | T001 | tests/test_docs_opengraph_gate.py |
| E4 | T001 | tests/test_docs_opengraph_gate.py |

## Dependency notes

Single task; no dependencies.
