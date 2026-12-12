# Evidence — codebase

<!-- Written by the codebase mapper during /gsd-path-inspect. Read by define
     (brownfield mode), researchers (fifth standard dimension), the planner
     (conventions are binding), and reviewers. -->

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-10 (Audited HEAD c7d31fdd05ea047472d220a7681781f7470ab7e1, verify sidecar at the same revision)
Checks run: (all in the verify sidecar, after `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs` → OK; venv = uv-managed CPython 3.14, `.venv/pyvenv.cfg` version_info 3.14)
- `LC_ALL=C uv run pytest -q -p no:cacheprovider` → 1928 passed, 1 skipped in 223.60s (exit 0)
- `uv run black --check .` → 407 files would be left unchanged
- `uv run ruff check .` → All checks passed!
- `uv run mypy typsphinx/` → Success: no issues found in 10 source files
- Node-visitor census script (scratchpad `nodes.py`, `uv run python -I`): 157 docutils/addnodes/graphviz/todo node classes, 40 with no `visit_*` on `TypstTranslator` along their MRO
- Probe builds `LC_ALL=C uv run python -m sphinx -b typstpdf -q -E <src> <out>` with one fixture each for `hlist`, `sidebar`, `centered`, `acks`, PEP 695 type parameters (`py:function func[T, U: int = str]`, `py:class Box[T]`, `py:type Alias[T]`), plus one combining all five → exit 0 in all six; each logs `WARNING: unknown node type: ...`; PDF text extracted with pypdf
- Same `centered` probe with `-b typst -W` → exit 1; with `suppress_warnings=["typsphinx"]` → warning still printed
- `gh -R YuSabo90002/typsphinx issue view 194` → OPEN; `gh issue list --state open` → #194 is the only open issue; `gh pr list --state open` → none

## Map

- **Stack**: Python package `typsphinx` 0.10.0 (pyproject.toml:7), `requires-python >=3.12`; runtime deps `sphinx>=9.1,<10`, `docutils>=0.21,<0.23`, `typst>=0.15.0,<0.16` (typst-py; sidecar resolved typst 0.15.2) (pyproject.toml:28-32). setuptools build backend; builders exposed via `sphinx.builders` entry points `typst`/`typstpdf`. Dev: pytest, tox + tox-uv, black 26, ruff, mypy, pypdf (`<8`), pillow, sphinxcontrib-bibtex; docs extra: furo, sphinx-autodoc-typehints, sphinx-intl, myst-parser. Lock: uv.lock. NixOS devShell via flake.nix (FHS shims; `grep -q typsphinx-fhs-run "$(command -v uv)"` succeeded). Typst Universe `@preview` packages single-sourced in typsphinx/typst_deps.py.
- **Entry points**: `typsphinx/__init__.py` `setup(app)` (80 lines) registers `TypstBuilder` (`typst`) and `TypstPDFBuilder` (`typstpdf`) and the `typst_*` config values; driven by `sphinx-build -b typst|typstpdf`.
- **Architecture**: builder.py (2858 lines) runs the write loop, image copy, `_typsphinx/deps.typ`, template-bundle copy and PDF compile (pdf.py, typst-py). writer.py writes per-docname content `.typ` (deps preamble, no template) and per-master wrapper files via template_engine.py (837) and template_registry.py (550). translator.py (8435 lines, 104 `visit_*` / 97 `depart_*`) converts doctree nodes into one code-mode `#{ ... }` body per document; every content file is a sequence of Typst code-mode statements, so two juxtaposed expressions without a separator are a compile error. Visitor-less nodes go to `unknown_visit` / `unknown_departure` (translator.py:6125-6185).
- **Conventions**: docutils visitor naming (`visit_<node>`, ruff N802 ignored); builtin generics; black line 88; new integration tests are subprocess gates `tests/test_*_gate.py` building a fixture under `tests/fixtures/` with `sys.executable -m sphinx` and asserting on `.typ` text and pypdf-extracted PDF text; extensive in-code docstrings citing requirement/phase ids (e.g. SIG-05, D-14, TBL-01). Commit style under GSD Path: `T00N: <task>`, `build: ...`, `plan: ...`, `ship: M00N — <slug>`, merged to main by PR (`Merge pull request #211 ...`); dependabot `chore(deps): bump ...`. CHANGELOG follows Keep a Changelog with an `[Unreleased]` section.
- **Maturity**: Production/Stable classifier; 199 entries in tests/ (≈190 test modules), full suite result above; black/ruff/mypy clean; CI matrix ubuntu/windows/macos × py3.12–3.14 (.github/workflows/ci.yml) plus docs, drift, links, release workflows. Last tag `milestone/009-fix-unhandled-nodes`; last release tag `v0.10.0`; CHANGELOG `[Unreleased]` holds the M009 `### Fixed` entry (unreleased).
- **Recent activity**: GSD Path milestones M001–M009 shipped 2026-11-03 → 2026-11-23 (archives 001–009). M009 (fix-unhandled-nodes, PR #211, HEAD merge c7d31fdd) added visitors for option lists, classifiers and productionlists and a statement-context fallback in `unknown_visit`; it explicitly vetoed hlist, sidebar, centered, acks and PEP 695 type parameters (archive 009 INTENT "Scope: out", ruling 1A) and left #194 open (`Refs #194`). Between M008 and M009, ten dependabot bumps (pypdf 7, pillow 13, ruff 0.17.5, mypy 2.4.1, tox 4.67, tox-uv 1.37, myst-parser 5.2, pre-commit 4.7, sphinx-autodoc-typehints 3.17, typst). Product-code change since 2026-10-01 is concentrated in uv.lock, CHANGELOG/README/pyproject, docs gates; translator.py touched in 2 commits.

## Finding: The five #194 "Additional Context" node families still have no visitor, but none breaks compilation any more

- **Claim**: At HEAD, `hlist`/`hlistcol`, `sidebar`, `centered`, `acks`, `desc_type_parameter_list`/`desc_type_parameter` have no `visit_*` method; a typstpdf build of each (and of all five in one document) exits 0 and produces a PDF, logging one `unknown node type` warning per node instance (hlist: 4 warnings for 3 columns; the PEP 695 probe: 6 warnings for 3 signatures).
- **Source**: grep `hlist|sidebar|centered|acks|type_parameter` in typsphinx/translator.py → no matches; node census script; probe builds (Checks run).
- **Confidence**: high
- **Why it matters here**: The remaining #194 work is rendering quality and warning noise, not compile failures; a planner should not budget for compile-error fixes here. M009's fallback (translator.py:6125-6165) is what makes them compile.

## Finding: `sidebar` title becomes an unlabeled depth-1 section heading and re-parents following sections

- **Claim**: For `.. sidebar:: Side Title` with `:subtitle: Sub` inside section "Title", the emitted .typ contains `heading(depth: 1, {text("Side Title")})` (no label), the subtitle as `emph(text("Sub"))`, and the body as loose text; in the PDF the outline lists `3 Side Title` as a top-level chapter and the following subsection "Section" (a child of "Title") is numbered `3.1` under it instead of `2.1`.
- **Source**: probe `sidebar` → out/index.typ and pypdf text (`2 Title`, `3 Side Title`, `3.1 Section`); `visit_title` (translator.py:1127) special-cases only tables, admonitions and topics.
- **Confidence**: high
- **Why it matters here**: This is the one remaining construct that corrupts document structure (TOC and numbering), not just styling. A fix touches `visit_title`'s parent dispatch, a high-traffic visitor whose output for existing nodes is guarded by byte-identity tests.

## Finding: PEP 695 type parameters lose their brackets and commas

- **Claim**: `py:function func[T, U: int = str](x: T) -> U` renders as PDF text `funcTU: int = str(x: T) → U`; `py:class Box[T]` as `class BoxT`; `py:type Alias[T]` as `type AliasT = list[T]`. Each type parameter is emitted as newline-separated `raw(...)` statements with no `[`, `]` or `, ` delimiters (the `default_value` inline `str` is kept).
- **Source**: probe `pep695` → out/index.typ and pypdf text. The existing `visit_desc_parameterlist` / `depart_desc_parameter` (translator.py:7632-7700+) emit `raw("(")`, `raw(", ")`, `raw(")")` for ordinary parameters — the analogous machinery for type parameters does not exist.
- **Confidence**: high
- **Why it matters here**: Output is semantically wrong (reader cannot tell `Box[T]` from `BoxT`), affecting any autodoc of Python 3.12+ generic code — which typsphinx's own supported Python range produces. The signature emission path has its own contract tests (SIG-0x, `test_signature_*_gate.py`) that a fix must keep green.

## Finding: hlist, centered and acks preserve content but lose their layout semantics

- **Claim**: `hlist :columns: 3` renders as a single vertical bullet list (no columns); `centered` renders as unwrapped `text("CENTERED TEXT ") emph(...)` statements outside any `par`/`align` (not centered, not bold as in Sphinx's HTML/LaTeX); `acks` renders as a plain bullet list. All text is present in the PDF.
- **Source**: probes `hlist`, `centered`, `acks` → index.typ and pypdf text.
- **Confidence**: high (content); medium on what "correct" rendering is — that is a user ruling.
- **Why it matters here**: These are low-risk, self-contained visitors; the open design questions are layout choices (Typst `columns`/`grid` for hlist, `align(center)` for centered), not mechanics.

## Finding: The `unknown node type` warning cannot be suppressed and fails `-W` builds

- **Claim**: `logger.warning(f"unknown node type: {node}")` (translator.py:6149) passes no `type=`/`subtype=` and no `location=`, so `suppress_warnings` cannot silence it and the message carries no file:line; with `-W` a document containing `centered` makes `sphinx-build -b typst` exit 1. The message embeds the node's full pseudo-XML repr (the hlist warning in the probe is several hundred characters).
- **Source**: translator.py:6149; probe `centered` with `-W` → exit 1; probe with `suppress_warnings=["typsphinx"]` → warning still printed.
- **Confidence**: high
- **Why it matters here**: #194's Additional Context names `-W` failure as the user-visible symptom of the remaining nodes. M009 ruling 7A forbade removing or downgrading the warning; whether adding a suppressible type/location counts as "downgrading" needs a ruling if it is in scope.

## Finding: The node census shows visitor-less node classes beyond the five #194 families

- **Claim**: 40 node classes in docutils.nodes / sphinx.addnodes / sphinx.ext.graphviz / sphinx.ext.todo have no visitor along their MRO, including `header`, `footer`, `docinfo` and its bibliographic fields (`author`, `organization`, `address`, `contact`, `version`, `revision`, `status`, `date`, `copyright`, `authors`), `meta`, `decoration`, `acronym`, `generated`, `citation_reference`, `substitution_reference`, `problematic`, `desc_type`, `only`, `start_of_file`, `highlightlang`, `pending_xref_condition`, `todolist`, plus `option_string`/`option_argument`/`option`/`production` (rendered inside their parents' M009 visitors, not via dispatch).
- **Source**: census script output (Checks run).
- **Confidence**: medium — static; many of these are normally removed or transformed by docutils/Sphinx transforms before the writer runs (e.g. `docinfo` fields, `only`, `highlightlang`, `pending_xref_condition`, `todolist`), so which ones actually reach `TypstTranslator` was not probed.
- **Why it matters here**: If the milestone goal is "no `unknown node type` warnings for standard constructs", the five #194 families may not be the complete set; `.. header::`/`.. footer::`, `:problematic:` output and `docinfo` fields are plausible candidates a planner would otherwise miss.

## Finding: M009's fix is not yet released

- **Claim**: pyproject.toml version is 0.10.0, the latest release tag is `v0.10.0`, and CHANGELOG `[Unreleased]` carries the M009 `### Fixed` entry for #194.
- **Source**: pyproject.toml:7; `git tag --sort=-creatordate`; CHANGELOG.md:8-16.
- **Confidence**: high
- **Why it matters here**: M009 ruling 8A put the release in a separate milestone. A follow-on #194 milestone could ship as part of that release or precede it; the CHANGELOG entry text ("A node type without a Typst visitor no longer breaks compilation ...") would need extension.

## Finding: Probe fixtures and tests reference none of the remaining constructs

- **Claim**: No `.. hlist::`, `.. sidebar::`, `.. centered::` or `.. acks::` directive appears under docs/, examples/, tests/fixtures/ or tests/roots/, and no test module mentions hlist, sidebar, centered, acks or type_parameter.
- **Source**: `grep -rnE "\.\. (hlist|sidebar|centered|acks)::" docs examples tests/fixtures tests/roots` → no output; grep over tests/*.py → only unrelated substring hits (`backslash`, `tracks`).
- **Confidence**: high
- **Why it matters here**: New subprocess-gate fixtures are needed for each construct; `tox -e docs-pdf` will not exercise them.

## Apparent intent

- Inference: the project is closing out issue #194 node by node toward "every standard Sphinx/docutils construct renders, with no `unknown node type` warning" — based on M009 INTENT scope-out list naming exactly the five remaining families and #194 being the only open issue.
- Inference: a 0.10.1 (or 0.11.0) release is pending to ship the M009 fix — based on `[Unreleased] ### Fixed` and ruling 8A.

## Open questions for define

- Which of the five families are in scope (all of hlist, sidebar, centered, acks, PEP 695), and does the milestone close #194?
- Desired rendering for each: hlist as real columns (Typst `columns`/`grid`) or kept as a single list; sidebar as a boxed/side block with its title as a non-heading label (excluded from the outline); centered as centered bold text; acks as a plain list or a compact inline list; PEP 695 as `name[T, U: int = str]` in signature monospace.
- Should the broader census candidates (`header`/`footer`, `problematic`, `docinfo` fields, etc.) be probed and included, or stay out?
- Should the `unknown node type` warning gain a Sphinx warning type/subtype (so `suppress_warnings` works) and a location, given M009 ruling 7A forbade removing or downgrading it?
- Is the release (version bump, CHANGELOG) part of this milestone or still separate?

## Blocked areas

- none — the sidecar provisioned and every listed check ran. The census of which visitor-less node classes actually survive to the writer was static only (not probed per class).
