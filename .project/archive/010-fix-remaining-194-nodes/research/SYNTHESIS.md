# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Scope — dedicated visitors for `hlist`/`hlistcol`, `sidebar`, `centered`, `acks`, `desc_type_parameter_list`/`desc_type_parameter`; `unknown_visit` warning gains `type="typsphinx"`, `subtype="unknown_node"`, `location`; examples/advanced/README.md:270-273 fix-doc (DOCS-AUDIT #1); CHANGELOG `[Unreleased]` `### Fixed` extension; census nodes, release, closing #194, warning rewording and a user-guide page are out (INTENT.md Scope in/out; owner rulings 1A–5A, 13A).
- Rendering — hlist as an N-column grid of bullet lists following Sphinx's `hlistcol` split; sidebar as a full-width stroked `block` with bold title and italic subtitle, never `heading(...)`; centered as `align(center, ...)` with `strong(...)`; acks as one `, `-joined sentence ending in `.` from each item's plain text (Sphinx LaTeX writer `visit_acks`); type parameters as `[`…`]` with `, ` separators in signature monospace via the existing parameter-list mechanism (INTENT.md SC1–SC5; owner rulings 6A–10A, 14A–18A).
- Current behaviour — the five families have no visitor and fall to `unknown_visit` (typsphinx/translator.py:6125-6185), which logs `logger.warning(f"unknown node type: {node}")` at :6149 with no type/subtype/location; the sidebar title is emitted by `visit_title` (translator.py:1127, special-cases only tables, admonitions and topics) as `heading(depth: 1, ...)`; ordinary signature parameters use `visit_desc_parameterlist` (:7632) / `visit_desc_parameter` (:7679) emitting `raw("(")`, `raw(", ")`, `raw(")")` (evidence-codebase.md Findings 1–5).
- Warning-text pins — `tests/test_corpus_gate.py` matches `WARNING: unknown node type: <` unanchored, so a location prefix and a `[typsphinx.unknown_node]` suffix keep it matching; `tests/test_unhandled_nodes_render_gate.py` asserts the warning for its test-only node (plan measurement: `grep -ln "unknown node type" tests/*.py`).
- CHANGELOG pin — `tests/test_release_0_10_0_docs_gate.py` asserts the `[Unreleased]` subsection set (`### Fixed`, `### Documentation`, `### Planned for Future Releases`) and `test_unreleased_fixed_records_issue_194`; extending the existing `### Fixed` keeps the set (plan measurement).
- Advanced README pins — `tests/test_release_0_9_8_docs_gate.py` (ADVANCED_README audit checks) and `tests/test_examples_typstpdf_gate.py` read examples/advanced/README.md (plan measurement: `grep -ln advanced tests/*.py`).
- No regression — output of nodes with visitors stays byte-identical to c7d31fdd; no pre-existing expected-.typ assertion edited; full suite, lint/type and a clean docs PDF build pass; if byte-identity cannot be kept, stop and ask (INTENT.md SC7; owner rulings 12A, 21A).
- `.gitignore` — `git check-ignore` matches no `.project/` plan, task or build path nor `tests/fixtures/remaining_nodes_render_gate/` (plan measurement; LESSONS 001).
- Integration is pull-request; PR body `Refs #194`; PR checks/merge/issue state are not SCs (INTENT.md Constraints; LESSONS 001).

## For the planner

- **Wave-1 blockers**: none.
- **Walking skeleton**: T001 lands the five visitors, the suppressible warning and their subprocess gate with fixtures, proven by `typstpdf` exit 0 plus pypdf text and outline checks; T002 lands the advanced README fix and the CHANGELOG entry with their gate updates.
- **Pitfalls → tasks**: no literal triple-backtick in Verify (LESSONS 004); enumerate every test asserting changed CHANGELOG/README text in T002 `files` (LESSONS 004); no index-reading checks in Verify (LESSONS 005); DOCS-AUDIT row #1 carries T002 as planned (LESSONS 006); warning-text assertions under `LC_ALL=C`.
