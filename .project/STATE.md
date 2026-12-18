---
pipeline: gsd-path/v2
project: typsphinx
milestone: macos-ci-single-lane
phase: shipped
                    # inspect only for brownfield; greenfield starts at define
                    # roadmap only in program flow (CHARTER.md exists)
status: done
branch: gsd-path/M014
                    # the router rebinds before any next-milestone file change
                    # the bound branch is never main; ship integrates it there
archive: .project/archive/014-macos-ci-single-lane
integration_default: pull-request
integration: pull-request
integration_source: default
default_branch: main # origin default branch; initialization records it once, nothing changes it
---

# Project State

One file, always current. The router reads this first; every phase updates
it on completion. If this file and the artifacts disagree, the artifacts win
— fix this file.

## Log

<!-- append one line per transition: date, phase, event -->
- 2026-11-03 — inspect — project initialized
- 2026-11-03 — inspect — integration default set to pull-request
- 2026-11-03 — inspect — router bound initial milestone
- 2026-11-03 — inspect — inspection artifacts passed
- 2026-11-03 — define — definition started
- 2026-11-03 — define — milestone intent approved
- 2026-11-03 — research — research started
- 2026-11-03 — research — research manifest .project/research/RESEARCH.md: dispatched none; skipped domain, stack, pitfalls, similar; 0 questions
- 2026-11-03 — decide — decision synthesis started
- 2026-11-03 — decide — synthesis validated: .project/research/SYNTHESIS.md
- 2026-11-03 — plan — planning started
- 2026-11-03 — plan — plan approved
- 2026-11-03 — build — build started
- 2026-11-03 — build — plan defect repaired: T003 files +.gitignore for the GSD Path ignore-rule check (owner ruling: 1で)
- 2026-11-03 — build — plan defect repaired: T003 Verify names ignore-check paths through a variable (brief lint refuses absent literal paths)
- 2026-11-03 — build — T001 and T002 attempt 1 refused at landing (isolate base predates T003 .gitignore fix); redispatch at current HEAD. T003 Verify note: its multi-path check-ignore -q clause is vacuous (fatal 128); coder verified each path separately, and the landing ignore-rule gate proves the same property
- 2026-11-03 — build — corrected a dropped word in the T001/T002 attempt-1 log lines
- 2026-11-03 — build — wave 1 review cycle 1 passed
- 2026-11-03 — build — wave 2 review cycle 1 passed
- 2026-11-03 — ship — build done; final review pending
- 2026-11-03 — ship — owner ruling C2 recorded in INTENT.md outside define (no ship-to-define route in 1.7.1): SC6 PR-checks clause observed at integration; review_final redispatched for SC6
- 2026-11-03 — ship — final gate passed; shipping approval pending
- 2026-11-03 — shipped — archive preflight passed; shipment recorded
- 2026-11-03 — inspect — next milestone bound gsd-path/M002 at base 79ed090eb30aeb255e5775c699c41c9fc3dd766c; previous archive .project/archive/001-release-0-9-8, ship 6714276651f01f121c9ec858c08423c597d2b111, integration 37d2fdb35cd31d89e7c0a54081685ad3aab9bc80 (PR #187), branch gsd-path/M001
- 2026-11-03 — inspect — inspection artifacts passed
- 2026-11-03 — define — definition started
- 2026-11-03 — define — milestone intent approved
- 2026-11-03 — research — research started
- 2026-11-03 — research — research complete: manifest .project/research/RESEARCH.md; dispatched none; skipped domain, stack, pitfalls, similar; 0 questions
- 2026-11-03 — decide — decision synthesis started
- 2026-11-03 — decide — decision synthesis validated: .project/research/SYNTHESIS.md
- 2026-11-03 — plan — planning started
- 2026-11-03 — plan — owner ruling recorded INTENT correction C2 (SC2 wording: no #import @preview/<five> line) before plan approval; owner chose C2:1
- 2026-11-03 — plan — plan approved
- 2026-11-03 — build — build started
- 2026-11-03 — ship — build done; final review pending
- 2026-11-03 — ship — final gate passed; shipping approval pending
- 2026-11-03 — shipped — archive preflight passed; shipment recorded
- 2026-11-03 — inspect — next milestone bound gsd-path/M003 at base f8e9b152e13d05ff54b2c645cd950537cde0836f; previous archive .project/archive/002-externalize-typst-deps, ship a4863ca221a5adb48bbae76faedc5d7483259255, integration f8e9b152e13d05ff54b2c645cd950537cde0836f (PR #188), branch gsd-path/M002
- 2026-11-03 — inspect — inspection artifacts passed
- 2026-11-03 — define — definition started
- 2026-11-03 — define — milestone intent approved
- 2026-11-03 — plan — planning started
- 2026-11-03 — plan — plan approved
- 2026-11-03 — build — build started
- 2026-11-03 — build — Constraint observation: ci.yml run 41592991566 on temp branch ci-probe/m003-windows at 9a1dc595 succeeded, including Test Python 3.12/3.13 on windows-latest; temp branch deleted
- 2026-11-03 — ship — build done; final review pending
- 2026-11-03 — ship — final gate passed; shipping approval pending
- 2026-11-03 — shipped — archive preflight passed; shipment recorded
- 2026-11-03 — inspect — next milestone bound: gsd-path/M004 at base 46a72b5f80b9510f67f43031288fcba52478f701; previous M003 ship 5942dafe7822e8a16e29c20cf935673b25db811a archive .project/archive/003-windows-test-portability integrated via PR #189 landing 46a72b5f80b9510f67f43031288fcba52478f701
- 2026-11-03 — inspect — inspection artifacts passed
- 2026-11-03 — define — definition started
- 2026-11-03 — define — milestone intent approved
- 2026-11-03 — research — research started
- 2026-11-03 — research — research complete: manifest .project/research/RESEARCH.md; dispatched stack, pitfalls; skipped domain, similar; 4 questions (orchestrator normalized header/answer question text and two Confidence fields to the gate format, content unchanged)
- 2026-11-03 — decide — decision synthesis started
- 2026-11-03 — decide — synthesis validated: .project/research/SYNTHESIS.md (8 decisions; user rulings Q1 a, Q2 a recorded; INTENT C4 appended)
- 2026-11-03 — plan — planning started
- 2026-11-03 — plan — plan approved
- 2026-11-03 — build — build started
- 2026-11-03 — build — plan defect repaired in T001: files += tests/test_deps_output_gate.py, tests/test_integration_basic.py (NEEDS-ORCHESTRATOR answer a); Verify grep pattern rewritten to avoid closing its code fence; T001 returned to pending for serial redispatch
- 2026-11-03 — ship — build done; final review pending
- 2026-11-03 — ship — final gate passed; shipping approval pending
- 2026-11-03 — ship — shipping approved by user: "2" (archive and ship now; CI checked on the PR)
- 2026-11-03 — shipped — archive preflight passed; shipment recorded
- 2026-11-03 — define — next milestone bound: gsd-path/M005 at base 660e3436274607e52981b849ef77701edfe9cad9; previous M004 ship f34a9f9d7efd7265d1698dc73d13eaf34e74baf2 archive .project/archive/004-codly-2-upgrade integrated via PR #190 landing 660e3436274607e52981b849ef77701edfe9cad9; inspect at 660e3436 completed (evidence-codebase.md, DOCS-AUDIT.md kept); milestone test-suite-dedup was defined and researched, then discarded on owner ruling "3" then "1" (Q4 a/b inventory saved ~5 s of 214 s); its uncommitted intent and research were removed and state reset to define/active from the committed shipped state because research/done has no legal edge back to define
- 2026-11-03 — define — milestone intent approved
- 2026-11-03 — plan — planning started
- 2026-11-03 — plan — plan approved
- 2026-11-03 — build — build started
- 2026-11-03 — build — plan defect repaired in T001: Verify clause git ls-files 'docs/S0*' removed (index check cannot pass on an unstaged isolate); T001 isolate retired for a retry at a new base
- 2026-11-03 — ship — build done; final review pending
- 2026-11-03 — ship — final gate passed; shipping approval pending
- 2026-11-03 — ship — shipping approved by user: "1" (archive and ship)
- 2026-11-03 — shipped — archive preflight passed; shipment recorded
- 2026-11-03 — inspect — next milestone bound: gsd-path/M006 at base 81af8d6b2bd538e99747f65e78c366946d7b81d1; previous M005 ship 4b9a418e71775c94f2b23246203a15969bfb73fe archive .project/archive/005-housekeeping-py314 integrated via PR #191 landing 81af8d6b2bd538e99747f65e78c366946d7b81d1
- 2026-11-03 — inspect — inspection artifacts passed
- 2026-11-03 — define — definition started
- 2026-11-03 — define — milestone intent approved
- 2026-11-03 — plan — planning started
- 2026-11-03 — plan — plan approved
- 2026-11-03 — build — build started
- 2026-11-03 — ship — build done; final review pending
- 2026-11-03 — ship — final gate passed; shipping approval pending
- 2026-11-03 — ship — shipping approved by user: "1" (ship now; v0.10.0 tag deferred until a follow-up milestone adds the Python 3.14 release-note line)
- 2026-11-03 — shipped — archive preflight passed; shipment recorded
- 2026-11-03 — inspect — next milestone bound: gsd-path/M007 at base 6defa41d1bf9815083d5567c0dd9a4c7f7df4ca1; previous M006 ship 7659a097bd513952a6592d62cf57b1d4095be25d archive .project/archive/006-release-0-10-0 integrated via PR #192 landing 6defa41d1bf9815083d5567c0dd9a4c7f7df4ca1; v0.10.0 tag deferred until the follow-up release-note fix lands
- 2026-11-03 — inspect — inspection artifacts passed
- 2026-11-03 — define — definition started
- 2026-11-03 — define — milestone intent approved
- 2026-11-03 — plan — planning started
- 2026-11-03 — plan — plan approved
- 2026-11-03 — build — build started
- 2026-11-03 — ship — build done; final review pending
- 2026-11-03 — ship — final gate passed; shipping approval pending
- 2026-11-03 — ship — shipping approved by user: "1" (archive and ship)
- 2026-11-03 — shipped — archive preflight passed; shipment recorded
- 2026-11-03 — inspect — next milestone bound: gsd-path/M008 at base c1606cd9ebb4f4e33a6c9301ca6e7abb39a88601; previous M007 ship fcb0139867e7f5c97e0decbb74a165cea62a0059 archive .project/archive/007-release-notes-py314 integrated via PR #193 landing c1606cd9ebb4f4e33a6c9301ca6e7abb39a88601
- 2026-11-04 — inspect — inspection artifacts passed
- 2026-11-04 — define — definition started
- 2026-11-04 — define — milestone intent approved
- 2026-11-04 — plan — planning started
- 2026-11-04 — plan — plan approved
- 2026-11-04 — build — build started
- 2026-11-05 — ship — build done; final review pending
- 2026-11-05 — ship — final gate passed; shipping approval pending
- 2026-11-05 — ship — shipping approved by user: "1" (archive and ship)
- 2026-11-05 — shipped — archive preflight passed; shipment recorded
- 2026-11-05 — inspect — next milestone bound: gsd-path/M009 at base a31fd6ca45bfb1a1873f3f191ca8fb565416e2e9; previous M008 ship 979cca2e3ea0b62b9ac9188ab820f46668edc72c archive .project/archive/008-readme-simplify integrated via PR #195 landing a31fd6ca45bfb1a1873f3f191ca8fb565416e2e9
- 2026-11-07 — inspect — inspection artifacts passed
- 2026-11-07 — define — definition started
- 2026-11-23 — define — milestone intent approved
- 2026-11-23 — plan — planning started
- 2026-11-23 — plan — plan approved
- 2026-11-23 — build — build started
- 2026-11-23 — ship — build done; final review pending
- 2026-11-23 — ship — final gate passed; shipping approval pending
- 2026-11-23 — ship — shipping approved by user: "承認する" (given while project Verify ran; applied after every final gate passed)
- 2026-11-23 — shipped — archive preflight passed; shipment recorded
- 2026-11-23 — inspect — next milestone bound: gsd-path/M010 at base c7d31fdd05ea047472d220a7681781f7470ab7e1; previous M009 ship 9c4c513b5e58f443ccfe011fcf78d91c517eebcd archive .project/archive/009-fix-unhandled-nodes integrated via PR #211 landing c7d31fdd05ea047472d220a7681781f7470ab7e1
- 2026-12-10 — inspect — inspection artifacts passed
- 2026-12-10 — define — definition started
- 2026-12-12 — define — milestone intent approved
- 2026-12-12 — plan — planning started
- 2026-12-12 — plan — plan approved
- 2026-12-12 — build — build started
- 2026-12-12 — ship — build done; final review pending
- 2026-12-12 — ship — final gate passed; shipping approval pending
- 2026-12-12 — shipped — archive preflight passed; shipment recorded
- 2026-12-12 — inspect — next milestone bound: gsd-path/M011 at base 61f81ecf572fea069b2c73fa35490aa0f07481a0; previous M010 ship 6a9c5431d8bce7fed9667f5ae1af55417a3a1968 archive .project/archive/010-fix-remaining-194-nodes integrated via PR #218 landing 61f81ecf572fea069b2c73fa35490aa0f07481a0 on branch gsd-path/M010
- 2026-12-12 — inspect — inspection artifacts passed
- 2026-12-12 — define — definition started
- 2026-12-12 — define — milestone intent approved
- 2026-12-12 — plan — planning started
- 2026-12-12 — plan — plan approved
- 2026-12-12 — build — build started
- 2026-12-12 — ship — build done; final review pending
- 2026-12-12 — ship — final gate passed; shipping approval pending; branch CI run 48967765684 green on all 15 jobs incl. windows-latest
- 2026-12-12 — shipped — archive preflight passed; shipment recorded
- 2026-12-12 — inspect — next milestone bound: gsd-path/M012 at base db1109fe9e70d4354c57b46e277ec7ecd95d695e; previous M011 ship 81e464133db17db66d0263fa97a767796bdc6e95 archive .project/archive/011-windows-colour-safe-warning-test integrated via PR #219 landing db1109fe9e70d4354c57b46e277ec7ecd95d695e on branch gsd-path/M011
- 2026-12-12 — inspect — inspection artifacts passed
- 2026-12-12 — define — definition started
- 2026-12-12 — define — milestone intent approved
- 2026-12-12 — plan — planning started
- 2026-12-12 — plan — plan approved
- 2026-12-12 — build — build started
- 2026-12-12 — ship — build done; final review pending
- 2026-12-12 — ship — final gate passed; shipping approval pending; CI probe run 48975357180 on ci/M012-probe green on all 15 jobs incl. windows-latest; probe branch deleted
- 2026-12-12 — shipped — archive preflight passed; shipment recorded
- 2026-12-12 — inspect — next milestone bound: gsd-path/M013 at base b931093225d074b5a0a1d687435120f1561b3f73; previous M012 ship 2e496f4e4d944ae1396f57195da3fc93db651a6c archive .project/archive/012-config-naming-cleanup integrated via PR #220 landing b931093225d074b5a0a1d687435120f1561b3f73 on branch gsd-path/M012
- 2026-12-12 — inspect — inspection artifacts passed
- 2026-12-12 — define — definition started
- 2026-12-12 — define — milestone intent approved
- 2026-12-12 — plan — planning started
- 2026-12-12 — plan — plan approved
- 2026-12-12 — build — build started
- 2026-12-12 — ship — build done; final review pending
- 2026-12-12 — ship — final gate passed; shipping approval pending; CI probe run 48980578023 on ci/M013-probe green on all 15 jobs incl. windows-latest; probe branch deleted
- 2026-12-12 — shipped — archive preflight passed; shipment recorded
- 2026-12-12 — inspect — next milestone bound: gsd-path/M014 at base d3d7b3088db5b8ca8fe99b1869459c3cf5324eb9; previous M013 ship 9a02351338d711b9cb74af107d04520de9080d30 archive .project/archive/013-release-1-0-0 integrated via PR #221 landing d3d7b3088db5b8ca8fe99b1869459c3cf5324eb9 on branch gsd-path/M013
- 2026-12-19 — inspect — inspection artifacts passed
- 2026-12-19 — define — definition started
- 2026-12-19 — define — milestone intent approved
- 2026-12-19 — plan — planning started
- 2026-12-19 — plan — plan approved
- 2026-12-19 — build — build started
- 2026-12-19 — ship — build done; final review pending
- 2026-12-19 — ship — final gate passed; shipping approval pending
- 2026-12-19 — shipped — archive preflight passed; shipment recorded
