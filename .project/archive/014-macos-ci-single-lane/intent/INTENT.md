# Intent — typsphinx

Lane: quick   <!-- one deliverable-sized task (ci.yml matrix + CLAUDE.md prose + one gate test) in one wave; no RESEARCH or NEEDS-USER items; no cross-wave risk -->

Review panel: off

Finding skeptics: off

Surfaces: GitHub Actions CI run page for ci.yml

## Summary

The CI workflow `.github/workflows/ci.yml` runs the test suite on ubuntu, windows and macOS × Python 3.12/3.13/3.14. The three macOS lanes add no defect-detection value (no macOS-only defect has ever been caught) but frequently turn whole runs red: 17 of the last 30 failed runs were macOS-only `cancelled` jobs whose runner was never acquired (arm64 capacity). This milestone reduces macOS to a single `Test Python 3.14 on macos-latest` job marked `continue-on-error: true`, keeps every required check name unchanged, updates the contributor-facing prose that describes the matrix, and adds a local gate test that pins the new matrix shape.

## Problem

Contributors and the maintainer see red CI runs caused by GitHub-hosted macOS arm64 runner capacity ("The job was not acquired by Runner of type hosted even after multiple attempts"), not by code. This forces manual re-runs and hides the real signal. The macOS lanes are not required checks, so they never blocked merges — they only make the run conclusion misleading.

## Users

The maintainer (sole regular committer) and occasional contributors / dependabot PRs reading the GitHub Actions run page and PR check summary.

## Success criteria

1. `.github/workflows/ci.yml`'s `test` job expands to exactly 7 test jobs: `Test Python 3.12 on ubuntu-latest`, `Test Python 3.13 on ubuntu-latest`, `Test Python 3.14 on ubuntu-latest`, `Test Python 3.12 on windows-latest`, `Test Python 3.13 on windows-latest`, `Test Python 3.14 on windows-latest`, and exactly one macOS job `Test Python 3.14 on macos-latest` (runner label `macos-latest`), kept inside the existing matrix (macOS 3.12/3.13 removed via the matrix, not a separately named job).
2. `continue-on-error: true` applies to the macOS test job only; no ubuntu or windows test job, and no lint/type-check/coverage/build/integration job, is `continue-on-error`.
3. The required-check job names `Test Python 3.12 on ubuntu-latest`, `Test Python 3.13 on ubuntu-latest`, `Lint and Format Check`, `Type Check`, `Code Coverage`, and `Build Package` are produced by `ci.yml` byte-identically to base d3d7b308.
4. Prose describing the CI matrix in the search space `CLAUDE.md` and `.github/workflows/ci.yml` (comments) states the new shape (ubuntu/windows × py312–py314 plus one non-blocking macOS py3.14 lane); check: `grep -nE 'ubuntu/windows/macos|macos' CLAUDE.md .github/workflows/ci.yml` shows no line claiming macOS runs all three Python versions; `git diff d3d7b308 -- CHANGELOG.md` is empty.
5. A new gate test under `tests/` parses `ci.yml` and fails if SC1, SC2 or SC3 is violated; it passes on the milestone HEAD under `pytest`.
6. On the GitHub Actions CI run page, a `workflow_dispatch` run of `ci.yml` at the reviewed HEAD (milestone branch or a probe branch pushed during build) shows exactly one macOS test job, all six ubuntu/windows test jobs succeeded, and the run's overall conclusion is `success` — including when the macOS job is cancelled or failed.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC1 | boundary | criterion SC1 | exactly one macOS job, Python 3.14, matrix-generated name kept; any second macOS job or a different Python version fails |
| E2 | SC2 | boundary | criterion SC2 | continue-on-error scope is the macOS job only; ubuntu/windows/other jobs must not carry it |
| E3 | SC3 | encoding | criterion SC3 | required check names compared as exact strings, byte-identical to base d3d7b308 |
| E4 | SC4 | empty | criterion SC4 | absence search space ruled by user (1a): CLAUDE.md and .github/workflows/ci.yml only; released CHANGELOG entries and tests/ docstrings are out of the search space |
| E5 | SC5 | none | dismissed | the gate test reads one fixed file (ci.yml); no varying data shape beyond what SC1–SC3 already pin |
| E6 | SC6 | concurrency | criterion SC6 | user ruling (3a): if the macOS runner is not acquired and the job is cancelled, SC6 is met as long as the run conclusion is success and all six ubuntu/windows test jobs succeeded; no wait-time cap. Evidence reach (ruling 2a): GitHub Actions is third-party; SC6 is restated as an observable workflow_dispatch run at the reviewed HEAD on a pushed milestone or probe branch during build, before integration |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | SC2 | make a genuine macOS test failure invisible | judgment | continue-on-error must be job-level so the macOS job itself still shows its failed/cancelled status on the run page; only the run conclusion is shielded. Reviewer rejects step-level suppression, `|| true`, or skipping the job |
| N2 | SC1 | none | dismissed | matrix shape change touches only contributor CI; no values, safety, privacy, fairness or transparency item beyond N1 |
| N3 | SC3 | none | dismissed | name preservation is an engineering invariant already stated in SC3 |
| N4 | SC4 | none | dismissed | prose update for maintainers; no person-affecting value at stake |
| N5 | SC5 | none | dismissed | local gate test affects no person directly |
| N6 | SC6 | none | dismissed | run-page transparency is already covered by N1 |

## Scope: in

- Edit `.github/workflows/ci.yml` test matrix: drop macOS 3.12/3.13 (e.g. via `exclude`), keep `Test Python 3.14 on macos-latest`, add job-level `continue-on-error` true only for macOS.
- Update the ci.yml FORCE_COLOR comment and `CLAUDE.md` CI description (line ~88) to the new shape.
- Add one gate test pinning SC1–SC3 (pattern of `tests/test_toolchain_config_gate.py`).
- Probe the change with a `workflow_dispatch` CI run during build (SC6).

## Scope: out (vetoes)

- No CHANGELOG entry — "全部推奨どおりでOK" on 5a: the shipped package is unchanged; only contributor CI changes.
- No change to branch-protection required checks (6a) — none involve macOS.
- No runner label change; keep `macos-latest` arm64 (4a).
- Do not rename or remove any required-check job name (SC3).
- Do not touch `drift.yml`, `docs.yml`, `links.yml`, `release.yml`.
- Do not edit released CHANGELOG entries or `tests/` docstrings describing ubuntu/windows/macos (still true).

## Constraints

- Python ≥3.12, black 88, ruff, builtin generics; gate tests follow existing `tests/test_*_gate.py` conventions.
- Worktree-isolated execution per CLAUDE.md (per-worktree `uv sync --extra dev` + `uv run`).
- Integration mode: pull-request (STATE).
- SC6 evidence comes from GitHub Actions (third party), observed during build via workflow_dispatch before integration; PR checks/merge/tag are not success criteria.

## Current state (brownfield only)

- **What exists**: typsphinx 1.0.0 (Sphinx → Typst/PDF builders), ~1800 test functions, 145 subprocess gate test files. `ci.yml` runs 15 jobs per run: 9 test jobs (3 OS × 3 Python, `fail-fast: false`, no `continue-on-error`) + lint, type-check, coverage, build, integration×2. No test parses the CI matrix. Required checks on `main`: ubuntu py3.12/3.13 tests, lint, type, coverage, build.
- **Must not break**: required-check names; ubuntu and windows test lanes for all three Pythons; other workflows.
- **Doc-vs-code rulings**: none — DOCS-AUDIT found 24/24 claims verified, empty remediation queue.
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- GitHub-hosted runner queues (including ubuntu, observed 2026-12-18) may delay SC6 observation; no wait cap by ruling.
- `matrix.include` entries mapping python-version → tox-env must still apply to the remaining macOS combination.

## Open questions

- none

## Corrections

- C1 2026-12-19: "macOSは1本だけにしてcontinue-on-errorで"
- C2 2026-12-19: "全部推奨どおりでOK" — define round 1: 1a (macOS Python 3.14), 2a (keep matrix name via exclude), 3a (accept masking real macOS failures at run level), 4a (keep macos-latest), 5a (update CLAUDE.md + ci.yml comment, no CHANGELOG), 6a (no branch-protection change)
- C3 2026-12-19: "全部推奨どおりでOK" — edge round: 1a (SC4 search space CLAUDE.md + ci.yml), 2a (SC6 via workflow_dispatch during build), 3a (cancelled macOS acceptable if run succeeds), 4a (add matrix gate test), N1 OK
