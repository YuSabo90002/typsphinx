"""
Release-prep gate for 1.0.0 (M013 T002).

Reads files only -- no Sphinx build. It pins:

* the version: ``pyproject.toml``, ``uv.lock`` and README.md's status line
  name 1.0.0 (SC1);
* the CHANGELOG fold (SC2): ``## [Unreleased]`` still carries ``### Planned for
  Future Releases`` with its three entries, next to any entries added since the
  release; ``## [1.0.0] - YYYY-MM-DD`` sits directly below it and
  directly above ``## [0.10.0]``, opens with a lead paragraph naming the four
  breaking changes and the migration guide, and holds every entry that was
  under ``[Unreleased]`` at b9310932 (the ``typst_template_package`` rename,
  the ``typst_use_mitex`` / ``typst_package_imports`` removals, both #194
  ``### Fixed`` entries, the README-simplification bullet) plus the
  ``compile_typst_to_pdf`` removal;
* the link block: ``[Unreleased]`` compares from v1.0.0 and ``[1.0.0]`` sits
  directly above ``[0.10.0]``;
* ``scripts/extract_changelog_section.py 1.0.0`` (the release-notes source
  ``release.yml`` uses) exits 0 and prints the breaking changes.

The date check uses ``git log``; it skips when git is unavailable or the
checkout is shallow (CI's ``actions/checkout`` uses depth 1), and falls back
to today's date while the heading is not yet committed.
"""

from __future__ import annotations

import datetime
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
CHANGELOG = REPO_ROOT / "CHANGELOG.md"
PYPROJECT = REPO_ROOT / "pyproject.toml"
UV_LOCK = REPO_ROOT / "uv.lock"
README = REPO_ROOT / "README.md"
EXTRACT_SCRIPT = REPO_ROOT / "scripts" / "extract_changelog_section.py"

REPO_URL = "https://github.com/YuSabo90002/typsphinx"

_SECTION_RE = re.compile(r"^## \[")
_HEADING_1_0_0_RE = re.compile(r"^## \[1\.0\.0\] - (\d{4}-\d{2}-\d{2})$")


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _changelog_lines() -> list[str]:
    return _read(CHANGELOG).splitlines()


def _section_bounds(predicate) -> tuple[int, int]:
    lines = _changelog_lines()
    for start, line in enumerate(lines):
        if _SECTION_RE.match(line) and predicate(line):
            end = start + 1
            while end < len(lines) and not _SECTION_RE.match(lines[end]):
                end += 1
            return start, end
    pytest.fail("CHANGELOG.md section not found")


def _section(predicate) -> list[str]:
    start, end = _section_bounds(predicate)
    return _changelog_lines()[start:end]


def _section_1_0_0() -> list[str]:
    return _section(lambda line: line.startswith("## [1.0.0]"))


def _subsection(section: list[str], heading: str) -> list[str]:
    start = section.index(heading) + 1
    end = start
    while end < len(section) and not section[end].startswith("### "):
        end += 1
    return section[start:end]


def _entries(block: list[str]) -> list[str]:
    """Each ``- `` bullet joined with its continuation lines, whitespace-normalised."""
    entries: list[list[str]] = []
    for line in block:
        if line.startswith("- "):
            entries.append([line])
        elif entries and line.strip():
            entries[-1].append(line)
    return [" ".join(" ".join(entry).split()) for entry in entries]


def _lead_paragraph(section: list[str]) -> str:
    body: list[str] = []
    for line in section[1:]:
        if line.startswith("### "):
            break
        body.append(line)
    return " ".join(" ".join(body).split())


# --- SC1: version -------------------------------------------------------


def test_pyproject_version_is_1_0_0() -> None:
    assert re.search(r'^version = "1\.0\.0"$', _read(PYPROJECT), re.M)
    data = tomllib.loads(_read(PYPROJECT))
    assert data["project"]["version"] == "1.0.0"


def test_uv_lock_records_typsphinx_1_0_0() -> None:
    lock = tomllib.loads(_read(UV_LOCK))
    versions = [pkg["version"] for pkg in lock["package"] if pkg["name"] == "typsphinx"]
    assert versions == ["1.0.0"], versions


def test_readme_status_names_v1_0_0() -> None:
    text = _read(README)
    assert "**Status**: Stable (v1.0.0)" in text
    assert "Stable (v0.10.0)" not in text


# --- SC2: the [Unreleased] and 1.0.0 sections ---------------------------


def test_unreleased_keeps_planned_for_future_releases() -> None:
    section = _section(lambda line: line == "## [Unreleased]")
    subsections = [line for line in section if line.startswith("### ")]
    assert subsections.count("### Planned for Future Releases") == 1, subsections
    planned = _entries(_subsection(section, "### Planned for Future Releases"))
    assert planned == [
        "- Index generation",
        "- Pre-commit hooks",
        "- Additional Typst Universe template integration",
    ], planned


def test_1_0_0_sits_between_unreleased_and_0_10_0() -> None:
    lines = _changelog_lines()
    headings = [line for line in lines if _SECTION_RE.match(line)]
    assert headings[0] == "## [Unreleased]", headings[:3]
    assert _HEADING_1_0_0_RE.match(headings[1]), headings[:3]
    assert headings[2].startswith("## [0.10.0] - "), headings[:3]


def _git(*args: str) -> str:
    return subprocess.run(
        ["git", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout.strip()


def test_1_0_0_date_is_release_prep_commit_date() -> None:
    heading = _section_1_0_0()[0]
    match = _HEADING_1_0_0_RE.match(heading)
    assert match, f"1.0.0 heading is not '## [1.0.0] - YYYY-MM-DD': {heading!r}"
    datetime.date.fromisoformat(match.group(1))
    if shutil.which("git") is None:
        pytest.skip("git is not available")
    try:
        shallow = _git("rev-parse", "--is-shallow-repository")
    except (subprocess.CalledProcessError, OSError):
        pytest.skip("not a git checkout")
    if shallow == "true":
        pytest.skip("shallow checkout: commit history is incomplete")
    dates = _git(
        "log", "--reverse", f"-S{heading}", "--format=%cs", "--", "CHANGELOG.md"
    ).splitlines()
    expected = dates[0] if dates else datetime.date.today().isoformat()
    assert match.group(1) == expected


def test_1_0_0_lead_names_the_breaking_changes() -> None:
    lead = _lead_paragraph(_section_1_0_0())
    assert lead, "## [1.0.0] has no lead paragraph"
    for fragment in (
        "breaking",
        "`typst_template_package`",
        "`typst_package`",
        "2.0.0",
        "`typst_use_mitex`",
        "`typst_package_imports`",
        "compile_typst_to_pdf",
        "Migrating from 0.10.x to 1.0.0",
    ):
        assert fragment in lead, (fragment, lead)


def test_1_0_0_subsections() -> None:
    subsections = [line for line in _section_1_0_0() if line.startswith("### ")]
    assert subsections == [
        "### Changed",
        "### Removed",
        "### Fixed",
        "### Documentation",
    ], subsections


def test_1_0_0_changed_records_the_rename() -> None:
    changed = _entries(_subsection(_section_1_0_0(), "### Changed"))
    assert len(changed) == 1, changed
    for fragment in (
        "`typst_package` is renamed to `typst_template_package`",
        "The old name still works in this release",
        "Migration: rename `typst_package` to `typst_template_package` in `conf.py`.",
    ):
        assert fragment in changed[0], fragment


def test_1_0_0_removed_records_the_three_removals() -> None:
    removed = _entries(_subsection(_section_1_0_0(), "### Removed"))
    assert len(removed) == 3, removed
    assert removed[0].startswith("- `typst_use_mitex`: math is now always rendered")
    assert removed[1].startswith("- `typst_package_imports`: the template package")
    assert removed[2].startswith("- `typsphinx.pdf.compile_typst_to_pdf`")
    assert "0.6.2" in removed[2]
    assert "`typstpdf`" in removed[2]


def test_1_0_0_fixed_records_issue_194() -> None:
    """M009 SC7: the first ``### Fixed`` entry names the three constructs and #194."""
    fixed = _entries(_subsection(_section_1_0_0(), "### Fixed"))
    assert len(fixed) == 2, fixed
    for fragment in (
        "Option lists",
        "definition-list classifiers",
        "productionlists",
        "#194",
        "PDF compile",
        "without a Typst visitor",
        "unknown node type",
    ):
        assert fragment in fixed[0], fragment


def test_1_0_0_fixed_records_m010_constructs() -> None:
    """M010 SC9: the second ``### Fixed`` entry names the five families,
    #194, the sidebar-heading fix and the ``typsphinx.unknown_node`` type."""
    fixed = _entries(_subsection(_section_1_0_0(), "### Fixed"))
    assert len(fixed) == 2, fixed
    for fragment in (
        "hlist",
        "sidebar",
        "centered",
        "acks",
        "PEP 695",
        "#194",
        "numbered heading",
        'suppress_warnings = ["typsphinx.unknown_node"]',
    ):
        assert fragment in fixed[1], fragment


def test_1_0_0_documentation_keeps_readme_bullet() -> None:
    documentation = _entries(_subsection(_section_1_0_0(), "### Documentation"))
    assert documentation[0] == (
        "- README simplified: configuration, advanced usage and development "
        "details moved to the manual."
    ), documentation


# --- SC2: link block ----------------------------------------------------


def test_link_block_targets_v1_0_0() -> None:
    lines = _changelog_lines()
    unreleased = [line for line in lines if line.startswith("[Unreleased]:")]
    assert unreleased == [f"[Unreleased]: {REPO_URL}/compare/v1.0.0...HEAD"]
    tag_1_0_0 = f"[1.0.0]: {REPO_URL}/releases/tag/v1.0.0"
    tag_0_10_0 = f"[0.10.0]: {REPO_URL}/releases/tag/v0.10.0"
    assert tag_1_0_0 in lines
    assert lines.index(tag_1_0_0) + 1 == lines.index(tag_0_10_0)


# --- SC1: the release-notes extraction ----------------------------------


def test_extracted_1_0_0_release_notes_name_the_breaking_changes() -> None:
    result = subprocess.run(
        [sys.executable, str(EXTRACT_SCRIPT), "1.0.0"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert result.returncode == 0, result.stderr
    for fragment in (
        "typst_template_package",
        "typst_use_mitex",
        "typst_package_imports",
        "compile_typst_to_pdf",
        "#194",
    ):
        assert fragment in result.stdout, fragment
    assert "Planned for Future Releases" not in result.stdout
