# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Scope — strip ANSI SGR sequences from captured warning lines in `tests/test_remaining_nodes_render_gate.py` only, keeping every assertion as strict; force Sphinx colour in the CI test job on all platforms; no shared helper, no `-N`/`NO_COLOR`, no product change, no CHANGELOG (INTENT.md Scope in/out; owner rulings 1A–6A).
- Cause — Sphinx 9.1.1 colours warning lines on win32 unless `NO_COLOR`/`NO_COLOUR` or `-N`, elsewhere only with `FORCE_COLOR` or `CI=true|1` (sphinx/_cli/util/colour.py:21-42); the test compares raw lines with `endswith`/`startswith`/equality (test file lines 393-407) (evidence-codebase.md Findings 1, 2).
- Precedent — `tests/test_template_dependency_drift_gate.py:35` `ANSI_SGR_RE = re.compile(r"\x1b\[[0-9;]*m")` strips colour before asserting (M003) (evidence-codebase.md Finding 5).
- CI mechanism — tox 4 passes `FORCE_COLOR` through to test environments but not `CI` (evidence-codebase.md Finding 3); `tox.ini` has no `pass_env`/`set_env`, so setting `FORCE_COLOR: "1"` in the env of `.github/workflows/ci.yml`'s `Run tests with tox` step forces Sphinx colour on every OS without touching `tox.ini` or the toolchain pin (CLAUDE.md toolchain-pin hazard).
- With colour forced on Linux the only failing test in the full suite is the target test (evidence-codebase.md Finding 4).
- Windows proof — dispatch `gh workflow run ci.yml --ref gsd-path/M011` during build after landing; observed outside final review (INTENT.md Constraints; LESSONS 001).
- `.gitignore` — `git check-ignore` matches no `.project/` plan, task or build path (plan measurement).

## For the planner

- **Wave-1 blockers**: none.
- **Walking skeleton**: T001 adds colour stripping to the warning-line helper/assertions of the gate and the `FORCE_COLOR` step env in ci.yml, proven by the gate under `FORCE_COLOR=1`, `CI=true` and `NO_COLOR=1` and the full suite under `FORCE_COLOR=1`.
- **Pitfalls → tasks**: no literal triple-backtick in Verify (LESSONS 004); no index-reading checks in Verify (LESSONS 005); warning-text assertions under `LC_ALL=C`.
