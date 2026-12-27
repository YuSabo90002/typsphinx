# Intent — typsphinx

Lane: quick   <!-- one deliverable-sized task in one wave, no open questions -->

Review panel: off

Finding skeptics: off

Surfaces: CHANGELOG.md section 1.0.1 (GitHub release notes and changelog page)

## Summary

Prepare the patch release 1.0.1: version, changelog section and release gates. It
brings the rendering fixes of M001 to M008 to PyPI users. Tagging and publishing follow
after the merge, with a separate approval.

## Problem

- PyPI still has 1.0.0 of 2026-12-12. 27 fixes, many of them for aborted PDF builds or
  silently missing content, are on `main` only.
- The unreleased changelog has about 1,500 words in 27 entries, in the order of
  development and without a lead. It would become the release notes as it is.

## Users

- Users who install typsphinx from PyPI and read the release notes to decide on the update.
- The maintainer, who tags the merge commit and approves the publication.

## Success criteria

1. `pyproject.toml`, `uv.lock` and the status line of `README.md` name 1.0.1. No other
   package version in `uv.lock` changes.
2. `CHANGELOG.md` has `## [1.0.1] - <date>` directly between `[Unreleased]` and
   `[1.0.0]`. `[Unreleased]` keeps only "Planned for Future Releases". The link block has
   the `[1.0.1]` tag link, and `[Unreleased]` compares from v1.0.1. Older sections stay
   unchanged.
3. The section starts with a short lead: no setting changes, builds that aborted now
   work, missing content is printed, and page breaks and footnote numbers can change.
   Its fixes are grouped by topic, so that a reader finds an area without reading all.
   Every fix that is under `[Unreleased]` today is still there.
4. The text is true for 1.0.0 against 1.0.1: the table header entry says that the
   footnote text was missing and its mark renumbered; raw Typst starting with `#` in
   captions, `parsed-literal` and `acks` is named as something that now stops the build,
   with the remedy; "everywhere" is gone from the inline target entry; the diagram guide
   has one line under `### Documentation`. Fixed issues #235 to #238 and the known limit
   #243 are linked.
5. The release notes extracted by `scripts/extract_changelog_section.py 1.0.1` are this
   section, and the changelog page of the documentation shows it in HTML and PDF without
   a new warning.
6. A new gate pins the current version, the changelog position, the date, the link block
   and the extraction. The 1.0.0 gate keeps only what concerns 1.0.0. The whole suite passes.
7. The built wheel and sdist pass `twine check`. The wheel, installed in a new environment
   outside of the checkout, reports 1.0.1 and builds a project to a PDF that 1.0.0
   cannot build.

## Edge coverage

| Edge | Criterion | Category | Disposition | Detail |
|------|-----------|----------|-------------|--------|
| E1 | SC6 | boundary | held-out | The date test passes before the commit, after it and after a merge commit on a later day, and skips in a shallow checkout |
| E2 | SC4 | adjacency | held-out | The remedy for raw Typst with `#` is tried in a caption, a `parsed-literal` block and an `acks` list |
| E3 | SC1 | none | dismissed | Fixed values, compared as a whole |
| E4 | SC2 | none | dismissed | Fixed positions, compared as a whole |
| E5 | SC3 | none | dismissed | Prose; the reviewer compares the old and the new entries one by one |
| E6 | SC5 | none | dismissed | One extraction and one documentation build |
| E7 | SC7 | none | dismissed | One package build |

## Prohibitions

| Prohibition | Criterion | Must not | Disposition | Detail |
|-------------|-----------|----------|-------------|--------|
| N1 | all | none | dismissed | Text and version numbers; publishing is excluded from the build and needs its own approval |

## Scope: in

- Version, lock, README status line, changelog section with links, release gates.
- Rewording only where SC3 and SC4 ask for it, and shorter text for the hard entries
  (tables, inline markup, footnotes, `parsed-literal`, field descriptions).

## Scope: out (vetoes)

- Changes to code under `typsphinx/`, among them fixes for #243 and #252.
- Tagging, publishing, or a GitHub release during the build.
- Older changelog sections, and `release = "1.0.0"` in example projects and fixtures.
- A migration guide; 1.0.1 needs none.

## Constraints

- All changes land in one commit, since the gates compare the files with each other.
- The date in the heading is the date of the commit that lands the task (Japanese time).
- After the merge, with the maintainer's renewed approval: tag `v1.0.1` on the merge
  commit, approve the `pypi` environment, check PyPI and the GitHub release, then update
  the pin and the tag of the translations repository. These steps, the checks of the pull
  request and the merge are not criteria.
- The date test skips in pull request checks. It is run locally after landing and again
  on the merge commit before the tag.

## Current state (brownfield only)

- **What exists**: 1.0.0 on PyPI. Since then only `translator.py` and
  `templates/README.md` changed in the package; settings, `deps.typ`, the template and
  the runtime dependencies are the same, so 1.0.1 fits the versioning policy. A
  prototype passed the full suite (5403 passed, 7 skipped) and its wheel built a PDF.
- **Must not break**: `release.yml`, which needs the matching version and changelog section.
- **Doc-vs-code rulings**: none open; the DOCS-AUDIT queue is empty.
- **Ground truth**: `.project/research/evidence-codebase.md`, `.project/research/DOCS-AUDIT.md`

## Risks

- `release.yml` has not run since it uses four workers. The same options passed in CI.
- If the landing happens after midnight, the heading needs a corrected date.

## Open questions

None.

## Corrections
