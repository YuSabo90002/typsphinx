# Intent — typsphinx

Lane: quick   <!-- one deliverable-sized task in one wave, no open questions -->

Review panel: off

Finding skeptics: off

Surfaces: typstpdf PDF output, Windows test jobs of ci.yml

## Summary

Update three of the five default Typst packages, let Renovate propose later updates of
these five as pull requests, and stop the Windows CI from failing when several tests
download the same Typst package at once.

## Problem

- mitex 0.2.8, diagraph 0.3.8 and gentle-clues 1.3.3 are out. Nobody was told:
  Dependabot does not know Typst, and the weekly drift check only looks at Python.
- A pull request that changes only the versions fails today, because six test files
  repeat them.
- On Windows, Typst can fail when several builds download the same package at once. This
  stopped the 1.0.1 release for a while (run 52065959281, first attempt). M009 had judged
  the risk as absent.

## Users

- Users who write formulas and diagrams.
- The maintainer, who wants updates as pull requests that only need a look, and a CI that
  fails only for real reasons.

## Success criteria

1. A default build uses mitex 0.2.8, diagraph 0.3.8 and gentle-clues 1.3.3 with the
   unchanged codly packages. In the PDF `\lVert` and `\rVert` are one double bar that
   grows with the formula, and `gather*` works. The documents of the test suite, the
   documentation and the four examples look as before.
2. The documentation names the new versions and quotes the new error text for broken DOT.
   The changelog says what users notice, among it that `:layout: fdp` can place nodes
   differently and that a template pinning an old default version gets the drift warning.
3. A change of the five versions in only `typst_deps.py` and the version table of the
   user guide passes the whole suite. The gates still fail for a missing or reordered
   package, a malformed version, a table that differs from the module, and a pin elsewhere.
4. Renovate, run locally on a copy with the old versions, finds exactly the five packages
   in both places, proposes exactly the three updates, each as its own pull request, and
   proposes nothing for Python and GitHub Actions. `dependabot.yml` is unchanged.
5. A test without network access fails when the Renovate patterns no longer find the five
   packages or when another part of Renovate is switched on.
6. The test run fetches every Typst package that several tests use before the first test,
   one after another and with retries. On Windows with an empty cache, a full run stores
   no further package after that. No package list is kept by hand.
7. Without a network, tests that need no package still run, after one warning.
   `pytest <test id>` with a filled cache takes at most one second longer.
8. A new changelog entry under `[Unreleased]` fails no test.
9. `CLAUDE.md` describes the update path, the split between Renovate and Dependabot, and
   the fetch.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC1 | boundary | held-out | `\left\lVert`, `\bigl\lVert`, a norm with a fraction, and `\|` which must not change |
| E2 | SC3 | boundary | held-out | A version with two digits per part, and one package updated alone |
| E3 | SC6 | concurrency | held-out | Four workers with an empty cache; a serial run; a test file that starts several builds itself |
| E4 | SC6 | boundary | held-out | A download that fails once and works on the next try; a package that does not compile with this Typst |
| E5 | SC7 | empty | held-out | No network with an empty and with a filled cache; `--collect-only` |
| E6 | SC2 | none | dismissed | Prose and one quoted message |
| E7 | SC4 | none | dismissed | One dry run, compared as a whole |
| E8 | SC5 | none | dismissed | Covered by the failing cases named in the criterion |
| E9 | SC8 | none | dismissed | One example entry |
| E10 | SC9 | none | dismissed | Prose |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | all | none | dismissed | Package versions, test set-up and a bot configuration; nobody's data or safety is involved |

## Scope: in

- The three updates with documentation, changelog and tests.
- `.github/renovate.json` for the five default packages, one pull request per package.
- The fetch before the tests, for all workflows that run the suite.
- Relaxing the 1.0.1 gate that forbids changelog entries.

## Scope: out (vetoes)

- Moving Python or GitHub Actions from Dependabot to Renovate.
- Automatic merging of Renovate pull requests.
- Updates of `charged-ieee` through Renovate; 0.1.4 is the latest and is named in more
  than 20 files.
- A retry for users' own builds in `typsphinx/`; the defect is in Typst.
- A release.

## Constraints

- Old versions that fixtures pin on purpose, and history, stay.
- Renovate needs no `config:recommended`; the configuration is plain JSON.
- The maintainer installs the Renovate app after the merge, for this repository only
  ("Only select repositories"). Whether the hosted app works, the checks of the pull
  request, the merge and the tag are watched later; they are not criteria.
- Renovate pull requests carry no changelog entry; it is added at the latest when a
  release is prepared.
- The Windows runs for criterion 6 are started by hand on a `ci/` branch.

## Current state (brownfield only)

- **What exists**: the five versions in `typsphinx/typst_deps.py`, a table in the user
  guide, repeated versions in six test files, no Renovate configuration. A prototype
  passed the full suite on Linux with an empty cache (5419 passed, 7 skipped), and
  Renovate's local dry run gave exactly the expected updates.
- **Must not break**: the `deps.typ` contract, the drift warning, Dependabot.
- **Doc-vs-code rulings**: none open; the DOCS-AUDIT queue is empty.
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- `fdp` diagrams move; of ten pairs looked at one is slightly worse, one better.
- The exact cause of the unpack error on Windows is not known; the retries are meant for it.

## Open questions

None.

## Corrections
