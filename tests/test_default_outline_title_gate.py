"""Default-template TOC title must not advance section numbering (#293)."""

import subprocess
import sys

import pytest

pytest.importorskip("typst")
pypdf = pytest.importorskip("pypdf")


@pytest.mark.parametrize(
    "toctree, caption, language, expected",
    [
        (True, None, "en", "Contents"),
        (True, "Guide", "en", "Guide"),
        (False, None, "en", "Contents"),
        (False, None, "de", "Inhaltsverzeichnis"),
    ],
)
def test_default_outline_title_is_unnumbered(
    tmp_path, toctree, caption, language, expected
):
    source = tmp_path / "source"
    source.mkdir()
    output = tmp_path / "out"
    (source / "conf.py").write_text(
        'extensions = ["typsphinx"]\n'
        'typst_documents = [("index", "manual", "Title", "Author")]\n'
        f"language = {language!r}\n",
        encoding="utf-8",
    )
    rst = "Top\n===\n\nText.\n"
    if toctree:
        rst += "\n.. toctree::\n"
        if caption:
            rst += f"   :caption: {caption}\n"
        rst += "\n   page\n"
        (source / "page.rst").write_text(
            "Child\n=====\n\nChild body.\n", encoding="utf-8"
        )
    (source / "index.rst").write_text(rst, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "-b", "typstpdf", source, output],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    pages = pypdf.PdfReader(output / "manual.pdf").pages
    assert len(pages) == 3
    outline = pages[1].extract_text().splitlines()
    assert outline[0] == expected
    assert outline[1].startswith("1 Top ")
    assert outline.count(expected) == 1
    body = pages[2].extract_text().splitlines()
    assert body[0] == "1 Top"
    if toctree:
        assert outline[2].startswith("1.1 Child ")
        assert "1.1 Child" in body
        assert "Child body." in body
