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


def named_image(inliner, uri):
    """Return an image with an id, which plain reST has no inline markup for."""
    image = nodes.image(uri=uri, names=["inline-named"])
    inliner.document.note_explicit_target(image)
    return image


def named_image_role(name, rawtext, text, lineno, inliner, options=None, content=None):
    """Put a named image in running text, as MyST attributes can."""
    return [named_image(inliner, text)], []


def linked_named_image_role(
    name, rawtext, text, lineno, inliner, options=None, content=None
):
    """Put a named image and text in one link, as MyST attributes can."""
    image = named_image(inliner, text)
    link = nodes.reference(refuri="https://example.com/inline")
    link += [nodes.Text("link "), image, nodes.Text(" link")]
    return [link], []


def setup(app):
    app.add_role("strongimage", strong_image_role)
    app.add_role("namedimage", named_image_role)
    app.add_role("linkednamedimage", linked_named_image_role)
