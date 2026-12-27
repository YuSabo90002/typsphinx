# Archive — 010-release-1-0-1

Milestone: release-1-0-1
Shipped: 2026-12-27
Final verdict: all criteria met; project verify passed
Waves: 2  Tasks: 2 done / 2 total  Review cycles used: 2
Carried forward: none

## Success criteria at ship

| Criterion | Verdict | Evidence |
|-----------|---------|----------|
| `pyproject.toml`, `uv.lock` and the status line of `README.md` name 1.0.1. No other package version in `uv.lock` changes. | met | pyproject.toml:7, uv.lock:1649, README.md:163 |
| `CHANGELOG.md` has `## [1.0.1] - <date>` directly between `[Unreleased]` and `[1.0.0]`. `[Unreleased]` keeps only "Planned for Future Releases". The link block has the `[1.0.1]` tag link, and `[Unreleased]` compares from v1.0.1. Older sections stay unchanged. | met | CHANGELOG.md:8-15 and its link block |
| The section starts with a short lead: no setting changes, builds that aborted now work, missing content is printed, and page breaks and footnote numbers can change. Its fixes are grouped by topic, so that a reader finds an area without reading all. Every fix that is under `[Unreleased]` today is still there. | met | CHANGELOG.md section 1.0.1; T001 Log mapping table; .project/review/wave-1.cycle1.md (one-by-one comparison) |
| The text is true for 1.0.0 against 1.0.1: the table header entry says that the footnote text was missing and its mark renumbered; raw Typst starting with `#` in captions, `parsed-literal` and `acks` is named as something that now stops the build, with the remedy; "everywhere" is gone from the inline target entry; the diagram guide has one line under `### Documentation`. Fixed issues #235 to #238 and the known limit #243 are linked. | met | .project/build/verify-ledger.jsonl at c9cea2d4; .project/review/wave-1.cycle2.md (448 projects); docs/source/user_guide/diagrams.rst:57 |
| The release notes extracted by `scripts/extract_changelog_section.py 1.0.1` are this section, and the changelog page of the documentation shows it in HTML and PDF without a new warning. | met | .project/review/wave-1.cycle1.md (warnings at the base commit); CHANGELOG.md section 1.0.1 |
| A new gate pins the current version, the changelog position, the date, the link block and the extraction. The 1.0.0 gate keeps only what concerns 1.0.0. The whole suite passes. | met | .project/review/final-gap-1.md; .project/build/verify-ledger.jsonl at c9cea2d4; T001 Log |
| The built wheel and sdist pass `twine check`. The wheel, installed in a new environment outside of the checkout, reports 1.0.1 and builds a project to a PDF that 1.0.0 cannot build. | met | uv build` in a clone outside of the checkout, `twine check --strict` on both files, installation of the wheel in a new Python 3.12 environment, then `python -m sphinx -b typstpdf` on a small project |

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
- review/wave-1.cycle2.md
- tasks/T001-release-1-0-1.md
- tasks/T002-fix-wave-1-cycle-1.md

## Notes

- none
