# Evidence — codebase

<!-- Written by the codebase mapper during /gsd-path-inspect. Read by define
     (brownfield mode), researchers (fifth standard dimension), the planner
     (conventions are binding), and reviewers. -->

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-12 (Audited HEAD 61f81ecf572fea069b2c73fa35490aa0f07481a0, sidecar `verify/inspect-codebase`)
Checks run:
- `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --extra docs` → ok; sidecar venv = uv-managed CPython 3.14.4, Sphinx 9.1.1, tox 4.67.19 (+ tox-uv 1.37.10 plugin)
- `env -u CI -u FORCE_COLOR -u NO_COLOR LC_ALL=C uv run pytest tests/test_remaining_nodes_render_gate.py::TestUnknownNodeWarningSuppressible -q` → 4 passed
- `env -u NO_COLOR CI=true LC_ALL=C uv run pytest tests/test_remaining_nodes_render_gate.py::TestUnknownNodeWarningSuppressible -q` → 1 failed, 3 passed (same `endswith` assertion and same `\x1b[91m…\x1b[39;49;00m` line shape as Windows CI)
- `CI=true NO_COLOR=1 LC_ALL=C uv run pytest tests/test_remaining_nodes_render_gate.py::TestUnknownNodeWarningSuppressible -q` → 4 passed
- `env -u NO_COLOR CI=true LC_ALL=C uv run pytest tests/ -q -p no:cacheprovider` → 1 failed, 1954 passed, 1 skipped (only failure: `test_default_prints_typed_located_warning_once_per_node`)
- `gh run view 48963901793 --job 150599192010 --log-failed` → PR #218 CI (head 6a9c5431): `1 failed, 1920 passed, 35 skipped`; failure at tests\test_remaining_nodes_render_gate.py:394
- `gh run view 48963901793 --json jobs` → failure only on the three `windows-latest` test jobs; ubuntu/macOS/lint/type/cov/integration success
- `gh run list --branch main` / `gh run view 48964889911` → main push CI for 61f81ecf was still `in_progress` at scan time; `Test Python 3.13 on windows-latest` already `completed/failure` (its log was not retrievable while the run was in progress); py3.12/py3.14 windows still running; Documentation and Link Check on main `success`

## Map

- **Stack**: Python ≥3.12 (pyproject.toml `requires-python = ">=3.12"`), package version 0.10.0; runtime deps Sphinx `>=9.1,<10` (locked 9.1.1 in uv.lock), typst-py; dev tooling pytest, black, ruff, mypy, tox 4.67.19 with tox-uv (`uv-venv-lock-runner`), uv for env management.
- **Entry points**: `typsphinx/__init__.py:setup(app)` registers the `typst` and `typstpdf` builders (also exposed via `sphinx.builders` entry points). Tests drive Sphinx as `sys.executable -m sphinx` subprocesses.
- **Architecture**: builder (`builder.py`) → writer (`writer.py`) → translator (`translator.py`, node visitors) → `template_engine.py` → `.typ` → optional PDF via `pdf.py`. Leaf modules `typst_deps.py`, `pathfmt.py`, `template_registry.py`, `removed_config.py`. 14,205 lines across `typsphinx/*.py`.
- **Conventions**: integration tests are subprocess "gates" (`tests/test_*_gate.py`) that build fixtures under `tests/fixtures/` and assert on stdout/stderr and emitted files; each gate file defines its own local `_build`/`_run_sphinx_build` helper (no shared helper, no conftest env setup — `tests/conftest.py` has no `os.environ`/`setenv` use). Gates set `LC_ALL=C` themselves (`dict(os.environ, LC_ALL="C"...)`) and pass the rest of the parent environment through. Commit subjects follow GSD Path (`T00N: …`, `build: …`, `ship: M00N — …`).
- **Maturity**: 1,955 tests collected in the sidecar (1954 pass + 1 skip under no-colour conditions apart from the one colour-sensitive test). CI matrix ubuntu/windows/macos × py312/313/314 runs `uv run tox -e py31x` (`.github/workflows/ci.yml:38-42`).
- **Recent activity**: M010 (`1d204686` T001: hlist/sidebar/centered/acks/PEP 695 rendering and the suppressible typed unknown-node warning; `a2c0357e` T002 docs) shipped as `6a9c5431` and merged by PR #218 (`61f81ecf`). Before that, dependabot bumps (tox, tox-uv, pypdf, sphinx-autodoc-typehints, types-docutils). Prior Windows-portability work: M003 commit `9a1dc595` (2026-11-03).

## Finding: The Windows failure is Sphinx colouring the whole warning line, prefix and suffix

- **Claim**: On windows-latest the captured warning line is `\x1b[91m<path>:6: WARNING: unknown node type: <warn_block>located-text</warn_block> [typsphinx.unknown_node]\x1b[39;49;00m` — wrapped in a leading `\x1b[91m` as well as the trailing reset.
- **Source**: CI log run 48963901793 job 150599192010, line ~1997 (`'\x1b[91mD:\\a\\typsphinx\\...index.rst:6: WARNING: ...[typsphinx.unknown_node]\x1b[39;49;00m'.endswith`); `.venv/.../sphinx/_cli/util/colour.py` `_create_colour_func` returns `f'\x1b[{escape_code}m{text}\x1b[39;49;00m'`.
- **Confidence**: high
- **Why it matters here**: Fixing only the `endswith` (e.g. stripping the trailing reset) will not make the test pass: the same test also asserts `w.startswith(f"{source}:6: WARNING: ...")`, `w.startswith(f"{source}:10: ...")` and `lineless == [f"{source}: WARNING: ..."]` (tests/test_remaining_nodes_render_gate.py:395-407), all of which the leading `\x1b[91m` breaks. Those are currently masked because line 394 fails first.

## Finding: Sphinx 9.1.1 colour decision — win32 always colours unless NO_COLOR/NO_COLOUR or `-N`/`--no-color`

- **Claim**: `terminal_supports_colour()` returns False if `NO_COLOUR` or `NO_COLOR` is in the environment; otherwise True on `sys.platform == 'win32'`; otherwise True if `FORCE_COLOUR`/`FORCE_COLOR` set or `CI` is `true`/`1`; otherwise depends on `sys.stdout.isatty()` and `TERM`. The CLI flag `--no-color` / `-N` sets colour `'no'` and calls `disable_colour()` unconditionally (`--color` forces it on).
- **Source**: `.venv/lib/python3.14/site-packages/sphinx/_cli/util/colour.py:21-42`; `sphinx/cmd/build.py:236-249,328-330,402`.
- **Confidence**: high
- **Why it matters here**: Three independent fix levers exist and all are honoured by Sphinx 9.1.1: (a) pass `-N` (or `--no-color`) in the gate's argv, (b) set `NO_COLOR` in the subprocess env, (c) strip ANSI SGR from captured lines. Measured: `CI=true NO_COLOR=1` makes the test pass on Linux.

## Finding: Linux/macOS CI pass only because tox drops `CI` from the environment

- **Claim**: GitHub Actions sets `CI=true`, which would colour Sphinx output on any platform, but tox 4's default `pass_env` list contains `FORCE_COLOR` and `NO_COLOR` and not `CI`, and `tox.ini` declares no `pass_env`/`set_env`. So under `uv run tox` the gate subprocesses on ubuntu/macOS see no colour trigger and stdout is not a TTY; only win32 colours unconditionally.
- **Source**: `.venv/lib/python3.14/site-packages/tox/tox_env/api.py:261-282` (`_default_pass_env`); `grep -n -i "pass_env\|passenv\|set_env\|setenv" tox.ini` → no matches; `.github/workflows/ci.yml:41-42`.
- **Confidence**: high (code read); the CI runtime env itself was not dumped.
- **Why it matters here**: Running `pytest` directly (outside tox) on any CI runner, or a future `pass_env = CI`, would turn this into a cross-platform failure. It also gives a Linux-observable reproduction: `CI=true` (or `FORCE_COLOR=1`) with `NO_COLOR` unset reproduces the exact Windows failure locally (measured).

## Finding: Exactly one test in the suite is colour-sensitive; one gate already handles colour

- **Claim**: With colour forced (`CI=true`, `NO_COLOR` unset) the full suite gives 1 failed / 1954 passed / 1 skipped; the single failure is `TestUnknownNodeWarningSuppressible::test_default_prints_typed_located_warning_once_per_node`. The sibling tests in that class (`-W` / `suppress_warnings` variants) use substring or empty-list checks and pass coloured. Only `tests/test_template_dependency_drift_gate.py` handles colour: `ANSI_SGR_RE = re.compile(r"\x1b\[[0-9;]*m")` (line 35) applied to each stderr line in `_drift_messages` (line 96), with a comment at 33-34 naming win32/FORCE_COLOR/NO_COLOR. No test file passes `-N`, `--no-color`, `NO_COLOR` or `FORCE_COLOR` to its subprocess (`grep -ln '"-N"\|--no-color\|NO_COLOR\|FORCE_COLOR' tests/*.py tox.ini .github/workflows/*.yml pyproject.toml` → only the drift gate, and only in its comment). 134 test files invoke `"sphinx"`.
- **Source**: commands above; `/tmp/claude-1000/s/397484257251/scratchpad/ci_colour_run.txt`; Windows CI totals (1 failed, 1920 passed) agree.
- **Confidence**: high
- **Why it matters here**: Other stderr line parsers (`test_out02_escape_target_gate.py:151`, `test_registry_prewrite_validation_gate.py:75`, `test_unhandled_nodes_render_gate.py:82`, `test_package_template_routing.py:138,199`, `test_bibtex_full_form_render_gate.py:2237`) use substring filters or marker-relative slicing compared within the same colour regime, so they are colour-tolerant today. Scope of the fix is one test (and its `_build` helper at tests/test_remaining_nodes_render_gate.py:95-117), unless define chooses a suite-wide convention.

## Finding: Precedent and a prior veto from M003 bear on the fix shape

- **Claim**: M003 (`003-windows-test-portability`) fixed six colour-sensitive drift-gate tests by stripping every ANSI SGR sequence from captured lines (not just the trailing reset), proved it on Linux with `FORCE_COLOR=1` / `NO_COLOR` unset, and recorded a scope-out veto: "A project-wide colour-disabling helper or conftest convention — owner chose "1: a"". M010 then added a new stderr-line-anchored test without either measure, and it reached main.
- **Source**: `.project/archive/003-windows-test-portability/intent/INTENT.md:18,27,37,47,63`; `.project/archive/003-windows-test-portability/research/SYNTHESIS.md:8-13`; commit `9a1dc595`.
- **Confidence**: high
- **Why it matters here**: The M003 veto was milestone-scoped (in that milestone's INTENT, not CHARTER — no CHARTER.md exists in `.project/`), so whether a shared helper/conftest is now allowed is an owner ruling. The established pattern (strip SGR, Linux simulation via forced colour) is ready to reuse; alternatively `-N` is a one-argument fix in `_build`. `.project/LESSONS.md` has no Windows/colour lesson.

## Finding: Main CI after the merge is going red on Windows

- **Claim**: Main push CI run 48964889911 for 61f81ecf: at scan time `Test Python 3.13 on windows-latest` was `completed/failure`; py3.12 and py3.14 windows, and macOS jobs were still `in_progress`; lint, type, build, integration jobs success. The PR CI run 48963901793 (head 6a9c5431) failed all three windows test jobs on this one test.
- **Source**: `gh run view 48964889911 --json status,conclusion,jobs`; `gh run view 48963901793 --json jobs`.
- **Confidence**: high for the observed states; the main failure's test name is inferred (log not served while the run was in progress) — medium.
- **Why it matters here**: main is red on Windows since the M010 merge; the fix milestone restores it. Per memory/LESSONS, a passing Windows CI run cannot be a success criterion observable before integration; Linux forced-colour simulation can.

## Apparent intent

- Keep the test suite platform-independent on the ubuntu/windows/macos matrix with Linux-observable proofs — based on M003's scope and SYNTHESIS, and CI matrix in `.github/workflows/ci.yml`.
- Each gate stays self-contained with its own subprocess helper rather than a shared harness — based on 134 files each defining local build helpers and the M003 veto.

## Open questions for define

- Fix mechanism: strip ANSI SGR in the test (M003 precedent), pass `-N`/`--no-color` to the gate's sphinx invocation, set `NO_COLOR` in its env, or a combination?
- Scope: only `test_remaining_nodes_render_gate.py`, or a suite-wide guard (shared helper/conftest or a lint-style gate catching new anchored stderr assertions)? This would revisit M003's milestone-scoped veto on a project-wide helper.
- Should `tox.ini` gain `pass_env = CI` (or the CI workflow set `FORCE_COLOR`) so ubuntu/macOS CI also exercise coloured output and catch this class before Windows?
- Is Windows CI dispatch during build (on the milestone branch) wanted as a Constraint, as in M003?

## Blocked areas

- Main CI run 48964889911 failed-job log — not retrievable while the run was still in progress; the failing test name on main is inferred from the identical PR run.
- Real Windows execution — not available locally; Windows behaviour is established from the CI log and Sphinx source, and simulated on Linux with `CI=true`.
