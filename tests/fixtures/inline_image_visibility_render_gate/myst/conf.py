"""Fixture project: the MyST source from the original report."""

project = "Inline Image Visibility Render Gate (MyST)"
extensions = ["myst_parser", "typsphinx"]
suppress_warnings = ["myst.header"]
typst_documents = [("index", "index-out.typ", "MyST", "Test Author")]
