"""
The examples of the documentation, built as a reader would copy them.

``EXAMPLES`` names each code block by its page, its section title, its language
and a text in it. The tests take the blocks out of the pages, put them into a
small project and build it with ``typstpdf``. A block that is gone, or that is
there twice, is an error.
"""

import os
import re
import subprocess
import sys
import textwrap
import unicodedata
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from PIL import Image
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
CONFIGURATION = "docs/source/user_guide/configuration.rst"
TEMPLATES = "docs/source/user_guide/templates.rst"
OUTPUT_LAYOUT = "docs/source/user_guide/output_layout.rst"
BUILDERS = "docs/source/user_guide/builders.rst"
BASIC = "docs/source/examples/basic.rst"
ADVANCED = "docs/source/examples/advanced.rst"
CHANGES = "docs/source/changelog.rst"
IEEE_README = "examples/charged-ieee/README.md"


class Example(NamedTuple):
    page: str
    section: str
    language: str
    #: A text that only this block of the section has.
    marker: str = ""


NODES = "Third-Party Extension Nodes"
MINIMAL = "Complete Basic Example"
GUIDE = "Migrating from 0.7.0 to 0.7.1"
EXAMPLES = {
    "function": Example(CONFIGURATION, "Template Function", "python", '"params"'),
    "mapping": Example(CONFIGURATION, "Template Parameter Mapping", "python"),
    "mapping-typ": Example(CONFIGURATION, "Template Parameter Mapping", "typst"),
    "package": Example(CONFIGURATION, "Template Package", "python"),
    "registry": Example(CONFIGURATION, "Per-Document Templates", "python", '"package"'),
    "native-math": Example(CONFIGURATION, "Native Typst Math", "rst"),
    "authors": Example(CONFIGURATION, "Detailed Author Structure", "python"),
    "complete": Example(CONFIGURATION, "Complete Example", "python"),
    "node-module": Example(CONFIGURATION, NODES, "python", "_ext/box.py"),
    "node-conf": Example(CONFIGURATION, NODES, "python", "# conf.py"),
    "node-rst": Example(CONFIGURATION, NODES, "rst"),
    "ieee": Example(TEMPLATES, "Configuration-Based Templates", "python"),
    "assets": Example(TEMPLATES, "Template Assets", "python"),
    "assets-typ": Example(TEMPLATES, "Template Assets", "typst"),
    "minimal": Example(TEMPLATES, "Minimal Template", "python"),
    "minimal-typ": Example(TEMPLATES, "Minimal Template", "typst"),
    "academic": Example(TEMPLATES, "Academic Paper Template", "python"),
    "academic-typ": Example(TEMPLATES, "Academic Paper Template", "typst"),
    "layout": Example(OUTPUT_LAYOUT, "Wrapper and Content Files", "python"),
    "builders": Example(BUILDERS, "Document Definitions", "python"),
    "math": Example(BASIC, "Adding Math", "rst"),
    "figure": Example(BASIC, "Images", "rst"),
    "project-tree": Example(BASIC, MINIMAL, "text"),
    "project-conf": Example(BASIC, MINIMAL, "python", "typst_documents"),
    "project-index": Example(BASIC, MINIMAL, "rst", "toctree"),
    "project-usage": Example(BASIC, MINIMAL, "rst", "Usage\n====="),
    "ieee-paper": Example(ADVANCED, "charged-ieee Template", "python"),
    "per-document": Example(ADVANCED, "Per-Document Templates", "python"),
    "citation": Example(ADVANCED, "Bibliographies", "rst"),
    "advanced-math": Example(ADVANCED, "Advanced Math", "rst"),
    "guide-authors": Example(CHANGES, GUIDE, "python", "# New way -- the same"),
    "guide-params": Example(CHANGES, GUIDE, "python", "# New way -- name every"),
    "approach1": Example(IEEE_README, "Configuration Example", "python"),
    "approach2": Example(IEEE_README, "Custom Template Example", "python"),
    "approach2-typ": Example(IEEE_README, "Custom Template Example", "typst"),
}


def _section(text: str, title: str) -> str:
    """The text below the heading *title*, up to the next heading."""
    if "\n```" in text:
        heading = re.compile(r"^#+ (?P<title>.+)\n", re.M)
        # A comment in a code block is no heading.
        outside = re.sub(r"(?ms)^```.*?^```", lambda m: "x" * len(m[0]), text)
    else:
        heading = re.compile(r"^(?P<title>\S.*)\n(?:=+|-+|~+|\^+)\n", re.M)
        outside = text
    found = list(heading.finditer(outside))
    places = [i for i, match in enumerate(found) if match["title"] == title]
    assert len(places) == 1, f"{len(places)} sections with the title {title!r}"
    following = found[places[0] + 1 :]
    end = following[0].start() if following else len(text)
    return text[found[places[0]].end() : end]


def _blocks(section: str, language: str) -> list[str]:
    """The code blocks of *language*, also those in a list."""
    fenced = re.findall(rf"(?ms)^```{language}\n(.*?)^```", section)
    directive = rf"^( *)\.\. code-block:: {language}\n((?:\n|\1 +\S.*\n)+)"
    indented = [body for _, body in re.findall(directive, section, re.M)]
    return [textwrap.dedent(block).strip("\n") + "\n" for block in fenced + indented]


def find(text: str, wanted: Example) -> str:
    """The one code block of *text* that *wanted* names."""
    blocks = [
        block
        for block in _blocks(_section(text, wanted.section), wanted.language)
        if wanted.marker in block
    ]
    assert len(blocks) == 1, f"{len(blocks)} blocks for {wanted}"
    return blocks[0]


def page(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def example(key: str) -> str:
    return find(page(EXAMPLES[key].page), EXAMPLES[key])


class Built(NamedTuple):
    out: Path
    pdfs: dict[str, PdfReader]

    @property
    def text(self) -> str:
        pages = [page for pdf in self.pdfs.values() for page in pdf.pages]
        return " ".join(" ".join(page.extract_text() for page in pages).split())


BASE_CONF = 'project = "Base"\nauthor = "Base Author"\nextensions = ["typsphinx"]\n'
#: With a toctree the wrapper passes more arguments to the template.
INDEX = "Main\n====\n\n.. toctree::\n\n   chapter\n\nMain text.\n"
CHAPTER = "Chapter\n=======\n\nChapter text.\n"


def build(
    tmp_path: Path,
    conf: str,
    files: dict[str, str] | None = None,
    *,
    builder: str = "typstpdf",
) -> Built:
    """Build a project; a warning is a failure."""
    source, out = tmp_path / "source", tmp_path / builder
    texts = {"conf.py": conf, **(files or {"index.rst": INDEX, "chapter.rst": CHAPTER})}
    for name, text in texts.items():
        (source / name).parent.mkdir(parents=True, exist_ok=True)
        (source / name).write_text(text, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-W", "--keep-going", "-E", "-b", builder]
        + [str(source), str(out)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "LC_ALL": "C", "PYTHONIOENCODING": "utf-8"},
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return Built(out, {pdf.stem: PdfReader(pdf) for pdf in out.rglob("*.pdf")})


def settings(conf: str) -> dict[str, Any]:
    values: dict[str, Any] = {}
    exec(BASE_CONF + conf, values)
    return values


@pytest.mark.parametrize("key", EXAMPLES)
def test_a_missing_example_is_an_error(key):
    """The gate must not pass with nothing to build."""
    wanted = EXAMPLES[key]
    text = page(wanted.page)
    first_line = find(text, wanted).splitlines()[0]
    section = _section(text, wanted.section)

    without_blocks = text.replace(
        section, section.replace("code-block::", "literal::").replace("```", "~~~")
    )
    assert first_line in without_blocks
    with pytest.raises(AssertionError, match="0 blocks"):
        find(without_blocks, wanted)
    with pytest.raises(AssertionError, match="2 blocks"):
        find(text.replace(section, section * 2), wanted)
    with pytest.raises(AssertionError, match="0 sections"):
        find(text.replace(wanted.section, "Another title"), wanted)


@pytest.mark.parametrize(
    ("key", "expected"),
    [
        ("function", ["My Paper", "Author Name", "This paper presents"]),
        ("package", ["My Paper", "Author Name"]),
        ("registry", ["My Paper", "Author Name"]),
        ("authors", ["My Paper", "Jane Smith", "Stanford"]),
        ("complete", ["My Documentation", "My Organization", "me@example.com"]),
        ("ieee", ["My Paper", "Author Name", "This paper presents"]),
        ("ieee-paper", ["Machine Learning Applications", "John Doe", "MIT"]),
        ("approach1", ["Machine Learning Applications", "John Doe", "MIT"]),
    ],
)
def test_ieee_configurations(tmp_path, key, expected):
    """The template function of a package gets every argument from ``params``."""
    conf = example(key)
    # ``params`` replaces ``typst_elements``, so an example must not have both.
    assert "typst_elements" not in settings(conf)

    text = build(tmp_path, BASE_CONF + conf).text
    for part in [*expected, "Main text.", "Chapter text."]:
        assert part in text
    # What charged-ieee prints without a title.
    assert "Paper Title" not in text


#: The template of the reader in the migration guide.
OWN_TEMPLATE = """\
#let project(
  title: "", subtitle: none, authors: (), date: none, toctree_maxdepth: 2,
  toctree_numbered: false, toctree_caption: "Contents", papersize: "a4",
  fontsize: 11pt, lang: "en", body
) = {
  set page(paper: papersize)
  set text(size: fontsize, lang: lang)
  [#title #subtitle #date]
  for author in authors {
    if type(author) == str [Name: #author] else [#author.name, #author.organization]
  }
  body
}
"""
LONE_INDEX = {"index.rst": "Main\n====\n\nMain text.\n"}


@pytest.mark.parametrize(
    ("key", "template", "expected"),
    [
        ("mapping", "mapping-typ", ["Base", "Base Author", "Version 2.5"]),
        ("minimal", "minimal-typ", ["Minimal Report"]),
        (
            "academic",
            "academic-typ",
            ["A Study of Typst Templates", "Alice Smith, Bob Jones"]
            + ["Abstract: This paper examines", "Keywords: Typst, Sphinx, Templates"],
        ),
        ("approach2", "approach2-typ", ["Base Author", "Computer Science"]),
        ("guide-authors", None, ["John Doe, MIT"]),
        ("guide-params", None, ["My Document A Technical Report", "Name: John Doe"]),
    ],
)
def test_configurations_with_a_template_of_their_own(tmp_path, key, template, expected):
    conf = example(key)
    # Without the setting the build uses the default template, as for a reader.
    path = settings(conf).get("typst_template", "_typst/unused.typ")
    files = {path: example(template) if template else OWN_TEMPLATE, **LONE_INDEX}

    text = build(tmp_path, BASE_CONF + 'release = "2.5"\n' + conf, files).text
    for part in [*expected, "Main text."]:
        assert part in text


def test_template_assets(tmp_path):
    """Images and the font of the template reach the PDF."""
    conf, template = example("assets"), example("assets-typ")
    path = settings(conf)["typst_template"]
    bundle = (tmp_path / "source" / path).parent
    (bundle / "icons").mkdir(parents=True)
    Image.new("RGB", (40, 20), "red").save(bundle / "logo.png")
    icon = '<svg xmlns="http://www.w3.org/2000/svg" width="9" height="9"/>'
    (bundle / "icons" / "icon.svg").write_text(icon, encoding="utf-8")

    files = {path: template, "index.rst": INDEX, "chapter.rst": CHAPTER}
    built = build(tmp_path, BASE_CONF + conf, files)
    first = built.pdfs["base"].pages[0]
    assert len(first.images) == 1
    fonts = [str(font.get_object()["/BaseFont"]) for font in _fonts(first)]
    families = re.findall(r'font: "(.+?)"', template)
    assert families
    for family in families:
        assert any(family.replace(" ", "") in font for font in fonts), fonts
    assert "icon.svg" in template
    assert "fonts/" not in page(TEMPLATES)


def _fonts(pdf_page: Any) -> list[Any]:
    return list(pdf_page["/Resources"]["/Font"].values())


def test_output_layout(tmp_path):
    """The files that the page names, and the sentence on the fifth element."""
    conf = example("layout")
    files = {"index.rst": "Main\n====\n\nMain text.\n"}
    built = build(tmp_path, BASE_CONF + conf, files, builder="typst")
    names = {file.relative_to(built.out).as_posix() for file in built.out.rglob("*.*")}
    typ = {name for name in names if name.endswith(".typ")}
    template = "_template/typst/base.typ"
    generated = {f"_typsphinx/{name}.typ" for name in ("deps", "index", "style")}
    assert typ == {"manual.typ", "index.typ", template} | generated

    section = " ".join(
        _section(page(OUTPUT_LAYOUT), "Wrapper and Content Files").split()
    )
    assert [len(entry) for entry in settings(conf)["typst_documents"]] == [5]
    assert 'fifth element names the reserved ``"typst"`` key' in section

    section = " ".join(_section(page(BUILDERS), "Document Definitions").split())
    entries = settings(example("builders"))["typst_documents"]
    assert [entry[4] for entry in entries] == ["typst", "typst"]
    assert 'name the same registry key, the reserved ``"typst"``' in section


def test_documents_with_markup(tmp_path):
    """Math, a figure and a citation: a wrong one prints other text, unnoticed."""
    keys = ["math", "advanced-math", "native-math", "figure", "citation"]
    files = {f"{key}.rst": f":orphan:\n\n{example(key)}" for key in keys}
    files["native-math.rst"] = f":orphan:\n\nNative\n======\n\n{example('native-math')}"
    files["index.rst"] = "Main\n====\n"
    path = re.search(r"figure:: (\S+)", files["figure.rst"])
    assert path is not None
    image = tmp_path / "source" / path[1]
    image.parent.mkdir(parents=True)
    Image.new("RGB", (40, 20), "red").save(image)
    entries = [(key, f"{key}-book", key, "Author") for key in keys]

    built = build(tmp_path, BASE_CONF + f"typst_documents = {entries}\n", files)
    text = {
        key: Built(built.out, {key: built.pdfs[f"{key}-book"]}).text for key in keys
    }
    source = r"infty|frac|sqrt|mathbf|begin|pmatrix|align|integral|sum_|\\"
    for key in ("math", "advanced-math", "native-math"):
        # NFKC turns the letters of a formula into ordinary ones.
        plain = unicodedata.normalize("NFKC", text[key])
        assert not re.search(source, plain), plain
    assert "∫" in text["math"]
    assert "∫" in text["native-math"] and "∑" in text["native-math"]
    # A lost row end would only join two rows.
    typ = (built.out / "advanced-math.typ").read_text(encoding="utf-8")
    assert typ.count(r"\\") == 4
    assert "Figures Figure 1: System Architecture" in text["figure"]
    assert "Smith2023" in text["citation"] and "15(2), 123-145" in text["citation"]
    assert text["citation"].count("References") == 2  # the outline and the heading


def test_per_document_templates(tmp_path):
    """Each document has its own template."""
    paper = "Paper\n=====\n\nPaper text.\n"
    files = {"index.rst": INDEX.replace("chapter", "paper"), "paper.rst": paper}
    conf = BASE_CONF + example("per-document")
    built = build(tmp_path, conf, files)
    main, paper = (
        Built(built.out, {name: built.pdfs[name]}).text
        for name in ("main", "research-paper")
    )
    assert "Main Docs" in main and "Paper text." in main
    assert "Research Paper" in paper and "John Doe" in paper
    # The default template has a table of contents, charged-ieee has none.
    assert "Contents" in main and "Contents" not in paper


def test_minimal_project(tmp_path):
    """The project has all the files of its tree, and no others."""
    tree = set(re.findall(r"[\w.]+\.(?:py|rst)\b", example("project-tree")))
    files = {
        "index.rst": example("project-index"),
        "usage.rst": example("project-usage"),
    }
    assert tree == {"conf.py", *files}
    built = build(tmp_path, example("project-conf"), files)
    text = built.pdfs["myproject"].pages[-1].extract_text()
    assert "Usage" in text and "myproject.do_something()" in text


def test_node_of_an_extension(tmp_path):
    """The handlers work in the places in which a directive can stand."""
    places = """
- First.

  .. box::

     In a list.

  Last.
- .. box::

     Alone in an item.

term
   Definition.

   .. box::

      In a definition.

.. note::

   .. box::

      In a note.

   After it.

+----------------+---+
| .. box::       | b |
|                |   |
|    In a cell.  |   |
+----------------+---+
"""
    conf = 'project = "Base"\nauthor = "A"\n' + example("node-conf")
    files = {
        "_ext/box.py": example("node-module"),
        "index.rst": f"Main\n====\n\nBefore.\n\n{example('node-rst')}\nAfter.\n{places}",
    }
    built = build(tmp_path, conf, files)
    parts = ["This paragraph stands in a frame.", "In a list.", "Alone in an item."]
    parts += ["In a definition.", "In a note.", "In a cell."]
    for part in parts:
        assert part in built.text
    typ = (built.out / "index.typ").read_text(encoding="utf-8")
    assert typ.count("rect({") == len(parts)

    html = build(tmp_path, conf, files, builder="html").out / "index.html"
    assert html.read_text(encoding="utf-8").count('class="box') == len(parts)
