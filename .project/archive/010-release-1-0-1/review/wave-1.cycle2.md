# Review — wave 1, cycle 2

Reviewed HEAD: e45d714cf8b0c78f531e98b05e9b0f143a9511ea
Review scope: final

Wave verdict: pass
Cycle: 2
Depth: full
Tasks reviewed: 1

## T001 — Prepare the 1.0.1 version, changelog section and release gates: pass

Judged with the repair receipt for T002 (base 9d27b5f3, landing 2409fb6d); the landing 0422d928 has the recorded base af7b9cca as its parent.

- ✅ T001/AC1 — one changed line each in `pyproject.toml`, `uv.lock` and `README.md`; version test passed in the recorded Verify.
- ✅ T001/AC2 — nothing changed from `## [1.0.0]` down except the link block; position and planned items are tested.
- ✅ T001/AC3 — lead and six groups are there; the Log table maps all 27 entries, checked in cycle 1, and the repair removes none.
- ✅ T001/AC4 — repaired: every changed sentence is true in my builds with 1.0.0 and 1.0.1 (details under SC4), and the T002 Log records the builds.
- ✅ T001/AC5 — extraction equals the section; clean HTML and PDF builds have no new warning.
- ✅ T001/AC6 — both gates pass in the recorded Verify; the 1.0.0 gate is unchanged since cycle 1.
- ✅ T001/AC7 — repeated at the reviewed HEAD: build, `twine check --strict`, version 1.0.1, and a PDF from a project on which 1.0.0 aborts.
- ✅ T001/AC8 — the four cases are in the Log; merge commit, real history and shallow clone repeated with the same result.
- ✅ T001/AC9 — the gate builds the described spellings in the three places; confirmed with own builds.
- ✅ T001/AC10 — black, ruff and mypy passed in the recorded Verify and in the GitHub run.

Warnings (non-blocking):
- `test_unreleased_holds_only_planned_items` fails with the first entry added after the release; its comment says so.

Contract violations (blocking):
- none

## Intent coverage

### SC1 — `pyproject.toml`, `uv.lock` and the status line of `README.md` name 1.0.1. No other package version in `uv.lock` changes.: pass
- ✅ Unchanged by the repair (`git diff 0422d928 e45d714c` touches only `CHANGELOG.md` and the new gate). `pyproject.toml`, `uv.lock` and `README.md` differ from af7b9cca by one line each, the version; `test_version_is_1_0_1` passed in the recorded T002 Verify.

### SC2 — `CHANGELOG.md` has `## [1.0.1] - <date>` directly between `[Unreleased]` and `[1.0.0]`. `[Unreleased]` keeps only "Planned for Future Releases". The link block has the `[1.0.1]` tag link, and `[Unreleased]` compares from v1.0.1. Older sections stay unchanged.: pass
- ✅ A diff of everything from `## [1.0.0]` down between af7b9cca and e45d714c shows only the new `[1.0.1]` tag link and the `[Unreleased]` compare link. The section stands between `[Unreleased]` and `[1.0.0]`, the heading line is the one of 0422d928, and `[Unreleased]` holds only the planned items.

### SC3 — The section starts with a short lead: no setting changes, builds that aborted now work, missing content is printed, and page breaks and footnote numbers can change. Its fixes are grouped by topic, so that a reader finds an area without reading all. Every fix that is under `[Unreleased]` today is still there.: pass
- ✅ The lead names all four points: no setting changed, aborted builds work, missing content is printed, page breaks and footnote numbers can change. The six topics and 27 entries are the same as in cycle 1, whose one-by-one comparison still holds: the repair only adds text to the entries for images in running text and `parsed-literal`, and changes the last pointer in the `acks` entry.
- **Surface**: CHANGELOG.md section 1.0.1 (GitHub release notes and changelog page)
- **Check**: `uv run python scripts/extract_changelog_section.py 1.0.1`, read from the top as a user of 1.0.0, then a search for the topics tables and images; `uv run python scripts/extract_changelog_section.py 1.0.2` for the empty state
- **Observed**: success state: the lead fits in the upper half of a PDF page: what is better, what can look different, what can now stop a build, each case with a pointer to the topic that has the error and the remedy. The table fixes stand under the one heading Tables. Longer than in cycle 1, still short sentences and simple words. Empty state: version 1.0.2 exits 1 with an error naming it.

### SC4 — The text is true for 1.0.0 against 1.0.1: the table header entry says that the footnote text was missing and its mark renumbered; raw Typst starting with `#` in captions, `parsed-literal` and `acks` is named as something that now stops the build, with the remedy; "everywhere" is gone from the inline target entry; the diagram guide has one line under `### Documentation`. Fixed issues #235 to #238 and the known limit #243 are linked.: pass
- ✅ The exclusive sentence of cycle 1 is gone. I built 448 small projects (32 contents in 14 places) with `-b typstpdf`, 1.0.0 from PyPI and the 1.0.1 wheel in equal environments (Sphinx 9.2.0, typst 0.15.2); 117 built with 1.0.0 and abort now, and each belongs to a case or to the general sentence of the text:
  - code captions (`code-block`, `literalinclude`), `parsed-literal`, `acks`: `#text(red)[xx]` gives ``the character `#` is not valid in code``; `\qty`, `\mathbbm` give `unknown command`; a link to a missing target or one in `only:: html` gives `label ... does not exist`; a missing or unreachable remote image gives `file not found`, where 1.0.0 built with a warning.
  - images in paragraphs, cells, block quotes, admonitions and footnotes, and in the places above: BMP, TIFF, ICO give `unknown image format`; damaged PNG and JPEG, a JPEG named `.png`, a PNG named `.jpg` and a BMP named `.png` give `failed to decode image`. In list items, headings, terms and figure captions both versions abort, so "an image that was missing in this way" is right.
  - Remedies: `text(red)[xx]`, `[#text(red)[xx]]`, `[*xx*]`, `1\,\mathrm{m}`, an existing target and a PNG file all give a PDF in each of these places.
  - Only a wrong formula such as `\frac{1}` (`missing argument`), `*xx*` (`unexpected star`, named in the entry) and a damaged SVG (`failed to parse SVG`) have no error message of their own in the text; the sentence that anything Typst cannot process stops the build covers them. Fifteen further probes (image sizes, links on images, diagrams with an automatic page height, blocks in `acks`, special characters, glossary) found no other new abort.
- ✅ The other parts are untouched by the repair and hold from cycle 1: table header entry, inline target entry without "everywhere", the diagram guide line, links to #235 to #238 and #243. E2: `tests/test_release_1_0_1_docs_gate.py::test_recommended_spellings_of_raw_typst_build` passed in the recorded T002 Verify, and my builds agree in a caption, a `parsed-literal` block and an `acks` list.

### SC5 — The release notes extracted by `scripts/extract_changelog_section.py 1.0.1` are this section, and the changelog page of the documentation shows it in HTML and PDF without a new warning.: pass
- ✅ The extracted notes are the section (exit 0, no difference). Documentation built from clean folders at e45d714c: HTML has only the warning about the missing `dot` command, PDF none, the same as the base in cycle 1; `docs/` and `typsphinx/` are unchanged since then.
- **Surface**: CHANGELOG.md section 1.0.1 (GitHub release notes and changelog page)
- **Check**: `uv run sphinx-build -E -b html docs/source` and `-b typstpdf` into clean folders; section read in the HTML source, PDF pages 123 and 125 viewed as images, link addresses read from the PDF
- **Observed**: the lead list and the new nested list of four errors are lists in HTML and PDF, the nested one indented under its entry; inline code with backticks, `#` and backslashes is correct, no Markdown is left over, and the 12 links (the tag and 11 issue links) have the right address. Error state: no warning about the changelog page.

### SC6 — A new gate pins the current version, the changelog position, the date, the link block and the extraction. The 1.0.0 gate keeps only what concerns 1.0.0. The whole suite passes.: pass
- ✅ Both gates pass in the recorded T002 Verify (60 tests). Ten mutations of the repaired text in a scratch clone (a case dropped from the lead, an error message or the spelling removed) each failed exactly one test. The new tests only read UTF-8 text, so they are safe on Windows, and they passed there. E1: `tests/test_release_1_0_1_docs_gate.py::test_1_0_1_date_is_release_prep_commit_date` passes on the real history of this sidecar (first commit with the heading is 0422d928, 2026-12-27 +0900) and after a merge commit dated 2027-01-03, and skips in a `--depth 1` clone; the state before a commit is recorded in the T001 Log and cycle 1. Whole suite: GitHub run 52063855962 at the reviewed HEAD, conclusion success, Ubuntu and Windows with Python 3.12 to 3.14; the project Verify runs later in the runtime.

### SC7 — The built wheel and sdist pass `twine check`. The wheel, installed in a new environment outside of the checkout, reports 1.0.1 and builds a project to a PDF that 1.0.0 cannot build.: pass
- ✅ Repeated at e45d714c in a clone outside of the checkout: the package build and `twine check --strict` pass for wheel and sdist. The wheel in a new Python 3.13 environment reports 1.0.1 from its own site-packages. A project with a two-term glossary entry, superscript in a term and a list in a single `:param:` gives a PDF with all its text; 1.0.0 from PyPI aborts with `expected semicolon or line break`.

## Fixed since last cycle

- SC4 and T001/AC4 — confirmed fixed: the sentence "One change can stop a build that worked" is gone; both cases found in cycle 1 (unreadable image formats, unknown LaTeX commands) and three more are named with error and remedy. No regression.
- Repair task T002 (PLAN.md lists it as wave 2, so it has no section of its own here) — pass. Its first criterion is the text of SC4 and is met. Its second is met: the Log records the search over 1,210 documents with places, errors and remedies, and my own builds of the named cases agree. The landing 2409fb6d has the recorded base 9d27b5f3 as its parent and changes only `CHANGELOG.md`, `tests/test_release_1_0_1_docs_gate.py` and its task file.

## Summary for orchestrator

- blocked findings: none
- repeat offenders: none
- warnings worth a human eye: none. GitHub run 52063855962 at the reviewed HEAD: success.
