# Evidence — codebase

Repo root: /home/yuta/Documents/typsphinx
Scanned: 2026-12-27
Checks run: in the assigned sidecar and scratch directories at `2483351c6d896c1bfd801bfe7f06b0df383e7a5b` (HEAD), Python 3.14, extras `dev` and `docs`. "Prototype" is `/tmp/m010-inspect/prototype.patch` (6 files, applies to HEAD).

| Command | Result |
|---|---|
| Release tests with only the version, lock, README and CHANGELOG changed | 5 failed, all in `tests/test_release_1_0_0_docs_gate.py` |
| Release gate tests with the whole prototype | 37 passed |
| `pytest -n 4 --dist loadfile tests/` with the prototype | 5403 passed, 7 skipped, 174 s |
| `black --check .`, `ruff check .`, `mypy typsphinx/` with the prototype | pass |
| `uv build`, `twine check --strict` with the prototype | both files pass |
| Wheel in a fresh Python 3.12 venv, small project with `-b typstpdf` | PDF written |
| 1.0.0 (PyPI) and 1.0.1 (prototype wheel), 68 small documents | table in "Every changelog claim that was probed" |
| 1.0.0 and 1.0.1, docs and four examples | same page count and same text in all five PDFs |

Not run: Windows, macOS, the release workflow itself, the suite with only the `dev` extra. CI at HEAD passed on Ubuntu and Windows with that extra (run 52060100485).

## Map

- **Stack**: Python >=3.12, Sphinx 9.1, docutils, typst-py 0.15; uv, tox, pytest with xdist, black, ruff, mypy. Version 1.0.0.
- **Entry points**: `sphinx.builders` entry points `typst` and `typstpdf`; `typsphinx/__init__.py` `setup(app)`.
- **Architecture**: `builder.py` drives the build, `writer.py` writes content and wrapper files, `translator.py` turns nodes into Typst, `pdf.py` compiles. This milestone touches none of them.
- **Conventions**: each release has a gate file `tests/test_release_<version>_docs_gate.py`. The newest one holds the checks of the current version; the next release moves them on. CHANGELOG sections are newest first, with a tag link each.
- **Maturity**: stable, published on PyPI; 5410 tests with the prototype.
- **Recent activity**: M001 to M008 fixed rendering, M009 made the tests parallel.

## Finding: 1.0.1 is the right number

- **Claim**: By the project's own policy the changes since v1.0.0 are bug fixes. 1.1.0 is not required.
- **Source**: `git diff v1.0.0..HEAD -- typsphinx`; `docs/source/changelog.rst` 465-471; `docs/source/api/index.rst` 6-19.
- **Confidence**: high

The policy covers the configuration values, the two builders and the `deps.typ` contract. Python modules are internal. "Patch versions (1.0.x): Bug fixes, backward compatible."

| Point | Since v1.0.0 |
|---|---|
| Files changed in the package | `translator.py` and `templates/README.md` only |
| Configuration values | none added, changed or removed |
| `deps.typ` | file unchanged; generated output of both versions is identical |
| Template `base.typ` | unchanged |
| Runtime dependencies, Python version | unchanged |
| Optional extras | `dev` gains `pytest-xdist`, `docs` gains `sphinxext-opengraph` |
| New warnings | none; `:download:` loses a wrong one |

Three changes alter output on purpose. Each corrects wrong output, so they stay fixes:

- Large diagrams are scaled down; before, they were cut off.
- The variable part of `:samp:` is in italics, as in HTML.
- Raw Typst in captions, `parsed-literal` and `acks` runs; before, its source was printed.

The third can stop a build that worked. Raw Typst that starts with `#`, such as `#text(red)[x]`, was printed as source in these places and now aborts with ``the character `#` is not valid in code``. It aborted in a paragraph in 1.0.0 too.

- **Why it matters here**: the number can stay, but the notes should mention the `#` case.

## Finding: What changes for the version

- **Claim**: Four files carry the current version. Two test files follow.
- **Source**: `git grep` for `1.0.0`; prototype; commit d3aa0bb8.
- **Confidence**: high

| File | Change |
|---|---|
| `pyproject.toml` 7 | `version = "1.0.1"` |
| `uv.lock` 1649 | same, through `uv lock`; one line changes. Without it every `--locked` job fails |
| `README.md` 163 | `**Status**: Stable (v1.0.1)` |
| `CHANGELOG.md` 8 | empty `[Unreleased]` with "Planned for Future Releases", then `## [1.0.1] - <date>` |
| `CHANGELOG.md` 1815, 1842 | new `[1.0.1]` link above `[1.0.0]`; `[Unreleased]` compares from v1.0.1 |
| `tests/test_release_1_0_1_docs_gate.py` | new |
| `tests/test_release_1_0_0_docs_gate.py` | keep only what concerns 1.0.0 |

These stay as they are:

- `docs/source/conf.py` and `typsphinx/__init__.py` read the version themselves.
- `release = "1.0.0"` in `quickstart.rst` 89, `configuration.rst` 19 and 667, `examples/advanced/conf.py` 16 and the test fixtures is the version of an example project.
- "removed in v1.0.0", "From 1.0.0" and the migration guide are history. 1.0.1 needs no migration guide.

After the change, run `uv sync`. Until then `test_extension.py::test_version_matches_pyproject_toml` fails, because the installed metadata still says 1.0.0.

- **Why it matters here**: all of this belongs in one commit, because the tests compare the files with each other.

## Finding: Five assertions belong to the current version

- **Claim**: Only `test_release_1_0_0_docs_gate.py` fails at 1.0.1, in five tests.
- **Source**: prototype run.
- **Confidence**: high

| Test in the 1.0.0 gate | Action |
|---|---|
| `test_pyproject_version_is_1_0_0` | move to the new gate |
| `test_uv_lock_records_typsphinx_1_0_0` | move |
| `test_readme_status_names_v1_0_0` | move |
| `test_1_0_0_sits_between_unreleased_and_0_10_0` | move; keep "directly above 0.10.0" |
| `test_link_block_targets_v1_0_0` | move the `[Unreleased]` part; keep the `[1.0.0]` link |
| `test_unreleased_keeps_planned_for_future_releases` | passes; move, since it is about the present |
| all others: date, lead, subsections, entries, extraction | stay |

The gates for 0.10.0 and 0.9.8, `test_readme_version_sync.py`, `test_changelog_page_gate.py`, `test_changelog_extraction.py` and `test_extension.py` pass unchanged. The version list in `test_changelog_page_gate.py` 57 ends at 0.9.7; extending it is optional.

- **Why it matters here**: the new gate in the prototype also pins 27 entries and `### Fixed` as the only heading. Adapt both if the text is regrouped.

## Finding: The date must be the day the commit is made

- **Claim**: The date test compares the heading with the committer date of the first commit that contains exactly this heading.
- **Source**: `test_1_0_0_date_is_release_prep_commit_date`; the same test for 1.0.1 run in scratch clones.
- **Confidence**: high

| Case, heading `2026-12-27` | Result |
|---|---|
| Not committed yet, same day | pass; compared with today |
| Committed on 27 December | pass |
| Merged a week later with a merge commit | pass |
| Merged a week later as a squash | fail |
| Committed after midnight | fail |
| Then the heading corrected on the day of the correction | pass |
| Committed at 01:00 Japanese time on the 27th, clock set to UTC | fail |

- The date used is the one in the commit's own time zone.
- The task's landing commit counts, not the time of the edit. If the date has changed by then, correct the heading in a new commit on that day.
- The pull request must be merged with a merge commit, as the integration contract already demands.
- Pull request checks use a shallow checkout and skip this test. In CI it first runs in `release.yml`, after the tag is pushed, because that job fetches the whole history. Run it locally after landing.
- The heading then shows the preparation date, not the publication date. That was also so for 1.0.0.
- **Why it matters here**: a wrong date is only noticed when the release workflow stops.

## Finding: Every changelog claim that was probed is true, with three corrections

- **Claim**: The entries describe real defects of 1.0.0 that are gone at HEAD.
- **Source**: 68 small documents built with the PyPI wheel of 1.0.0 and the prototype wheel.
- **Confidence**: high for the probed cases; entry 14 (list of figures) was not probed

Entries are numbered 1 to 27 in file order.

| Entry | Problem | Suggestion |
|---|---|---|
| 12, table header | says a footnote "was printed again on each page under a new number". In 1.0.0 only the mark was repeated as 1, 2, 3; the text was missing, as entry 6 says | "its text was missing and its mark got a new number on each page" |
| 19 and 23, raw Typst | "now runs, as it does in a paragraph" hides that code starting with `#` now stops the build | say so and name the remedy: write it without the leading `#` |
| 8, inline targets | "silently missing everywhere" is too strong: `acks` lists printed their items as plain text, so it was there (from #246 and the code, not probed) | drop "everywhere" |

- The closing paragraph "Because of these footnote fixes ..." stands ten entries after the footnotes, and it names too few causes. Diagrams, images and `:param:` descriptions move page breaks as well. It fits better in the lead.
- Entry 6 states the open defect #243 correctly. That case aborted the build in 1.0.0, so it is not a regression. A link to #243 is missing.
- #252 behaves the same in 1.0.0 and at HEAD. No entry claims otherwise, and none mentions it.
- No entry contradicts another apart from the first row of the table.
- **Why it matters here**: this text becomes the GitHub release notes and the changelog page.

## Finding: No fix is missing, three smaller changes have no entry

- **Claim**: All commits that touch `translator.py` have entries.
- **Source**: `git log v1.0.0..HEAD` for `typsphinx/`, `docs/`, `pyproject.toml`; closed issues since 12 December.
- **Confidence**: high

| Change | Entry needed? |
|---|---|
| New "Size" section in the diagram guide | optional, one line under `### Documentation` |
| Link previews for the documentation site, with the new `docs` dependency | optional, same place; it does not affect the package |
| `pytest-xdist` in the `dev` extra, CI changes, tool updates | no, contributors only |
| Corrected `templates/README.md`, which is copied into the output | no |

The issues #235 to #238 are fixed but not linked, while #245 to #250 are. By their titles #235 belongs to entry 19, #236 to entry 7, #237 to entries 11 and 13, and #238 to entry 6.

- **Why it matters here**: 0.10.0 and 1.0.0 both have a `### Documentation` part, so an entry there would be in keeping.

## Finding: The notes are long and unordered

- **Claim**: 27 entries follow each other in the order of development, without a lead.
- **Source**: `scripts/extract_changelog_section.py`; word counts.
- **Confidence**: high

| Section | Entries | Words |
|---|---|---|
| 0.9.8 | 18 | 1221 |
| 0.10.0 | 8 | 832 |
| 1.0.0 | 8 | 396 |
| 1.0.1, prototype with lead | 27 | 1557 |

A lead would help. It should say that no setting changes, that many builds that aborted now work and missing content is printed, and that page breaks and footnote numbers can change. The prototype has such a lead in five lines.

Suggested groups, as `####` headings under `### Fixed`; the 0.1.0 part of the file already uses that level:

| Group | Entries |
|---|---|
| Images and diagrams | 1, 2, 3, 4, 5, 13 |
| Tables | 6, 12 |
| Footnotes, citations and references | 11, 14, 15, 16, 17, 18, 20 |
| Code and literals | 19, 24, 26 |
| Lists, terms and fields | 10, 21, 22, 23, 25 |
| Inline markup and admonitions | 7, 8, 9, 27 |

Hard to read:

- Entries 6, 19 and 25 have 120 to 137 words and mix the fix with side effects. Put the effect first and the limits last.
- Entries 15 and 7 list many constructs before the reader learns what was wrong.
- Error messages such as `expected semicolon or line break` help people who search for them. Keep them, but once per group is enough.

- **Why it matters here**: regrouping moves text only. The rewording needed is limited to the entries named above.

## Finding: The package is sound

- **Claim**: The 1.0.1 wheel differs from the published one only where expected.
- **Source**: PyPI wheel and sdist of 1.0.0, unpacked and compared.
- **Confidence**: high

- Wheel: the same 18 files. Contents differ in `translator.py` and `templates/README.md`, besides the metadata.
- Sdist: 12 more files, all tests; 1.21 MB instead of 1.08 MB.
- Metadata: classifiers, URLs, Python version and runtime requirements are the same. Only the version, the README status line and the two extras differ.
- `uv build` prints a setuptools warning that `typsphinx.templates` is not listed as a package. The template files are in the wheel all the same.
- Installed in a new venv outside the checkout, 1.0.1 builds a project with a wide diagram, a glossary entry with two terms and a list under `:param:`. 1.0.0 aborts on it.
- **Why it matters here**: nothing in the packaging has to change.

## Finding: The release workflow has one changed step

- **Claim**: Since v1.0.0 `release.yml` changed in one line: `uv run pytest -n 4 --dist loadfile tests/ -v`.
- **Source**: `git diff v1.0.0..HEAD -- .github`; run 48983149655 (1.0.0); run 52060100485.
- **Confidence**: medium; the workflow has not run in this form

- The needed plugin is in the `dev` extra and in `uv.lock`, and the job installs both. The same options passed in CI on Ubuntu at HEAD.
- Two things are tested only after the tag: the date test, and the match of tag, version and changelog section. Check both locally before the tag is pushed.
- The actions are pinned by major version and uv by "latest", as at 1.0.0.
- Publishing waits for the owner's approval and a timer of 15 minutes.
- Tags named `milestone/...` do not start the workflow; it reacts to `v*` only.
- The advisory link check failed at HEAD: GitHub answered 503 for one link in `WORKFLOW.md`. It is not a required check.
- **Why it matters here**: a failure before publishing costs a moved tag, not a broken release.

## Finding: Size

- **Claim**: One task in one wave.
- **Source**: prototype.
- **Confidence**: high
- **Why it matters here**: version, changelog and gates check each other, so a split would leave failing tests in between.

## Apparent intent

- Inference: the owner wants to publish the rendering fixes now instead of waiting for the two open defects — based on the choice of this milestone while #243 and #252 are open.

## Open questions for define

- Ship with #243 and #252 open? Recommended: yes. Neither is a regression. Link #243 in the entry that describes it, and mention #252 as a known limit or leave it to the issue.
- How much of the changelog text may change? Recommended: add a lead, group the entries, correct the three points above, and shorten only entries 6, 7, 15, 19 and 25.
- Add a `### Documentation` part with the diagram guide and the link previews? Recommended: one line for the guide; leave out the link previews.

## Blocked areas

- The release workflow on GitHub: runs only with a tag or a manual start, both excluded by the brief.
- Windows and macOS: not available here.
