# Synthesis

<!-- Quick lane: research and decide skipped (INTENT.md Lane: quick). Settled-only synthesis written by plan. -->

## Settled

- Number — 1.0.1; only `translator.py` and `templates/README.md` differ in the package, no setting or dependency changed (evidence-codebase.md, "1.0.1 is the right number").
- Files — version, lock, README, changelog and gates in one commit (evidence-codebase.md, "What changes for the version"; INTENT.md Constraints).
- Gates — a new gate for the current version; the 1.0.0 gate keeps what concerns 1.0.0 (evidence-codebase.md, "Five assertions belong to the current version").
- Changelog — a lead, topic groups as `####` headings under `### Fixed`, three corrections, five shorter entries, one documentation line (INTENT.md SC3, SC4; evidence-codebase.md, "The notes are long and unordered").
- Raw Typst starting with `#` — described with its remedy, no code change (INTENT.md SC4, Scope: out).
- #243 and #252 stay open (INTENT.md Scope: out).
- Date — the committer date of the landing commit, Japanese time (evidence-codebase.md, "The date must be the day the commit is made").

## For the planner

- **Walking skeleton**: one task; the gates compare the files with each other.
- **Pitfalls → tasks**: the regrouping may lose an entry or change its meaning, so the reviewer compares old and new one by one (T001); the changelog is included in the documentation, so new headings must not produce duplicate-label warnings (T001); the installed metadata needs a sync after the bump (T001).
