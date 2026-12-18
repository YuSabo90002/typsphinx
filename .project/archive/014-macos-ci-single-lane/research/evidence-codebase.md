# Evidence — codebase

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-19 (Audited HEAD d3d7b3088db5b8ca8fe99b1869459c3cf5324eb9, verify sidecar)
Checks run:
- `git rev-parse HEAD` → d3d7b3088db5b8ca8fe99b1869459c3cf5324eb9 (sidecar clean)
- `grep -rnE "macos|macOS|windows-latest|ubuntu-latest|12 jobs|census|matrix|runs-on|continue-on-error|fail-fast" .` (excl. .git, .project, uv.lock) → results cited per finding below
- `grep -rnE "ci\.yml|workflows" tests docs scripts README.md CHANGELOG.md tox.ini flake.nix pyproject.toml .github` → only badge/README, docs.yml, release.yml references; no test parses ci.yml's matrix
- `gh api repos/YuSabo90002/typsphinx/branches/main/protection` → required_status_checks contexts: "Test Python 3.12 on ubuntu-latest", "Test Python 3.13 on ubuntu-latest", "Lint and Format Check", "Type Check", "Code Coverage", "Build Package" (strict: true)
- `gh api repos/YuSabo90002/typsphinx/rulesets` → `[]`
- `gh run list -w ci.yml -L 20` / `gh run view 50324300713 --json jobs` → 5 newest runs (push to main, 2026-12-18) all `queued`, every job including ubuntu ones queued
- `git fetch -q origin` then `git log d3d7b308..origin/main` → origin/main is 10 commits ahead (5 dependabot merges #222–#226). Note: this fetch updated remote-tracking refs in the shared object store; no working-tree or branch change.
- `grep -rhE "^\s*(async )?def test_" tests/*.py | wc -l` → 1801 test functions (static count; pytest not run — full suite is multi-minute and not required for this map)
- pytest / tox / ruff / mypy: not run (static evidence only)

## Map

- **Stack**: Python >=3.12 (classifiers 3.12/3.13/3.14), setuptools build; runtime deps `sphinx>=9.1,<10`, `docutils>=0.21,<0.23`, `typst>=0.15.0,<0.16` (pyproject.toml). Dev extra: pytest, pytest-cov, tox>=4.56,<5, tox-uv>=1.35,<2, black 26, ruff 0.15–0.17, mypy, pypdf, pillow, sphinxcontrib-bibtex. `uv.lock` + `tox.ini` (`requires = tox-uv~=1.35`, runner `uv-venv-lock-runner`, `package = editable`). Version 1.0.0.
- **Entry points**: Sphinx extension `typsphinx.setup()`; builders `typst` / `typstpdf` also registered via `[project.entry-points."sphinx.builders"]`.
- **Architecture**: builder.py (2858 lines) drives write loop/bundle copy/deps.typ; writer.py splits content vs wrapper files; translator.py (8578 lines) does node→Typst conversion; template_engine.py / template_registry.py / typst_deps.py / removed_config.py / pathfmt.py / pdf.py as leaves. 14,075 lines total in `typsphinx/*.py`.
- **Conventions**: subprocess "gate" tests (`tests/test_*_gate.py`, 145 files of 198 test modules) building fixtures under `tests/fixtures/`; black 88 / ruff; builtin generics; long rationale docstrings citing phase/requirement IDs. Commits on milestone branches follow gsd-path subjects (`plan:`, `build:`, `T00N:`, `ship: M0NN — slug`), integrated to main via PR merge commits.
- **Maturity**: 1.0.0 released (M013). 1801 static test functions. CI: `ci.yml` test matrix 3 OS × 3 Python = 9 jobs plus lint, type-check, coverage, build, integration×2 = 15 jobs per run; docs.yml, drift.yml (weekly), links.yml, release.yml (tag-triggered) are ubuntu-only.
- **Recent activity**: last ~40 commits are gsd-path milestones M010–M013 (unknown-node rendering, Windows colour-safe warning test, config renames, 1.0.0 release) plus dependabot uv bumps. Since base, origin/main gained 5 more dependabot merges (#222–#226).

## Finding: The CI matrix shape is encoded in exactly one executable place — ci.yml

- **Claim**: The OS × Python test matrix is defined only at `.github/workflows/ci.yml:11-56` (`os: [ubuntu-latest, windows-latest, macos-latest]`, `python-version: ['3.12','3.13','3.14']` with `include` mapping to tox envs, `fail-fast: false`, job name `Test Python ${{ matrix.python-version }} on ${{ matrix.os }}`, artifact name `test-results-${{ matrix.os }}-py${{ matrix.python-version }}`). No `continue-on-error` exists anywhere in `.github/workflows/`. No other workflow has an OS matrix.
- **Source**: `.github/workflows/ci.yml:11-56`; grep for `continue-on-error|matrix|macos` across repo.
- **Confidence**: high
- **Why it matters here**: Reducing macOS to one job is a single-file workflow change; `fail-fast: false` already isolates lanes, and the matrix needs an `exclude`/`include` restructure (or a separate job) to give only the macOS entry `continue-on-error`.

## Finding: No test, gate, or script parses the CI matrix or asserts a job count

- **Claim**: No file under `tests/` reads `ci.yml` except `tests/test_readme_structure_gate.py:74`, which only asserts the README badge URL `actions/workflows/ci.yml/badge.svg`. `tests/test_readthedocs_config.py:38` reads `docs.yml` (Python pin), `tests/test_changelog_extraction.py:6` references `release.yml`, `tests/test_bibliography_docs_gate.py:31` mentions `docs.yml` in prose. No "12 jobs", "job census", or job-count assertion was found anywhere outside `.project/archive` (excluded from scan). `tests/test_toolchain_config_gate.py` checks tox/pyproject pins only.
- **Source**: grep `ci\.yml|workflows` over tests/docs/scripts; grep `12 jobs|census` (census hits are unrelated test-internal output censuses, e.g. `tests/test_bibtex_full_form_render_gate.py`, `tests/test_docstring_rest_census_guard.py`).
- **Confidence**: high (for the scanned tree; `.project/archive` was excluded by the brief and may contain prior milestones' "12 jobs" wording in reviews/INTENTs)
- **Why it matters here**: Changing the matrix breaks no test gate; any "12 jobs" assumption the user recalls lives in archived pipeline artifacts or external memory, not in the active tree. Note the actual current count is 9 test jobs (15 total), not 12.

## Finding: Branch protection requires only ubuntu test lanes — macOS (and Windows) jobs are already non-required

- **Claim**: `main` required status checks are "Test Python 3.12 on ubuntu-latest", "Test Python 3.13 on ubuntu-latest", "Lint and Format Check", "Type Check", "Code Coverage", "Build Package". No macOS, Windows, or py3.14 lane is required. Job-name strings are the contract: renaming the matrix job's `name:` template would orphan these required contexts.
- **Source**: `gh api repos/YuSabo90002/typsphinx/branches/main/protection` (run 2026-12-19); rulesets `[]`.
- **Confidence**: high
- **Why it matters here**: A macOS failure/cancellation already cannot block merge by protection; what it affects is the run's overall conclusion (red/cancelled workflow badge, run counted failed). Any restructure must keep the two ubuntu job names byte-identical, which is a repository-settings dependency outside the codebase.

## Finding: Prose that describes the current matrix shape (would drift if the matrix changes)

- **Claim**: These non-executable texts state the 3-OS × py312–314 shape:
  - `CLAUDE.md:88` — "CI (`.github/workflows/ci.yml`) runs the test job on an ubuntu/windows/macos × py312/py313/py314 matrix, plus lint, type and cov jobs." (also omits build/integration jobs)
  - `CLAUDE.md:28-29` — "matrixed across py312–py314" (tox env_list, not OS; unaffected)
  - `.github/workflows/ci.yml:41-44` — FORCE_COLOR comment: "so colour-sensitive warning assertions fail on ubuntu/macOS too, not only on windows-latest"
  - `CHANGELOG.md:103-104` (released 0.10.0 entry: "CI test matrix (Ubuntu, Windows and macOS)"), `CHANGELOG.md:357-359` ("green across the Linux, Windows and macOS test lanes"), `CHANGELOG.md:1521,1591,1638` (old history). Released entries; historical.
  - Test docstrings referencing CI lanes: `tests/test_codly2_render_gate.py:23` ("CI runs ubuntu/windows/macos"), `tests/test_diagraph_escaping_render_gate.py:242` and `tests/test_graphviz_render_gate.py:301` (CJK PDF-tier assertion "passes on macOS and fails on the ubuntu and windows CI runners"), `tests/test_preview_smoke_gate.py:5` ("cross-OS inside the matrix"), `tests/test_track_image_key_construction.py:18,144`, `tests/test_template_registry.py:550,569`, `tests/test_inline_image_separator_render_gate.py:329`, `tests/test_templates_path_collision_gate.py:414` (windows-latest lane); `typsphinx/builder.py:463` ("This repository's Linux CI must catch what only a case-insensitive filesystem would otherwise surface").
  - `docs/source/user_guide/output_layout.rst:149` mentions macOS as a platform, not CI. `docs/source/examples/advanced.rst:371` `runs-on: ubuntu-latest` is a user example.
- **Source**: grep results listed above.
- **Confidence**: high
- **Why it matters here**: Only `CLAUDE.md:88` and the ci.yml comment are current-state descriptions likely to need updating; CHANGELOG entries are released history; test docstrings describe why assertions are platform-neutral and remain true if macOS keeps one lane.

## Finding: No test is macOS-specific; macOS is the only case-insensitive-filesystem + POSIX lane

- **Claim**: No test or product code branches on `darwin`/`platform.system()`. Platform branches are `os.name == "nt"` / `sys.platform == "win32"` only (`tests/test_builder.py:558`, `tests/test_include_edge_separator_collision_gate.py:52`, `tests/test_out02_escape_target_gate.py:89`, `tests/test_graphviz_render_gate.py:134,561`, `tests/test_template_registry_path_quoting_gate.py:85`). Case-insensitive collision handling is deliberately platform-unconditional (`typsphinx/builder.py:458-468`) so Linux CI catches it.
- **Source**: `grep -rnE "darwin|platform\.system|sys\.platform|os\.name ==" tests typsphinx`
- **Confidence**: high
- **Why it matters here**: Dropping two of three macOS lanes removes no macOS-only code path coverage; the remaining macOS signal is per-Python-version runtime behaviour on macOS (font availability noted in graphviz/diagraph docstrings).

## Finding: Current CI queueing affects all lanes, not only macOS

- **Claim**: The five newest ci.yml runs (push to main from dependabot merges #222–#226, created 2026-12-18 15:12–15:15Z) were all still `queued` on 2026-12-19, including ubuntu, windows, lint, and coverage jobs (run 50324300713 job list).
- **Source**: `gh run list -w ci.yml -L 5`; `gh run view 50324300713 --json jobs`
- **Confidence**: medium (point-in-time snapshot; cause not determined — could be account-level concurrency from 5 × 15 jobs)
- **Why it matters here**: Runner-acquisition trouble observed now is not macOS-exclusive; define should not attribute every queued/cancelled run to arm64 capacity without checking. Reducing macOS from 3 to 1 job also cuts per-run job count from 15 to 13, which marginally reduces concurrency pressure.

## Finding: Audited base is behind origin/main

- **Claim**: origin/main is 10 commits (5 dependabot PR merges #222–#226: tox 4.68.3, ruff 0.17.7, pypdf 7.3.1, black 26.12.0, tox-uv 1.38.0) ahead of the M014 base d3d7b308. None touch `.github/workflows/`.
- **Source**: `git log --oneline d3d7b308..origin/main`
- **Confidence**: high
- **Why it matters here**: Ship integration merges into a moved main; `uv.lock`/`pyproject.toml` changed there, so any task touching those would conflict. A ci.yml-only change would not.

## Finding: release.yml does not depend on ci.yml

- **Claim**: `release.yml` triggers on `v*` tags / dispatch and runs its own ubuntu-only `validate → build → publish` chain (`needs:` lines 95, 129, 147, 220); it has no `workflow_run` or dependency on CI conclusion.
- **Source**: `.github/workflows/release.yml:1-40`, grep `needs|workflow_run`
- **Confidence**: high
- **Why it matters here**: Making macOS non-blocking does not alter release gating.

## Apparent intent

- The project is in post-1.0 maintenance: small gsd-path milestones (one or two tasks) for CI/tooling hygiene and dependency bumps — based on M010–M013 history and dependabot cadence.
- The user wants CI run conclusions to stop going red from macOS runner-acquisition cancellations while retaining some macOS signal — based on the user ruling supplied in the brief and the absence of macOS from required checks.

## Open questions for define

- Which Python version should the single macOS lane run (3.12 floor, 3.14 newest, or 3.13)?
- Should the macOS job keep the matrix-generated name form `Test Python X on macos-latest` (stable history/artifact names) or become a separately named job?
- Does `continue-on-error` cover only runner-acquisition cancellation or also genuine macOS test failures (it cannot distinguish them — a real macOS regression would also be masked to a green run)?
- Should `macos-latest` (arm64) stay, or switch to an Intel/other label with different capacity?
- Should `CLAUDE.md:88` and the ci.yml FORCE_COLOR comment be updated in the same milestone, and does the change need a CHANGELOG `Unreleased` entry (contributor-facing only)?
- Should branch-protection required checks change (repository settings, outside the codebase)? Currently none involve macOS.

## Blocked areas

- `.project/archive/**` — excluded by the brief; prior milestones' "12 jobs"/job-census wording, if any, was not scanned.
- Full pytest/tox/lint execution — not run (static evidence only); test count is a static grep, not a collection count.
- Historical 300-run CI failure statistics — supplied by the orchestrator, not re-measured here.
