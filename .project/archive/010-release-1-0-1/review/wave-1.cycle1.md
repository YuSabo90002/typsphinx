# Review — wave 1, cycle 1

Reviewed HEAD: ab2ce2df52cf7aeecc17e93ce125fd6e991a1efe
Review scope: final

Wave verdict: blocked
Cycle: 1
Depth: full
Tasks reviewed: 1

## T001 — Prepare the 1.0.1 version, changelog section and release gates: fail

- ✅ T001/AC1 — version in three files, `uv.lock` one line; the gate fails when any one is set back.
- ✅ T001/AC2 — position, link block and planned items are tested; nothing else changed from `## [1.0.0]` down.
- ✅ T001/AC3 — lead and six groups are there; the Log table maps all 27 entries and agrees with my own comparison of `0422d928^` and `0422d928`.
- ❌ SC4: each corrected statement is true in builds with 1.0.0 and this checkout, recorded in the Log; the links and the documentation line are there. — found: the lead at `CHANGELOG.md` 28-30 says "One change can stop a build that worked" and names only raw Typst. More changes do this. Built with `-b typstpdf`, 1.0.0 from PyPI against the 1.0.1 wheel: (a) a valid BMP, TIFF or ICO image used through a substitution in a paragraph or table cell gave a PDF without the image and now aborts with `unknown image format` (6 of 6 builds); (b) a formula with a LaTeX command that mitex does not know (`\mathbbm{1}`, `\qty{1}{m}`) in a code caption or a `parsed-literal` block was printed as source and now aborts with `unknown command` (4 of 4 builds; an unknown command in an `acks` list aborts too). A user of 1.0.0 who relies on this sentence gets an unexpected failed build, and neither the lead nor the entries for images and `parsed-literal` name these cases.
  fix: in the lead of `CHANGELOG.md` remove the claim that there is only one such change. Say, for example, that content which was ignored or printed as source is now processed, so a mistake in it can stop a build that worked, and name three cases: raw Typst (text and pointer as now), formulas with LaTeX commands that mitex does not know in the same places, and images in running text in a format that Typst cannot read, such as BMP or TIFF. Adapt the fragment `can stop a build that worked: raw Typst` in `test_1_0_1_lead_says_what_can_change` of `tests/test_release_1_0_1_docs_gate.py`. Keep the heading date rule in mind: the date test follows the first commit with this heading, so the date stays 2026-12-27 when the heading is unchanged.
- ✅ T001/AC5 — extraction equals the section; clean HTML and PDF builds have no new warning against af7b9cca.
- ✅ T001/AC6 — both gates pass in the recorded Verify; the removed 1.0.0 assertions concern only the current version, `[Unreleased]` and its compare link, and moved to the new gate.
- ✅ T001/AC7 — repeated outside of the checkout: build, `twine check --strict`, version 1.0.1, and a PDF from a project on which 1.0.0 aborts.
- ✅ T001/AC8 — the four cases are in the Log and were repeated in scratch clones with the same result.
- ✅ T001/AC9 — the gate builds both spellings in the three places and checks the PDF text; confirmed with own builds.
- ✅ T001/AC10 — black, ruff and mypy passed in the recorded Verify (exit 0, `.project/build/verify-ledger.jsonl`) and in the GitHub run.

Warnings (non-blocking):
- `test_unreleased_holds_only_planned_items` fails with the first entry added after the release; its comment says so.
- The entry gate counts entries by topic, so it does not notice when the text of an entry is replaced.

Contract violations (blocking):
- none; the landing commit 0422d928 has the recorded base af7b9cca as its parent and changes only the declared files and the task file.

## Intent coverage

### SC1 — `pyproject.toml`, `uv.lock` and the status line of `README.md` name 1.0.1. No other package version in `uv.lock` changes.: pass
- ✅ `pyproject.toml` 7, `uv.lock` 1649 and `README.md` 163 name 1.0.1; `git diff --numstat` for `uv.lock` is 1 added and 1 removed line, the typsphinx version. Setting any one of the three back to 1.0.0 in a scratch clone makes `test_version_is_1_0_1` fail.

### SC2 — `CHANGELOG.md` has `## [1.0.1] - <date>` directly between `[Unreleased]` and `[1.0.0]`. `[Unreleased]` keeps only "Planned for Future Releases". The link block has the `[1.0.1]` tag link, and `[Unreleased]` compares from v1.0.1. Older sections stay unchanged.: pass
- ✅ The new section stands between `[Unreleased]` and `[1.0.0]`; `[Unreleased]` holds only the planned items; a diff of everything from `## [1.0.0]` down shows only the new `[1.0.1]` tag link and the `[Unreleased]` compare link. Mutations of the compare link, the tag link and `[Unreleased]` each fail a gate.

### SC3 — The section starts with a short lead: no setting changes, builds that aborted now work, missing content is printed, and page breaks and footnote numbers can change. Its fixes are grouped by topic, so that a reader finds an area without reading all. Every fix that is under `[Unreleased]` today is still there.: pass
- ✅ The lead names all four points and the fixes stand under six topic headings. My own comparison of the 27 old entries with the new section: 16 are identical, 1 to 4, 9, 10, 14, 16 to 18, 20 to 22, 24, 26 and 27; 11 and 13 only gain the #237 link; 5, 6, 7, 8, 12, 15, 19, 23 and 25 are reworded and still name their fix. No entry is lost. The new exclusive sentence in the lead is judged under SC4.
- **Surface**: CHANGELOG.md section 1.0.1 (GitHub release notes and changelog page)
- **Check**: `uv run python scripts/extract_changelog_section.py 1.0.1`, read from the top as a user of 1.0.0, then a search for the topic tables
- **Observed**: success state: the lead says that no setting changes, what now builds and what can look different; the table fixes stand under the one heading "Tables", and the lead points to "Code and literals" for raw Typst. Empty state: version 1.0.2 exits 1 with an error naming it.

### SC4 — The text is true for 1.0.0 against 1.0.1: the table header entry says that the footnote text was missing and its mark renumbered; raw Typst starting with `#` in captions, `parsed-literal` and `acks` is named as something that now stops the build, with the remedy; "everywhere" is gone from the inline target entry; the diagram guide has one line under `### Documentation`. Fixed issues #235 to #238 and the known limit #243 are linked.: fail
- ❌ The text is true for 1.0.0 against 1.0.1: the table header entry says that the footnote text was missing and its mark renumbered; raw Typst starting with `#` in captions, `parsed-literal` and `acks` is named as something that now stops the build, with the remedy; "everywhere" is gone from the inline target entry; the diagram guide has one line under `### Documentation`. Fixed issues #235 to #238 and the known limit #243 are linked. — found: the lead at `CHANGELOG.md` 28-30 says "One change can stop a build that worked" and names only raw Typst. More changes do this. Built with `-b typstpdf`, 1.0.0 from PyPI against the 1.0.1 wheel: (a) a valid BMP, TIFF or ICO image used through a substitution in a paragraph or table cell gave a PDF without the image and now aborts with `unknown image format` (6 of 6 builds); (b) a formula with a LaTeX command that mitex does not know (`\mathbbm{1}`, `\qty{1}{m}`) in a code caption or a `parsed-literal` block was printed as source and now aborts with `unknown command` (4 of 4 builds; an unknown command in an `acks` list aborts too). A user of 1.0.0 who relies on this sentence gets an unexpected failed build, and neither the lead nor the entries for images and `parsed-literal` name these cases.
  fix: in the lead of `CHANGELOG.md` remove the claim that there is only one such change. Say, for example, that content which was ignored or printed as source is now processed, so a mistake in it can stop a build that worked, and name three cases: raw Typst (text and pointer as now), formulas with LaTeX commands that mitex does not know in the same places, and images in running text in a format that Typst cannot read, such as BMP or TIFF. Adapt the fragment `can stop a build that worked: raw Typst` in `test_1_0_1_lead_says_what_can_change` of `tests/test_release_1_0_1_docs_gate.py`. Keep the heading date rule in mind: the date test follows the first commit with this heading, so the date stays 2026-12-27 when the heading is unchanged.
- The other parts of the criterion hold. E2: `tests/test_release_1_0_1_docs_gate.py::test_recommended_spellings_of_raw_typst_build` passed in the recorded Verify, and my own builds agree: `text(red)[Note]` and `[#text(red)[Note]]` print Note in a code caption, a `parsed-literal` block and an `acks` list, `[*Note*]` too, while `#text(red)[Note]` and `*Note*` abort there. In figure and table captions and paragraphs the form with `#` aborts in both versions, so not naming them is right. The table header entry is right: in 1.0.0 the marks were 1 to 4 on the pages without a text, now each page shows 1 and the text is there once. "everywhere" is gone, the diagram guide line is there, and #235 to #238 and #243 concern the entries that link them. About 190 small documents built with both versions confirmed the reworded entries 5, 6, 7, 8, 12, 15, 19, 23 and 25.

### SC5 — The release notes extracted by `scripts/extract_changelog_section.py 1.0.1` are this section, and the changelog page of the documentation shows it in HTML and PDF without a new warning.: pass
- ✅ The extracted notes are the section (exit 0), and an unknown version stops the script with an error naming it. Clean HTML and PDF builds of the documentation gave the same warnings at the base commit and at the reviewed HEAD: HTML only the missing `dot` command, PDF none.
- **Surface**: CHANGELOG.md section 1.0.1 (GitHub release notes and changelog page)
- **Check**: `uv run sphinx-build -E -b html docs/source` and `-b typstpdf` into clean folders; headings, code and links of the section read in the HTML, and PDF pages 123 and 125 viewed as images
- **Observed**: HTML and PDF show the lead, six topics, all entries and the documentation line; inline code with backticks and `#` is correct, no Markdown is left over, and all 12 links (the tag and 11 issue links) have the right address in both. Error state: no warning about the changelog page.

### SC6 — A new gate pins the current version, the changelog position, the date, the link block and the extraction. The 1.0.0 gate keeps only what concerns 1.0.0. The whole suite passes.: pass
- ✅ The new gate and the reduced 1.0.0 gate pass in the recorded Verify (59 tests). Ten mutations in scratch clones each failed exactly one gate: version in one of three files, date, compare link, tag link, lost entry, added subsection, added `[Unreleased]` entry, changed 1.0.0 date. The 1.0.0 gate lost only assertions about the current version. E1: `tests/test_release_1_0_1_docs_gate.py` date test passed before the commit, after landing, on the real history of this sidecar (0422d928, 2026-12-27 14:24 +0900) and after a merge commit dated 2027-01-03, and skipped in a `--depth 1` clone. Whole suite: GitHub run 52062466276 at the reviewed HEAD, conclusion success on Ubuntu and Windows with Python 3.12 to 3.14; the project Verify runs later in the runtime.

### SC7 — The built wheel and sdist pass `twine check`. The wheel, installed in a new environment outside of the checkout, reports 1.0.1 and builds a project to a PDF that 1.0.0 cannot build.: pass
- ✅ `uv build` in a clone outside of the checkout and `twine check --strict` passed for wheel and sdist. The wheel in a new Python 3.12 environment reports 1.0.1 and imports from its own site-packages. A project with a two-term glossary entry, superscript in a term and a list in a single `:param:` gives a PDF with all its text; 1.0.0 from PyPI aborts with `expected comma`.

## Summary for orchestrator

- blocked findings: SC4 with T001/AC4, one cause: the lead claims that only one change can stop a build that worked. Files: `CHANGELOG.md`, `tests/test_release_1_0_1_docs_gate.py`.
- repeat offenders: none
- warnings worth a human eye: none beyond the two above. GitHub run 52062466276 at the reviewed HEAD: success.
