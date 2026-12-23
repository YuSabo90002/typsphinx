# Evidence — codebase

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-24
Checks run: all in the assigned sidecar at `a931449a4c0f91198aa689811fc00d8f50c40d84`, with `LC_ALL=C`
- `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs --locked` → succeeded
- `ls tests/test_*.py | xargs -P 4 -n 25 uv run pytest -q -p no:cacheprovider` → exit 0; 2076 passed, 7 skipped, 0 failed (sum of 8 batches). Skips: 6 in `tests/test_graphviz_docs_gate.py` (no `dot` binary), 1 in `tests/test_corpus_gate.py` (env-gated by `TYPSPHINX_CORPUS_REPORT=1`)
- `uv run black --check .` → 423 files unchanged; `uv run ruff check .` → all passed; `uv run mypy typsphinx/` → no issues in 10 files
- Probe P1: throwaway projects built with `python -m sphinx -b typstpdf -E` under the default template, 11 inline markups x 23 containers, plus the issue examples → results in the findings below
- Probe P2: 12 further projects (MyST `attrs_inline` images, headings, footnotes, parsed-literal) and 4 table-cell projects → results below
- `gh issue view`, `gh api .../actions/runs/<id>/jobs`, `.../check-runs/<id>/annotations`, `.../branches/main/protection` (read-only)

## Map

- **Stack**: Python >=3.12; Sphinx >=9.1,<10; docutils >=0.21,<0.23; typst-py >=0.15.0,<0.16 (`pyproject.toml`). Sidecar resolved to Python 3.14.4, Sphinx 9.1.1, docutils 0.22.4, typst 0.15.2, pytest 9.2.0. Package version 1.0.0. Tooling: uv with `uv.lock`, tox + tox-uv, black, ruff, mypy.
- **Entry points**: `sphinx.builders` entry points `typst` and `typstpdf` → `typsphinx/__init__.py` `setup(app)`. No CLI of its own; it runs through `sphinx-build -b typst|typstpdf`.
- **Architecture**: `builder.py` (2858 lines) drives writing, asset and template-bundle copying, and PDF compilation through `pdf.py`. `writer.py` emits a content file per docname and a wrapper file per `typst_documents` entry. `translator.py` (8653 of 14150 package lines) converts each docutils node to Typst code mode. `template_engine.py` and `template_registry.py` wrap the result in a template; `typst_deps.py` is the single source of `@preview` package pins. The default template calls `outline()` (`typsphinx/templates/base.typ:70`), so heading bodies are rendered twice.
- **Conventions**: visitor pairs `visit_*`/`depart_*`, with separator state held in instance flags. Leaf visitors raise `SkipNode`. All labels go through `_namespace_label`; all string content through `escape_typst_string`. Tests are mostly `tests/test_*_gate.py` files that build a project under `tests/fixtures/` in a subprocess and assert on `.typ`/PDF output; warnings of class DeprecationWarning are errors. Pipeline commits use `T###: ...`, `build: ...`, `plan: ...`; others use `chore:`/`chore(deps):`. User-visible fixes get a `CHANGELOG.md` entry under `## [Unreleased]`, `### Fixed`.
- **Maturity**: released 1.0.0 (tag `v1.0.0`), classifier Production/Stable. 200 test modules, 174 fixture entries. CI covers ubuntu/windows x py3.12-3.14, one macOS lane, lint, type, coverage, package build and two example builds. Subscript and superscript have only direct-call unit tests (`tests/test_translator.py:673,691`); no test or fixture puts `:sub:`/`:sup:` in a real build, and none covers an image in a parsed-literal.
- **Recent activity**: since 2026-12-18, M014 (CI macOS lane, PR #227), pipeline-state retirement (PR #228) and M001 inline image rendering (PR #234, `translator.py` `visit_image`). The three inline-image fixes are in `[Unreleased]`, not yet in a release. Five Dependabot PRs (#229-#233) are open.

## Reference: which visitors take part in which separator protocol

There are three protocols. An inline visitor must take part in all three:

| Protocol | Helper | Active when | Emits |
|---|---|---|---|
| paragraph | `_add_paragraph_separator` (`translator.py:952`) | `in_paragraph` | newline |
| concat | `_emit_inline_concat_separator` (1714) + `_mark_inline_concat_content` (1729) for leaves; `_enter_/_exit_inline_concat_element` (1742/1770) for elements with children | a flag in `_CONCAT_CONTEXTS` (1693-1700): desc parameter, link, term, field body, attribution, production | ` + ` |
| list item | inline check of `in_list_item and list_item_needs_separator`, then arming the flag | list items; also forced on inside emph/strong, headings, captions of tables, legends, topic/admonition/sidebar titles, rubrics | newline |

| Visitor | paragraph | concat | list item (check / arm) |
|---|---|---|---|
| `visit_Text`, `visit_literal`, `visit_math`, `visit_image`, signature and field-body monospace leaves | yes | yes (leaf form) | yes / yes |
| `visit_emphasis`, `visit_strong`, `visit_reference`, `visit_centered` | yes | yes (enter/exit form) | yes / yes |
| `visit_subscript` (2238), `visit_superscript` (2278) | yes | **no** | **no / no** |
| `visit_footnote_reference` (3588) | yes | **no** | yes / yes |
| `visit_target` (5233) | **no** (writes its own newlines) | **no** | yes / yes |

`_inline_concat_context` returns the first active flag, or `None`. `_emit_id_anchors` (964) writes `\n[#metadata(none) <id>]\n` as a statement; it knows the list-item protocol but not the concat one. `visit_image` works around that by joining anchor and image in a `{ ... }` block when a concat context is active (5140-5201).

## Finding: Issue #236 is correct, but the failure covers more containers than it lists

- **Claim**: Every "fails" cell in the issue's table reproduces with the quoted Typst errors, and the same markup also fails in containers the issue does not name.
- **Source**: probe P1. `H\ :sub:`2`\ O` and the `:sup:` form fail in: list item, heading, collapsed field body, `:param:` body, definition term, classifier, legend, attribution, rubric, table caption, and titles of admonition, topic and sidebar. A footnote reference fails in: field body, `:param:` body, term, classifier, attribution, table caption. An inline target fails in: field body, `:param:` body, term, classifier, attribution. All of them build in a paragraph, table cell, definition body, line block, note body, figure caption, and a field body with more than one paragraph.
- **Confidence**: high
- **Why it matters here**: the failures follow the protocol table above, not a list of containers. Scoping to the issue's four columns would leave the same crash in captions, titles, rubrics and API `:param:` text.

## Finding: Subscript and superscript also leave the next sibling unseparated

- **Claim**: `depart_subscript`/`depart_superscript` never record the element as a sibling, and children run with the outer concat flag still active, which yields `sub( + text("2"))`. Fixing only the leading separator is not enough.
- **Source**: `typsphinx/translator.py:2238-2316`; probe P1: `:sub:` as the first child builds in a plain list item only because the list-item flag is armed by its inner `text(...)`, and fails in a `:param:` body and after `**x**` in a list item.
- **Confidence**: high
- **Why it matters here**: the issue suggests `_emit_inline_concat_separator()` (the leaf form) as a starting point. These nodes have children, so the enter/exit form used by `visit_emphasis` is the closer existing model.

## Finding: Footnotes first referenced inside a table cell lose their text from the footnote (not in any issue)

- **Claim**: When the first reference to a footnote is in a table cell, the build exits 0 with no warning, the footnote is empty, and its body is written into the cell stream instead.
- **Source**: probe P1/P2 `foot-cell` emits `text("a ")par({text("NOTEBODY")})` then `[#footnote({}) <index:fn-id2>]`; the text extracted from the PDF contains no `NOTEBODY` anywhere. Cause: `visit_footnote_reference` buffers by swapping `self.body` (`translator.py:3665`), but `add_text` writes to `table_cell_content` while `in_table` is set (906-920). If the footnote was first referenced earlier in a paragraph, the cell reference is correct.
- **Confidence**: high
- **Why it matters here**: this is silent content loss, more severe than a loud compile error, and it sits in the function #236 changes. #236's own table does not cover table cells, so a fix tested only against it would miss this. The same cause makes a footnote in a table caption fail with `unexpected argument`. `_capture_children` (2976) already swaps both destinations and is used by classifiers and productionlists.

## Finding: Other buffered constructs in table cells abort the PDF build (not in any issue)

- **Claim**: Inside a `list-table` cell, a captioned `.. figure::`, a titled `.. admonition::` and a definition list each make `typstpdf` exit 2.
- **Source**: probe P2. Errors in order: `expected comma` (caption text lands next to `image(...)`), `unclosed delimiter` (the admonition title becomes the table's caption), `expected semicolon or line break` (`terms.item(, {})`). These constructs also buffer through `self.body` (`translator.py:1226`, `3455`, `visit_term` 2852, `visit_definition` 2912).
- **Confidence**: high for the failures; medium that one shared cause explains all three, since only the footnote and caption paths were read line by line for it
- **Why it matters here**: this is a separate defect class next to the candidates. It needs an explicit in or out decision, or it will surface during review of the footnote fix.

## Finding: Issue #237 is correct; the heading half affects every label written inside a heading

- **Claim**: Both causes in the issue hold. The heading failure also hits citation references and repeated footnotes, which the issue does not mention.
- **Source**: legend/caption: `visit_image` skips `_emit_id_anchors` when `in_figure` (`translator.py:5147`); reproduced for a legend image, and from MyST for inline images in a caption and a legend (`label ... does not exist`). The guard's comment says a nested image "never carries a propagated block target", but `.. _im:` before an image in a legend does, and fails the same way. Heading: reproduced with a MyST image and with ``_`tt` `` (`occurs multiple times`). Also failing: `a [C]_ b` as a heading, on its own, with label `index:id1`; and `a [1]_ b` as a heading plus a second `[1]_` elsewhere, with label `index:fn-id3`.
- **Confidence**: high
- **Why it matters here**: without a reference to it, a duplicated label compiles, so most of these are latent. A citation in a heading fails unconditionally, because the bibliography entry links back to it. `depart_title` already places a section's extra ids after the heading as `[#metadata(none) <id>]` (`translator.py:1310-1318`), outside the body the outline repeats.

## Finding: Ids inside captions and legends resolve for targets but not for images

- **Claim**: An inline target in a figure caption or legend builds and can be referenced; an image with an id in the same place cannot.
- **Source**: probe P1 `targetref-caption` and `targetref-legend` pass; probe P2 `md-caption` and `md-legend-inline` fail.
- **Confidence**: high
- **Why it matters here**: the caption/legend half of #237 is limited to the `in_figure` guard in `visit_image`. It is independent of the heading half and much smaller.

## Finding: Issue #235 is correct, and parsed-literal drops all non-text markup by documented design

- **Claim**: An image substitution in `parsed-literal` becomes its alt text with exit 0 and no warning. The same path also drops other inline markup.
- **Source**: `visit_literal_block` emits one `raw()` from `node.astext()` and raises `SkipNode` (`translator.py:2486-2611`; docstring: "a parsed-literal's inline markup is flattened to its text"). Probes: a footnote reference becomes `1` and the footnote text is absent from the PDF; an external link becomes plain text; `*c*` loses emphasis. A reference to an inline target defined in a parsed-literal aborts the build (`label <index:tt> does not exist`), as does one defined in a code-block caption.
- **Confidence**: high
- **Why it matters here**: the issue accepts either rendering the image or warning. They differ greatly in size: a warning fits the current single-`raw()` design, while rendering needs a different output shape for parsed-literal blocks and touches codly output. No user documentation mentions parsed-literal (`grep` over `docs/source/user_guide`, `docs/source/*.rst` and `README.md`).

## Finding: The macOS lane still turns runs red when no runner is assigned

- **Claim**: With `continue-on-error` true for macOS, all four completed runs whose macOS job was never given a runner ended as `failure`, although every other job succeeded.
- **Source**: runs 51351929614, 51354657024, 51360104291 (PR #234) and 51367817282 (latest `main`, 6d92a356). In each, `Test Python 3.14 on macos-latest` is `cancelled` with 0 steps, 15 min after start; the annotation on each reads "The job was not acquired by Runner of type hosted even after multiple attempts". A fifth run, 51357123352, was itself `cancelled` and is not counted. The commit's status rollup on `main` is `FAILURE`.
- **Confidence**: high for the behaviour; medium for the reason. That job-level `continue-on-error` does not cover a cancelled job is inferred from these runs; no official GitHub statement was found.
- **Why it matters here**: the lane's stated purpose is not met for the case it was written for. The comment at `.github/workflows/ci.yml:14-18`, the docstring of `tests/test_ci_matrix_gate.py` and `CLAUDE.md` all say a cancelled macOS job does not turn the run red. The other 11 runs since the change were green because macOS got a runner and passed, so a macOS job that runs and *fails* has not been observed under this setting.

## Finding: The red run does not block merging, but does mark main as failing

- **Claim**: No macOS check is required on `main`. The visible effects are a red run, a red commit status and a failing README badge.
- **Source**: branch protection (`strict: true`) requires six contexts: ubuntu py3.12 and py3.13, lint, type, coverage, package build. Rulesets: none. `README.md:3` shows the `ci.yml` badge. `release.yml` has no reference to `ci.yml` or `workflow_run`.
- **Confidence**: high
- **Why it matters here**: this is a signal problem, not a delivery blocker. It hides real failures on `main` because red becomes normal.

## Finding: The CI gate test forbids most ways of fixing the macOS problem

- **Claim**: `tests/test_ci_matrix_gate.py` must change together with `ci.yml` for almost any fix.
- **Source**: the test requires exactly seven rendered matrix names including the macOS one, rejects macOS in any other job of `ci.yml`, rejects a job-level `if:` on `test`, rejects step-level `continue-on-error` and `|| true` in every job, accepts only `matrix.<key> == '<literal>'` for `continue-on-error`, and pins the six required check names. It reads `ci.yml` only, so a separate workflow file would not be checked at all.
- **Confidence**: high
- **Why it matters here**: these rules came from an owner ruling in M014 (module docstring), so moving or removing the macOS lane is an owner decision, not an implementation detail. The effect of a fix on an unassigned runner cannot be tested locally or on demand; it depends on GitHub capacity.

## Apparent intent

- Inference: the project is hardening 1.0.0 by closing rendering gaps found while fixing the previous one — based on #235, #236 and #237 being filed within seconds of each other on 2026-12-23, right after PR #234 merged, and citing it.
- Inference: the owner treats silent content loss as a defect of its own — based on M001's prohibition against reporting a successful build while an inline image is missing, and on #235's expected behaviour.
- Inference: #194 is still open although its constructs (option lists, classifiers, productionlists) have visitors in `translator.py` marked for that issue; it may only need closing. Its examples were not re-run here.

## Open questions for define

- Which candidates are in this milestone: #235, #236, #237, the macOS CI problem, or a subset?
- For #236, is the target every inline container, or only the four in the issue?
- Are the table-cell defects in scope (the silently emptied footnote; captioned figures, titled admonitions and definition lists that abort), or should they become new issues?
- For #235, should the image be rendered, or is a build warning enough? Does the same answer apply to footnotes and links lost in parsed-literal?
- For #237, should the heading fix cover all labelled content (targets, images, citations, footnotes), or only the reported cases?
- For CI, may the macOS lane leave `ci.yml` (own workflow, scheduled, or removed), given the M014 ruling that it stays in the matrix? Is a red run on `main` acceptable when only macOS lacks a runner?
- Should the `[Unreleased]` fixes be released as 1.0.1 with this milestone?

## Blocked areas

- Behaviour of `continue-on-error` when a macOS job runs and fails — not observed in any run since the change, and not testable without dispatching CI.
- The six graphviz documentation tests — skipped, no `dot` binary in the sidecar environment.
- Rendered appearance — probes checked exit status, emitted Typst and, for some, extracted PDF text; pages were not compared visually.
