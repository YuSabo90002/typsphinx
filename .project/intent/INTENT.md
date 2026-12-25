# Intent — typsphinx

Lane: quick — two small tasks in one wave, no open questions, no cross-wave risk.

Review panel: off

Finding skeptics: off

Surfaces: documentation site

## Summary

Links to the typsphinx documentation show no preview when shared, because the
published pages carry no Open Graph (OGP) metadata. This milestone adds the
metadata with `sphinxext-opengraph`, plus one static share image used by every
page in English and Japanese. The site URL comes from the Read the Docs
environment, so one shared `conf.py` serves both languages and every version.
One wrong statement in `typsphinx/templates/README.md` is corrected as well.

## Problem

A documentation link posted to X, Slack, Discord or similar shows a bare URL.
Checked 2026-12-25: `/en/latest/`, `/en/stable/` and `/ja/latest/` contain no
`og:` tag.

## Users

- People who see or share a link to the documentation, in English or Japanese.
- The maintainer, who runs one `conf.py` for two Read the Docs projects.

## Success criteria

"Read the Docs build" below means a local `sphinx-build -b html` of
`docs/source` with `READTHEDOCS=True`, `READTHEDOCS_CANONICAL_URL` and
`READTHEDOCS_LANGUAGE` set as Read the Docs sets them.

1. On the documentation site as produced by a Read the Docs build for
   `https://typsphinx.readthedocs.io/en/latest/`, the pages `index.html`,
   `user_guide/configuration.html` and `api/index.html` each carry non-empty
   `og:title`, `og:type`, `og:site_name`, `og:description` and `og:image:alt`
   tags, `twitter:card` with the value `summary_large_image`, and an `og:url`
   equal to that base URL joined with the page's own path.
2. A Read the Docs build for `https://typsphinx.readthedocs.io/ja/latest/` with
   language `ja` gives `og:url` and `og:image` values under
   `https://typsphinx.readthedocs.io/ja/latest/`.
3. The `og:image` value on those pages is an absolute URL whose path below the
   base URL exists in the build output as a 1200x630 PNG, and that picture is
   the white design the user approved (draft "a": the typsphinx wordmark, the
   line "Sphinx documentation to PDF, through Typst", and the `index.rst` to
   `index.pdf` cards). The Typst source of the picture is in the repository
   with the command that regenerates it.
4. The HTML build and the `typstpdf` build of `docs/source` print no Sphinx
   warning that the same build of commit
   4402604ddeebe9da633cd6698a5f213f881d9fe6 does not print, and the PDF keeps
   its extracted text, version string and date aside.
5. `typsphinx/templates/README.md` says that this bundle is copied to
   `<outdir>/_template/typst/` only when the `"typst"` key resolves to this
   built-in template, and names the cases where it does not: `typst_template`,
   a `_typst/base.typ` in the source directory, and `typst_template_package`.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC1 | empty | held-out | Generated pages without a source document (`genindex.html`, `search.html`) carry no `og:` tag, and that is accepted |
| E2 | SC1 | encoding | dismissed | Descriptions are cut by the extension at 200 characters, mid-sentence if need be; the user accepted automatic descriptions (3a) |
| E3 | SC2 | none | dismissed | Two fixed base URLs; builds outside Read the Docs emit relative URLs and the user accepted that (6a) |
| E4 | SC3 | empty | held-out | When the image file is missing from the repository or not copied to the output, a test fails; the extension itself stays silent |
| E5 | SC4 | none | dismissed | A comparison of two fixed commits |
| E6 | SC5 | none | dismissed | Prose in one file |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | all | none | dismissed | Public metadata about public pages; nobody's data is involved |

## Scope: in

- `sphinxext-opengraph` in the `docs` extra and `uv.lock`; the extension and
  its settings in `docs/source/conf.py`.
- One static share image, its Typst source, and tests for tags and image.
- The statement in `typsphinx/templates/README.md` (DOCS-AUDIT queue 5).

## Scope: out (vetoes)

- Images generated per page (matplotlib social cards) — user chose one shared image ("1a").
- Hand-written page descriptions — user chose automatic ones ("3a").
- A release; the root URL (`stable`) gets the tags with the next release.
- Changes to the typsphinx package itself other than the README sentence.
- The macOS CI item (DOCS-AUDIT queue 2, #239).

## Constraints

- No hard-coded `/en/` or version URL in `conf.py`: the file is shared with the
  Japanese project and by every version.
- The Japanese project installs the `docs` extra with pip and ignores `uv.lock`,
  so the extra needs a sensible lower bound on the extension.
- Tests must skip, not fail, where the `docs` extra is not installed (the CI
  test jobs); a check that needs no docs build must run everywhere.
- Read the Docs does not build pull requests here. The live pages and the look
  of the card on social sites are checked after the merge, outside the criteria.
- The missing `graphviz` package in `typsphinx-doc-translations` is fixed by a
  separate pull request there ("5a"), not in this milestone.

## Current state (brownfield only)

- **What exists**: typsphinx 1.0.0. The docs are built by Read the Docs from
  `docs/source/conf.py` (furo) with the `docs` extra. There is no
  `html_static_path`, no `_static` directory and no brand image.
- **Must not break**: the HTML and PDF documentation builds in both languages.
- **Doc-vs-code rulings**: queue 5 `typsphinx/templates/README.md` → fix-doc
  ("4a"); queue 2 stays queued (#239).
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- The real value of `READTHEDOCS_CANONICAL_URL` was read from the Read the Docs
  documentation, not observed in a build of this project.

## Open questions

None.

## Corrections
