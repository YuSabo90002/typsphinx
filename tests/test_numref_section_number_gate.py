"""
Gate for the number in ``:numref:`` to a section (#285).

The gate reads the PDFs: the number is that of the heading in the same PDF, whatever
number Sphinx has for the section.
"""

import re
import subprocess
import sys

import pytest

pytest.importorskip("typst")
pypdf = pytest.importorskip("pypdf")

#: The heading numbering of the templates.
NUMBERINGS = {
    "dot": '"1.1."',
    "function": '(..n) => numbering("(A.1)", ..n)',
    "none": "none",
    "shallow": '(..n) => if n.pos().len() < 3 { numbering("1.1", ..n) }',
    "content": "(..n) => [*#n.pos().len()*]",
}

CONF = f"""\
project = "gate"
author = "gate"
language = "en"
extensions = ["typsphinx"]
smartquotes = False
exclude_patterns = ["_*"]
typst_document_templates = {{
    name: {{"template": f"_{{name}}/{{name}}.typ"}} for name in {list(NUMBERINGS)}
}}
typst_documents = [("index", "a", "A", "gate"), ("other", "b", "B", "gate")] + [
    ("index", name, "A", "gate", name) for name in typst_document_templates
]
"""

TEMPLATE = """\
#let project(title: "", authors: (), date: none, body, ..rest) = {{
  set heading(numbering: {numbering})
  body
}}
"""

SOURCES = {
    "index": "A\n=\n\n.. toctree::\n   OPTION\n\n   one\n   two\n",
    "other": ":orphan:\n\nB\n=\n\n.. toctree::\n\n   two\n   only\n",
    "one": ".. _one:\n\nOne\n===\n\nFrom one :numref:`sec-install` end\n",
    "only": ".. _only:\n\nOnly\n====\n\nText.\n",
    "two": """\
.. _sec-two:

Two
===

.. _sec-install:

Install
-------

| plain :numref:`sec-install`, :numref:`sec-two` end
| old :numref:`P %s Q <sec-install>` end
| new :numref:`P {number} Q {name} <sec-install>` end
| name :numref:`only {name} <sec-install>` end
| other :numref:`only`, :numref:`one` end
""",
}

#: The option of the toctree: Sphinx numbers all sections, the top ones, or none.
OPTIONS = [":numbered:", ":numbered: 1", ":titlesonly:"]


@pytest.fixture(scope="module", params=OPTIONS)
def build(request, tmp_path_factory):
    source = tmp_path_factory.mktemp("numref")
    (source / "conf.py").write_text(CONF, encoding="utf-8")
    for name, text in SOURCES.items():
        text = text.replace("OPTION", request.param)
        (source / f"{name}.rst").write_text(text, encoding="utf-8")
    for name, numbering in NUMBERINGS.items():
        (source / f"_{name}").mkdir()
        (source / f"_{name}/{name}.typ").write_text(
            TEMPLATE.format(numbering=numbering), encoding="utf-8"
        )
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-b", "typstpdf", source, source / "out"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert result.returncode == 0, result.stderr
    assert "WARNING" not in result.stderr, result.stderr

    def text(name: str) -> str:
        reader = pypdf.PdfReader(source / "out" / f"{name}.pdf")
        pages = " ".join(page.extract_text() for page in reader.pages)
        return re.sub(r"\s+", " ", pages)

    return text


@pytest.mark.parametrize(
    "name, heading, two, install",
    [
        ("a", "2.2.1 Install", "2.2", "2.2.1"),
        ("b", "2.1.1 Install", "2.1", "2.1.1"),
        ("dot", "1.2.1. Install", "1.2", "1.2.1"),
        ("function", "(A.2.1) Install", "A.2", "A.2.1"),
        ("content", "3 Install", "2", "3"),
    ],
)
def test_number_of_the_heading(build, name, heading, two, install):
    text = build(name)
    assert heading in text
    assert f"plain Section {install}, Section {two} end" in text
    assert f"old P {install} Q end" in text
    assert f"new P {install} Q Install end" in text
    assert "name only Install end" in text
    if name != "b":
        assert f"From one Section {install} end" in text


@pytest.mark.parametrize("name", ["none", "shallow"])
def test_heading_without_number(build, name):
    """The title stands in, never the number that Sphinx has."""
    text = build(name)
    assert "plain Install, " in text
    assert "old Install end" in text


def test_section_in_another_pdf(build):
    """The title stands in, also for "One", which Sphinx numbers in ``index``."""
    assert "other Only, Section 2.1 end" in build("a")
    assert "other Section 2.2, One end" in build("b")
