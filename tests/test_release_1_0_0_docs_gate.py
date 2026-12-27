"""
Release-prep gate for 1.0.0 (M013 T002).

Reads files only -- no Sphinx build. It pins the historical 1.0.0 release. The
checks of the current version, of ``## [Unreleased]`` and of its compare link are
in ``tests/test_release_1_0_1_docs_gate.py``:

* the CHANGELOG section: ``## [1.0.0] - YYYY-MM-DD`` sits directly above
  ``## [0.10.0]``, opens with a lead paragraph naming the breaking changes and
  the migration guide, and holds its entries;
* the ``[1.0.0]`` tag link directly above ``[0.10.0]``;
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
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
CHANGELOG = REPO_ROOT / "CHANGELOG.md"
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


# --- the 1.0.0 section --------------------------------------------------


def test_1_0_0_sits_directly_above_0_10_0() -> None:
    _, end = _section_bounds(lambda line: line.startswith("## [1.0.0]"))
    assert _changelog_lines()[end].startswith("## [0.10.0] - ")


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


# --- link block ---------------------------------------------------------


def test_link_block_keeps_v1_0_0_tag_link() -> None:
    lines = _changelog_lines()
    tag_1_0_0 = f"[1.0.0]: {REPO_URL}/releases/tag/v1.0.0"
    tag_0_10_0 = f"[0.10.0]: {REPO_URL}/releases/tag/v0.10.0"
    assert tag_1_0_0 in lines
    assert lines.index(tag_1_0_0) + 1 == lines.index(tag_0_10_0)


# --- the release-notes extraction ---------------------------------------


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
