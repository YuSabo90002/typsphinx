# Archive — 011-windows-colour-safe-warning-test

Milestone: windows-colour-safe-warning-test
Shipped: 2026-12-12
Final verdict: all criteria met; project verify passed
Waves: 1  Tasks: 1 done / 1 total  Review cycles used: 1
Carried forward: none

## Success criteria at ship

| Criterion | Verdict | Evidence |
|-----------|---------|----------|
| Colour-safe test: on Linux, `LC_ALL=C uv run pytest tests/test_remaining_nodes_render_gate.py` passes both with colour forced (`FORCE_COLOR=1`, and separately `CI=true`, with `NO_COLOR` unset) and with colour off (`NO_COLOR=1`). The test strips ANSI SGR sequences (`\x1b[…m`) from each captured warning line before asserting, and no Sphinx invocation in that file passes `-N`/`--no-color` or sets `NO_COLOR`. | met | .project/review/wave-1.cycle1.md — SC1 |
| Assertions not weakened: after the change, `test_default_prints_typed_located_warning_once_per_node` still asserts exactly 3 unknown-node warnings, each containing `WARNING: unknown node type: <warn_block>` and ending with `[typsphinx.unknown_node]`, one starting with `<source>:6: WARNING: unknown node type: `, one with `<source>:10: WARNING: unknown node type: `, and the lineless entry equal to exactly `<source>: WARNING: unknown node type: <warn_block>unlocated-text</warn_block> [typsphinx.unknown_node]` (search space: `git diff 61f81ecf -- tests/test_remaining_nodes_render_gate.py`; check: no removed assertion line lacks an equally strict replacement on the stripped line; absent result: only colour stripping is added). | met | .project/review/wave-1.cycle1.md — SC2 |
| Coloured CI on every platform: `.github/workflows/ci.yml`'s test job runs the tox test environments with Sphinx colour forced on (e.g. `FORCE_COLOR` set in that job's environment, which tox passes through), so ubuntu and macOS jobs see the same coloured warning lines as Windows; on Linux the full suite run with that same environment (`FORCE_COLOR=1 LC_ALL=C uv run pytest tests/`) reports 0 failed. | met | .project/review/wave-1.cycle1.md — SC3 |
| No regression: on the final HEAD, `LC_ALL=C uv run pytest tests/` reports 0 failed, `black --check .`, `ruff check .`, `mypy typsphinx/` are clean, and a clean docs PDF build (`rm -rf docs/_build` first, `sphinx-build -b typstpdf -E source _build/pdf` in docs/) succeeds; `git diff 61f81ecf -- typsphinx/` is empty. | met | .project/review/wave-1.cycle1.md — SC4 |

## Contents

- build/evidence.json
- build/verify-ledger.jsonl
- intent/INTENT.md
- plan/PLAN.md
- research/DOCS-AUDIT.md
- research/SYNTHESIS.md
- research/evidence-codebase.md
- review/FINAL.md
- review/final-gap-1.md
- review/wave-1.cycle1.md
- tasks/T001-colour-safe-warning-test.md

## Notes

- none
