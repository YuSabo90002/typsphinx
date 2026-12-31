"""The TOC has one title, without a section number (#293, #299).

As in Sphinx's LaTeX output (``LaTeXBuilder.get_contentsname()``), the title is the
caption of the first toctree, also if there are several toctrees (#300).
"""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("typst")
pypdf = pytest.importorskip("pypdf")

DOCS_TEMPLATE = Path(__file__).parent.parent / "docs/source/_typst/custom_template.typ"


@pytest.mark.parametrize("template", ["default", "docs"])
@pytest.mark.parametrize(
    "captions, language, expected",
    [
        ([None], "en", "Contents"),
        (["Guide"], "en", "Guide"),
        (["Getting Started", "User Guide"], "en", "Getting Started"),
        ([None, "User Guide"], "en", "Contents"),
        (["Guide"], "de", "Guide"),
        ([], "en", "Contents"),
        ([], "de", "Inhaltsverzeichnis"),
    ],
)
def test_outline_title(tmp_path, template, captions, language, expected):
    source = tmp_path / "source"
    source.mkdir()
    output = tmp_path / "out"
    conf = (
        'extensions = ["typsphinx"]\n'
        'typst_documents = [("index", "manual", "Title", "Author")]\n'
        f"language = {language!r}\n"
    )
    if template == "docs":
        (source / "_typst").mkdir()
        shutil.copy(DOCS_TEMPLATE, source / "_typst")
        conf += f'typst_template = "_typst/{DOCS_TEMPLATE.name}"\n'
    (source / "conf.py").write_text(conf, encoding="utf-8")
    rst = "Top\n===\n\nText.\n"
    for number, caption in enumerate(captions, 1):
        rst += "\n.. toctree::\n"
        if caption:
            rst += f"   :caption: {caption}\n"
        rst += f"\n   page{number}\n"
        (source / f"page{number}.rst").write_text(
            f"Child {number}\n=======\n\nBody {number}.\n", encoding="utf-8"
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
    for number, caption in enumerate(captions, 1):
        assert outline[1 + number].startswith(f"1.{number} Child {number} ")
        assert f"1.{number} Child {number}" in body
        assert f"Body {number}." in body
        assert caption == expected or caption not in outline
