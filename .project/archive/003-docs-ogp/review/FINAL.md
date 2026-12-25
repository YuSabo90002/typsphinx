# Final Review — typsphinx

Reviewed HEAD: b9b3e0b4f8fab52d076cf42d88d72a66f67d660e
Overall verdict: pass

## Success criteria

### SC1 — On the documentation site as produced by a Read the Docs build for `https://typsphinx.readthedocs.io/en/latest/`, the pages `index.html`, `user_guide/configuration.html` and `api/index.html` each carry non-empty `og:title`, `og:type`, `og:site_name`, `og:description` and `og:image:alt` tags, `twitter:card` with the value `summary_large_image`, and an `og:url` equal to that base URL joined with the page's own path.

- **Verdict**: met
- **Surface**: documentation site
- **Check**: `READTHEDOCS=True READTHEDOCS_CANONICAL_URL=https://typsphinx.readthedocs.io/en/latest/ READTHEDOCS_LANGUAGE=en uv run python -m sphinx -b html docs/source /tmp/tmp.0KdFIGUC3U/en`, then parsed the meta tags of the three pages, `genindex.html` and `search.html` (walkthrough steps 1, 2 and 5)
- **Observed**: Exit 0. `og:title` is "typsphinx Documentation", "Configuration" and "API Reference"; `og:type` is website; `og:site_name` is typsphinx; each `og:description` is a non-empty automatic text; `og:image:alt` is "typsphinx: Sphinx documentation to PDF, through Typst"; `twitter:card` is summary_large_image; `og:url` is https://typsphinx.readthedocs.io/en/latest/ plus index.html, user_guide/configuration.html and api/index.html. E1: `genindex.html` and `search.html` carry no `og:` tag, the accepted behaviour.
- **Reference**: docs/source/conf.py:47,74-92; E1: `test_generated_page_has_no_open_graph_tag` in tests/test_docs_opengraph_gate.py, all 13 tests of the file passed in the T001 Verify (.project/build/verify-ledger.jsonl, commit 4992b7ec), and the project Verify at b9b3e0b4 ran the file again without a failure
- **Finding**: none
- **Fix direction**: none

### SC2 — A Read the Docs build for `https://typsphinx.readthedocs.io/ja/latest/` with language `ja` gives `og:url` and `og:image` values under `https://typsphinx.readthedocs.io/ja/latest/`.

- **Verdict**: met
- **Surface**: documentation site
- **Check**: `READTHEDOCS=True READTHEDOCS_CANONICAL_URL=https://typsphinx.readthedocs.io/ja/latest/ READTHEDOCS_LANGUAGE=ja uv run python -m sphinx -b html docs/source /tmp/tmp.0KdFIGUC3U/ja`, then parsed the meta tags of the three pages (walkthrough step 4)
- **Observed**: Exit 0. `og:url` is https://typsphinx.readthedocs.io/ja/latest/ plus each page's own path and `og:image` is https://typsphinx.readthedocs.io/ja/latest/_static/og-image.png on all three pages. No page of the 25 in the output has an `og:url` outside that base. `docs/source/conf.py` holds no language or version URL of the site.
- **Reference**: docs/source/conf.py:76-92
- **Finding**: none
- **Fix direction**: none

### SC3 — The `og:image` value on those pages is an absolute URL whose path below the base URL exists in the build output as a 1200x630 PNG, and that picture is the white design the user approved (draft "a": the typsphinx wordmark, the line "Sphinx documentation to PDF, through Typst", and the `index.rst` to `index.pdf` cards). The Typst source of the picture is in the repository with the command that regenerates it.

- **Verdict**: met
- **Surface**: documentation site
- **Check**: Resolved `og:image` below the base URL in the English and Japanese output, read the PNG headers, and opened `/tmp/tmp.0KdFIGUC3U/en/_static/og-image.png` as an image (walkthrough step 3); ran the command documented in `docs/og-image.typ` into a scratch file and compared it with `cmp`
- **Observed**: `og:image` is absolute and names `_static/og-image.png`, present in both outputs as a 1200x630 PNG. The picture is white with a blue top bar, the typsphinx wordmark, the line "Sphinx documentation to PDF, through Typst", the `index.rst` card, an arrow and the `index.pdf` card; nothing is cut off or overlapping. The regenerated PNG is byte-identical to the committed one. E4: the source check and the output checks pass on this tree, and the wave review saw them fail in scratch copies with the PNG deleted (7 failed, 6 passed).
- **Reference**: docs/og-image.typ:1-34; E4: `test_image_is_covered_by_html_static_path`, `test_image_url_names_a_file_in_the_output` and `test_urls_are_below_the_japanese_base` in tests/test_docs_opengraph_gate.py, all 13 tests of the file passed in the T001 Verify (.project/build/verify-ledger.jsonl, commit 4992b7ec), and the project Verify at b9b3e0b4 ran the file again without a failure; observed failures in .project/review/wave-1.cycle1.md and the T001 Log
- **Finding**: none
- **Fix direction**: none

### SC4 — The HTML build and the `typstpdf` build of `docs/source` print no Sphinx warning that the same build of commit 4402604ddeebe9da633cd6698a5f213f881d9fe6 does not print, and the PDF keeps its extracted text, version string and date aside.

- **Verdict**: met
- **Check**: `uv run python -m sphinx -b html` and `uv run python -m sphinx -b typstpdf` on `docs/source` of the reviewed HEAD and of a `git archive` copy of 4402604ddeebe9da633cd6698a5f213f881d9fe6, then compared the warnings and the text per page with pypdf
- **Observed**: All four builds exit 0. `html`: the same single warning in both (the `dot` command cannot be run on this machine). `typstpdf`: no warning in either. Both PDFs have 163 pages with equal extracted text on every page (369922 characters).
- **Reference**: .project/review/wave-1.cycle1.md SC4 reports the same result from separate builds
- **Finding**: none
- **Fix direction**: none

### SC5 — `typsphinx/templates/README.md` says that this bundle is copied to `<outdir>/_template/typst/` only when the `"typst"` key resolves to this built-in template, and names the cases where it does not: `typst_template`, a `_typst/base.typ` in the source directory, and `typst_template_package`.

- **Verdict**: met
- **Check**: Read `typsphinx/templates/README.md`; `uv run python -m sphinx -q -E -b typst` on four small projects: default, `typst_template`, `_typst/base.typ`, `typst_template_package`
- **Observed**: The README states the condition and names the three replacing cases. The default project gets `README.md` and `base.typ` of this bundle in `_template/typst/`; `typst_template` gets only the directory of its own template; `_typst/base.typ` gets only the `_typst` directory; `typst_template_package` gets no `_template/typst/`.
- **Reference**: typsphinx/templates/README.md:3-18
- **Finding**: none
- **Fix direction**: none
