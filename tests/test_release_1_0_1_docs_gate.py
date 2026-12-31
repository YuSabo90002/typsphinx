"""
Release-prep gate for 1.0.1.

It pins the historical 1.0.1 release: the ``## [1.0.1]`` section of CHANGELOG.md, its
tag link, and the release notes that ``release.yml`` takes from it. The checks of the
current version and of ``## [Unreleased]`` are in ``tests/test_release_1_2_0_docs_gate.py``.
These tests only read files. One more test builds the spellings of raw Typst that the
1.0.1 section recommends.

The date check uses ``git log``. It skips without git and in a shallow checkout, and
falls back to today's date while the heading is not yet committed.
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

# The topics under "### Fixed" with their number of entries.
TOPICS = {
    "#### Images and diagrams": 6,
    "#### Tables": 2,
    "#### Footnotes, citations and references": 7,
    "#### Inline markup and admonitions": 4,
    "#### Code and literals": 3,
    "#### Lists, terms and fields": 5,
}

# Issues that 1.0.1 fixes, and #243, which it names as a known limit.
ISSUES = {235, 236, 237, 238, 243, 245, 246, 247, 249, 250}

_SECTION_RE = re.compile(r"^## \[")
_HEADING_1_0_1_RE = re.compile(r"^## \[1\.0\.1\] - (\d{4}-\d{2}-\d{2})$")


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


def _section_1_0_1() -> list[str]:
    return _section(lambda line: line.startswith("## [1.0.1]"))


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


def test_1_0_1_sits_directly_above_1_0_0() -> None:
    _, end = _section_bounds(lambda line: line.startswith("## [1.0.1]"))
    assert _changelog_lines()[end].startswith("## [1.0.0] - ")


def _git(*args: str) -> str:
    return subprocess.run(
        ["git", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout.strip()


def test_1_0_1_date_is_release_prep_commit_date() -> None:
    heading = _section_1_0_1()[0]
    match = _HEADING_1_0_1_RE.match(heading)
    assert match, f"1.0.1 heading is not '## [1.0.1] - YYYY-MM-DD': {heading!r}"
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


def test_1_0_1_lead_says_what_can_change() -> None:
    lead = _lead_paragraph(_section_1_0_1())
    for fragment in (
        "`conf.py` can stay as it is",
        "page breaks",
        "Footnote numbers",
        "can now abort the PDF build",
        "raw Typst that starts with `#`",
        "formulas with unknown LaTeX commands",
        "links to a target that is not in the PDF",
        "missing image files",
        "images in running text that Typst cannot read",
    ):
        assert fragment in lead, (fragment, lead)


def test_1_0_1_names_the_errors_that_can_appear_now() -> None:
    text = " ".join(" ".join(_section_1_0_1()).split())
    for error in (
        "``the character `#` is not valid in code``: ",
        "`unknown command`: ",
        "`label ... does not exist`: ",
        "`file not found`: ",
        "`unknown image format` for BMP, TIFF and ICO files",
        "`failed to decode image` for damaged files",
    ):
        assert error in text, error


def test_1_0_1_groups_every_fix_by_topic() -> None:
    section = _section_1_0_1()
    assert [line for line in section if line.startswith("### ")] == [
        "### Fixed",
        "### Documentation",
    ]
    counts: dict[str, int] = {}
    topic = "(no topic)"
    for line in _subsection(section, "### Fixed"):
        if line.startswith("#### "):
            topic = line
        elif line.startswith("- "):
            counts[topic] = counts.get(topic, 0) + 1
    assert list(counts.items()) == list(TOPICS.items())


def test_1_0_1_links_its_issues() -> None:
    text = "\n".join(_section_1_0_1())
    links = re.findall(rf"\[#(\d+)\]\({re.escape(REPO_URL)}/issues/(\d+)\)", text)
    assert all(label == target for label, target in links), links
    assert {int(label) for label, _ in links} == ISSUES


def test_1_0_1_names_the_diagram_guide() -> None:
    documentation = _entries(_subsection(_section_1_0_1(), "### Documentation"))
    assert len(documentation) == 1, documentation
    assert documentation[0].startswith("- The Diagrams page of the user guide")


def test_link_block_keeps_v1_0_1_tag_link() -> None:
    lines = _changelog_lines()
    index = lines.index(f"[1.0.1]: {REPO_URL}/releases/tag/v1.0.1")
    assert lines[index + 1] == f"[1.0.0]: {REPO_URL}/releases/tag/v1.0.0"


def test_extracted_1_0_1_release_notes_are_the_section() -> None:
    result = subprocess.run(
        [sys.executable, str(EXTRACT_SCRIPT), "1.0.1"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "\n".join(_section_1_0_1()[1:]).strip()


def test_recommended_spellings_of_raw_typst_build(tmp_path: Path) -> None:
    """The spellings from the changelog run in a caption, a literal block and acks."""
    pytest.importorskip("typst")
    pypdf = pytest.importorskip("pypdf")
    spellings = ("text(red)[Note]", "[#text(red)[Note]]")
    section = "\n".join(_section_1_0_1())
    for spelling in spellings:
        assert f"`{spelling}`" in section, spelling

    source = tmp_path / "source"
    source.mkdir()
    (source / "conf.py").write_text(
        'project = "gate"\nauthor = "gate"\nextensions = ["typsphinx"]\n',
        encoding="utf-8",
    )
    blocks = [".. role:: typ(raw)\n   :format: typst", "Gate\n===="]
    # "*Note*" has no spelling without brackets.
    for number, spelling in enumerate((*spellings, "[*Note*]")):
        raw = f":typ:`{spelling}`"
        blocks += [
            f".. |raw{number}| raw:: typst\n\n   {spelling}",
            f".. code-block:: text\n   :caption: Caption {raw} end\n\n   body",
            f".. parsed-literal::\n\n   literal {raw} and |raw{number}| end",
            f".. acks::\n\n   * Ann {raw} end\n   * Bob",
        ]
    (source / "index.rst").write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-b", "typstpdf", str(source), str(tmp_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr

    (pdf,) = tmp_path.glob("*.pdf")
    pages = pypdf.PdfReader(pdf).pages
    text = " ".join(" ".join(page.extract_text() for page in pages).split())
    assert text.count("Caption Note end") == 3, text
    assert text.count("literal Note and Note end") == 3, text
    assert text.count("Ann Note end, Bob.") == 3, text
