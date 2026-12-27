# Final Review — typsphinx

Reviewed HEAD: c9cea2d4f2797b5ebe3aeb766154c3da34c9f884
Overall verdict: pass

## Success criteria

### SC1 — `pyproject.toml`, `uv.lock` and the status line of `README.md` name 1.0.1. No other package version in `uv.lock` changes.

- **Verdict**: met
- **Check**: `git diff 2483351c HEAD -- pyproject.toml uv.lock README.md`
- **Observed**: One changed line in each file, 1.0.0 to 1.0.1; the line in `uv.lock` is the typsphinx version, so no other package version changed. `test_version_is_1_0_1` passed in the recorded project Verify.
- **Reference**: pyproject.toml:7, uv.lock:1649, README.md:163
- **Finding**: none
- **Fix direction**: none

### SC2 — `CHANGELOG.md` has `## [1.0.1] - <date>` directly between `[Unreleased]` and `[1.0.0]`. `[Unreleased]` keeps only "Planned for Future Releases". The link block has the `[1.0.1]` tag link, and `[Unreleased]` compares from v1.0.1. Older sections stay unchanged.

- **Verdict**: met
- **Check**: `diff <(git show 2483351c:CHANGELOG.md | sed -n '/^## \[1.0.0\]/,$p') <(sed -n '/^## \[1.0.0\]/,$p' CHANGELOG.md)`
- **Observed**: From `## [1.0.0]` to the end only two things differ: the new `[1.0.1]` tag link and `[Unreleased]`, which now compares from v1.0.1. `## [1.0.1] - 2026-12-27` stands directly between `[Unreleased]` and `[1.0.0]`, and `[Unreleased]` holds only the three planned items.
- **Reference**: CHANGELOG.md:8-15 and its link block
- **Finding**: none
- **Fix direction**: none

### SC3 — The section starts with a short lead: no setting changes, builds that aborted now work, missing content is printed, and page breaks and footnote numbers can change. Its fixes are grouped by topic, so that a reader finds an area without reading all. Every fix that is under `[Unreleased]` today is still there.

- **Verdict**: met
- **Surface**: CHANGELOG.md section 1.0.1 (GitHub release notes and changelog page)
- **Check**: `uv run python scripts/extract_changelog_section.py 1.0.1`; walkthrough steps 1 and 2: read from the top as a user of 1.0.0, then looked for the topic tables; `uv run python scripts/extract_changelog_section.py 1.0.2` for the empty state
- **Observed**: Success state: the lead says that `conf.py` can stay, aborted builds now work, missing content is printed, line and page breaks and footnote numbers can change, and which content can now stop a build, with pointers to the topics. Six topics follow; both table entries stand under the one heading Tables. I read the 27 old entries of 2483351c next to the new section: each fix is still there (6, 2, 7, 4, 3 and 5 entries), and the old closing paragraph is in the lead. Empty state: 1.0.2 exits 1 and the error names that version. Loading does not apply.
- **Reference**: CHANGELOG.md section 1.0.1; T001 Log mapping table; .project/review/wave-1.cycle1.md (one-by-one comparison)
- **Finding**: none
- **Fix direction**: none

### SC4 — The text is true for 1.0.0 against 1.0.1: the table header entry says that the footnote text was missing and its mark renumbered; raw Typst starting with `#` in captions, `parsed-literal` and `acks` is named as something that now stops the build, with the remedy; "everywhere" is gone from the inline target entry; the diagram guide has one line under `### Documentation`. Fixed issues #235 to #238 and the known limit #243 are linked.

- **Verdict**: met
- **Check**: `python -m sphinx -b typstpdf <case> <out>` for 39 small projects, each with 1.0.0 from PyPI and with the wheel built from this HEAD (both Python 3.12, Sphinx 9.1.1, typst 0.15.2)
- **Observed**: Cycle 1 finding is repaired: the lead no longer speaks of one change, and names the cases. Every sampled case built with 1.0.0 and aborts now with the error in the text: BMP, TIFF and ICO in a paragraph and a cell (`unknown image format`), a JPEG named `.png` (`failed to decode image`), and in a code caption, `parsed-literal` and `acks` each `#text(red)[Note]` (``the character `#` is not valid in code``), `\qty{1}{m}` (`unknown command`), a link to a missing target (`label ... does not exist`) and a missing image (`file not found`; 1.0.0 only warned). PNG and `1\,\mathrm{m}` build. Table header: 1.0.0 shows marks 1, 2, 3 on three pages without the text; now mark 1 on each page and the text once; a referenced target there aborted with `occurs multiple times` and now builds; a figure there is counted on each page, as the #243 limit says. Inline target text was missing in a paragraph and is printed now; the word everywhere is gone. The one diagram guide line is true, the guide has the section Size. #235 to #238 are closed issues about the entries that link them, #243 is open. E2: held-out test `tests/test_release_1_0_1_docs_gate.py::test_recommended_spellings_of_raw_typst_build` passed in the recorded project Verify; my own builds agree: `text(red)[Note]` and `[#text(red)[Note]]` print Note in a caption, a `parsed-literal` block and an `acks` list.
- **Reference**: .project/build/verify-ledger.jsonl at c9cea2d4; .project/review/wave-1.cycle2.md (448 projects); docs/source/user_guide/diagrams.rst:57
- **Finding**: none
- **Fix direction**: none

### SC5 — The release notes extracted by `scripts/extract_changelog_section.py 1.0.1` are this section, and the changelog page of the documentation shows it in HTML and PDF without a new warning.

- **Verdict**: met
- **Surface**: CHANGELOG.md section 1.0.1 (GitHub release notes and changelog page)
- **Check**: `uv run sphinx-build -E -b html docs/source <out>` and `uv run sphinx-build -E -b typstpdf docs/source <out>` into new folders; walkthrough steps 1 to 3: extracted notes compared with the section, HTML page viewed as a Chromium screenshot, PDF pages 123 to 126 rendered to PNG and viewed
- **Observed**: The extracted notes equal the section (exit 0, no difference). Success state: HTML and PDF show the lead with its lists, six topic headings, all 27 entries, the nested list of four errors and the documentation line; inline code with backticks, `#` and backslashes is right, no Markdown is left over, and the tag link and issue links go to the right addresses in both. Error state: no warning about the changelog page; HTML has only the warning about the missing `dot` command, which the base has too, and the PDF build has none.
- **Reference**: .project/review/wave-1.cycle1.md (warnings at the base commit); CHANGELOG.md section 1.0.1
- **Finding**: none
- **Fix direction**: none

### SC6 — A new gate pins the current version, the changelog position, the date, the link block and the extraction. The 1.0.0 gate keeps only what concerns 1.0.0. The whole suite passes.

- **Verdict**: met
- **Check**: `uv run pytest -q -rs -p no:cacheprovider tests/test_release_1_0_1_docs_gate.py::test_1_0_1_date_is_release_prep_commit_date` in this sidecar, in a clone with a merge commit dated 2027-01-03, and in a `--depth 1` clone; both gate files read
- **Observed**: E1: the held-out date test in `tests/test_release_1_0_1_docs_gate.py` passed on the real history (first commit with the heading is 0422d928, 2026-12-27 +0900), passed after the later merge commit and skipped in the shallow clone in my own runs; the pass before a commit is recorded in the T001 Log and cycle 1. The new gate has tests for version, position, date, link block and extraction. The 1.0.0 gate lost only assertions about the current version, `[Unreleased]` and its compare link. Whole suite in the recorded project Verify: 5407 passed, 7 skipped, 0 failed; black, ruff and mypy clean. GitHub run 52063855962 at e45d714c: success; no product file changed since then.
- **Reference**: .project/review/final-gap-1.md; .project/build/verify-ledger.jsonl at c9cea2d4; T001 Log
- **Finding**: none
- **Fix direction**: none

### SC7 — The built wheel and sdist pass `twine check`. The wheel, installed in a new environment outside of the checkout, reports 1.0.1 and builds a project to a PDF that 1.0.0 cannot build.

- **Verdict**: met
- **Check**: `uv build` in a clone outside of the checkout, `twine check --strict` on both files, installation of the wheel in a new Python 3.12 environment, then `python -m sphinx -b typstpdf` on a small project
- **Observed**: Wheel and sdist PASSED. The installed package reports 1.0.1 and is imported from its own site-packages. The project (glossary entry with two terms and a superscript, list in a single `:param:`) gives a PDF with all its text; 1.0.0 from PyPI aborts on it with `expected semicolon or line break`.
- **Reference**: none
- **Finding**: none
- **Fix direction**: none
