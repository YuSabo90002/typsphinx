# Review — wave 1, cycle 1

Reviewed HEAD: 819e068ad7cc22eed59bd73ab0e68ca7380051ff
Review scope: final

Wave verdict: pass
Cycle: 1
Depth: full
Tasks reviewed: 1

Inspection: verify sidecar at the reviewed HEAD; landing commit 4992b7ecf62b4b0983c513c8b46a178039380b10, whose parent is the task base f5ac069eaff2388657aef18ebc2239c9b15567ec. The later commit changes no product file.

## T001 — Add Open Graph metadata and a share image to the documentation site: pass

- ✅ T001/AC1 — `test_page_carries_the_tags` covers the three pages and every tag, with exact `og:url`; passed in the recorded Verify (68 passed, 6 skipped). Confirmed by an own build with the real `conf.py`.
- ✅ T001/AC2 — `TestJapaneseSite` asserts `og:url` and `og:image` below the `/ja/latest/` base; passed in the recorded Verify and confirmed by an own build.
- ✅ T001/AC3 — `_assert_image_in_output` checks the absolute URL, the file and the 1200x630 header. PNG viewed; source equals the approved one; the command in `docs/og-image.typ:5` regenerates the PNG byte for byte.
- ✅ T001/AC4 — `test_extension_adds_no_warning` compares both warning lists and proves the baseline ran without the extension. The task Log records the `typstpdf` comparison; repeated here with the same result (163 pages, equal text, no warning).
- ✅ T001/AC5 — `typsphinx/templates/README.md:3-15` names the condition and all three replacing cases; behaviour confirmed by builds of the setting combinations.
- ✅ T001/AC6 — `test_generated_page_has_no_open_graph_tag` passed for both pages in the recorded Verify.
- ✅ T001/AC7 — The Log records both failures. Repeated in scratch copies: with only the `dev` extra, the static test failed for a deleted PNG and for `html_static_path = ["_other"]`; with the `docs` extra and a deleted PNG, the output checks failed too.
- ✅ T001/AC8 — Fresh environment with only the `dev` extra: 28 passed, 39 skipped, no failure over the five gates; `TestShareImageSource` ran. Each helper handles `ModuleNotFoundError` from `find_spec`. The Log records the environment that lacks only `sphinxext-opengraph`.
- ✅ T001/AC9 — The `uv.lock` diff holds the new package block, the `docs` extra entry and its requires-dist line, nothing else. `black --check .`, `ruff check .` and `mypy typsphinx/` clean in the sidecar.
- ✅ T001/IF1 — None: no interface is declared and none is exchanged.

Warnings (non-blocking):
- none

Windows was checked by reading only: the new gate uses explicit utf-8, joins URL parts through `Path`, passes `SYSTEMROOT`, `TEMP` and `USERPROFILE` to the child, and asserts no localised text.

## Intent coverage

### SC1 — On the documentation site as produced by a Read the Docs build for `https://typsphinx.readthedocs.io/en/latest/`, the pages `index.html`, `user_guide/configuration.html` and `api/index.html` each carry non-empty `og:title`, `og:type`, `og:site_name`, `og:description` and `og:image:alt` tags, `twitter:card` with the value `summary_large_image`, and an `og:url` equal to that base URL joined with the page's own path.: pass
- ✅ Own Read the Docs build with the real `conf.py` (intersphinx included) exited 0; the three pages carry every required tag, non-empty, once each. Held-out edge E1: `test_generated_page_has_no_open_graph_tag` passed for `genindex.html` and `search.html` (task Log Verify, `tests/test_docs_opengraph_gate.py` 13 passed), and my build shows no `og:` tag on either page.
- **Surface**: documentation site
- **Check**: `READTHEDOCS=True READTHEDOCS_CANONICAL_URL=https://typsphinx.readthedocs.io/en/latest/ READTHEDOCS_LANGUAGE=en uv run python -m sphinx -b html docs/source /tmp/tmp.FJOuHRlt38/en`, then parsed the meta tags of the three pages and of `genindex.html` and `search.html` (walkthrough steps 1, 2, 5)
- **Observed**: exit 0. `og:title` is "typsphinx Documentation", "Configuration" and "API Reference"; `og:type` website; `og:site_name` typsphinx; automatic descriptions; `og:image:alt` "typsphinx: Sphinx documentation to PDF, through Typst"; `twitter:card` summary_large_image; `og:url` equals the base URL plus the page path on each page. `genindex.html` and `search.html` have no `og:` tag.

### SC2 — A Read the Docs build for `https://typsphinx.readthedocs.io/ja/latest/` with language `ja` gives `og:url` and `og:image` values under `https://typsphinx.readthedocs.io/ja/latest/`.: pass
- ✅ Own `ja` build with the real `conf.py` exited 0; `og:url` and `og:image` of all three pages are below the Japanese base. `docs/source/conf.py` contains no `/en/`, `/ja/` or version URL.
- **Surface**: documentation site
- **Check**: `READTHEDOCS=True READTHEDOCS_CANONICAL_URL=https://typsphinx.readthedocs.io/ja/latest/ READTHEDOCS_LANGUAGE=ja uv run python -m sphinx -b html docs/source /tmp/tmp.FJOuHRlt38/ja`, then parsed the meta tags (walkthrough step 4)
- **Observed**: exit 0. `og:url` is `https://typsphinx.readthedocs.io/ja/latest/` plus `index.html`, `user_guide/configuration.html` and `api/index.html`; `og:image` is `https://typsphinx.readthedocs.io/ja/latest/_static/og-image.png` on each.

### SC3 — The `og:image` value on those pages is an absolute URL whose path below the base URL exists in the build output as a 1200x630 PNG, and that picture is the white design the user approved (draft "a": the typsphinx wordmark, the line "Sphinx documentation to PDF, through Typst", and the `index.rst` to `index.pdf` cards). The Typst source of the picture is in the repository with the command that regenerates it.: pass
- ✅ The file named by `og:image` is in both outputs with a 1200x630 PNG header, and I viewed it: the approved design. `docs/og-image.typ` equals the approved source in the task, and its documented command regenerated a byte-identical PNG. Held-out edge E4: with the PNG deleted in a scratch copy, `test_image_is_covered_by_html_static_path` and the six output-image checks failed (7 failed, 6 passed); the unchanged tree passes all 13 (task Log Verify).
- **Surface**: documentation site
- **Check**: resolved the path of `og:image` below the base URL in the build output, read the PNG header, and opened `/tmp/tmp.FJOuHRlt38/en/_static/og-image.png` as an image (walkthrough step 3)
- **Observed**: 1200x630, white with a blue top bar, the typsphinx wordmark, the line "Sphinx documentation to PDF, through Typst", the `index.rst` card, an arrow and the `index.pdf` card; nothing is cut off or overlapping.

### SC4 — The HTML build and the `typstpdf` build of `docs/source` print no Sphinx warning that the same build of commit 4402604ddeebe9da633cd6698a5f213f881d9fe6 does not print, and the PDF keeps its extracted text, version string and date aside.: pass
- ✅ Built `git archive` copies of 4402604d and the reviewed HEAD with the real `conf.py`, separate output and doctree directories. `html`: the same single warning in both (`dot` cannot be run on this machine). `typstpdf`: empty warning file in both; 163 pages each, extracted text equal on every page (369922 characters).

### SC5 — `typsphinx/templates/README.md` says that this bundle is copied to `<outdir>/_template/typst/` only when the `"typst"` key resolves to this built-in template, and names the cases where it does not: `typst_template`, a `_typst/base.typ` in the source directory, and `typst_template_package`.: pass
- ✅ `typsphinx/templates/README.md:3-15` states the condition and the three cases. Checked against `builder.py:2424-2530` and `template_engine.py` (`resolve_package_for_engine`, `resolve_template`), and by `typst` builds of nine small projects: no setting copies this bundle; `typst_template` wins over `_typst/base.typ` and over the package; `_typst/base.typ` alone copies `_typst`; `typst_template_package` without `typst_template` copies nothing, also with `_typst/base.typ` present; a document on another key copies only that key.

## Summary for orchestrator

- blocked findings: none
- repeat offenders: none
- warnings worth a human eye: none
