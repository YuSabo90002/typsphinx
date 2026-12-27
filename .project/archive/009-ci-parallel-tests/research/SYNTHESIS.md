# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Scope — four workers through tox and in `release.yml`, two Windows shards by file, cancelled superseded pull request runs; no time limit as a condition (INTENT.md Scope).
- Parallel runner — `pytest-xdist` with `-n 4 --dist loadfile`; module fixtures that build many projects need whole files per worker (evidence-codebase.md, "The suite is safe with parallel workers on Linux").
- Place of the options — the two pytest commands of `tox.ini`, not `addopts`; `release.yml` calls pytest itself and gets its own (evidence-codebase.md, "The options belong in `tox.ini`"; INTENT.md SC4).
- Shard rule — `zlib.crc32(file name) % N` behind `--shard K/N` in `tests/conftest.py`; `pytest-split` and `pytest-shard` split single tests (evidence-codebase.md, "Shard by a checksum of the file name").
- Matrix — a `shard` axis with excludes and empty labels for Ubuntu, which keeps the required names (evidence-codebase.md, "The matrix can grow without touching the required names"). It ran on GitHub: run 52054027824, 409 s, all test jobs green.
- Fewer Typst threads, more workers and another order of files gain nothing (evidence-codebase.md, "The gain is limited by the processor"; runs 52051097152 and 52052838638).
- No warm-up of the Typst package cache — 240 simultaneous starts with an empty cache on Windows had no failure (run 52054876031).

## For the planner

- **Walking skeleton**: one task; the gates tie the files together.
- **Pitfalls → tasks**: `ci.yml`, `macos.yml` and the gate change together (T001); artifact names must differ per shard (T001); a concurrency group shared by pushes to `main` would cancel waiting runs even without `cancel-in-progress` (T001).
