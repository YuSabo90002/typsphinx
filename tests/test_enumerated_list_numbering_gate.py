"""
Regression gate for enumerated lists losing their start number and numbering
style (issue #271).

visit_enumerated_list() emitted a bare enum( and ignored the docutils start,
enumtype, prefix and suffix attributes, so every enumerated list rendered as
1., 2., 3. in the PDF. The fix maps those attributes onto Typst start and
numbering arguments, while a plain 1. list keeps the bare enum(.
"""

import subprocess
import sys
from pathlib import Path

import pytest

try:
    import typst  # noqa: F401

    TYPST_AVAILABLE = True
except ImportError:
    TYPST_AVAILABLE = False

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "enumerated_list_numbering_gate"


def _build(builder: str, build_dir: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "sphinx",
            "-b",
            builder,
            str(FIXTURE_DIR),
            str(build_dir),
        ],
        capture_output=True,
        text=True,
    )


def test_typst_output_carries_start_and_numbering(tmp_path):
    result = _build("typst", tmp_path / "_build")
    assert result.returncode == 0, result.stderr
    typ = (tmp_path / "_build" / "index.typ").read_text(encoding="utf-8")
    assert 'enum(start: 3, numbering: "A.", {' in typ
    assert 'enum(start: 5, numbering: "1)", {' in typ
    assert 'enum(start: 4, numbering: "i.", {' in typ
    assert 'enum(start: 3, numbering: "(1)", {' in typ
    assert 'enum(start: 3, numbering: "I.", {' in typ
    # A plain "1." list is emitted exactly as before.
    assert "\nenum({" in typ


@pytest.mark.skipif(not TYPST_AVAILABLE, reason="typst-py is required")
def test_pdf_shows_start_number_and_numbering_style(tmp_path):
    result = _build("typstpdf", tmp_path / "_build")
    assert result.returncode == 0, result.stderr
    pypdf = pytest.importorskip("pypdf")
    pdf = tmp_path / "_build" / "manual.pdf"
    text = "\n".join(page.extract_text() for page in pypdf.PdfReader(str(pdf)).pages)
    lines = [line.strip() for line in text.splitlines()]
    for expected in (
        "C. gamma",
        "D. delta",
        "5) five",
        "6) six",
        "iv. four",
        "v. five",
        "(3) three",
        "(4) four",
        "1. one",
        "2. two",
        "III. three",
        "IV. four",
    ):
        assert expected in lines, expected + " missing from PDF text:\n" + text
