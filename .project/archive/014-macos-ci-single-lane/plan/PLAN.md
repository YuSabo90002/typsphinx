# Plan — typsphinx

Project verify: `env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT uv sync --extra dev --locked && LC_ALL=C uv run pytest tests/ -q -p no:cacheprovider && uv run black --check . && uv run ruff check . && uv run mypy typsphinx/`

## Config

- max_review_cycles: 3
- wave_budget: none
- review_panel: off
- finding_skeptics: off

## Wave 1 — single macOS lane

Goal: `ci.yml` runs ubuntu/windows × py3.12–3.14 plus one non-blocking macOS py3.14 job, pinned by a local gate test, with matrix prose updated; a probe CI run shows the run page result.
Review depth: full

## Surface contract

### GitHub Actions CI run page for ci.yml — T001

Criteria: SC6
Entry: `gh workflow run ci.yml --ref <probe branch at reviewed HEAD>` then the run page `https://github.com/YuSabo90002/typsphinx/actions/runs/<id>` (or `gh run view <id>`)
States: queued/in-progress — jobs listed as queued; error — any ubuntu/windows test job failed or run conclusion failure; success — run conclusion success with exactly one `Test Python 3.14 on macos-latest` job whose own status may be success, failure, or cancelled
Walkthrough:
1. Push the reviewed HEAD to a probe branch (e.g. `ci/M014-probe`) and dispatch `ci.yml` on it with `gh workflow run ci.yml --ref ci/M014-probe`.
2. Wait for completion (`gh run watch <id>`; no wait cap per E6).
3. `gh run view <id> --json conclusion,jobs` — confirm conclusion `success`, exactly 7 `Test Python` jobs, exactly one containing `macos`, and all six ubuntu/windows test jobs `success`.
4. Record the run id and job census; delete the probe branch afterwards.

## Intent coverage

| Criterion | Task | Acceptance |
|-----------|------|------------|
| SC1 | T001 | AC1 |
| SC2 | T001 | AC2 |
| SC3 | T001 | AC3 |
| SC4 | T001 | AC4 |
| SC5 | T001 | AC5 |
| SC6 | T001 | AC6 |

## Dependency notes

Single task; no dependencies.
