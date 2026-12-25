# Archive — 003-docs-ogp

Milestone: docs-ogp
Shipped: 2026-12-26
Final verdict: all criteria met; project verify passed
Waves: 1  Tasks: 1 done / 1 total  Review cycles used: 1
Carried forward: 1 DOCS-AUDIT ruling(s)

## Success criteria at ship

| Criterion | Verdict | Evidence |
|-----------|---------|----------|
| On the documentation site as produced by a Read the Docs build for `https://typsphinx.readthedocs.io/en/latest/`, the pages `index.html`, `user_guide/configuration.html` and `api/index.html` each carry non-empty `og:title`, `og:type`, `og:site_name`, `og:description` and `og:image:alt` tags, `twitter:card` with the value `summary_large_image`, and an `og:url` equal to that base URL joined with the page's own path. | met | docs/source/conf.py:47,74-92; E1: `test_generated_page_has_no_open_graph_tag` in tests/test_docs_opengraph_gate.py, all 13 tests of the file passed in the T001 Verify (.project/build/verify-ledger.jsonl, commit 4992b7ec), and the project Verify at b9b3e0b4 ran the file again without a failure |
| A Read the Docs build for `https://typsphinx.readthedocs.io/ja/latest/` with language `ja` gives `og:url` and `og:image` values under `https://typsphinx.readthedocs.io/ja/latest/`. | met | docs/source/conf.py:76-92 |
| The `og:image` value on those pages is an absolute URL whose path below the base URL exists in the build output as a 1200x630 PNG, and that picture is the white design the user approved (draft "a": the typsphinx wordmark, the line "Sphinx documentation to PDF, through Typst", and the `index.rst` to `index.pdf` cards). The Typst source of the picture is in the repository with the command that regenerates it. | met | docs/og-image.typ:1-34; E4: `test_image_is_covered_by_html_static_path`, `test_image_url_names_a_file_in_the_output` and `test_urls_are_below_the_japanese_base` in tests/test_docs_opengraph_gate.py, all 13 tests of the file passed in the T001 Verify (.project/build/verify-ledger.jsonl, commit 4992b7ec), and the project Verify at b9b3e0b4 ran the file again without a failure; observed failures in .project/review/wave-1.cycle1.md and the T001 Log |
| The HTML build and the `typstpdf` build of `docs/source` print no Sphinx warning that the same build of commit 4402604ddeebe9da633cd6698a5f213f881d9fe6 does not print, and the PDF keeps its extracted text, version string and date aside. | met | .project/review/wave-1.cycle1.md SC4 reports the same result from separate builds |
| `typsphinx/templates/README.md` says that this bundle is copied to `<outdir>/_template/typst/` only when the `"typst"` key resolves to this built-in template, and names the cases where it does not: `typst_template`, a `_typst/base.typ` in the source directory, and `typst_template_package`. | met | typsphinx/templates/README.md:3-18 |

## Contents

- build/evidence.json
- build/verify-ledger.jsonl
- intent/INTENT.md
- plan/PLAN.md
- research/DOCS-AUDIT.md
- research/SYNTHESIS.md
- research/evidence-codebase.md
- review/FINAL.md
- review/final-gap-1.md
- review/wave-1.cycle1.md
- tasks/T001-docs-opengraph.md

## Notes

- none
