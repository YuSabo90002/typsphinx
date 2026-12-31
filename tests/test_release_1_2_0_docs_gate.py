"""
Release-prep gate for 1.2.0.

It pins the current version (``pyproject.toml``, ``uv.lock``, README.md), the
``## [Unreleased]`` and ``## [1.2.0]`` sections of CHANGELOG.md, its link block, and the
release notes that ``release.yml`` takes from it. These tests only read files.

The date check uses ``git log``. It skips without git and in a shallow checkout, and
falls back to today's date while the heading is not yet committed.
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
EXTRACT_SCRIPT = REPO_ROOT / "scripts" / "extract_changelog_section.py"

REPO_URL = "https://github.com/YuSabo90002/typsphinx"

# Issues that 1.2.0 closes, and #284, which its section names as still open.
ISSUES = {
    269,
    270,
    271,
    272,
    273,
    277,
    278,
    279,
    283,
    285,
    287,
    293,
    295,
    299,
    302,
    306,
}
OPEN_ISSUES = {284}

_SECTION_RE = re.compile(r"^## \[")
_HEADING_1_2_0_RE = re.compile(r"^## \[1\.2\.0\] - (\d{4}-\d{2}-\d{2})$")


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


def _section_1_2_0() -> list[str]:
    return _section(lambda line: line.startswith("## [1.2.0]"))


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


def test_version_is_1_2_0() -> None:
    project = tomllib.loads(_read(REPO_ROOT / "pyproject.toml"))["project"]
    assert project["version"] == "1.2.0"
    lock = tomllib.loads(_read(REPO_ROOT / "uv.lock"))
    versions = [pkg["version"] for pkg in lock["package"] if pkg["name"] == "typsphinx"]
    assert versions == ["1.2.0"], versions
    statuses = re.findall(r"^\*\*Status\*\*: .*", _read(REPO_ROOT / "README.md"), re.M)
    assert statuses == ["**Status**: Stable (v1.2.0) - Production ready"]


def test_unreleased_keeps_the_planned_items() -> None:
    section = _section(lambda line: line == "## [Unreleased]")
    planned = _subsection(section, "### Planned for Future Releases")
    assert [line for line in planned if line] == [
        "- Pre-commit hooks",
        "- Additional Typst Universe template integration",
    ]


def test_1_2_0_sits_between_unreleased_and_1_1_0() -> None:
    headings = [line for line in _changelog_lines() if _SECTION_RE.match(line)]
    assert headings[0] == "## [Unreleased]", headings[:3]
    assert _HEADING_1_2_0_RE.match(headings[1]), headings[:3]
    assert headings[2].startswith("## [1.1.0] - "), headings[:3]


def _git(*args: str) -> str:
    return subprocess.run(
        ["git", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout.strip()


def test_1_2_0_date_is_release_prep_commit_date() -> None:
    heading = _section_1_2_0()[0]
    match = _HEADING_1_2_0_RE.match(heading)
    assert match, f"1.2.0 heading is not '## [1.2.0] - YYYY-MM-DD': {heading!r}"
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


def test_1_2_0_lead_says_what_can_change() -> None:
    lead = _lead_paragraph(_section_1_2_0())
    for fragment in (
        "`conf.py` can stay as it is",
        "the first section is now 1, not 2",
        "the PDF gets an index at the end",
        "external links are blue and underlined",
        "Page breaks can move",
        "A PDF build can fail where it passed before",
        "If your template is a copy of the default template",
    ):
        assert fragment in lead, (fragment, lead)


def test_1_2_0_holds_its_entries() -> None:
    section = _section_1_2_0()
    headings = [line for line in section if line.startswith("### ")]
    assert headings == ["### Added", "### Fixed"]
    counts = [len(_entries(_subsection(section, heading))) for heading in headings]
    assert counts == [4, 11]


def test_1_2_0_credits_its_contributors() -> None:
    text = "\n".join(_section_1_2_0())
    for name, pull in (("sunxiuguo", 297), ("DBrotkatze", 281), ("zimiDev", 280)):
        assert f"[@{name}](https://github.com/{name})" in text, name
        assert f"[#{pull}]({REPO_URL}/pull/{pull})" in text, pull


def test_1_2_0_links_its_issues() -> None:
    text = "\n".join(_section_1_2_0())
    links = re.findall(rf"\[#(\d+)\]\({re.escape(REPO_URL)}/issues/(\d+)\)", text)
    assert all(label == target for label, target in links), links
    assert {int(label) for label, _ in links} == ISSUES | OPEN_ISSUES


def test_link_block_targets_v1_2_0() -> None:
    lines = _changelog_lines()
    unreleased = [line for line in lines if line.startswith("[Unreleased]:")]
    assert unreleased == [f"[Unreleased]: {REPO_URL}/compare/v1.2.0...HEAD"]
    index = lines.index(f"[1.2.0]: {REPO_URL}/releases/tag/v1.2.0")
    assert lines[index + 1] == f"[1.1.0]: {REPO_URL}/releases/tag/v1.1.0"


def test_extracted_1_2_0_release_notes_are_the_section() -> None:
    result = subprocess.run(
        [sys.executable, str(EXTRACT_SCRIPT), "1.2.0"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "\n".join(_section_1_2_0()[1:]).strip()
