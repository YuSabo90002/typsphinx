"""
Render gate for notes that are cited in the body of a footnote.

Typst can drop a footnote inside a footnote near the end of a page, without an
error. The gate builds one document for each pair of ``BODIES`` (what the outer note
holds) and ``PLACES`` (what cites it) in its lists. Each document holds the pair
once per height in a sweep, on a page of its own, so that the citing line comes
closer and closer to the end of the page. The checks read the PDF: how often each
note is printed, the numbers of the marks and the notes, the page that each link
leads to, and the images.
"""

import base64
import os
import re
import subprocess
import sys
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path
from textwrap import indent

import pytest

from typsphinx.translator import TypstTranslator

typst = pytest.importorskip("typst")
pypdf = pytest.importorskip("pypdf")

#: Number of sphinx-build processes that share the documents.
PROJECTS = 4

CONF = """\
project = "gate"
author = "gate"
language = "en"
extensions = ["typsphinx"]
smartquotes = False
rst_prolog = '''
.. |img| image:: dot.png
'''
typst_documents = {documents!r}
typst_document_templates = {{"lists": {{"template": "_lists/lists.typ"}}}}
"""

#: A user template that repeats headings and captions on its front pages.
LISTS_TEMPLATE = """\
#let project(title: "", authors: (), date: none, body, ..rest) = {
  title
  pagebreak()
  outline()
  outline(target: figure.where(kind: image), title: "Figures")
  outline(target: figure.where(kind: table), title: "Tables")
  outline(target: figure.where(kind: raw), title: "Code")
  pagebreak()
  body
}
"""

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6"
    "kgAAAABJRU5ErkJggg=="
)

PAGEBREAK = "\n\n.. raw:: typst\n\n   pagebreak()\n\n"


# --------------------------------------------------------------------------
# Documents
# --------------------------------------------------------------------------


def cite(letter: str) -> str:
    """Return a mark between two words. ``@@`` stands for the position."""
    return f"mark@@{letter} [#note@@{letter}]_ end"


def list_table(cells: list[list[str]], caption: str = "") -> str:
    """Return a ``list-table`` directive with a header row."""
    lines = [f".. list-table:: {caption}".rstrip(), "   :header-rows: 1", ""]
    for row in cells:
        for number, cell in enumerate(row):
            lines.append(("   * - " if number == 0 else "     - ") + cell)
    return "\n".join(lines)


@dataclass
class Body:
    """What the outer note holds behind its first words."""

    source: str
    #: The notes cited in it, in the order of their numbers.
    order: str = "a"
    #: Note -> what it holds behind its first words.
    inner: dict[str, str] = field(default_factory=dict)
    images: int = 0
    #: Whether it holds the target ``aim@@``.
    target: bool = False


EVERYTHING = f"|img| {cite('a')} **bold** _`aim@@`"

BODIES: dict[str, Body] = {
    "paragraph": Body(cite("a")),
    "list": Body(f"* {cite('a')}\n* {cite('b')}", "ab"),
    "table": Body(list_table([[cite("a"), "two"], [cite("b"), "x"]]), "ab"),
    # Typst sets the captions below what they belong to.
    "captioned-table": Body(
        list_table([[cite("b"), "two"], [cite("c"), "x"]], cite("a")), "bca"
    ),
    "figure": Body(
        f".. figure:: dot.png\n\n   {cite('a')}\n\n   {cite('b')}", "ba", images=1
    ),
    "parsed-literal": Body(
        f".. parsed-literal::\n\n   {EVERYTHING}", images=1, target=True
    ),
    "code-block": Body(
        f".. code-block:: python\n   :caption: {EVERYTHING}\n\n   code = 1",
        images=1,
        target=True,
    ),
    "literalinclude": Body(
        f".. literalinclude:: sample.py\n   :caption: {EVERYTHING}",
        images=1,
        target=True,
    ),
    "two-blocks": Body(
        f".. parsed-literal::\n\n   {EVERYTHING}\n\n"
        f".. code-block:: python\n   :caption: |img| {cite('b')}\n\n   code = 1",
        "ab",
        images=2,
        target=True,
    ),
    "three-levels": Body(
        f"{cite('a')} {cite('c')}", "abc", inner={"a": f"* {cite('b')}"}
    ),
    "long-notes": Body(
        f"{'filler ' * 60}\n\n{cite('a')} {cite('b')}",
        "ab",
        inner={"a": "filler " * 60, "b": "filler " * 60},
    ),
}

#: Place -> source around the text of a line.
PLACES: dict[str, Callable[[str], str]] = {
    "paragraph": lambda text: text,
    "bold-text": lambda text: f"**bold** {text} **bold**",
    "list-item": lambda text: f"* item\n* {text}",
    "term": lambda text: f"{text}\n   meaning",
    "field": lambda text: f":name: {text}",
    "admonition": lambda text: f".. note::\n\n   {text}",
    "admonition-title": lambda text: f".. admonition:: {text}\n\n   content",
    "parsed-literal": lambda text: f".. parsed-literal::\n\n   code\n   {text}",
    "table-cell": lambda text: list_table([["head", "two"], [text, "x"]]),
    "long-table-header": lambda text: list_table(
        [[text, "two"], *([f"row{number}", "x"] for number in range(40))]
    ),
    "heading": lambda text: f"{text}\n{'-' * 40}",
    "heading-with-text": lambda text: f"{text}\n{'-' * 40}\n\nunder",
    "table-caption": lambda text: list_table([["head", "two"], ["one", "x"]], text),
    "figure-caption": lambda text: f".. figure:: dot.png\n\n   {text}",
    "code-caption": lambda text: (
        f".. code-block:: python\n   :caption: {text}\n\n   code = 1"
    ),
}

#: Places that Typst also shows on the front pages.
REPEATED = ("heading", "heading-with-text", "table-caption", "figure-caption")
REPEATED += ("code-caption",)

#: Space above the citing line in points. The page holds about 700.
FINE = range(540, 700, 5)
COARSE = range(520, 700, 15)


@dataclass
class Sweep:
    """A document with one pair of body and place at several heights."""

    body: str
    place: str
    heights: range
    template: str = "typst"

    @property
    def name(self) -> str:
        return f"{self.body}-in-{self.place}"


SWEEPS = {
    sweep.name: sweep
    for sweep in [
        *(Sweep(body, "paragraph", FINE) for body in BODIES),
        *(
            Sweep(body, place, COARSE, "lists" if place in REPEATED else "typst")
            for place in PLACES
            if place != "paragraph"
            for body in ("paragraph", "two-blocks", "three-levels")
        ),
    ]
}


def positions(name: str) -> dict[str, int]:
    """Return a unique text for each position of a sweep, and its height."""
    number = list(SWEEPS).index(name)
    return {
        f"{number:02}x{index:02}": height
        for index, height in enumerate(SWEEPS[name].heights)
    }


def sweep_source(name: str) -> str:
    sweep = SWEEPS[name]
    body = BODIES[sweep.body]
    place = PLACES[sweep.place]("cite@@ [#outer@@]_ behind")
    notes = [f".. [#outer@@] outer@@\n\n{indent(body.source, '   ')}"]
    for letter in body.order:
        note = f".. [#note@@{letter}] inner@@{letter}"
        if letter in body.inner:
            note += "\n\n" + indent(body.inner[letter], "   ")
        notes.append(note)
    parts = ["BODY"]
    for position, height in positions(name).items():
        part = f"{PAGEBREAK}.. raw:: typst\n\n   v({height}pt)\n\n{place}\n\n"
        if body.target:
            part += "look@@ `go <aim@@_>`__\n\n"
        parts.append((part + "\n\n".join(notes)).replace("@@", position))
    return "".join(parts)


#: Single documents. The outer note is always the first one.
DOCUMENTS = {
    "again-in-the-text": "BODY [#out]_ then [#in]_ last [#next]_ end\n\n"
    ".. [#out] outer [#in]_ rest\n.. [#in] inner\n.. [#next] following",
    "first-in-the-text": "BODY [#in]_ then [#out]_ last [#next]_ end\n\n"
    ".. [#out] outer [#in]_ rest [#two]_ tail\n.. [#in] inner\n.. [#two] second\n"
    ".. [#next] following",
    "one-inner-note": "BODY [#out]_ then [#other]_ last [#next]_ end\n\n"
    ".. [#out] outer [#in]_ rest\n.. [#other] different [#in]_ tail\n"
    ".. [#in] inner\n.. [#next] following",
    "citing-each-other": "BODY [#out]_ then [#in]_ last [#next]_ end\n\n"
    ".. [#out] outer [#in]_ rest\n.. [#in] inner [#out]_ self [#in]_ tail\n"
    ".. [#next] following",
    "comma": "BODY cite [#out]_, next\n\ncite [#out]_, next\n\n"
    ".. [#out] outer [#in]_\n.. [#in] inner",
    "plain": "BODY [#out]_ end\n\n.. [#out] outer",
    "labels": "BODY [#out]_ `go <aim_>`__\n\n.. [#out] outer |img| _`aim` [Cit]_\n\n"
    "   .. code-block:: python\n      :caption: capt _`spot` [#in]_\n\n      code = 1\n"
    ".. [#in] inner\n.. [Cit] source",
    "last": '.. raw:: typst\n\n   v(float(sys.inputs.at("height", default: "0"))'
    " * 1pt)\n\nBODY [#out]_\n\n.. [#out] outer [#in]_\n.. [#in] inner",
}


@pytest.fixture(scope="module")
def builds(tmp_path_factory) -> dict[str, tuple[Path, str]]:
    """Build all documents; map each name to its PDF path and the output of its build."""
    root = tmp_path_factory.mktemp("nested_footnote")
    sources = {name: sweep_source(name) for name in SWEEPS} | DOCUMENTS
    running = []
    for number in range(PROJECTS):
        share = list(sources)[number::PROJECTS]
        source = root / f"source{number}"
        (source / "_lists").mkdir(parents=True)
        (source / "_lists" / "lists.typ").write_text(LISTS_TEMPLATE, encoding="utf-8")
        templates = {name: sweep.template for name, sweep in SWEEPS.items()}
        conf = CONF.format(
            documents=[
                (name, f"{name}-out", name, "gate", templates.get(name, "typst"))
                for name in share
            ]
        )
        (source / "conf.py").write_text(conf, encoding="utf-8")
        (source / "dot.png").write_bytes(PNG)
        (source / "sample.py").write_text("code = 1\n", encoding="utf-8")
        index = "Index\n=====\n\n.. toctree::\n\n" + indent("\n".join(share), "   ")
        (source / "index.rst").write_text(index, encoding="utf-8")
        for name in share:
            text = f"Page\n====\n\n{sources[name]}\n"
            (source / f"{name}.rst").write_text(text, encoding="utf-8")
        out = root / f"out{number}"
        log = root / f"log{number}.txt"
        with open(log, "w", encoding="utf-8") as stream:
            process = subprocess.Popen(
                [sys.executable, "-m", "sphinx", "-b", "typstpdf", source, out],
                stdout=stream,
                stderr=subprocess.STDOUT,
                env={**os.environ, "PYTHONIOENCODING": "utf-8", "NO_COLOR": "1"},
            )
        running.append((process, share, out, log))
    result = {}
    for process, share, out, log in running:
        code = process.wait()
        output = log.read_text(encoding="utf-8", errors="replace")
        output += f"\nexit code {code}"
        for name in share:
            result[name] = (out / f"{name}-out.pdf", output)
    return result


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------


def squeeze(text: str) -> str:
    """Drop white space, and the zero-width spaces that let code wrap in a cell."""
    return re.sub(r"[\s\u200b]", "", text)


def read(builds, name: str) -> tuple["pypdf.PdfReader", list[str]]:
    """Return the PDF of a document, and the text of its pages without white space."""
    pdf, output = builds[name]
    assert pdf.exists(), f"{name}: no PDF\n{output[-2000:]}"
    reader = pypdf.PdfReader(pdf)
    return reader, [squeeze(page.extract_text()) for page in reader.pages]


def content(builds, name: str) -> str:
    """Return the Typst code of a document."""
    path = builds[name][0].parent / f"{name}.typ"
    return path.read_text(encoding="utf-8")


def page_links(reader: "pypdf.PdfReader", page: "pypdf.PageObject") -> list[int]:
    """Return the page index that each internal link of a page leads to."""
    numbers = {p.indirect_reference.idnum: i for i, p in enumerate(reader.pages)}
    targets = []
    for annotation in (a.get_object() for a in page.get("/Annots") or []):
        if annotation.get("/Subtype") != "/Link":
            continue
        action = annotation.get("/A", {}).get_object() if "/A" in annotation else {}
        place = annotation.get("/Dest") or action.get("/D")
        if isinstance(place, (str, bytes)):
            idnum = reader.named_destinations[place].raw_get("/Page").idnum
        else:
            idnum = place.get_object()[0].idnum
        targets.append(numbers[idnum])
    return targets


def count_images(content, resources) -> int:
    """Return how many images a content stream draws, also inside of its forms."""
    count = 0
    for operands, operator in content.operations:
        if operator != b"Do":
            continue
        drawn = resources["/XObject"][operands[0]]
        if drawn["/Subtype"] == "/Image":
            count += 1
        else:
            stream = pypdf.generic.ContentStream(drawn, None)
            count += count_images(stream, drawn.get("/Resources") or resources)
    return count


@pytest.mark.parametrize("name", SWEEPS)
def test_every_note_is_printed_once(builds, name):
    """Check the notes, numbers, links and images at every height."""
    sweep = SWEEPS[name]
    body = BODIES[sweep.body]
    reader, pages = read(builds, name)
    first = next(index for index, page in enumerate(pages) if "BODY" in page)

    def pages_with(words: str) -> list[int]:
        return [i for i, page in enumerate(pages) if i >= first and words in page]

    def page_of_number(note: str) -> int | None:
        """Return the page of the number of a note, which begins with it.

        Typst can put the number at the end of a page and the text on the next.
        """
        if found := pages_with(note):
            return found[0]
        digits = re.match(r"\d+", note)[0]
        for index in pages_with(note.removeprefix(digits)):
            if re.search(rf"{digits}({index})?$", pages[index - 1]):
                return index - 1
        return None

    lost = {}
    for position, height in positions(name).items():
        notes = [f"outer{position}", *(f"inner{position}{x}" for x in body.order)]
        counts = {note: sum(page.count(note) for page in pages) for note in notes}
        if set(counts.values()) != {1}:
            lost[f"{height}pt"] = counts
    assert not lost, f"{name}: not printed once at {len(lost)} heights: {lost}"

    links = Counter()
    number = 0
    for position, height in positions(name).items():
        where = f"{name} at {height}pt"
        number += 1
        marks = {f"cite{position}{number}behind": f"{number}outer{position}"}
        for letter in body.order:
            number += 1
            marks[f"mark{position}{letter}{number}end"] = (
                f"{number}inner{position}{letter}"
            )
        citing = pages_with(next(iter(marks)))
        for mark, note in marks.items():
            assert pages_with(mark), f"{where}: no mark {mark!r}\n{pages}"
            number_page = page_of_number(note)
            assert number_page is not None, f"{where}: no note {note!r}\n{pages}"
            # A link to a note leads to its number.
            # The header of a table shows its mark on each page.
            links.update((page, number_page) for page in pages_with(mark))
            # The number of a note leads back to where the outer note is cited.
            links[number_page, citing[0]] += 1
        if body.target:
            target = pages_with(f"mark{position}a{number - len(body.order) + 1}end")
            links[pages_with(f"look{position}")[0], target[0]] += 1

    found = Counter(
        (index, target)
        for index in range(first, len(pages))
        for target in page_links(reader, reader.pages[index])
    )
    assert found == links, f"{name}: {found - links} instead of {links - found}"

    images = sum(
        count_images(page.get_contents(), page["/Resources"])
        for page in reader.pages[first:]
        if "/XObject" in page["/Resources"]
    )
    expected = body.images + (sweep.place == "figure-caption")
    assert images == expected * len(sweep.heights), f"{name}: {images} images"

    if sweep.place in REPEATED:
        front = "".join(pages[:first])
        for position in positions(name):
            assert re.search(rf"cite{position}\d+behind", front), f"{name}: {front}"
    if sweep.place == "long-table-header":
        for position in positions(name):
            assert len(pages_with(f"cite{position}")) > 1, f"{name}: {position}"


@pytest.mark.parametrize(
    "name, flow",
    [
        (
            "again-in-the-text",
            ["BODY1then2last3end", "1outer2rest", "2inner", "3following"],
        ),
        (
            "first-in-the-text",
            ["BODY1then2last4end", "1inner", "2outer1rest3tail", "3second"]
            + ["4following"],
        ),
        (
            "one-inner-note",
            ["BODY1then3last4end", "1outer2rest", "2inner", "3different2tail"]
            + ["4following"],
        ),
        (
            "citing-each-other",
            ["BODY1then2last3end", "1outer2rest", "2inner1self2tail", "3following"],
        ),
    ],
)
def test_a_note_cited_twice_has_one_definition(builds, name, flow):
    _, pages = read(builds, name)
    text = "".join(pages)
    position = 0
    for words in flow:
        assert text.count(words) == 1, f"{name}: {words!r}\n{text}"
        found = text.find(words, position)
        assert found >= 0, f"{name}: {words!r} is out of order\n{text}"
        position = found + len(words)
    code = content(builds, name)
    assert code.count("footnote({") == len(flow) - 1, code


def test_nothing_stands_behind_the_mark(builds):
    """The note with a note in it is set like the plain reference to it."""
    pdf, _ = builds["comma"]
    text = "".join(page.extract_text() for page in pypdf.PdfReader(pdf).pages)
    assert len(re.findall(r"cite\s+1, next", text)) == 2, text
    assert not re.search("[\u200b-\u200d\u2060\ufeff]", text), ascii(text)


def test_citing_line_breaks_like_one_with_a_plain_note():
    """Compare the lines at many widths, with different text behind the mark."""
    plain = TypstTranslator._footnote_with_inner_notes("out", 'text("outer")', [])
    nested = TypstTranslator._footnote_with_inner_notes(
        "out", 'text("outer")', [("in", 'text("inner")')]
    )
    assert plain == '[#footnote({text("outer")})<out>]'
    behind = [".", ",", ")", " word", "word", "(word", "-word", "\u6f22\u5b57", ""]

    def lines(mark: str) -> list[bytes]:
        code = "#set page(width: 220pt, height: 3000pt, margin: 5pt)\n"
        # The notes themselves stay out of the picture.
        code += "#show footnote.entry: none\n"
        code += "#set footnote.entry(separator: none, clearance: 0pt, gap: 0pt)\n"
        for index, text in enumerate(behind):
            for width in range(50, 210, 4):
                labelled = re.sub(r"<(\w+)>", rf"<\1-{index}-{width}>", mark)
                more = f'text("{text}"); text(" and more words")' if text else ""
                code += (
                    f"#block(width: {width}pt, {{\ncounter(footnote).update(0)\n"
                    f'text("some words that cite ")\n{labelled}\n{more}\n}})\n'
                )
            code += "#pagebreak(weak: true)\n"
        return typst.compile(code.encode("utf-8"), format="png", ppi=72)

    pages = zip(behind, lines(plain), lines(nested), strict=True)
    for text, before, after in pages:
        assert before == after, f"another line in front of {text!r}"


def test_nothing_is_lost_at_the_end_of_the_document(builds):
    """Compile a document that ends with the mark, at several heights."""
    pdf, _ = builds["last"]
    lost = {}
    for height in range(560, 700, 10):
        data = typst.compile(
            str(pdf.with_suffix(".typ")),
            root=str(pdf.parent),
            sys_inputs={"height": str(height)},
        )
        reader = pypdf.PdfReader(BytesIO(data))
        text = squeeze("".join(page.extract_text() for page in reader.pages))
        if [text.count(x) for x in ("BODY1", "outer2", "inner")] != [1, 1, 1]:
            lost[height] = text
    assert not lost


def test_emitted_code(builds):
    """The definition of the inner note stands behind the mark of the outer one."""
    code = content(builds, "comma")
    assert """
[#footnote({par({text("outer ")
footnote(<comma:fn-in>)})

})<comma:fn-out>#{
show footnote: none
[#footnote({par({text("inner")})

})<comma:fn-in>]
}#h(0pt)]
text(", next")})
""" in code, code
    # Without an inner note there is nothing but the note.
    code = content(builds, "plain")
    assert """
[#footnote({par({text("outer")})

})<plain:fn-out>]
text(" end")})
""" in code, code


def test_labels_stay_in_the_body(builds):
    """Only the notes leave the body of the outer note."""
    code = content(builds, "labels")
    body, rest = code.split("})<labels:fn-out>")
    body = body.split("#footnote({")[1]
    for label in ("<labels:aim>", "<labels:spot>"):
        assert f"[#metadata(none){label}]" in body, code
        assert label not in rest.replace(f"link({label}", ""), code
    assert "link(<labels:cit>" in body and '#label("labels:id' in body, code
    assert (
        'image("dot.png", alt: "img")' in body and "footnote(<labels:fn-in>)" in body
    ), code
    assert "<labels:fn-in>]" in rest, code
    read(builds, "labels")


def test_builds_print_no_warning(builds):
    for output in {output for _, output in builds.values()}:
        problems = [
            line for line in output.splitlines() if re.search("WARNING|ERROR", line)
        ]
        assert not problems and output.endswith("exit code 0"), output[-3000:]
