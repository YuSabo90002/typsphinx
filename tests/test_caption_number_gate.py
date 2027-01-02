"""
Gate for the captions of figures, tables and code blocks: ``numfig_secnum_depth`` and
``numfig_format`` (#284).

The gate reads the PDFs. The number of the section is that of the heading in the PDF, and
the rules of a template are stronger.
"""

import base64
import re
import subprocess
import sys
from types import SimpleNamespace

import pytest

from typsphinx.captions import caption_format, render_caption_rules
from typsphinx.typst_style import render_style

typst = pytest.importorskip("typst")
pypdf = pytest.importorskip("pypdf")

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6"
    "kgAAAABJRU5ErkJggg=="
)

LISTS = "".join(
    f"outline(title: none, target: figure.where(kind: {kind}))\n"
    for kind in ("image", "table", "raw")
)

RESETS = """\
show heading.where(level: 2): it => {
  for kind in (image, table, raw) { counter(figure.where(kind: kind)).update(0) }
  it
}
"""

#: The rules in the template of each PDF.
TEMPLATES = {
    "default": 'set heading(numbering: "1.1")',
    "lists": f'set heading(numbering: "1.1")\n{LISTS}',
    "plain": "",
    "words": """set heading(numbering: (..n) => if n.pos().len() > 1 {
        "Chapter " + numbering("1.a:", ..n.pos().slice(1)) })""",
    "ideographs": 'set heading(numbering: "一、")',
    "numbering": 'set heading(numbering: "1.1")\nset figure(numbering: "I")',
    "supplement": 'set heading(numbering: "1.1")\nset figure(supplement: [Own])',
    "tables": """set heading(numbering: "1.1")
        show figure.where(kind: table): set figure(numbering: "I", supplement: [Own])""",
    "resets": f'set heading(numbering: "1.1")\n{RESETS}',
    "caption": """set heading(numbering: "1.1")
        show figure.caption: it => context [
          #it.supplement #it.counter.display(it.numbering)#it.separator#it.body]""",
}


def items(name: str) -> str:
    return f"""
.. figure:: dot.png
   :name: {name}-fig

   {name}fig

.. table:: {name}tab
   :name: {name}-tab

   == ==
   a  b
   == ==

.. code-block:: c
   :caption: {name}code
   :name: {name}-code

   x;

"""


SOURCES = {
    "index": "Title\n=====\n" + items("zero") + "\n.. toctree::\n\n   one\n   two\n",
    "one": "One\n===\n" + items("a") + "Sub\n---\n" + items("b"),
    "two": "Two\n===\n"
    + items("c")
    + """
.. figure:: dot.png

   outerfig

   .. table:: innertab

      == ==
      a  b
      == ==

   .. figure:: dot.png

      innerfig

| see :numref:`b-fig`, :numref:`c-tab`, :numref:`c-code`, :numref:`only %s <c-fig>` end
""",
}


@pytest.fixture(scope="module")
def build(tmp_path_factory):
    """Build the PDFs of the named templates and return the text of each."""

    def run(conf: str, *names: str) -> dict[str, str]:
        source = tmp_path_factory.mktemp("captions")
        for name, text in SOURCES.items():
            (source / f"{name}.rst").write_text(text, encoding="utf-8")
        (source / "dot.png").write_bytes(PNG)
        for name in names:
            (source / f"_{name}").mkdir()
            (source / f"_{name}/t.typ").write_text(
                '#let project(title: "", authors: (), date: none, body, ..rest) = {\n'
                f"{TEMPLATES[name]}\nbody\n}}\n",
                encoding="utf-8",
            )
        templates = {name: {"template": f"_{name}/t.typ"} for name in names}
        documents = [("index", name, "T", "g", name) for name in names]
        (source / "conf.py").write_text(
            'extensions = ["typsphinx"]\nlanguage = "en"\nnumfig = True\n'
            'exclude_patterns = ["_*"]\n'
            f"typst_document_templates = {templates!r}\n"
            f"typst_documents = {documents!r}\n{conf}",
            encoding="utf-8",
        )
        out = source / "_out"
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-W", "-b", "typstpdf", source, out],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert result.returncode == 0, result.stdout + result.stderr
        texts = {}
        for name in names:
            _, warnings = typst.compile_with_warnings(
                str(out / f"{name}.typ"), root=str(out)
            )
            assert [str(w) for w in warnings if "converge" in str(w)] == []
            pages = pypdf.PdfReader(out / f"{name}.pdf").pages
            text = " ".join(page.extract_text() for page in pages)
            texts[name] = re.sub(r"\s+", " ", text)
        return texts

    return run


@pytest.fixture(scope="module")
def texts(build):
    """All templates with the default values of Sphinx."""
    return build("", *TEMPLATES)


def check(text: str, *expected: str) -> None:
    for part in expected:
        assert part in text, text


def test_numbers_start_again_at_each_chapter(texts):
    check(
        texts["default"],
        "Fig. 1.1: zerofig",
        "Fig. 1.1.1: afig",
        "Table 1.1.1: atab",
        "Listing 1.1.1: acode",
        "Fig. 1.1.2: bfig",
        "Table 1.1.2: btab",
        "Listing 1.1.2: bcode",
        "Fig. 1.2.1: cfig",
        "Table 1.2.1: ctab",
        "Listing 1.2.1: ccode",
        "see Fig. 1.1.2, Table 1.2.1, Listing 1.2.1, only 1.2.1 end",
    )


def test_figures_in_a_legend(texts):
    check(
        texts["default"],
        "Fig. 1.2.2: outerfig",
        "Table 1.2.2: innertab",
        "Fig. 1.2.3: innerfig",
    )


def test_a_template_that_writes_the_captions(texts):
    """Typst itself gives such a caption the last number in front of it."""
    check(texts["caption"], "Fig. 1.1.2: bfig", "Table 1.2.1: ctab", "Fig. 1.2.3: in")


def test_lists_have_the_same_numbers(texts):
    text = texts["lists"]
    for entry in ("Fig. 1.1.2 bfig", "Table 1.2.1 ctab", "Listing 1.2.1 ccode"):
        check(text, entry, re.sub(r" (\w+)$", r": \1", entry))


def test_the_number_is_that_of_the_heading(texts):
    """Without its words and punctuation, and without one if the headings have none."""
    check(texts["plain"], "Fig. 1: zerofig", "Fig. 2: afig", "Fig. 4: cfig")
    check(texts["plain"], "see Fig. 3, Table 4, Listing 4, only 4 end")
    check(texts["words"], "Chapter 2: Two", "Fig. 1: zerofig", "Fig. 2.1: cfig")
    check(texts["words"], "see Fig. 1.2, Table 2.1, Listing 2.1, only 2.1 end")
    check(texts["ideographs"], "Fig. 1.1.2: bfig", "Fig. 1.2.1: cfig")


def test_the_rules_of_a_template_win(texts):
    check(texts["numbering"], "Fig. I: zerofig", "Fig. III: bfig", "see Fig. III, ")
    check(texts["supplement"], "Own 1.1.2: bfig", "Own 1.2.1: ctab", "see Fig. 1.1.2")
    check(texts["tables"], "Fig. 1.1.2: bfig", "Own III: btab", "Table IV, Listing")


def test_a_template_that_resets_the_counters(texts):
    check(texts["resets"], "Fig. 1.1: zerofig", "Fig. 1.1.1: afig", "Fig. 1.1.2: bfig")
    check(texts["resets"], "Table 1.2.1: ctab", "Fig. 1.2.3: innerfig")


@pytest.mark.parametrize(
    ("depth", "zero", "first", "second"),
    [
        ("0", "1", "2", "3"),
        ("2", "1.1", "1.1.1", "1.1.1.1"),
        ("None", "1.1", "1.1.1", "1.1.1.1"),
    ],
)
def test_depth(build, depth, zero, first, second):
    text = build(f"numfig_secnum_depth = {depth}\n", "default")["default"]
    check(text, f"Fig. {zero}: zerofig", f"Fig. {first}: afig", f"Fig. {second}: bfig")
    check(text, f"see Fig. {second}, ")


def test_formats(build):
    """A text that touches the number, or stands behind it, stays there."""
    formats = {"figure": "Abb.%s", "table": '%s. "áb\\', "code-block": "Code %s"}
    found = build(f"numfig_format = {formats!r}\n", "default", "numbering", "lists")
    check(
        found["default"], "Abb.1.1.2: bfig", '1.2.1. "áb\\: ctab', "Code 1.2.1: ccode"
    )
    check(found["default"], 'see Abb.1.1.2, 1.2.1. "áb\\, Code 1.2.1, only 1.2.1 end')
    check(found["numbering"], "Abb. III: bfig")
    check(found["lists"], "Abb.1.1.2 bfig")


def test_split_of_the_format():
    def split(text):
        return tuple(caption_format(SimpleNamespace(numfig_format={"f": text}), "f"))

    assert split("Fig. %s") == ("Fig.", "", "")
    assert split("图%s") == ("", "图", "")
    assert split("%s. ábra") == ("", "", ". ábra")
    assert split("100%% %s") == ("100%", "", "")
    assert split("Nothing") == ("", "Nothing", "")
    assert split("") == split(None) == ("", "", "")


def test_nothing_is_written_without_numfig():
    assert render_caption_rules(SimpleNamespace(numfig=False)) == ""
    assert "caption" not in render_style()
