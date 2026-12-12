# Final Review — reused full wave

Reviewed HEAD: 4cf75bdaae481e07cb76f82e8f3aebf52ef5c0ee
Overall verdict: pass
Source review: .project/review/wave-1.cycle1.md
Source commit: f0d416637a3fd96117fa35cf6669bf0b127acd1b

## Success criteria

### SC1 — Colour-safe test: on Linux, `LC_ALL=C uv run pytest tests/test_remaining_nodes_render_gate.py` passes both with colour forced (`FORCE_COLOR=1`, and separately `CI=true`, with `NO_COLOR` unset) and with colour off (`NO_COLOR=1`). The test strips ANSI SGR sequences (`\x1b[…m`) from each captured warning line before asserting, and no Sphinx invocation in that file passes `-N`/`--no-color` or sets `NO_COLOR`.

- **Verdict**: met
- **Check**: none
- **Observed**: E1: recorded Verify ran the file with `env -u NO_COLOR FORCE_COLOR=1`, `env -u NO_COLOR -u FORCE_COLOR CI=true` and `NO_COLOR=1`, each `25 passed` (ledger stdout); strip at tests/test_remaining_nodes_render_gate.py:49 and :94-100; negative grep for `"-N"`, `--no-color`, `NO_COLOR` passed in the exit-0 chain. N2 dismissed.
- **Reference**: .project/review/wave-1.cycle1.md — SC1
- **Finding**: none
- **Fix direction**: none

### SC2 — Assertions not weakened: after the change, `test_default_prints_typed_located_warning_once_per_node` still asserts exactly 3 unknown-node warnings, each containing `WARNING: unknown node type: <warn_block>` and ending with `[typsphinx.unknown_node]`, one starting with `<source>:6: WARNING: unknown node type: `, one with `<source>:10: WARNING: unknown node type: `, and the lineless entry equal to exactly `<source>: WARNING: unknown node type: <warn_block>unlocated-text</warn_block> [typsphinx.unknown_node]` (search space: `git diff 61f81ecf -- tests/test_remaining_nodes_render_gate.py`; check: no removed assertion line lacks an equally strict replacement on the stripped line; absent result: only colour stripping is added).

- **Verdict**: met
- **Check**: none
- **Observed**: E2, N1: `git diff 61f81ecf -- tests/test_remaining_nodes_render_gate.py` (re-run in sidecar) removes only the single-line comprehension in `unknown_warnings()` and replaces it with the same filter over ANSI-stripped lines; no assert line is touched. The full regex `\x1b\[[0-9;]*m` removes both leading `\x1b[91m` and trailing `\x1b[39;49;00m`; lines 398-415 keep count 3, substring, suffix, `:6:`/`:10:` prefixes and lineless exact equality. Absent result holds: only colour stripping added.
- **Reference**: .project/review/wave-1.cycle1.md — SC2
- **Finding**: none
- **Fix direction**: none

### SC3 — Coloured CI on every platform: `.github/workflows/ci.yml`'s test job runs the tox test environments with Sphinx colour forced on (e.g. `FORCE_COLOR` set in that job's environment, which tox passes through), so ubuntu and macOS jobs see the same coloured warning lines as Windows; on Linux the full suite run with that same environment (`FORCE_COLOR=1 LC_ALL=C uv run pytest tests/`) reports 0 failed.

- **Verdict**: met
- **Check**: none
- **Observed**: ci.yml `test` job step `Run tests with tox` (`uv run tox -e ${{ matrix.tox-env }}`) has `env: FORCE_COLOR: "1"`, applying to every matrix OS; recorded Verify `env -u NO_COLOR FORCE_COLOR=1 LC_ALL=C uv run pytest tests/` gave `1955 passed, 1 skipped`, 0 failed. E3, N3 dismissed. Branch CI dispatch (gh run 48967765684) is a Constraint, not judged here.
- **Reference**: .project/review/wave-1.cycle1.md — SC3
- **Finding**: none
- **Fix direction**: none

### SC4 — No regression: on the final HEAD, `LC_ALL=C uv run pytest tests/` reports 0 failed, `black --check .`, `ruff check .`, `mypy typsphinx/` are clean, and a clean docs PDF build (`rm -rf docs/_build` first, `sphinx-build -b typstpdf -E source _build/pdf` in docs/) succeeds; `git diff 61f81ecf -- typsphinx/` is empty.

- **Verdict**: met
- **Check**: none
- **Observed**: E4: reviewer re-ran in this sidecar at f0d41663 (product identical to 6886ad68; f0d41663 changes only `.project/build/verify-ledger.jsonl`) `env -u FORCE_COLOR -u CI -u NO_COLOR LC_ALL=C uv run pytest tests/ -q -p no:cacheprovider` → `1955 passed, 1 skipped, 27 warnings`, 0 failed (the recorded Verify only ran the full suite coloured). `git diff 61f81ecf HEAD -- typsphinx/` → 0 bytes. black/ruff/mypy clean and clean docs typstpdf build succeeded per recorded Verify (ledger stdout). N4 dismissed.
- **Reference**: .project/review/wave-1.cycle1.md — SC4
- **Finding**: none
- **Fix direction**: none
