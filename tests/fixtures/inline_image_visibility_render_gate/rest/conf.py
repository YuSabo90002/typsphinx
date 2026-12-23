"""Fixture project: one master per container an image can sit in."""

from pathlib import Path

from docutils import nodes

project = "Inline Image Visibility Render Gate"
extensions = ["typsphinx"]
exclude_patterns = ["_build"]
suppress_warnings = ["toc.not_included"]

typst_documents = [
    (path.stem, f"{path.stem}-out.typ", path.stem, "Test Author")
    for path in sorted(Path(__file__).parent.glob("*.rst"))
    if path.stem != "index"
]


def strong_image_role(name, rawtext, text, lineno, inliner, options=None, content=None):
    """Put an image inside strong text, which plain reST markup cannot nest."""
    strong = nodes.strong()
    strong += [nodes.Text("bold "), nodes.image(uri=text), nodes.Text(" bold")]
    return [strong], []


def setup(app):
    app.add_role("strongimage", strong_image_role)
