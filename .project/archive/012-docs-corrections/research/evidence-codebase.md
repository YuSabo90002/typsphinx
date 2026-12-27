# Evidence — codebase

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-27 (Audited HEAD d3476e3c4dac4190ffaa46087621ac97062dc701, sidecar `verify/inspect-codebase`)
Checks run (all in the sidecar, after `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs`; CPython 3.14.4, Sphinx 9.1.1, docutils 0.22.4):
- `LC_ALL=C uv run pytest -n 4 --dist loadfile --cov=typsphinx -q tests/` → 5456 passed, 7 skipped, coverage 77 %, 153 s, exit 0
- `sphinx-build -b html docs/source` → exit 0, 1 warning (no `dot` binary on this machine)
- `sphinx-build -b typstpdf docs/source` → exit 0, no warnings
- about 45 small Sphinx projects built with `-b typst` or `-b typstpdf`, using the code blocks copied out of the .rst pages by script → results in the findings
- AST scan of all typsphinx docstrings, compared with the built API page
- `gh repo view` (Discussions, code of conduct)
- Not run: ruff, black, mypy, tox, linkcheck, a build without a network

## Map

- **Stack**: Python >=3.12, sphinx >=9.1,<10, docutils >=0.21,<0.23, typst (typst-py) >=0.15,<0.16; uv, tox, setuptools; version 1.0.1.
- **Entry points**: `sphinx.builders` entry points `typst` and `typstpdf`; `typsphinx.setup()`.
- **Architecture**: builder.py writes one content file per docname and one wrapper per `typst_documents` entry; writer.py runs translator.py (9953 lines) and applies template_engine.py for wrappers only; template_registry.py resolves template keys; typst_deps.py generates `_typsphinx/deps.typ`; pdf.py compiles.
- **Conventions**: black 88, ruff, mypy; tests are mostly subprocess gates (`tests/test_*_gate.py`) over fixture projects; many gates read docs text. Docs prose is hard-wrapped reST; Google-style docstrings.
- **Maturity**: production/stable; suite green at the baseline. API page renders builder, pdf, writer, translator and template_engine only (`docs/source/api/index.rst`); `__init__`, typst_deps, template_registry, removed_config and pathfmt are not rendered. Private members (`_name`) are not rendered.
- **Recent activity**: M009 parallel CI, M010 release 1.0.1, M011 Typst package updates with Renovate. No product work since.

## How to read the findings

R = reported by the owner, N = new. "Class" is wrong fact, misleading or cosmetic. Line numbers are exact for the audited HEAD. All 16 .rst pages were read once; quickstart.rst, bibliography.rst, api/index.rst, user_guide/index.rst and the release steps in changelog.rst had no error.

## Finding: R01 — templates.rst uses a font file path as a font name

- **Claim**: [confirmed; wrong fact] Line 113 `#set text(font: "fonts/custom.otf")` names a file; Typst takes a family name and silently falls back. Beyond that, a font that sits only in the bundle is not found even by its family name: `compile_typst_file_to_pdf()` calls `typst.compile(typ_path, root=root_dir)` without `font_paths`. So the list at lines 83 and 102-103 ("assets like fonts", `fonts/custom.otf # Automatically copied`) is true for the copy but not for use. configuration.rst:235 repeats "fonts ... reach the output".
- **Source**: docs/source/user_guide/templates.rst:83,102-103,113; docs/source/user_guide/configuration.rst:233-236; typsphinx/pdf.py (compile_typst_file_to_pdf). Run with a renamed font present only in the bundle: path form gives `unknown font family: fonts/custom.otf`, family form gives `unknown font family: zzcustom`; with `font_paths=[.../_template/typst/fonts]` the family form embeds the font, the path form still does not. The Sphinx build prints no warning in either case.
- **Confidence**: high
- **Why it matters here**: Replacing the path by a family name alone still leaves an example that does not work. The text must say that the font has to be installed on the system (or known through TYPST_FONT_PATHS, not tested) or use another asset.

## Finding: R02 — stray space after a slash at a line break

- **Claim**: [confirmed; cosmetic] A literal followed by `/` at the end of a source line renders with a space ("fontsize/ lang"). Two places only.
- **Source**: docs/source/user_guide/templates.rst:375-376; docs/source/user_guide/configuration.rst:556-557; `grep -rnE` for lines ending in a literal plus slash finds no third place
- **Confidence**: high
- **Why it matters here**: Re-wrap only.

## Finding: R03 — "one parameter short of the unconditional subset" is wrong

- **Claim**: [confirmed; wrong fact] The unconditional subset is `title`, `authors`, `date`, `lang` (same page, lines 318-320). The template declares only `title`, so it is three short. Only templates.rst has the phrase.
- **Source**: docs/source/user_guide/templates.rst:431-434; build without `params` fails with `unexpected argument: authors`
- **Confidence**: high
- **Why it matters here**: No test pins the phrase.

## Finding: R04 — the Academic template sentence is unclear

- **Claim**: [confirmed; misleading] "none of which is the auto-derived default set on its own" says nothing checkable: `title` and `authors` are auto-derived, `abstract` and `keywords` are not, and `date` and `lang` are not declared, which is why `params` is needed. The example itself builds.
- **Source**: docs/source/user_guide/templates.rst:462-464; example built with typstpdf, exit 0
- **Confidence**: high
- **Why it matters here**: Wording fix, sample can stay.

## Finding: R05 — `uv sync --extra dev` does not install the documentation tools

- **Claim**: [confirmed; wrong fact] Lines 47 and 60 say "all dependencies" and "Documentation tools". furo, sphinx-autodoc-typehints, sphinx-intl, myst-parser and sphinxext-opengraph are only in the `docs` extra. `dev` also holds tox, pytest-xdist, pre-commit, twine and build. contributing.rst:27 says only "development dependencies" and is right.
- **Source**: docs/source/installation.rst:47,53,55-60; pyproject.toml optional-dependencies
- **Confidence**: high
- **Why it matters here**: `uv sync --extra dev --extra docs` is the working command (used for this scan); `tox -e docs` needs only `dev`.

## Finding: R06 — no "per-file" configuration exists; the sample gives both documents one template

- **Claim**: [confirmed; wrong fact] Lines 246-262 promise different templates for different documents, but both entries name `"typst"` and Sphinx has no `per-file` configuration. The real feature is `typst_document_templates` with a registry key as fifth element. The heading "Conditional Content" does not match either.
- **Source**: docs/source/examples/advanced.rst:243-262; docs/source/user_guide/configuration.rst:240-310; typsphinx/template_registry.py
- **Confidence**: high
- **Why it matters here**: Text should point to Per-Document Templates.

## Finding: R07 — the "with BibTeX" example has no BibTeX

- **Claim**: [confirmed; wrong fact] The sample uses plain `[Smith2023]_` citations and no sphinxcontrib-bibtex. The "Custom template with bibliography" adds a comment "Bibliography rendered from .bib file" but renders nothing: the PDF gets a second, empty "References" page.
- **Source**: docs/source/examples/advanced.rst:264-311; built PDF: References with the entry, then a last page holding only "References"; docs/source/user_guide/bibliography.rst:212-222 says Typst bibliography() is not used
- **Confidence**: high
- **Why it matters here**: The template half is best removed or replaced by a link to the bibliography page.

## Finding: R08 — output_layout.rst says the fifth element is omitted, the example passes it

- **Claim**: [confirmed; wrong fact] Line 28 passes `"typst"`; line 35 says "This entry's fifth element is omitted".
- **Source**: docs/source/user_guide/output_layout.rst:25-39
- **Confidence**: high
- **Why it matters here**: Same error in builders.rst, see N10.

## Finding: R09 — wrappers and content files are not always at the output root

- **Claim**: [confirmed; wrong fact] "both at the output directory's root" is false for a target with a path and for a docname in a directory. The page itself says so at lines 95-97 and 125-139. The nine-file count holds only when the names are flat.
- **Source**: docs/source/user_guide/output_layout.rst:230-239; build of target `man/guide` with docnames `index`, `sub/a` writes `man/guide.typ`, `index.typ`, `sub/a.typ`
- **Confidence**: high
- **Why it matters here**: tests/test_output_layout_docs_gate.py requires the literal "writes nine root-level ``.typ`` files" and the heading "Documents Shared by Several Masters".

## Finding: R10 — garbled definition schema sentence

- **Claim**: [confirmed; misleading] "a dict carrying ``template`` exclusively or ``package``" should be "either `template` or `package`, not both". A definition with neither is also accepted (falls back to the default template), which the page does not say.
- **Source**: docs/source/user_guide/configuration.rst:256-261; typsphinx/template_registry.py CONF-15 comment in resolve_template_registry()
- **Confidence**: high
- **Why it matters here**: Wording.

## Finding: R11 — "Move the template out of `srcdir`" is wrong advice

- **Claim**: [confirmed; wrong fact] The refused case is a template whose parent directory is srcdir itself or an ancestor. The fix is a subdirectory of its own; the recommended `_typst/` is inside srcdir.
- **Source**: docs/source/user_guide/configuration.rst:417-424; typsphinx/template_registry.py:_violates_conf17
- **Confidence**: high
- **Why it matters here**: tests/test_registry_documentation_gate.py checks the quoted multi-word literals of this section against the code in both directions. Edit the prose, keep the literals. Any new double-backtick literal with a space in it is read as a quoted message and fails.

## Finding: R12 — "Math is always rendered ... through the mitex package" has an exception

- **Claim**: [confirmed; wrong fact] A math node with class `typst-native` is written as native Typst math. The page never mentions the class.
- **Source**: docs/source/user_guide/configuration.rst:462-477 and 786-787; typsphinx/translator.py visit_math / visit_math_block (`is_typst_native`); typsphinx/removed_config.py message and changelog.rst:25-27 do name the class
- **Confidence**: high
- **Why it matters here**: The "Removed Configuration Values" row must keep "always rendered through mitex" (gate).

## Finding: R13 — a paragraph talks about its own history

- **Claim**: [confirmed; misleading] "that sentence described the *intent* here before this rule was implemented; it is now literally what the code does, with no residual merge behind it" is a developer note, not user text. The rule itself is right.
- **Source**: docs/source/user_guide/configuration.rst:527-530; typsphinx/template_engine.py render()
- **Confidence**: high
- **Why it matters here**: Can be deleted. No test pins it.

## Finding: R14 — the package route paragraph is hard to read

- **Claim**: [confirmed as wording only; cosmetic] "reaches this same case by a side door rather than by a rule of its own" is unclear, but every fact in it is right: without `typst_template_mapping` the mapping is `{}` and the back-fill is skipped.
- **Source**: docs/source/user_guide/configuration.rst:553-559; typsphinx/template_engine.py __init__ and map_parameters()
- **Confidence**: high
- **Why it matters here**: No fact to correct.

## Finding: R15 — TypstPDFBuilder is not in pdf.py

- **Claim**: [confirmed; wrong fact] `TypstPDFBuilder` is at typsphinx/builder.py:2698. pdf.py holds TypstCompilationError and the typst-py wrapper. The tree also omits template_registry.py, removed_config.py and pathfmt.py.
- **Source**: docs/source/contributing.rst:258-266
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: R16 — OpenSpec is not used

- **Claim**: [confirmed; wrong fact] "Consider creating an OpenSpec proposal": there is no `openspec/` directory at the baseline. The issue form for features is .github/ISSUE_TEMPLATE/feature_request.yml.
- **Source**: docs/source/contributing.rst:298; `ls openspec` fails
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: R17 — CHANGELOG 0.9.8 code span is broken at line 397, not 388

- **Claim**: [confirmed; cosmetic] `:cite:p:`A,B`` closes early; the page shows "A,B``" as text. Needs a longer fence. Lines 380-391 themselves are right as history (`grep -rc bibtex typsphinx/` is still 0 for every file).
- **Source**: CHANGELOG.md:397; rendered changelog.html
- **Confidence**: high
- **Why it matters here**: Release section gates: see the test list.

## Finding: R18 — CHANGELOG ~590 has no wrong fact

- **Claim**: [refuted as an error; cosmetic] The three entries at 576-593 describe 0.9.6 as history. At most the "so" in 591-593 is loose ("Previously ... listed a second time ..., so Sphinx no longer reports them").
- **Source**: CHANGELOG.md:576-593; test_docstring_rest_census_guard.py passes; the docs build has no such warning
- **Confidence**: medium
- **Why it matters here**: If the reporter meant something else on this line, it was not found.

## Finding: R19 — CHANGELOG 0.4.0 and 0.1.0b1 code spans with escaped backticks are broken

- **Claim**: [confirmed; cosmetic] A backslash does not escape inside a Markdown code span. The page shows stray backslashes and backticks.
- **Source**: CHANGELOG.md:1478 (`mi`/`mitex`), 1741, 1742; rendered changelog.html
- **Confidence**: high
- **Why it matters here**: These are the only broken spans besides line 397 (whole rendered page scanned).

## Finding: R20 — "Sphinx now supports 6 out of 8" should be typsphinx

- **Claim**: [confirmed; wrong fact] The entry describes typsphinx code-block options. Single occurrence.
- **Source**: CHANGELOG.md:1585
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: R21 — visit_todo_node names gentle-clues 1.3.1

- **Claim**: [confirmed; wrong fact] The default is 1.3.3. This is the only package version in a typsphinx docstring that is out of date.
- **Source**: typsphinx/translator.py:7886; typsphinx/typst_deps.py DEFAULT_PACKAGES. Rendered on the API page.
- **Confidence**: high
- **Why it matters here**: Better without a number, or Renovate will make it wrong again.

## Finding: R22 — visit_graphviz speaks of "all three import-declaration sites"

- **Claim**: [confirmed; wrong fact] The import is declared once, in typst_deps.py, and reaches files through deps.typ.
- **Source**: typsphinx/translator.py:8266-8267. Rendered.
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: R23 — "the last two dummy-node delegation sites in the translator" is not true

- **Claim**: [confirmed; wrong fact] Dummy `nodes.emphasis()` nodes are still used in visit_inline/depart_inline (8074, 8090) and visit_title_reference/depart_title_reference (9686, 9692); visit_abbreviation uses a dummy `nodes.Text` (8218).
- **Source**: typsphinx/translator.py:9933-9936. Rendered. The same phrase stands in a comment of tests/test_desc_rubric_decoupling_render_gate.py
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: R24 — typst_deps.py says a version bump happens "here and nowhere else"

- **Claim**: [confirmed; wrong fact] The version table in templates.rst must change too; a gate enforces it.
- **Source**: typsphinx/typst_deps.py:16-17; tests/test_deps_contract_docs_gate.py::test_templates_lists_the_default_versions; .github/renovate.json. Not rendered (module is not on the API page).
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: R25 — one broken inline literal in the rendered docstrings

- **Claim**: [confirmed; cosmetic] `` `` : `` `` with spaces inside does not parse; the page shows the backticks. It is the only one on the page.
- **Source**: typsphinx/translator.py:3934 (visit_classifier). Rendered.
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: R26 — single backticks render as italic titles

- **Claim**: [confirmed; cosmetic] On the API page: 35 docstrings, 130 occurrences. translator.py 33 docstrings / 128 occurrences, builder.py 2 / 2 (post_process_images, finish); pdf, writer, template_engine 0. Not rendered: translator 6 more docstrings, builder 2, template_registry 2, removed_config 2.
- **Source**: AST scan of all docstrings, and count of `<cite>` elements in the built api/index.html; both give 130. Smart quotes also damage the content (e.g. `raw(" ")`, `----`). List below.
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: R27 — backslashes outside a literal get lost in 9 rendered docstrings

- **Claim**: [confirmed; cosmetic] All in translator.py. `\\n` in the source becomes "n" on the page; `\\u{2192}` becomes "u{2192}".
- **Source**: translator.py docstring starts: visit_paragraph 1745 (text line 1772), depart_line 8037 (8040), depart_desc 8604 (8612, 8638, 8644), visit_desc_signature 8685 (8695), visit_desc_returns 8885 (8891), visit_desc_signature_line 8908 (8913), visit_desc_content 8932 (8949, 8955, 8956), depart_desc_content 8971 (8975), depart_rubric 9619 (9626). Not rendered: builder.py _build_relocation_key (406)
- **Confidence**: high
- **Why it matters here**: Double backticks fix them. No docstring has an unescaped control character.

## Finding: N01 — `app.add_node(..., typst=...)` has no effect

- **Claim**: [new; wrong fact] The page tells users to register Typst handlers with Sphinx's `app.add_node()`. typsphinx never reads these handlers: TypstWriter.translate() builds `TypstTranslator(self.document, self.builder)` itself and does not go through `registry.create_translator()`. The node still ends in "unknown node type" and its content is lost. The sample has two more errors: a mermaid node has no `name` attribute (KeyError), and `#image(...)` is markup syntax inside the code-mode output.
- **Source**: docs/source/user_guide/configuration.rst:704-742; typsphinx/writer.py:250; an extension with `typst=` and `typstpdf=` handlers: `unknown node type: <foo/>` on both builders, handler never runs; same result with sphinxcontrib-mermaid and the documented snippet. `TypstTranslator.visit_foo = handler` does work. CHANGELOG.md:1664-1665 announced the documented way
- **Confidence**: high
- **Why it matters here**: Largest find. It is a code defect or a docs error, depending on the owner. A docs-only milestone can only document the class-attribute way, which uses a module the API page calls internal, or remove the section.

## Finding: N02 — configuration.rst recommends the deprecated package form

- **Claim**: [new; misleading] `typst_template_package` with `typst_template_function = "ieee"` is what templates.rst:53-65 calls deprecated and changelog.rst:489 schedules for removal. It also fails as soon as the master has a toctree.
- **Source**: docs/source/user_guide/configuration.rst:206-214; build without toctree: exit 0; with toctree: `unexpected argument: toctree_maxdepth`
- **Confidence**: high
- **Why it matters here**: Needs the dict form with `params`.

## Finding: N03 — a package without a template function never compiles

- **Claim**: [new; wrong fact] "with no `typst_template_function` the whole package module is imported instead" is right about the import, but the wrapper then calls `project`, which does not exist. The registry example with only `package` (lines 293-297) fails the same way.
- **Source**: docs/source/user_guide/configuration.rst:211-214, 288-301; typsphinx/template_engine.py generate_package_import() and render(); both builds: `TypstError: unknown variable: project`
- **Confidence**: high
- **Why it matters here**: The docs should require the function.

## Finding: N04 — the template mapping example fails without more information

- **Claim**: [new; misleading] With the shown mapping the wrapper passes doc_title, doc_authors and version, plus title, authors, date and lang from the back-fill. The default template rejects `doc_title`; a custom template that declares only the mapped names and lang fails with `unexpected argument: title`.
- **Source**: docs/source/user_guide/configuration.rst:136-152; two builds
- **Confidence**: high
- **Why it matters here**: The page should say that a custom template is needed and that it must also declare title, authors, date and lang.

## Finding: N05 — the rich author example fails with the default template

- **Claim**: [new; wrong fact] `"name": "project"` with author dictionaries does not compile on the bundled template (`set document(author: authors)`, `authors.join`). The text at 517-519 presents the route as valid for "the bundled default alike".
- **Source**: docs/source/user_guide/configuration.rst:489-519; build: `TypstError: expected string, found dictionary`
- **Confidence**: high
- **Why it matters here**: Needs a note that the template must accept dictionaries, or the ieee package.

## Finding: N06 — the advice for `lang` on the package route contradicts itself

- **Claim**: [new; misleading] "If you use `typst_template_package` ... declare a `lang` parameter in your own wrapping template and set it through `typst_elements`": a wrapping template is the `typst_template` route, which gets `lang` by itself. With the package route, `typst_elements["lang"]` goes to the package function and breaks it.
- **Source**: docs/source/user_guide/configuration.rst:632-634; build with ieee and `typst_elements={"lang": "de"}`: `unexpected argument: lang`
- **Confidence**: high
- **Why it matters here**: tests/test_docs_contract_claims_gate.py classifies paragraphs naming `lang`, a route and "derived"; keep the wording of 618-624.

## Finding: N07 — the Complete Example sets values that do nothing

- **Claim**: [new; misleading] `typst_elements` is discarded because `params` is declared. The wrapper has no papersize, fontsize or lang; the paper size comes from `paper-size` in params.
- **Source**: docs/source/user_guide/configuration.rst:701-702; emitted mydoc.typ
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: N08 — sentence about the documentation itself, also false

- **Claim**: [new; cosmetic] "This is the only place the published documentation shows a non-default registry key": the next example uses the key `ieee`.
- **Source**: docs/source/user_guide/configuration.rst:285-286, 294
- **Confidence**: high
- **Why it matters here**: Delete.

## Finding: N09 — internal requirement ids in user text

- **Claim**: [new; cosmetic] CONF-15, CONF-16, CONF-17, "Phase 44.2".
- **Source**: docs/source/user_guide/configuration.rst:257,261,392,393,395,418,420,421; docs/source/changelog.rst:270
- **Confidence**: high
- **Why it matters here**: The literal at 421 quotes the real message, which contains "(CONF-17, A-01)"; it must stay while the code says so.

## Finding: N10 — builders.rst repeats the "fifth element" error

- **Claim**: [new; wrong fact] "since neither entry names a fifth element", but both entries pass `"typst"`.
- **Source**: docs/source/user_guide/builders.rst:117-119, 127-130
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: N11 — typstpdf is described as needing nothing from outside

- **Claim**: [new; misleading] "No external dependencies", "Works in restricted environments", "Generates .pdf files directly". The five `@preview` packages are downloaded on first use, so a machine without a network and a filled cache cannot build. The output directory also holds all `.typ` files, `_typsphinx/` and `_template/`.
- **Source**: docs/source/user_guide/builders.rst:19-21, 83-104; typsphinx/typst_deps.py; tests/conftest.py (fetch step); output listing of a typstpdf build; diagrams.rst:35-36 mentions the download
- **Confidence**: medium
- **Why it matters here**: The failure without a network was not run.

## Finding: N12 — content at the top level of a template file is not shown

- **Claim**: [new; wrong fact] The asset example writes `#image("logo.png")` and `#set text(...)` at the top level of custom.typ. The wrapper only imports the function, so nothing of it appears.
- **Source**: docs/source/user_guide/templates.rst:107-114; build: exit 0, 0 images in the PDF; the same image inside `project()` appears
- **Confidence**: high
- **Why it matters here**: The example must put them in the template function.

## Finding: N13 — the first ieee example prints a placeholder title

- **Claim**: [new; misleading] The `params` sample names no `title`, and params is the full set, so the PDF is titled "Paper Title" and has no author.
- **Source**: docs/source/user_guide/templates.rst:42-51; PDF text "Paper Title Abstract-This paper presents..."
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: N14 — nested markup shows raw backticks

- **Claim**: [new; cosmetic] `**... ``dot`` binary are needed ...**`: reST has no nested inline markup.
- **Source**: docs/source/user_guide/diagrams.rst:32-33; rendered page
- **Confidence**: high
- **Why it matters here**: tests/test_graphviz_docs_gate.py needs "no system graphviz installation" and "binary are needed for typst or pdf output" (lower-cased, spaces collapsed).

## Finding: N15 — typsphinx does not reproduce indexes

- **Claim**: [new; wrong fact] index.rst says "Reproduce Sphinx cross-references, indexes, and table of contents in Typst". visit_index skips the entries: "we don't generate indices".
- **Source**: docs/source/index.rst:19; typsphinx/translator.py:8114
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: N16 — math examples use doubled backslashes

- **Claim**: [new; wrong fact] In a reST file the directive content is raw, so `\\int_0^\\infty` prints "int0infty". All examples render as garbage with exit 0 and no warning; with single backslashes (and `\\` for a row end) they are right.
- **Source**: docs/source/examples/basic.rst:61; docs/source/examples/advanced.rst:329-350; four builds compared
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: N17 — "automatically rendered using mitex (LaTeX) or native Typst math"

- **Claim**: [new; misleading] Native math needs the `typst-native` class; nothing is automatic.
- **Source**: docs/source/examples/basic.rst:63; see R12; index.rst:27 is acceptable
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: N18 — the figure example numbers its caption by hand

- **Claim**: [new; misleading] The PDF shows "Figure 1: Figure 1: System Architecture". `:align: center` has no effect either.
- **Source**: docs/source/examples/basic.rst:128-132; PDF text; no `align` handling in translator.py
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: N19 — the "complete minimal project" is not complete

- **Claim**: [new; misleading] The toctree names introduction, usage and api, which are not in the shown tree and not given: three `toctree contains reference to nonexisting document` warnings.
- **Source**: docs/source/examples/basic.rst:196-259; build
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: N20 — "All examples are tested and ready to use"

- **Claim**: [new; wrong fact] Only `ieee_abstract` in advanced.rst is tested (test_advanced_example_abstract_gate.py). See R06, R07, N16, N19, N21.
- **Source**: docs/source/examples/index.rst:23
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: N21 — the performance example changes nothing

- **Claim**: [new; wrong fact] `parallel_read_safe` and `parallel_write_safe` are extension metadata, not conf.py values; `import multiprocessing` is unused; "Limit depth for faster builds" shows an ordinary `typst_documents`. The builder also rebuilds every document each time (get_outdated_docs).
- **Source**: docs/source/examples/advanced.rst:401-418; typsphinx/__init__.py:77-81; typsphinx/builder.py:1640
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: N22 — "We maintain 90%+ test coverage"

- **Claim**: [new; misleading] The project's own coverage command gives 77 % (translator.py 72 %). Subprocess builds are not measured.
- **Source**: docs/source/contributing.rst:58; `pytest -n 4 --cov=typsphinx`: TOTAL 3745 statements, 857 missed
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: N23 — GitHub Discussions are off

- **Claim**: [new; wrong fact] The repository has Discussions disabled. There is also no code of conduct file, though line 340 says the project follows the Contributor Covenant.
- **Source**: docs/source/contributing.rst:335, 340; `gh repo view --json hasDiscussionsEnabled,codeOfConduct` gives false and null
- **Confidence**: high
- **Why it matters here**: Enable them or drop the line: owner decision.

## Finding: N24 — docstring example shows output typsphinx does not write

- **Claim**: [new; cosmetic] `'#par[...]'`; the translator writes `par({...})`.
- **Source**: docs/source/contributing.rst:230
- **Confidence**: high
- **Why it matters here**: Illustration only.

## Finding: N25 — a leftover typst_authors is no longer silent

- **Claim**: [new; misleading] "Sphinx ignores without warning, so author information is lost silently" was true for 0.7.1. Since 0.9.0 typsphinx warns.
- **Source**: docs/source/changelog.rst:274-275; typsphinx/removed_config.py
- **Confidence**: high
- **Why it matters here**: Historical guide; one clause is enough. This page is listed as history in EXCLUDED_CLAIM_PAGES.

## Finding: N26 — two "New way" samples in the 0.7.1 guide do not compile

- **Claim**: [new; wrong fact] Sample 1 passes an author dictionary to the default template: `expected string, found dictionary`. Sample 2 passes `"fontsize": 11`, which arrives as an integer: `expected length, found integer` in a template that uses it as a text size. With the default template it stops earlier at `subtitle`.
- **Source**: docs/source/changelog.rst:291-305, 328-342; three builds; typsphinx/template_engine.py _format_typst_value()
- **Confidence**: high
- **Why it matters here**: A Python value cannot express a Typst length in params (a str becomes a quoted string), so the sample should leave fontsize out.

## Finding: N27 — one deprecated form gives no warning

- **Claim**: [new; wrong fact] The policy says deprecated features are "Warned about at build time wherever typsphinx can detect their use". The name-only package form can be detected, but the build prints nothing.
- **Source**: docs/source/changelog.rst:475-476, 489-491; `typst_template_function = "ieee"` build: exit 0, empty stderr; no such check in typsphinx/
- **Confidence**: high
- **Why it matters here**: Docs fix or code fix: owner decision.

## Finding: N28 — reST roles inside Python comments

- **Claim**: [new; cosmetic] `:doc:` in a code block is shown as is.
- **Source**: docs/source/examples/advanced.rst:34; docs/source/user_guide/configuration.rst:678
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: N29 — visit_literal says it writes a backtick raw string

- **Claim**: [new; wrong fact] It writes `raw("...")` with a string argument; a comment 30 lines below explains why backticks are not used.
- **Source**: typsphinx/translator.py:2763-2764. Rendered.
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: N30 — three docstrings still place the shadow template at `<srcdir>/base.typ`

- **Claim**: [new; wrong fact] Since 0.9.0 it is `<srcdir>/_typst/base.typ` (TEMPLATE_SEARCH_SUBDIR).
- **Source**: typsphinx/template_engine.py:78 (TemplateResolution.source), 343 (resolve_template), 422 (uses_bundled_default_template). All rendered. Same in a comment at typsphinx/writer.py:430
- **Confidence**: high
- **Why it matters here**: Correct in place; no test pins the text.

## Finding: N31 — further outdated docstrings

- **Claim**: [new; wrong fact] (a) template_engine.py:196 "once-per-build shared template file": now one bundle per key. (b) writer.py:294 entry shape `[, format]`: the fifth element is a registry key. (c) translator.py:7533, 7606 `<eq:label>`: the anchor is `<docname:equation-label>`; 7529-7534 and 7604 also show `#mi`/`#mitex`, the output has no `#`. (d) translator.py:8135-8137 "a bare transition renders nothing today": it writes `line(length: 100%)`. (e) builder.py finish (2533) leaves out the deps.typ step. (f) pdf.py:83 example version "0.13.7", the package needs 0.15.
- **Source**: lines given; emitted .typ of a small project. All rendered.
- **Confidence**: high
- **Why it matters here**: (e) is an omission, (f) only an example.

## Finding: N32 — internal references fill the public API page

- **Claim**: [new; cosmetic] 89 rendered docstrings name phases, decision ids or evidence files (D-07, 37-EMISSION-CONTRACT.md, Phase 54): translator 62, template_engine 14, builder 5, pdf 5, writer 3.
- **Source**: regex scan over docstrings; approximate
- **Confidence**: medium
- **Why it matters here**: Wide edit; decide scope before planning.

## Finding: N33 — an error message names an extra that does not exist

- **Claim**: [new; wrong fact] `pip install typsphinx[pdf]`: pyproject.toml has only `dev` and `docs`. typst is a normal dependency.
- **Source**: typsphinx/pdf.py:74
- **Confidence**: high
- **Why it matters here**: Runtime string, not docs. Outside the stated scope unless the owner adds it.

## Finding: T01 — tests that pin documentation text or docstrings

- **Claim**: None of the wrong phrases above is required by a test, but these tests read the same files and can break on an edit:
  - configuration.rst: `test_registry_documentation_gate.py` (sections "Registry Key Naming Rules", "When the Build Stops", "Removed Configuration Values": headings, phrases and all quoted messages; the last section must not contain `suppress_warnings`), `test_deps_contract_docs_gate.py` (section "Typst Dependencies"; must not contain "compatible" or "tested"), `test_authors_pipeline_stage_gate.py` (section "Author Information": five phrases of the mapping rule, and the config names), `test_docs_contract_claims_gate.py` (which routes get `lang`).
  - templates.rst: `test_deps_contract_docs_gate.py` (section on deps.typ, version table rows), `test_docs_contract_claims_gate.py`, `test_output_layout_docs_gate.py` (`build/typst/myproject.typ`); `.github/renovate.json` and `test_renovate_config_gate.py` match the version table.
  - output_layout.rst: `test_output_layout_docs_gate.py`, `test_hand_compile_root_gate.py`, `test_deps_contract_docs_gate.py`.
  - builders.rst: `test_output_layout_docs_gate.py` (`myproject` paths). quickstart.rst: `test_quickstart_docs_gate.py`.
  - diagrams.rst: `test_graphviz_docs_gate.py`, `test_readthedocs_config.py`. bibliography.rst and user_guide/index.rst: `test_bibliography_docs_gate.py`, `test_graphviz_docs_gate.py`.
  - examples/advanced.rst: `test_advanced_example_abstract_gate.py` (the `ieee_abstract` block), `test_docs_contract_claims_gate.py`.
  - All .rst pages: `test_docs_contract_claims_gate.py` (a page that newly names a template parameter together with a template route must be added to its list), `test_registry_documentation_gate.py` (phrase "accepted and ignored" banned), `test_bundle_layout_sweep_gate.py` and `test_docs_template_layout_gate.py` (old `_template.typ` and `_templates/` layouts banned), `test_readthedocs_config.py` (number of live graphviz directives), `test_codly2_output_gate.py` and `test_graphviz_docs_gate.py` (build the docs, need the `docs` extra).
  - CHANGELOG.md: `test_release_0_9_8_docs_gate.py`, `test_release_0_10_0_docs_gate.py`, `test_release_1_0_0_docs_gate.py`, `test_release_1_0_1_docs_gate.py` (section order, dates, items, `[Unreleased]` heading and planned items), `test_changelog_page_gate.py`, `test_changelog_extraction.py`, `test_deps_contract_docs_gate.py`, `test_codly2_output_gate.py` (two literal codly spans must stay verbatim).
  - Docstrings: `test_docstring_rest_census_guard.py` (no "Unexpected indentation" or "Block quote ends without a blank line" in any typsphinx docstring), `test_preview_version_sync.py` (no `@preview/<one of the five>:` text in typsphinx/ outside typst_deps.py; no codly init text in writer.py or template_engine.py). Source-reading tests that also see docstrings: `test_desc_content_indent_render_gate.py` (exactly one line with a number plus `em` in translator.py), `test_removed_config_deprecation_gate.py` (no "subtype" or "type=" in removed_config.py), `test_include_ledger_removal_gate.py`, `test_label_existence_guard_unit.py`, `test_template_registry.py`, `test_params_authors_writers.py`.
- **Source**: grep of tests/ for docs/source, CHANGELOG, `__doc__`, getsource and read_text; assertions read for the files named
- **Confidence**: high for the .rst and CHANGELOG gates, medium for the source-reading tests (assertions read in part)
- **Why it matters here**: Plan each task's Verify from these files. The docs-building tests skip without the `docs` extra.

## Finding: T02 — docstrings with single backticks or lost backslashes on the API page

- **Claim**: The full list for R26 is: builder.py `post_process_images`, `finish`; translator.py `visit_document`, `visit_title`, `depart_title`, `depart_term`, `visit_figure`, `visit_footnote_reference`, `visit_citation`, `visit_toctree`, `visit_math`, `visit_math_block`, `visit_important`, `visit_seealso`, `visit_hint`, `visit_todo_node`, `visit_danger`, `visit_attention`, `visit_admonition`, `visit_topic`, `visit_line_block`, `visit_line`, `depart_line`, `visit_inline`, `depart_inline`, `visit_transition`, `visit_glossary`, `visit_tabular_col_spec`, `visit_abbreviation`, `depart_abbreviation`, `depart_desc`, `visit_desc_signature`, `depart_desc_signature`, `visit_desc_returns`, `visit_rubric`.
- **Source**: `<cite>` elements per object in the built api/index.html, matched against the AST scan
- **Confidence**: high
- **Why it matters here**: A check for "no `<cite>` in the built API page" is a simple way to prove the fix. `visit_math` holds a backtick pair inside single backticks and needs more than doubling.

## Apparent intent

- Inference: the public pages were written alongside internal decisions, so correction notes and ids leaked into user text — based on R13, N08, N09, N32.
- Inference: the examples pages are older than the present code and were never built — based on R06, R07, N16 to N21.

## Open questions for define

- N01: document the class-attribute way, remove the section, or make typsphinx honour `app.add_node()` (code change)?
- N27 and N33: correct the docs only, or also add the warning and correct the message in code?
- R01: is font support from the bundle wanted (code change), or should the docs say that fonts must be installed?
- N23: enable GitHub Discussions or drop the line? Keep the Contributor Covenant claim without a file?
- N32: are the internal references in the 89 rendered docstrings part of this milestone?
- CHANGELOG entries and old migration guides (R20, N25, N26): may released sections be corrected in place?

## Blocked areas

- R18 — the reported problem at CHANGELOG ~590 could not be identified; only a loose sentence was found.
- N11 — a build without a network was not run.
- N32 — the count depends on the search pattern; the rendered docstrings were read in part (first lines of all translator ones, builder in full), so other outdated internal statements can remain.
