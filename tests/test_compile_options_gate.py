"""
Gate for the ``typst_compile_options`` config value (Issue #275).

The builds are real ``sys.executable -m sphinx`` subprocesses of a small
project, and the assertions read the PDF: the font it embeds, the standard it
declares and the text that depends on ``sys.inputs``. The font is made here, so
that no system has it installed.
"""

import os
import struct
import subprocess
import sys
from pathlib import Path

import pytest
from pypdf import PdfReader
from sphinx.errors import ExtensionError

from typsphinx.pdf import resolve_compile_options

FONT_FAMILY = "Typsphinx Gate"

TEMPLATE = f"""\
#let project(title: "", authors: (), body, ..args) = {{
  set document(title: title, author: authors)
  text(font: "{FONT_FAMILY}", fallback: false)[AAA]
  [Status: #sys.inputs.at("status", default: "unset")]
  body
}}
"""


def _make_font(family: str) -> bytes:
    """Return a TrueType font whose only letter, ``A``, is a square."""
    postscript = family.replace(" ", "")
    square = struct.pack(">hhhhh", 1, 100, 0, 600, 700)
    square += struct.pack(">HH", 3, 0) + b"\x01" * 4
    square += struct.pack(">8h", 100, 0, 500, 0, 0, 700, 0, -700)
    square += b"\0" * (-len(square) % 4)

    # Format 4: one segment for "A" (glyph 1) and the closing segment.
    segments = struct.pack(
        ">HHHHHHHHHhhHH", 4, 4, 1, 0, 65, 0xFFFF, 0, 65, 0xFFFF, 1 - 65, 1, 0, 0
    )
    subtable = struct.pack(">HHH", 4, 6 + len(segments), 0) + segments
    cmap = struct.pack(">HHHHL", 0, 1, 3, 1, 12) + subtable

    names = {1: family, 2: "Regular", 4: family, 6: postscript}
    records, strings = b"", b""
    for name_id, text in names.items():
        data = text.encode("utf-16-be")
        records += struct.pack(">6H", 3, 1, 0x409, name_id, len(data), len(strings))
        strings += data
    name = struct.pack(">HHH", 0, len(names), 6 + len(records)) + records + strings

    os2 = struct.pack(">HhHHH", 4, 700, 400, 5, 0) + b"\0" * 22 + b"\0" * 10
    os2 += struct.pack(">4L4s", 1, 0, 0, 0, b"NONE")
    os2 += struct.pack(">HHHhhhHH", 0x40, 65, 65, 800, -200, 0, 800, 200)
    os2 += struct.pack(">LLhhHHH", 1, 0, 500, 700, 0, 32, 1)

    tables = {
        b"OS/2": os2,
        b"cmap": cmap,
        b"glyf": square,
        b"head": struct.pack(
            ">LLLLHHQQhhhhHHhhh",
            *(0x10000, 0x10000, 0, 0x5F0F3CF5, 0, 1000, 0, 0),
            *(100, 0, 600, 700, 0, 8, 2, 1, 0),
        ),
        b"hhea": struct.pack(
            ">LhhhHhhhhhh8xhH", 0x10000, 800, -200, 0, 700, 100, 100, 600, 1, 0, 0, 0, 2
        ),
        b"hmtx": struct.pack(">HhHh", 700, 0, 700, 100),
        b"loca": struct.pack(">LLL", 0, 0, len(square)),
        b"maxp": struct.pack(">L14H", 0x10000, 2, 4, 1, 0, 0, 1, *([0] * 8)),
        b"name": name,
        b"post": struct.pack(">LLhhLLLLL", 0x30000, 0, -100, 50, 0, 0, 0, 0, 0),
    }
    directory, body = b"", b""
    offset = 12 + 16 * len(tables)
    for tag, data in tables.items():
        padded = data + b"\0" * (-len(data) % 4)
        checksum = sum(struct.unpack(f">{len(padded) // 4}L", padded)) & 0xFFFFFFFF
        directory += struct.pack(">4sLLL", tag, checksum, offset + len(body), len(data))
        body += padded
    return struct.pack(">LHHHH", 0x10000, len(tables), 128, 3, 32) + directory + body


@pytest.fixture
def project(tmp_path: Path) -> Path:
    src = tmp_path / "src"
    (src / "_templates").mkdir(parents=True)
    (src / "_templates" / "gate.typ").write_text(TEMPLATE, encoding="utf-8")
    (src / "_fonts" / "nested").mkdir(parents=True)
    (src / "_fonts" / "nested" / "gate.ttf").write_bytes(_make_font(FONT_FAMILY))
    (src / "index.rst").write_text("Title\n=====\n\nBody.\n", encoding="utf-8")
    return src


def _build(
    src: Path,
    options: object,
    builder: str = "typstpdf",
    template: str | None = "_templates/gate.typ",
) -> tuple[subprocess.CompletedProcess[str], Path]:
    (src / "conf.py").write_text(
        'project = "Gate"\nauthor = "Author"\nextensions = ["typsphinx"]\n'
        'typst_documents = [("index", "gate", "Gate", "Author")]\n'
        f"typst_template = {template!r}\n"
        f"typst_compile_options = {options!r}\n",
        encoding="utf-8",
    )
    out = src.parent / "out"
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-b", builder, str(src), str(out)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=dict(os.environ, LC_ALL="C", PYTHONIOENCODING="utf-8"),
    )
    return result, out


def _build_pdf(src: Path, options: object) -> PdfReader:
    result, out = _build(src, options)
    assert result.returncode == 0, result.stdout + result.stderr
    return PdfReader(out / "gate.pdf")


def _font_names(reader: PdfReader) -> set[str]:
    return {
        font.get_object()["/BaseFont"].partition("+")[2]
        for page in reader.pages
        for font in page["/Resources"]["/Font"].values()
    }


def test_options_reach_the_pdf_and_a_change_takes_effect(project: Path) -> None:
    plain = _build_pdf(project, {})
    assert not any("TypsphinxGate" in name for name in _font_names(plain))
    assert "Status: unset" in plain.pages[0].extract_text()
    assert "/Metadata" not in plain.root_object or (
        b"pdfaid" not in plain.root_object["/Metadata"].get_data()
    )

    # The second build has the same output directory.
    reader = _build_pdf(
        project,
        {
            "font_paths": ["_fonts"],
            "ignore_system_fonts": True,
            "pdf_standards": ["a-2b"],
            "sys_inputs": {"status": "draft"},
        },
    )
    assert any("TypsphinxGate" in name for name in _font_names(reader))
    assert "Status: draft" in reader.pages[0].extract_text()
    metadata = reader.root_object["/Metadata"].get_data()
    assert b"<pdfaid:part>2</pdfaid:part>" in metadata
    assert b"<pdfaid:conformance>B</pdfaid:conformance>" in metadata


@pytest.mark.parametrize("standard", ["a-2b", "ua-1"])
def test_default_template_meets_the_standard(project: Path, standard: str) -> None:
    result, out = _build(project, {"pdf_standards": [standard]}, template=None)
    assert result.returncode == 0, result.stdout + result.stderr
    assert (out / "gate.pdf").is_file()


def test_unknown_standard_fails_the_build(project: Path) -> None:
    result, out = _build(project, {"pdf_standards": ["a-9"]})
    assert result.returncode != 0
    assert "a-9" in result.stderr
    assert not (out / "gate.pdf").exists()


def test_bad_value_stops_typstpdf_before_writing_but_not_typst(project: Path) -> None:
    options = {"font_paths": ["_missing"]}
    result, out = _build(project, options)
    assert result.returncode != 0
    assert "typst_compile_options['font_paths']" in result.stderr
    assert not list(out.rglob("*.typ"))

    result, out = _build(project, options, builder="typst")
    assert result.returncode == 0, result.stdout + result.stderr
    assert (out / "gate.typ").is_file()


def test_font_paths_start_at_the_source_directory(tmp_path: Path) -> None:
    src = tmp_path / "src"
    (src / "_fonts").mkdir(parents=True)
    other = tmp_path / "other"
    other.mkdir()
    options = resolve_compile_options(
        {"font_paths": ["_fonts", str(other), other]}, str(src)
    )
    assert options == {"font_paths": [str(src / "_fonts"), str(other), str(other)]}


@pytest.mark.parametrize(
    ("value", "named"),
    [
        (["_fonts"], "expected a dict"),
        ({"fonts": []}, "'fonts'"),
        ({"font_paths": "_fonts"}, "['font_paths']"),
        ({"font_paths": [1]}, "['font_paths']"),
        ({"font_paths": [""]}, "['font_paths']"),
        ({"font_paths": ["font.ttf"]}, "['font_paths']"),
        ({"ignore_system_fonts": "no"}, "['ignore_system_fonts']"),
        ({"pdf_standards": "a-2b"}, "['pdf_standards']"),
        ({"pdf_standards": [1.7]}, "['pdf_standards']"),
        ({"sys_inputs": ["draft"]}, "['sys_inputs']"),
        ({"sys_inputs": {"draft": True}}, "['sys_inputs']"),
        ({"sys_inputs": {1: "draft"}}, "['sys_inputs']"),
    ],
)
def test_invalid_value_is_refused(tmp_path: Path, value: object, named: str) -> None:
    (tmp_path / "font.ttf").write_bytes(b"")
    with pytest.raises(ExtensionError) as error:
        resolve_compile_options(value, str(tmp_path))
    assert str(error.value).startswith("typst_compile_options")
    assert named in str(error.value)
