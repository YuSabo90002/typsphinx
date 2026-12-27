# Docs Audit

Repo root: /home/yuta/Documents/typsphinx
Audited: 2026-12-27
Audited HEAD: 2483351c6d896c1bfd801bfe7f06b0df383e7a5b
Alignment mode: no

## Summary

| Verdict | Count |
|---------|-------|
| verified | 92 |
| stale | 0 |
| aspirational | 0 |
| unverifiable | 0 |
| descriptive docs (no testable claims) | 38 |

Worst drift: none; no claim contradicts the code at this HEAD.

Outside Markdown: the macOS CI job has not run since the tests moved to four workers; its next run is Wednesday 2026-12-30 (or a manual dispatch).

## Doc: CHANGELOG.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Graphviz diagrams that do not fit are no longer cut off in the PDF"; scaled down with proportions and caption kept, diagrams that fit unchanged | feature | verified | tests/test_graphviz_fit_render_gate.py passed whole in the sidecar (86 passed) |
| An admonition, captioned table or figure legend with a diagram and too tall for one page "now continues on the next page instead of losing its end" | feature | verified | tests/test_graphviz_fit_render_gate.py passed whole in the sidecar (86 passed) |
| "A Graphviz diagram without a caption that follows text in a list item or in a figure legend no longer aborts the PDF build" | feature | verified | tests/test_graphviz_fit_render_gate.py passed whole in the sidecar (86 passed) |
| "An image inside a paragraph, table cell, block quote, admonition or footnote, including a `\|substitution\|` image or a linked one, was silently missing"; it now appears, and in list items, headings, captions and field lists it sits on its text line | feature | verified | tests/test_inline_image_visibility_render_gate.py passed whole in the sidecar (89 passed). Prior-audit repros: image printed in a heading, an acks item, `parsed-literal`, a `code-block` caption and a field description. Repros not repeated: typsphinx/ has no change since then |
| "Images placed in running text now appear in the PDF" | feature | verified | tests/test_inline_image_visibility_render_gate.py passed whole in the sidecar (89 passed); tests/test_terms_acks_samp_render_gate.py green in the full suite of CI run 52057767127. Prior-audit repro prints a substitution image in a heading, `acks`, a glossary term, `parsed-literal` and a code caption. Repros not repeated: typsphinx/ has no change since then |
| "A standalone `.. image::` with a `:target:` link no longer aborts the PDF build"; ids after text in field lists/definition terms no longer abort | feature | verified | tests/test_inline_image_visibility_render_gate.py passed whole in the sidecar (89 passed); tests/test_inline_image_separator_render_gate.py passed whole in the sidecar (30 passed) |
| "Tables can now hold every kind of content" | feature | verified | tests/test_container_markup_render_gate.py green in the full suite of CI run 52057767127; tests/test_repeated_content_render_gate.py green in the full suite of CI run 52057767127. #249 is closed: prior-audit repro of a function with a list and a code block in its single `:param:` inside a cell builds and prints all text. Repros not repeated: typsphinx/ has no change since then |
| "One limit remains: a captioned figure, table or code block in the header row of a table that is longer than a page is counted again on each page, which shifts the numbers after it" | feature | verified | unchanged: Sidecar repros at this HEAD: figure over 4 pages numbered 1 to 4 in the header and 5 after it; table and code block over 3 pages 1 to 3, then 4 (open issue #243) |
| In a table cell, captioned figures and Graphviz diagrams, titled admonitions, definition lists, glossaries, citations, function signatures and a table after list text build; footnote text present, option list in order; footnote in a table caption works; comment-only cell stays empty | feature | verified | tests/test_container_markup_render_gate.py green in the full suite of CI run 52057767127 (CONSTRUCTS x CELL_KINDS) |
| "Subscripts, superscripts, footnote references, inline targets, `:index:`, `:envvar:`, `:pep:` and inline raw Typst roles can now stand anywhere in a line of text" | feature | verified | tests/test_container_markup_render_gate.py green in the full suite of CI run 52057767127; tests/test_terms_acks_samp_render_gate.py green in the full suite of CI run 52057767127. Prior-audit repro: subscript, superscript, footnote reference, inline target, `:pep:`, `:envvar:`, `:index:` and a raw role in one `.. acks::` item build, all text and the note printed. Repros not repeated: typsphinx/ has no change since then |
| Emphasis, strong and literal text in a field name no longer abort the PDF build | feature | verified | tests/test_container_markup_render_gate.py green in the full suite of CI run 52057767127 (FIELD_NAME_MARKUPS x FIELD_NAME_CONTAINERS) |
| "The text of an inline target ... now appears in the PDF"; `:index:`, `:envvar:` and `:pep:` leave no gap in front of their text | feature | verified | tests/test_container_markup_render_gate.py green in the full suite of CI run 52057767127 (inline-target-* cases, test_target_anchor_prints_no_space) |
| "An admonition with a title inside another admonition, a note or a topic no longer replaces the title of the outer one" | feature | verified | tests/test_container_markup_render_gate.py green in the full suite of CI run 52057767127 (titles-* cases); prior-audit repro prints OUTER and INNER. Repros not repeated: typsphinx/ has no change since then |
| "A list that begins with a nested list, followed by more text in the same item, no longer aborts the PDF build" | feature | verified | tests/test_container_markup_render_gate.py green in the full suite of CI run 52057767127 (block-after-nested-list case); prior-audit repro builds and prints all text. #249 is closed, so lists in a single `:param:` build too. Repros not repeated: typsphinx/ has no change since then |
| "Citations, footnotes, inline targets and images with an id now work in section headings"; the footnote is printed once, on the page of the heading, with the same mark number on the contents page | feature | verified | tests/test_repeated_content_render_gate.py green in the full suite of CI run 52057767127. Prior-audit repro of an image and a footnote in a heading builds, note printed once. Repros not repeated: typsphinx/ has no change since then |
| The header row of a table longer than a page "can now hold anything that is referred to"; the note is printed once, where the table starts, with the same mark on each page | feature | verified | tests/test_repeated_content_render_gate.py green in the full suite of CI run 52057767127 (BLOCKS x TABLES) |
| "A reference to an image in the caption or legend of a figure no longer aborts the PDF build"; same for a Graphviz diagram in a legend and a field list with a target in front of it | feature | verified | tests/test_repeated_content_render_gate.py green in the full suite of CI run 52057767127 |
| "Captions with citations, footnotes or targets now work with a template that prints a list of figures or tables" | feature | verified | tests/test_repeated_content_render_gate.py green in the full suite of CI run 52057767127 (`lists` template) |
| "A footnote now looks the same wherever it is cited first"; in a glossary term, the whole entry was missing without a warning | feature | verified | tests/test_repeated_content_render_gate.py green in the full suite of CI run 52057767127 (NOTE_CONTENTS x CITING_PLACES); tests/test_terms_acks_samp_render_gate.py green in the full suite of CI run 52057767127. Prior-audit repro: glossary terms with and without a footnote print, notes printed, also a list inside a note first cited in `.. acks::`. Repros not repeated: typsphinx/ has no change since then |
| "A footnote cited inside another footnote is now always printed" | feature | verified | tests/test_nested_footnote_render_gate.py passed whole in the sidecar (63 passed). Prior-audit repro: outer note cited in `.. acks::`, both notes printed. Repros not repeated: typsphinx/ has no change since then |
| "Footnote marks are no longer followed by an extra space" | feature | verified | tests/test_repeated_content_render_gate.py green in the full suite of CI run 52057767127 (test_nothing_stands_behind_a_footnote_mark); tests/test_nested_footnote_render_gate.py passed whole in the sidecar (63 passed) |
| "In MyST documents, a reference to a span or a literal with an id ... no longer aborts the PDF build" | feature | verified | tests/test_repeated_content_render_gate.py green in the full suite of CI run 52057767127. CI may skip MyST cases, so they were run here: `-k myst` over the five large render gates -> 121 passed, none skipped (myst-parser installed) |
| "`parsed-literal` blocks and the captions of `code-block` and `literalinclude` now show their markup in the PDF"; a reference to a target in them no longer aborts | feature | verified | tests/test_literal_markup_render_gate.py green in the full suite of CI run 52057767127. Prior-audit repro: image, footnote, referenced target and `:samp:` in `parsed-literal`, image and `:samp:` in a code caption, all present, reference resolves. Repros not repeated: typsphinx/ has no change since then |
| In these blocks background, line numbers, highlighted lines, syntax colors and language badge "stay as they were"; "Code blocks without markup do not change" | feature | verified | tests/test_literal_markup_render_gate.py green in the full suite of CI run 52057767127 (tests at :1142, :1157, :1230, :1298) |
| "Raw Typst in these places, for example from a role or a substitution, was printed as source and now runs, as it does in a paragraph" | feature | verified | tests/test_literal_markup_render_gate.py green in the full suite of CI run 52057767127. Prior-audit repro: `text(red)[RAWP]` from a raw role prints as content in `parsed-literal`. Repros not repeated: typsphinx/ has no change since then |
| "`:download:` no longer prints the warning `Reference node has empty URL`"; it still appears for other references without a URL | feature | verified | tests/test_literal_markup_render_gate.py green in the full suite of CI run 52057767127, including :1421 test_only_downloads_go_without_a_warning; prior-audit repro prints the download text and no such warning. Repros not repeated: typsphinx/ has no change since then |
| "A glossary entry with several terms now shows all of them, each on its own line above the definition"; a `:term:` reference to any of them builds | feature | verified | tests/test_terms_acks_samp_render_gate.py green in the full suite of CI run 52057767127. Prior-audit repro: four terms above one body all print, references to two of them resolve. #245 closed. Repros not repeated: typsphinx/ has no change since then |
| "In MyST documents, a term with several definitions now shows all of them" | feature | verified | tests/test_terms_acks_samp_render_gate.py green in the full suite of CI run 52057767127. Prior-audit repro: three definitions of one term print, also with a list and a code block in them. CI may skip MyST cases, so they were run here: `-k myst` over the five large render gates -> 121 passed, none skipped (myst-parser installed). Repros not repeated: typsphinx/ has no change since then |
| "The names in an `acks` list now keep their markup"; still one sentence, or a bullet list "if an entry holds more than paragraphs"; raw Typst runs; comments are not printed | feature | verified | tests/test_terms_acks_samp_render_gate.py green in the full suite of CI run 52057767127. Prior-audit repro: image, note, bold, math, target and raw role kept, printed as "Ann ..., Eve.". #246 closed. Repros not repeated: typsphinx/ has no change since then |
| "The variable part of `:samp:` and `:file:` ... is now in italics" | feature | verified | tests/test_terms_acks_samp_render_gate.py green in the full suite of CI run 52057767127. Prior-audit repro: emitted as `emph(...)` in `parsed-literal` and in a code caption. #247 closed. Repros not repeated: typsphinx/ has no change since then |
| "The description of a single `:param:`, `:returns:`, `:raises:` or similar field can now hold lists, code blocks, tables, images, admonitions and every other block"; also in docstrings read by autodoc | feature | verified | tests/test_field_blocks_literals_render_gate.py green in the full suite of CI run 52057767127 (FIELDS x BLOCKS, autodoc and napoleon cases). Prior-audit repros: 31 block kinds behind text in each of single `:param:`, `:returns:` and `:raises:` build and print all text (`topic` is refused by docutils itself), also in a note, a list item and a table cell, through autodoc, and with a list as the only content. #249 closed. Repros not repeated: typsphinx/ has no change since then |
| "Several paragraphs in such a description ... are now separate paragraphs. The first one stays on the line of the field name, and everything else stands below it" | feature | verified | tests/test_field_blocks_literals_render_gate.py green in the full suite of CI run 52057767127. Prior-audit repro, text positions: param, returns, return, raises, rtype, var, ivar, keyword and JS throws all do so. Fields the domain does not know (`:yields:`, `:Example:`) put every paragraph below the name as ordinary field lists do; they never had the joined-paragraph defect. Repros not repeated: typsphinx/ has no change since then |
| "With several parameters, an `image` directive or a raw Typst block behind text now stands on its own line" | feature | verified | tests/test_field_blocks_literals_render_gate.py green in the full suite of CI run 52057767127. Prior-audit repro: raw block printed on its own line, image shown. A `rubric` there still shares the line of the text (prior-audit repro, open issue #252); the sentence does not name it. Repros not repeated: typsphinx/ has no change since then |
| "Paragraphs in which another extension puts blocks work as well" | feature | verified | tests/test_field_blocks_literals_render_gate.py green in the full suite of CI run 52057767127 (BLOCKS in a paragraph filled by the gate's own extension) |
| "Inline code that goes over a line end in the source is no longer broken at that place in the PDF"; includes `:samp:`, `:file:`, `:program:`, `:command:`, types in field lists and code captions; "`parsed-literal` and code blocks keep their line ends" | feature | verified | tests/test_field_blocks_literals_render_gate.py green in the full suite of CI run 52057767127 (LITERALS x LINES). Prior-audit repros: a space in plain literals, the four roles, field types, code, figure and table captions, titles, notes, table cells, definitions, `acks` and eight more roles; `parsed-literal` and `code-block` keep their lines. #250 closed. Repros not repeated: typsphinx/ has no change since then |
| "In MyST documents, bold text inside bold text and italic text inside italic text ... no longer abort the PDF build with `unclosed delimiter`" | feature | verified | tests/test_field_blocks_literals_render_gate.py green in the full suite of CI run 52057767127. Prior-audit repro: nested bold and italic, also mixed three deep, in a paragraph, list, heading and table cell build with all text. CI may skip MyST cases, so they were run here: `-k myst` over the five large render gates -> 121 passed, none skipped (myst-parser installed). Repros not repeated: typsphinx/ has no change since then |
| "[1.0.0] - 2026-12-12" is released | status | verified | unchanged: `gh release list` -> v1.0.0 published 2026-12-12, still Latest; PyPI JSON -> version 1.0.0 |
| `typst_package` renamed to `typst_template_package`; `typst_use_mitex` and `typst_package_imports` removed, each with one warning | config | verified | typsphinx/removed_config.py:47,89; tests/test_removed_config_deprecation_gate.py passed in the sidecar (10 modules, not slow: 100 passed) |

## Doc: CLAUDE.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "tox  # env_list: py312, py313, py314, lint, type, cov, docs"; docs-html, docs-pdf and linkcheck envs | command | verified | sidecar `tox -l` -> exactly those seven; `tox config` -> docs-html, docs-pdf and linkcheck resolve (tox.ini:67,75,92); HTML, PDF and linkcheck builds run directly in the sidecar (not through tox) -> all exit 0, typsphinx.pdf produced, no broken links |
| `black --check .`, `ruff check .`, `mypy typsphinx/` | command | verified | sidecar: 433 files unchanged; All checks passed; no issues found in 10 source files |
| `pytest -m "not slow"` | command | verified | sidecar: `pytest -m "not slow"` over 10 targeted modules -> 100 passed; full suite not run here. CI run 52057767127 (276493b3, same tree outside .project/): success, all 9 test jobs success |
| `pytest`, single-file run and `pytest --cov=typsphinx --cov-report=term-missing` | command | verified | sidecar: `pytest --collect-only` -> 5406 tests, exit 0; tests/test_translator.py -> 151 passed; the coverage command on tests/test_entry_points.py -> 2 passed with the term-missing table. Full suite not run here |
| "pytest -n 4 --dist loadfile  # full suite in four workers, as tox and CI run it" | command | verified | sidecar: those options over 4 test files -> 191 passed on gw workers; `tox config` shows them in py314 and cov; full suite passed that way in CI run 52057767127 (276493b3, same tree outside .project/) |
| "pytest tests/ --shard 1/2  # only the test files of one shard, as on Windows in CI" | command | verified | sidecar `--collect-only`: shard 1/2 -> 3134 and 2/2 -> 2272 of 5406 tests, which add up to the whole suite; `--shard 3/2` is refused |
| "tox -e py314 -- tests/ --shard 2/2  # one shard through tox" | command | verified | sidecar, same command plus `--collect-only -q` -> 2272 of 5406 tests collected, py314 OK |
| Architecture module list (builder, writer, translator, template_engine, typst_deps, template_registry, removed_config, pathfmt, pdf) | structure | verified | `ls typsphinx` matches; typsphinx/translator.py is the largest at 9953 lines |
| `finish()` writes `_typsphinx/deps.typ`, then copies used bundles, then warns on dependency drift | feature | verified | typsphinx/builder.py:2548-2551 calls in that order (image copy between the first two) |
| Content files carry the two-line deps preamble and no template; `render_wrapper()` applies the template once per `typst_documents` entry | feature | verified | typsphinx/writer.py:235,266,270; sidecar examples/advanced index.typ (two-line preamble, no template) vs advanced-example.typ |
| "The five Typst Universe `@preview` package versions ... have a single source: `DEFAULT_PACKAGES`" | structure | verified | typsphinx/typst_deps.py:92 DEFAULT_PACKAGES; tests/test_preview_version_sync.py passed in the sidecar (10 modules, not slow: 100 passed) |
| `removed_config.py` warns for six removed names and honours the renamed `typst_package` | config | verified | typsphinx/removed_config.py:47-89 (six names plus the rename); tests/test_removed_config_deprecation_gate.py passed in the sidecar (10 modules, not slow: 100 passed) |
| User-facing `typst_*` config values are registered in `__init__.py` | config | verified | typsphinx/__init__.py:45-64, all eight values read |
| `pathfmt.py` has zero typsphinx-internal imports and is used by builder, writer, translator and template_registry | structure | verified | typsphinx/pathfmt.py:43 imports only os; quote_path imported at typsphinx/builder.py:23, writer.py:15, translator.py:22 and template_registry.py:33 |
| "Most tests are subprocess gates" | structure | verified | 156 of 209 tests/test_*.py files are *gate.py; 147 use sys.executable |
| "`tests/roots/` holds only `test-basic`, which a few tests reach by its explicit path (none takes the `rootdir` fixture)" | structure | verified | `ls tests/roots` -> test-basic only; explicit paths in tests/test_codly2_output_gate.py, tests/test_preview_version_sync.py, tests/test_target_name_render_gate.py; `grep -rn rootdir tests/*.py` matches only the definition at tests/conftest.py:56 |
| "Python 3.12+ is required"; line length 88; `E501` and `N802` ignored | config | verified | pyproject.toml:10 requires-python, :113 and :137 line-length 88, :145 E501, :149 N802 |
| "`tox.ini` pins `tox-uv~=1.35`" | config | verified | tox.ini:17; tests/test_toolchain_config_gate.py passed in the sidecar (10 modules, not slow: 100 passed) |
| "runs the test job on an ubuntu/windows × py312/py313/py314 matrix plus lint, type and cov jobs"; macOS is not in that matrix | integration | verified | .github/workflows/ci.yml:16-50; job list of CI run 52057767127 (276493b3, same tree outside .project/): 15 jobs, all success, none on macOS; tests/test_ci_matrix_gate.py passed in the sidecar (10 modules, not slow: 100 passed). The run for this HEAD itself, 52060100485, was still in progress |
| "tox passes `-n 4 --dist loadfile` to pytest (`release.yml` repeats it) ... `addopts` does not, so a plain `pytest` is serial" | config | verified | tox.ini:43,65; .github/workflows/release.yml:82; pyproject.toml:93 addopts `-v --strict-markers`; tests/test_parallel_tests_gate.py passed in the sidecar (10 modules, not slow: 100 passed) |
| "Windows runs in two jobs per Python version ... `tests/conftest.py` picks the shard from a checksum of the file name, so a new test file needs no list" | integration | verified | .github/workflows/ci.yml:27-44; tests/conftest.py:48 crc32 of the file name; CI run 52057767127 (276493b3, same tree outside .project/): six Windows jobs, (1/2) and (2/2) for each Python version |
| "A new commit in a pull request cancels the older CI run" | integration | verified | .github/workflows/ci.yml:12-14 group by pull request number with cancel-in-progress; tests/test_ci_matrix_gate.py passed in the sidecar (10 modules, not slow: 100 passed). Read from the config; no such cancelled run exists yet to observe |
| "`macos.yml` runs the test suite on macOS with py3.14 once a week (Wednesdays) and on manual dispatch only, because a macOS job that never gets a runner would fail the whole CI run" | integration | verified | .github/workflows/macos.yml:8-12 (cron `17 3 * * 3`, workflow_dispatch), :20 macos-latest, :40 tox -e py314 with --shard 1/1; tests/test_ci_matrix_gate.py passed in the sidecar (10 modules, not slow: 100 passed). The only run, manual 51912174876 (2026-12-26), succeeded but predates the four-worker change; no macOS run has used it yet |
| "A weekly `drift.yml` re-resolves latest allowed deps and files an issue on breakage. `release.yml` publishes to PyPI" | integration | verified | .github/workflows/drift.yml:5,48; latest scheduled run 50731259350 (2026-12-21) success; .github/workflows/release.yml:127 publish-pypi job |
| On NixOS seven shims (`uv`, `tox`, `ruff`, `black`, `mypy`, `pytest`, `sphinx-build`) walk up to `.venv/bin/<tool>`; missing tool exits 127; `uv` falls back to nixpkgs | config | verified | static read of flake.nix:82-150 (venvWalk, venvShimOnStop, venvShimNames, uvShim). Not executed: this session's uv is /etc/profiles/per-user/yuta/bin/uv, not the shim |
| Worktree recipe `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev`, then `uv run`, binds to the worktree copy | command | verified | sidecar sync (with --extra docs --locked) exit 0; `.venv` python imports typsphinx from the sidecar path |

## Doc: README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "Python 3.12 or higher", "Sphinx 9.1 or higher (below 10)", "typst-py 0.15.0 or higher (below 0.16)" | config | verified | pyproject.toml:10 requires-python >=3.12, :29 sphinx>=9.1,<10, :31 typst>=0.15.0,<0.16 |
| "typsphinx is auto-discovered via entry points" | integration | verified | pyproject.toml:72 sphinx.builders entry points; tests/test_entry_points.py passed in the sidecar (10 modules, not slow: 100 passed) |
| `pip install typsphinx` | command | verified | PyPI JSON -> typsphinx 1.0.0; install from PyPI itself not run |
| `sphinx-build -b typst` and `sphinx-build -b typstpdf` generate Typst files and PDF | command | verified | sidecar builds of examples/basic and examples/advanced -> .typ files and basic-example.pdf, advanced-example.pdf; no Typst CLI on PATH |
| "LaTeX syntax via mitex, or native Typst math syntax" | feature | verified | tests/test_math_mitex.py and tests/test_math_native.py passed in the sidecar (10 modules, not slow: 100 passed) |
| Graphviz diagrams compile "without a Graphviz installation" | feature | verified | tests/test_graphviz_render_gate.py passed whole in the sidecar (14 passed, slow tests included) on a host without `dot` on PATH |
| Citations and sphinxcontrib-bibtex bibliographies render in the output | feature | verified | tests/test_citation_render_gate.py (9 passed) and tests/test_bibtex_citation_render_gate.py (13 passed) passed whole in the sidecar |
| Documentation quick links and the Japanese documentation link | integration | verified | unchanged: curl -> 200 for every readthedocs guide and quick link, including /ja/latest/ |
| "Status: Stable (v1.0.0)" | status | verified | pyproject.toml:7 version 1.0.0 and :17 classifier 5 - Production/Stable |

## Doc: examples/advanced/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Project structure with `_typst/custom.typ`, index and two chapters | structure | verified | unchanged: `ls -R examples/advanced` |
| Build generates advanced-example.typ, index.typ, chapter1.typ, chapter2.typ and `_template/typst/custom.typ` | command | verified | sidecar typst build -> exactly those files plus _typsphinx/deps.typ |
| `sphinx-build -b typstpdf . _build/pdf` creates `.typ` and `.pdf` | command | verified | sidecar build -> advanced-example.pdf and the .typ files |
| toctree becomes a compile-time guard inside index.typ | feature | verified | unchanged: sidecar examples/advanced index.typ carries the guarded `context` block with both include() calls |
| important renders as `warning(...)`, seealso as `tip(...)` | feature | verified | typsphinx/translator.py:7821,7841 (visit_important, visit_seealso); tests/test_admonitions.py passed in the sidecar (10 modules, not slow: 100 passed) |
| `typst_elements` accepts only papersize / fontsize / lang; "any other key aborts the build" | config | verified | unchanged: typsphinx/template_engine.py:112 ELEMENTS_ALLOWLIST and the ExtensionError at :566; scratch build with key foo aborts |

## Doc: examples/basic/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| typst build creates basic-example.typ and index.typ at the root and copies the template to `_template/typst/` | command | verified | sidecar build -> basic-example.typ, index.typ, _template/typst/base.typ (with the bundle README.md) |
| typstpdf build creates both `.typ` and `.pdf` | command | verified | sidecar build -> basic-example.pdf with its .typ files |
| `deps.typ` imports codly, codly-languages, mitex, gentle-clues and diagraph | structure | verified | unchanged: typsphinx/typst_deps.py:92 DEFAULT_PACKAGES; the five imports read in the sidecar examples/basic _typsphinx/deps.typ |

## Doc: examples/charged-ieee/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| Both approaches build with `sphinx-build -b typst -c . source build/typst` and paper.typ then compiles | command | verified | sidecar: both built; paper.typ compiled via typst-py (Typst CLI not installed), 77760-byte PDF each |
| "Both approaches produce identical output when configured correctly" | feature | verified | unchanged: pypdf text of the two sidecar PDFs is equal on both pages; visual identity not compared |
| Approach 2 hardcodes department, organization and location and derives each email from the name | structure | verified | unchanged: examples/charged-ieee/approach2/source/_typst/_template.typ ieee_authors |
| Setting both `typst_template_package` and `typst_template` warns and ignores the package | config | verified | unchanged: typsphinx/builder.py:2443-2450; scratch build setting both prints that warning and copies the local template |

## Doc: typsphinx/templates/README.md

| Claim | Type | Verdict | Evidence |
|-------|------|---------|----------|
| "copied to `<outdir>/_template/typst/` only when at least one document uses the `"typst"` key and that key resolves to the built-in template" | feature | verified | unchanged: typsphinx/builder.py:2180 records used keys. Sidecar: examples/basic gets base.typ and README.md; a scratch project whose only document selects key k gets no _template/typst/ |
| With `typst_template` set, "the directory of that template is copied to `<outdir>/_template/typst/` instead" | config | verified | unchanged: scratch build with mine/my.typ -> _template/typst/my.typ only; examples/advanced -> custom.typ only |
| With `_typst/base.typ` present and neither setting used, "the `_typst` directory is copied there instead" | config | verified | unchanged: scratch build -> _template/typst/ holds the shadow base.typ and its sibling file; typsphinx/template_engine.py:41 |
| With `typst_template_package` set without `typst_template`, "nothing is copied for this key" | config | verified | unchanged: scratch build and examples/charged-ieee/approach1 -> no _template/ at all |
| `README.md` is "the wheel-content canary for the packaging check in `.github/workflows/ci.yml`" | integration | verified | .github/workflows/ci.yml:183 "Verify wheel carries the template bundle" step targets typsphinx/templates/README.md; Build Package job success in CI run 52057767127 (276493b3, same tree outside .project/) |
| "Each registered key gets its own `<outdir>/_template/<key>/` directory" | feature | verified | scratch build with key k -> _template/k/my.typ; tests/test_bundle_layout_sweep_gate.py passed in the sidecar (10 modules, not slow: 100 passed); package-only keys have nothing to copy |


## Descriptive docs

- .agents/skills/async-python-patterns/SKILL.md
- .agents/skills/async-python-patterns/references/details.md
- .agents/skills/code-review-excellence/SKILL.md
- .agents/skills/deployment-pipeline-design/SKILL.md
- .agents/skills/deployment-pipeline-design/references/advanced-strategies.md
- .agents/skills/deployment-pipeline-design/references/details.md
- .agents/skills/docx/SKILL.md
- .agents/skills/error-handling-patterns/SKILL.md
- .agents/skills/error-handling-patterns/references/details.md
- .agents/skills/find-skills/SKILL.md
- .agents/skills/git-advanced-workflows/SKILL.md
- .agents/skills/git-advanced-workflows/references/details.md
- .agents/skills/github-actions-templates/SKILL.md
- .agents/skills/pdf/SKILL.md
- .agents/skills/pdf/forms.md
- .agents/skills/pdf/reference.md
- .agents/skills/pptx/SKILL.md
- .agents/skills/python-performance-optimization/SKILL.md
- .agents/skills/python-performance-optimization/references/advanced-patterns.md
- .agents/skills/python-performance-optimization/references/details.md
- .agents/skills/python-testing-patterns/SKILL.md
- .agents/skills/python-testing-patterns/references/advanced-patterns.md
- .agents/skills/python-testing-patterns/references/details.md
- .agents/skills/secrets-management/SKILL.md
- .agents/skills/skill-creator/SKILL.md
- .agents/skills/skill-creator/agents/analyzer.md
- .agents/skills/skill-creator/agents/comparator.md
- .agents/skills/skill-creator/agents/grader.md
- .agents/skills/skill-creator/references/schemas.md
- .agents/skills/sql-code-review/SKILL.md
- .agents/skills/sql-optimization/SKILL.md
- .agents/skills/uv-package-manager/SKILL.md
- .agents/skills/uv-package-manager/references/advanced-patterns.md
- .agents/skills/xlsx/SKILL.md
- AGENTS.md
- WORKFLOW.md
- tests/fixtures/inline_image_visibility_render_gate/myst/index.md
- tests/fixtures/state_guard_shapes_evidence/49-SHAPES-RED-EVIDENCE.md

Scope: `.agents/skills/**` are third-party skill bundles. AGENTS.md and WORKFLOW.md describe the installed GSD Path pipeline, a dependency. The myst index.md is fixture input. 49-SHAPES-RED-EVIDENCE.md is a dated capture of a pre-fix tree, not a statement about current behaviour. CHANGELOG.md was checked for Unreleased and the 1.0.0 release only; older entries are release history. README's "Production ready" wording carries an archived `accept-drift` ruling (milestone 001, queue 1) and is not raised again; that number is not reused. Queue items 2 to 13 were fixed in earlier milestones and are retired; the queue is empty and a new item starts at 14. Issues #243 and #252 are still open and were not reproduced again (no product code changed since the prior audit); no CHANGELOG sentence denies them (#243 is named as a limit).

## Alignment (alignment mode only)

- **INTENT success criteria**: n/a (alignment mode no)
- **Done tasks**: n/a
- **SYNTHESIS decisions**: n/a
- **STATE vs frontmatter**: n/a

## User rulings

| Queue # | Ruling | User's words | Planned |
|---------|--------|--------------|---------|
| 2 | fix-code | "全部推奨どおりでOK" (4a: file an issue, #239, and fix setting and wording together later) | T002 |
| 3 | fix-doc | "2a 3a 4a" (4a: fix the two stale statements in this milestone) | T001 |
| 4 | fix-doc | "2a 3a 4a" (4a: fix the two stale statements in this milestone) | T001 |
| 5 | fix-doc | "1a 2a 3a 4a 5a 6a" (4a: fix the wrong statement in typsphinx/templates/README.md in this milestone) | T001 |
| 6 | fix-code | "全部推奨どおりでOK" (the over-broad sentence becomes true through the fixes of this milestone) | T001 |
| 7 | fix-code | "全部推奨どおりでOK" (the over-broad sentence becomes true through the fixes of this milestone) | T001 |
| 8 | fix-code | "全部推奨どおりでOK" (1a 2a: render the markup in this milestone) | T001 |
| 9 | fix-code | "全部推奨どおりでOK" (1a 2a: render the markup in this milestone) | T001 |
| 10 | fix-doc | "全部推奨どおりでOK" (6a: comment on #243 and name code blocks in the sentence) | T001 |
| 11 | accept-drift | "承認" (the sentence stays until #245 is fixed) | n/a (accept-drift) |
| 12 | fix-code | "全部推奨どおりでOK" (the over-broad sentence becomes true through the fixes of #245 and #246 in this milestone) | T001 |
| 13 | fix-code | "全部推奨どおりでOK" (the over-broad sentence becomes true through the fixes of #245 and #246 in this milestone) | T001 |

## Remediation queue

| # | Doc | Claim | Verdict | Class | Suggested action |
|---|-----|-------|---------|-------|------------------|
