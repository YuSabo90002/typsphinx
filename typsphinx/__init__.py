"""
Sphinx Typst Extension
=======================

A Sphinx extension that provides Typst output format support.

This extension allows you to generate Typst documents from reStructuredText
sources using Sphinx, which can then be compiled to PDF using the Typst compiler.

:copyright: Copyright 2024 by Sphinx Typst Contributors
:license: MIT, see LICENSE for details.
"""

import importlib.metadata
from typing import Any

from sphinx.application import Sphinx

try:
    __version__ = importlib.metadata.version("typsphinx")
except importlib.metadata.PackageNotFoundError:
    __version__ = "unknown"
__author__ = "YuSabo"

from typsphinx.builder import TypstBuilder, TypstPDFBuilder, _default_typst_documents
from typsphinx.numref import CaptionNumberResolver
from typsphinx.removed_config import check_config_at_init


def setup(app: Sphinx) -> dict[str, Any]:
    """
    Sphinx extension setup function.

    This function will be called by Sphinx to register the extension.

    Args:
        app: The Sphinx application instance

    Returns:
        Extension metadata dictionary
    """
    app.add_builder(TypstBuilder)
    app.add_builder(TypstPDFBuilder)
    app.add_post_transform(CaptionNumberResolver)

    # Register configuration values
    app.add_config_value("typst_documents", _default_typst_documents, "html", [list])
    app.add_config_value("typst_template", None, "html", [str, type(None)])
    # Path (srcdir-relative or absolute) to one file copied byte-identical
    # to <outdir>/_typsphinx/deps.typ in place of the generated default.
    app.add_config_value("typst_dependencies", None, "html", [str, type(None)])
    # Options for the Typst compiler, used by the typstpdf builder only.
    app.add_config_value("typst_compile_options", {}, "html", [dict])
    app.add_config_value("typst_template_mapping", None, "html", [dict, type(None)])
    app.add_config_value("typst_elements", {}, "html", [dict])
    # Task 13.4: Other configuration options (Requirement 8.6)
    # M012: renamed from `typst_package`; the old name is read from the raw
    # conf.py namespace by `check_config_at_init()` and still honoured, with
    # a warning naming both names.
    app.add_config_value("typst_template_package", None, "html", [str, type(None)])
    app.add_config_value(
        "typst_template_function", None, "html", [str, dict, type(None)]
    )
    # Phase 53 (TPL-01): named template definitions, keyed by a registry
    # key referenced from a typst_documents entry's fifth element. Absent
    # or empty is legal -- it resolves to a registry containing only the
    # synthesized built-in "typst" key (D-02).
    app.add_config_value("typst_document_templates", {}, "html", [dict])

    # Phase 54 (CONF-19): this codebase's FIRST event-handler connection --
    # a deliberate, roadmap-locked exception to this project's usual
    # pattern of raising config-shape errors from inside a Builder method.
    # A removed config value is not an error in a Builder's config (there
    # is nothing left for a Builder to validate -- Sphinx no longer knows
    # the name exists at all by the time a Builder runs); it can only be
    # observed by reading the raw `conf.py` namespace before Sphinx's own
    # config validation drops unknown names, which happens at
    # `config-inited`, before any Builder is even selected.
    app.connect("config-inited", check_config_at_init)

    return {
        "version": __version__,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
