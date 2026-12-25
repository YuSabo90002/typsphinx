---
id: T001
title: Add Open Graph metadata and a share image to the documentation site
wave: 1
deps: []
status: done
agent: build_T001
base: f5ac069eaff2388657aef18ebc2239c9b15567ec
worktree: null
task_branch: null
files:
  - docs/source/conf.py
  - docs/source/_static/og-image.png
  - docs/og-image.typ
  - pyproject.toml
  - uv.lock
  - tests/test_docs_opengraph_gate.py
  - tests/test_graphviz_docs_gate.py
  - tests/test_bibliography_docs_gate.py
  - tests/test_codly2_output_gate.py
  - tests/test_changelog_page_gate.py
  - typsphinx/templates/README.md
---

# T001 — Add Open Graph metadata and a share image to the documentation site

## Context

The documentation pages on Read the Docs carry no Open Graph tags, so shared links show no
preview. `sphinxext-opengraph` 0.13.0 was tried on the real docs: when `READTHEDOCS` is set and
`ogp_site_url` is not, it builds absolute URLs from `READTHEDOCS_CANONICAL_URL`, correctly for
English and Japanese. A static `ogp_image` is only joined to the site URL; the extension neither
copies the file nor checks that it exists. The Japanese project builds the same `conf.py` and
installs the same `docs` extra with pip.

## Approach

- `pyproject.toml`: add `sphinxext-opengraph>=0.13.0` to the `docs` extra, without its `social-cards` extra. Refresh `uv.lock` with `uv lock`; no other package may change version.
- `docs/source/conf.py`: add the extension `sphinxext.opengraph`, `html_static_path = ["_static"]`, `ogp_image` (relative, no leading slash), `ogp_image_alt`, and `twitter:card` with `summary_large_image` through `ogp_custom_meta_tags`. Leave `ogp_site_url` unset and say why in a comment. Write no language or version URL into the file.
- Share image: put the source below into `docs/og-image.typ`, extended by a comment with the command that regenerates the PNG (typst-py, 72 ppi, run from the repository root). It uses only fonts embedded in Typst. Keep the approved design; do not redesign. Render it to `docs/source/_static/og-image.png` and look at the result.
- `tests/test_docs_opengraph_gate.py`, following the other `tests/test_*_gate.py` files (`sys.executable -m sphinx` in a subprocess, output in a temporary directory, English comments):
  - Static checks that run everywhere, without the `docs` extra: the image named by `ogp_image` in `conf.py` exists below an `html_static_path` directory, and its PNG header says 1200x630.
  - Checks on real HTML builds with the Read the Docs variables set, English and Japanese, skipped when the `docs` extra is missing: the tags of SC1, the URLs of SC1 and SC2, the image present in the output at the path its URL names, and no `og:` tag on `genindex.html` and `search.html`.
  - A comparison of the warnings of that HTML build with a build whose `extensions` leave out `sphinxext.opengraph`: the same set. Without `dot`, both print one warning about it. Keep the number of full builds small.
  - Parse the tags with `html.parser`, not by matching attribute order in text.
  - Tests run on Windows too: explicit utf-8, no path separator assumptions, no locale-dependent text. Build the child environment explicitly, so variables from the caller do not leak in.
- Gates that build the real docs skip when a module of the `docs` extra is missing: `_DOCS_EXTRA_MODULES` in the graphviz, bibliography and codly2 gates, and the `myst_parser` check in the changelog gate. Add `sphinxext.opengraph` there, so that an older environment skips instead of failing. `importlib.util.find_spec` raises for a dotted name whose parent package is missing; handle that in each helper.
- `typsphinx/templates/README.md`: check against `typsphinx/builder.py` (`_copy_used_template_bundles`) and `typsphinx/template_engine.py`, then correct the first paragraph. This bundle is copied only when the `"typst"` key resolves to it; a `typst_template`, a `base.typ` in a `_typst` folder of the user's source directory, or a `typst_template_package` replaces it.
- Out of scope: generated per-page cards, matplotlib, hand-written descriptions, `CHANGELOG.md` (nothing changes for users of the package), a release, #239.

Source of the approved image:

```typst
// 1200x630 px at 72 ppi
#set page(width: 1200pt, height: 630pt, margin: 0pt, fill: white)
#set text(font: "New Computer Modern", fill: rgb("#14213d"))
#let blue = rgb("#0a4bff")
#place(left + top, rect(width: 100%, height: 14pt, fill: blue))
#place(left + top, dx: 80pt, dy: 92pt, text(font: "DejaVu Sans Mono", size: 104pt, weight: "bold")[typ#text(fill: blue)[sphinx]])
#place(left + top, dx: 84pt, dy: 232pt, text(font: "Libertinus Serif", size: 42pt, fill: rgb("#4a5568"))[Sphinx documentation to PDF, through Typst])
#let card(title, body) = box(width: 400pt, height: 210pt, radius: 14pt, fill: rgb("#f3f6ff"), stroke: 2pt + rgb("#c9d6ff"), inset: 26pt)[
  #set align(left + top)
  #text(font: "DejaVu Sans Mono", size: 20pt, fill: blue, weight: "bold", title)
  #v(4pt)
  #body]
#place(left + top, dx: 84pt, dy: 340pt, grid(columns: (400pt, 232pt, 400pt), align: horizon + center,
  card("index.rst", {
    set text(font: "DejaVu Sans Mono", size: 24pt)
    set par(leading: 9pt)
    show raw: set text(font: "DejaVu Sans Mono", size: 24pt)
    raw("Euler\n=====\n\n:math:`e^{i\\pi}+1=0`", block: true)
  }),
  text(font: "DejaVu Sans Mono", size: 72pt, fill: blue)[→],
  card("index.pdf", {
    text(font: "Libertinus Serif", size: 34pt, weight: "bold")[1 #h(8pt) Euler]
    v(-8pt)
    text(size: 42pt, $e^(i pi) + 1 = 0$)
  })))
```

## Interface contract

- None

## Intent coverage

- SC1
- SC2
- SC3
- SC4
- SC5

## Acceptance criteria

1. SC1: a test builds the docs with the Read the Docs variables for `/en/latest/` and proves that `index.html`, `user_guide/configuration.html` and `api/index.html` carry non-empty `og:title`, `og:type`, `og:site_name`, `og:description` and `og:image:alt`, `twitter:card` = `summary_large_image`, and `og:url` equal to the page's own absolute URL.
2. SC2: a test proves that a build with language `ja` and the `/ja/latest/` base puts `og:url` and `og:image` below that base.
3. SC3: a test proves that `og:image` is absolute and that its file is in the build output as a 1200x630 PNG. The PNG shows the approved design, and `docs/og-image.typ` holds its source and the command that regenerates it.
4. SC4: a test proves that the HTML build prints the same warnings with and without the extension. The task Log records that a `typstpdf` build of the docs before and after the change prints no warning in either and gives equal extracted text.
5. SC5: `typsphinx/templates/README.md` says that this bundle is copied only when the `"typst"` key resolves to it, and names `typst_template`, `_typst/base.typ` and `typst_template_package` as the cases that replace it.
6. E1: a test proves that `genindex.html` and `search.html` carry no `og:` tag, which is the accepted behaviour.
7. E4: a test that needs no docs build fails when the image file is missing or `html_static_path` does not cover it, and a test on the build output fails when the image was not copied. The Log records that both were seen failing.
8. The gates that build the real docs skip, not fail, when `sphinxext.opengraph` cannot be found.
9. `uv.lock` differs only by the new package and the `docs` extra entry; black, ruff and mypy are clean.

## Verify

```bash
env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked && uv run black --check docs/source/conf.py tests && uv run ruff check . && grep -q 'typst_template_package' typsphinx/templates/README.md && LC_ALL=C uv run pytest -q -p no:cacheprovider tests/test_docs_opengraph_gate.py tests/test_graphviz_docs_gate.py tests/test_bibliography_docs_gate.py tests/test_codly2_output_gate.py tests/test_changelog_page_gate.py tests/test_readthedocs_config.py
```

Heavy: no

## Log

- 2026-12-26 — created by planner (quick lane)
- 2026-12-26 — coder build_T001: added `sphinxext-opengraph>=0.13.0` to the `docs` extra and `uv.lock` (one new package, the extra entry and its requires-dist line); extension, `html_static_path`, `ogp_image`, `ogp_image_alt` and the `twitter:card` tag in `conf.py`; `docs/og-image.typ` and the 1200x630 PNG rendered from it and looked at (approved design unchanged; the regeneration command also passes `ignore_system_fonts=True`); new `tests/test_docs_opengraph_gate.py`; `sphinxext.opengraph` in the skip conditions of the four docs gates; `typsphinx/templates/README.md` corrected.
  - Checks: black, ruff, mypy clean. The five gate files plus `test_readthedocs_config.py`: 68 passed, 6 skipped (no `dot`). With Graphviz 15.1.1 on PATH, those and seven more docs/config test files: 122 passed. The three HTML builds of the new gate take about 10 s together. They leave out `sphinx.ext.intersphinx`, because a network failure would add a warning to one build only.
  - AC4: base commit (`git archive` of f5ac069e; its product files equal 4402604d outside `.project/`) against the changed tree, real `conf.py` with intersphinx, separate copies and output directories. `html`: the same single warning in both (`dot` cannot be run). `typstpdf`: no warning in either; 163 pages in both, extracted text equal on every page.
  - AC7, seen failing in scratch copies: PNG deleted, `html_static_path = ["_other"]`, and `html_static_path = []`. In each, `TestShareImageSource` failed ("is in no html_static_path directory") and so did the image checks on the English and Japanese output ("is not in the build output"): 7 failed, 6 passed.
  - AC8: separate environments with only `--extra dev`, and with both extras but `sphinxext-opengraph` uninstalled: no failure; the classes that build the real docs skip and `TestShareImageSource` runs.
- 2026-12-25 — orchestrator Verify (sidecar gsd-path-verify/task-t001-verify): pass, exit 0; output tail:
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
  410 files would be left unchanged.
  ```
