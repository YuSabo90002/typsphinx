# Evidence — codebase

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-26
Checks run: all at `4402604ddeebe9da633cd6698a5f213f881d9fe6`, in the assigned sidecar or in scratch copies made from it with `git archive`; `LC_ALL=C`
- `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked` → succeeded; then `uv pip install sphinxext-opengraph` → added only `sphinxext-opengraph==0.13.0`
- Trial T1: `python -m sphinx -E -b html|typstpdf` on an unmodified scratch copy (`base`) and on a copy (`ogp`) with `"sphinxext.opengraph"`, `html_static_path = ["_static"]`, `ogp_image = "_static/og.png"`, `ogp_image_alt = "ALT"` and a 1200x630 PNG. Repeated with Read the Docs (RTD) variables, with the real Japanese catalogs, and with config variants → results in the findings
- Trial T2: 12 docs/config test modules (`test_readthedocs_config`, `test_toolchain_config_gate`, `test_bibtex_dependency_gate`, `test_changelog_page_gate`, `test_graphviz_docs_gate`, `test_bibliography_docs_gate`, `test_codly2_output_gate`, `test_docs_contract_claims_gate`, `test_docs_template_layout_gate`, `test_release_1_0_0_docs_gate`, `test_bundle_layout_sweep_gate`, `test_preview_version_sync`) → 102 passed, 7 skipped on the clean copy; the same on a copy with extension, dependency, lock and static file added. Skips: 6 need the `dot` binary, 1 needs a git checkout
- `uv lock` and `uv build` in the modified scratch copy → both succeeded
- Read-only network: `gh api`, `curl` of the RTD public API, the published pages, RTD documentation and PyPI
- Not run: full pytest suite (excluded by the brief), `tox`

`OG:n` below means line n of `sphinxext/opengraph/__init__.py`, version 0.13.0, as installed.

## Map

- **Stack**: Python >=3.12, Sphinx >=9.1,<10, docutils >=0.21,<0.23, typst-py >=0.15,<0.16 (`pyproject.toml:10-32`). Sidecar: Python 3.14.4, Sphinx 9.1.1, furo 2025.12.19. Package 1.0.0. uv with `uv.lock`, tox + tox-uv, black, ruff, mypy.
- **Entry points**: `sphinx.builders` entry points `typst` and `typstpdf` → `typsphinx/__init__.py` `setup(app)`. Docs: `docs/source/conf.py`.
- **Architecture**: builder → writer → translator → template engine → `.typ` → PDF through typst-py. Nothing in that path needs to change for this milestone; the surface is `docs/source/`, `pyproject.toml` and `uv.lock`.
- **Conventions**: tests are mostly `tests/test_*_gate.py`; config gates are static file reads (`tests/test_readthedocs_config.py`). `conf.py` options carry comments giving the reason, and black/ruff cover the file. Pipeline commits use `T###: ...`, `build: ...`, `plan: ...`.
- **Maturity**: released 1.0.0, Production/Stable; 201 test modules. The docs are published on RTD in English and Japanese, `latest` and `stable`. No Open Graph, description or canonical tag exists on the published pages.
- **Recent activity**: M001 inline images, M002 Graphviz scaling (PR #240). Both are unreleased (`CHANGELOG.md:8`, only `v1.0.0` tagged in the v1 series).

## Finding: The published HTML is built by Read the Docs from `conf.py` and the `docs` extra

- **Claim**: English HTML is RTD's default Sphinx HTML build of `docs/source/conf.py`, in an environment made by `uv sync` with the `docs` extra. `docs.yml` builds the same docs but only uploads artifacts and attaches the PDF to releases. No path uses `-W`.
- **Source**: `.readthedocs.yaml:45-66`; `tox.ini:67-90`; `.github/workflows/docs.yml:27-56`; RTD API build 36901952 (`fail_on_warning: false`, commit 4402604d).
- **Confidence**: high
- **Why it matters here**: the dependency belongs in the `docs` extra (`pyproject.toml:56-61`) and in `uv.lock`. CI and `docs.yml` sync with `--locked`, so a `pyproject.toml` change without a lock update fails there. A new Sphinx warning would not fail any of these builds.

## Finding: The shared root link points to `stable`, which gets no tags until the next release

- **Claim**: `https://typsphinx.readthedocs.io/` and `/ja/` redirect to `/en/stable/` and `/ja/stable/`. `stable` is built from a tag. After merging, only `latest` changes.
- **Source**: `curl -L` on `/`, `/en/`, `/ja/`; RTD API: `default_version: stable`, `stable` type `tag`. `pyproject.toml:65`, the README documentation link and the GitHub homepage field all use the root URL.
- **Confidence**: high
- **Why it matters here**: the link people are most likely to share will still show no preview after this milestone merges. That needs a release of this repo and a matching tag in the translations repo.

## Finding: Leaving `ogp_site_url` unset gives correct absolute URLs per language and version on RTD

- **Claim**: With `ogp_site_url` empty and `READTHEDOCS` set, the site URL is `READTHEDOCS_CANONICAL_URL`. `og:url` is that URL joined with the page's path, unless `ogp_canonical_url` is set.
- **Source**: OG:124-135, OG:260-271. T1 with the English URL gives `https://typsphinx.readthedocs.io/en/latest/user_guide/configuration.html`; with `READTHEDOCS_LANGUAGE=ja` and the Japanese URL it gives `https://typsphinx.readthedocs.io/ja/latest/...`. RTD's environment-variable reference defines the variable as the "Canonical base URL for the version that is built", with language and version in the path.
- **Confidence**: high for the extension; medium for RTD's actual value, which was read from its documentation and not from a build log
- **Why it matters here**: `conf.py` is shared by both languages, so a hard-coded `/en/latest/` URL would give wrong links on the Japanese site and on `stable`. The language variable itself plays no part in the URL.

## Finding: Outside RTD the URLs are relative, and some settings break silently

- **Claim**: Local, tox and `docs.yml` builds emit `og:url="user_guide/configuration.html"` and `og:image="_static/og.png"`, which are not valid share URLs. The build still succeeds without a warning.
- **Source**: T1 without RTD variables; OG:332-334 (comment: relative by default, "not officially supported by OGP"). Variants:
  - `ogp_site_url` without a trailing slash drops the last segment: `https://typsphinx.readthedocs.io/en/_static/og.png`
  - `ogp_image = "/_static/og.png"` resolves to `https://typsphinx.readthedocs.io/_static/og.png`
  - `READTHEDOCS` set without `READTHEDOCS_CANONICAL_URL` aborts the HTML build with exit 2 (OG:264-266); `typstpdf` is unaffected
- **Confidence**: high
- **Why it matters here**: a test of the real output has to set both RTD variables, and should assert absolute URLs. An ordinary local build cannot show the feature working.

## Finding: A static `ogp_image` is joined to the site URL but never copied or checked

- **Claim**: The path is relative to the site root on every page (`urljoin(ogp_site_url, path)`). The file reaches the output only through `html_static_path`.
- **Source**: OG:226-237. T1: `out/_static/og.png` exists with `html_static_path = ["_static"]`. Without that setting, or with the file deleted from `_static`, the tag is emitted unchanged, no image is in the output and no warning appears.
- **Confidence**: high
- **Why it matters here**: `conf.py` has no `html_static_path` and there is no `docs/source/_static/` today, so both must be added. Only a test can catch a missing image. `og:image` uses `ogp_site_url`, not `ogp_canonical_url` (T1 variant), so a canonical override does not move the image.

## Finding: Content pages get eight tags; generated pages get none

- **Claim**: `index`, `user_guide/configuration`, `api/index` and `changelog` each get `og:title`, `og:type` (`website`), `og:url`, `og:site_name` (`typsphinx`), `og:description`, `og:image`, `og:image:alt` and `<meta name="description">`. `genindex`, `search`, `py-modindex` and `_modules/index` get none.
- **Source**: T1 grep of the built HTML. The handler acts only when a page has a doctree (OG:71).
- **Confidence**: high
- **Why it matters here**: a criterion worded "every page" would be false. The plain `description` tag is an addition visible to search engines; `ogp_enable_meta_description = False` turns it off (OG:152-155, OG:357).

## Finding: No Twitter card or image-size tags are emitted for a static image

- **Claim**: `twitter:card`, `og:image:width` and `og:image:height` are written only for generated social cards.
- **Source**: OG:175-206; no `twitter:` tag in any T1 output. Adding `ogp_custom_meta_tags = ['<meta name="twitter:card" content="summary_large_image" />']` emitted the tag on the tested page.
- **Confidence**: high
- **Why it matters here**: if a large image preview on X is wanted, it needs that explicit setting. `ogp_custom_meta_tags` is written verbatim (OG:254).

## Finding: The index description is the opening text, cut at 200 characters

- **Claim**: The English index description is "typsphinx is a Sphinx extension that integrates the Sphinx documentation generator with the Typst typesetting system. It combines Sphinx's powerful documentation generation capabilities with Typst'..." (typographic apostrophes in the real output). It ends mid-phrase.
- **Source**: T1; `_description_parser.py:107-113`; default length OG:42. With the real Japanese catalogs, title (`typsphinx ドキュメント`) and description are Japanese. The Japanese text fits more content in 200 characters, so it runs into the feature list and ends `デュアルビルダー統合:- ty...`.
- **Confidence**: high
- **Why it matters here**: descriptions are translated without extra work, but their quality is automatic. The API page describes a module docstring, and the changelog page picks up unreleased entries. `ogp_description_length` applies globally or per page; a page can also override `og:description` through its field list (OG:105-110, OG:248).

## Finding: Without matplotlib the extension prints one line and works

- **Claim**: matplotlib is an optional extra (`social-cards`). When it is absent, importing the extension prints `matplotlib is not installed, social cards will not be generated` to stdout, on every builder. It is not a Sphinx warning.
- **Source**: OG:29-37; package metadata; T1 stdout. With `ogp_image` set, card generation is skipped even if matplotlib is installed (OG:175-178).
- **Confidence**: high for the absent case, which was run; the installed case was read from code only
- **Why it matters here**: plain `sphinxext-opengraph` is enough, and adding it to a scratch lock added one package (96 resolved). The extra log line is harmless but will appear in every docs build.

## Finding: The extension adds no warnings, is parallel-safe and leaves the PDF alone

- **Claim**: Warning output is identical with and without the extension, for English HTML, Japanese HTML (paths aside) and `typstpdf`.
- **Source**: T1. HTML: one warning in both, about the missing `dot` binary in the sidecar. With `-W --keep-going -j 4` both exit 1 for that warning only, with no parallel-build message. `typstpdf`: zero warnings in both; `diff -rq` finds only the PDF different, and two clean baseline PDFs also differ from each other; extracted text and page count (163) are equal. `og.png` is not copied to the PDF output. Flags `parallel_read_safe` and `parallel_write_safe` are both true (OG:364-369).
- **Confidence**: high
- **Why it matters here**: the PDF side needs no guard or conditional loading. A `-W` comparison needs `dot` installed, or the baseline fails too.

## Finding: No existing test breaks, but four gates would fail instead of skip in a stale venv

- **Claim**: No test pins the exact extension list, the contents of the `docs` extra, or a docs warning count. The constraints are narrower:
  - `conf.py` must not contain `sphinxcontrib.bibtex` and must keep `sphinx.ext.graphviz`
  - the `docs` extra must hold no `graphviz`-named entry
  - `changelog` must not appear in an HTML build warning
- **Source**: T2; `tests/test_readthedocs_config.py`, `tests/test_graphviz_docs_gate.py`, `tests/test_bibliography_docs_gate.py:391-397`, `tests/test_changelog_page_gate.py:187-201`. Tests that build the real docs skip only when listed modules are missing: `_DOCS_EXTRA_MODULES` in the graphviz (line 114), bibliography (73) and codly2 (74) gates, and `myst_parser` alone in the changelog gate. With the extension blocked from import, both `html` and `typstpdf` builds of the trial docs exit 2.
- **Confidence**: high
- **Why it matters here**: an environment with the older docs packages but not the new one will report failures until it is re-synced. Adding the module to those lists keeps the skip behaviour. The CI test jobs install only `--extra dev`, so these real-docs builds skip there; `docs.yml` is the CI job that builds the docs.

## Finding: The wheel and sdist do not carry the docs

- **Claim**: Adding a docs image and dependency does not change what users install, apart from the `docs` extra in the package metadata.
- **Source**: `uv build` of the modified copy: no `docs/` entry in the sdist or wheel; there is no `MANIFEST.in`; package data is limited to `templates/**/*` (`pyproject.toml:79-84`).
- **Confidence**: high
- **Why it matters here**: image size affects the repository and the site only. No packaging test needs changing.

## Finding: The Japanese site picks the change up without edits to its repository

- **Claim**: `typsphinx-doc-translations` builds this repo's `conf.py` from a git submodule tracking `main`, and installs `typsphinx[docs]` from that submodule. A daily workflow moves the pin and commits. Extension, dependency and image all arrive with the pin.
- **Source**: that repo's `.readthedocs.yaml:89-96,109-129`, `.gitmodules` and `.github/workflows/update-pin.yml:11-15,65-71,103-113`; submodule currently at 4402604d; last four scheduled runs succeeded; latest RTD `ja/latest` build succeeded on 2026-12-24.
- **Confidence**: high
- **Why it matters here**: the steps are to merge here, then wait up to a day or start `update-pin.yml` by hand. `ja/stable` also needs a release tag there. The install uses pip, not `uv.lock`, so the version bound in the `docs` extra is the only control over which extension version Japanese builds get. Its README still says the submodule tracks an old milestone branch; `.gitmodules` says `main`.

## Finding: The result on Read the Docs can only be seen after merging

- **Claim**: RTD does not build pull requests for this project.
- **Source**: RTD API: of 137 builds, 123 are type `branch`, 14 `tag`, none `external`.
- **Confidence**: high that none has run; the project setting itself is not public
- **Why it matters here**: success criteria should be checked on a local build with the RTD variables set. Checks of the live site or of preview tools belong after integration.

## Finding: There is no brand image or custom colour to match

- **Claim**: The repository has no logo, favicon or brand file. The site uses furo's defaults, and the GitHub repo uses the automatic social image.
- **Source**: `git ls-files` for image, logo and favicon names finds only files under `tests/fixtures/`; `conf.py:71-72` sets only `html_theme` and `html_title`; GitHub API `usesCustomOpenGraphImage: false`. Furo's default brand colours in the built CSS: `#0a4bff` (primary) and `#2757dd` (content) in light mode, `#3d94ff` and `#5ca5ff` in dark mode. The PDF template uses Libertinus Serif with Noto Serif CJK JP (`docs/source/_typst/custom_template.typ:85`).
- **Confidence**: high
- **Why it matters here**: the share image sets the project's look for the first time, so its design is an owner decision. The only existing cues are the furo blue and the PDF fonts.

## Finding: The Japanese diagrams page shows DOT source instead of a picture (outside this milestone's topic)

- **Claim**: `/ja/latest/user_guide/diagrams.html` contains `digraph dogfood {` as text and no Graphviz image; the English page has the PNG.
- **Source**: `curl` of both pages; the translations repo's `.readthedocs.yaml:29-30` installs `fonts-noto-cjk` but not `graphviz`, unlike this repo's `.readthedocs.yaml:17-26`.
- **Confidence**: high for the page; high for the missing package as the cause, given the behaviour described at `.readthedocs.yaml:19-25`
- **Why it matters here**: it is a one-line fix in the other repository, and this repo's tests cannot detect it.

## Apparent intent

- Inference: the owner wants links to the docs to look presentable when shared, now that 1.0.0 is out — based on the milestone brief and the absence of any share metadata today.
- Inference: English and Japanese are meant to stay on one shared `conf.py` — based on `conf.py:80-84` and the "read-only mirror" comments in the translations repo.

## Open questions for define

- What should the share image show, and in which colours? Should one image serve both languages, implying language-neutral text?
- Is `latest` enough for this milestone, or should a release follow so that the root URL (`stable`) gets the tags too?
- Should pages carry `twitter:card=summary_large_image`?
- Is the automatic index description acceptable, or should it be a written sentence? A written one would need a way to be translated.
- Should the extra `<meta name="description">` tag stay on?
- Should the missing `graphviz` package on the Japanese site be fixed alongside, or filed separately?

## Blocked areas

- The real value of `READTHEDOCS_CANONICAL_URL` in this project's builds — not observed; taken from RTD's documentation.
- How social sites render the preview — needs a published page.
- HTML output with a working `dot` binary — not in the sidecar environment; English RTD builds have it.
