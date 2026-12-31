"""
PDF generation utilities using typst-py.

This module provides functionality for generating PDFs from Typst markup
using the typst Python package (Requirement 9).
"""

import logging
import os
from collections.abc import Mapping
from typing import Any

from sphinx.errors import ExtensionError

from typsphinx.pathfmt import quote_path

logger = logging.getLogger(__name__)


class TypstCompilationError(Exception):
    """
    Exception raised when Typst compilation fails.

    This exception provides detailed information about compilation errors,
    including the original error from typst-py and contextual information.

    Attributes:
        message: Human-readable error message
        typst_error: Original error from typst compiler
        source_location: Location information if available

    Requirement 10.3: Error detection and handling
    Requirement 10.4: Error message parsing and user display
    """

    def __init__(
        self,
        message: str,
        typst_error: Exception | None = None,
        source_location: str | None = None,
    ):
        """
        Initialize TypstCompilationError.

        Args:
            message: Human-readable error description
            typst_error: Original exception from typst compiler
            source_location: Source file location information
        """
        self.message = message
        self.typst_error = typst_error
        self.source_location = source_location

        # Build full error message
        full_message = f"Typst compilation failed: {message}"
        if source_location:
            full_message += f"\nLocation: {source_location}"
        if typst_error:
            full_message += f"\nDetails: {str(typst_error)}"

        super().__init__(full_message)


def check_typst_available() -> None:
    """
    Check if typst package is available.

    Raises:
        ImportError: If typst package is not installed

    Requirement 9.1: Typst compiler functionality as dependency
    Requirement 9.7: Automatic availability of Typst compiler
    """
    try:
        import typst  # noqa: F401
    except ImportError as e:
        raise ImportError(
            "typst package not found. typsphinx needs it to write PDF files. "
            "Please install it:\n"
            "  pip install typst"
        ) from e


def get_typst_version() -> str:
    """
    Get the version of the typst package.

    Returns:
        Version string, ``"unknown"`` or ``"not installed"``

    Requirement 9.7: Version information for Typst compiler
    """
    try:
        import typst

        # Try to get version from __version__ attribute
        if hasattr(typst, "__version__"):
            return typst.__version__

        # Try to get from package metadata
        try:
            from importlib.metadata import version

            return version("typst")
        except Exception:
            pass

        # Fallback
        return "unknown"
    except ImportError:
        return "not installed"


#: The keys of ``typst_compile_options``. They are parameters of
#: ``typst.compile()`` with the same names.
COMPILE_OPTION_KEYS = (
    "font_paths",
    "ignore_system_fonts",
    "pdf_standards",
    "sys_inputs",
)


def resolve_compile_options(value: object, srcdir: str) -> dict[str, Any]:
    """
    Check ``typst_compile_options`` and resolve its font paths.

    typst-py ignores a font directory that does not exist, and its messages for
    a wrong type do not name the option, so both are errors here. The names of
    the PDF standards are left to typst-py, which knows the ones it supports.

    Args:
        value: The value of ``typst_compile_options``.
        srcdir: The source directory, where relative font paths start.

    Returns:
        Keyword arguments for ``typst.compile()``.

    Raises:
        ExtensionError: The value is not valid. The message starts with
            ``typst_compile_options``.
    """
    if not isinstance(value, dict):
        raise ExtensionError(
            f"typst_compile_options: expected a dict, got {type(value).__name__} "
            f"{value!r}"
        )

    options: dict[str, Any] = {}
    for key, option in value.items():
        if key not in COMPILE_OPTION_KEYS:
            raise ExtensionError(
                f"typst_compile_options: unknown key {key!r} -- the supported keys "
                f"are {', '.join(COMPILE_OPTION_KEYS)}"
            )
        if key == "font_paths":
            options[key] = _resolve_font_paths(option, srcdir)
        elif key == "ignore_system_fonts":
            if not isinstance(option, bool):
                raise ExtensionError(
                    f"typst_compile_options[{key!r}]: expected a bool, got {option!r}"
                )
            options[key] = option
        elif key == "pdf_standards":
            if not isinstance(option, (list, tuple)) or not all(
                isinstance(standard, str) for standard in option
            ):
                raise ExtensionError(
                    f'typst_compile_options[{key!r}]: expected a list of str such as ["a-2b"], '
                    f"got {option!r}"
                )
            options[key] = list(option)
        else:
            if not isinstance(option, dict) or not all(
                isinstance(item, str) for pair in option.items() for item in pair
            ):
                raise ExtensionError(
                    f"typst_compile_options[{key!r}]: expected a dict with str keys and str values such "
                    f'as {{"draft": "true"}}, got {option!r}'
                )
            options[key] = dict(option)
    return options


def _resolve_font_paths(value: object, srcdir: str) -> list[str]:
    """Return the font directories as paths that start at ``srcdir``."""
    if not isinstance(value, (list, tuple)) or not all(
        isinstance(item, (str, os.PathLike)) for item in value
    ):
        raise ExtensionError(
            "typst_compile_options['font_paths']: expected a list of directories "
            'such as ["_fonts"], '
            f"got {value!r}"
        )

    resolved_paths = []
    for item in value:
        if not os.fspath(item):
            raise ExtensionError(
                f"typst_compile_options['font_paths']: empty path in {value!r}"
            )
        resolved = os.path.join(srcdir, item)
        if not os.path.isdir(resolved):
            raise ExtensionError(
                f"typst_compile_options['font_paths']: not a directory: {quote_path(item)} "
                f"(resolved to {quote_path(resolved)})"
            )
        resolved_paths.append(resolved)
    return resolved_paths


def compile_typst_file_to_pdf(
    typ_path: str,
    root_dir: str | None = None,
    options: Mapping[str, Any] | None = None,
) -> bytes:
    """
    Compile a Typst FILE (already on disk) to PDF bytes.

    This takes a path directly -- no temporary file is created. The caller is
    responsible for ``typ_path`` already being at its real, intended location
    so that relative ``#include()`` / ``image()`` / ``read()`` paths inside it
    resolve correctly: Typst resolves relative paths against the file
    containing the call, not against ``root_dir``.

    Args:
        typ_path: Path to an existing .typ file to compile.
        root_dir: Typst project root (bounds relative/absolute path escape).
        options: More keyword arguments for ``typst.compile()``, as
            ``resolve_compile_options()`` returns them.

    Returns:
        PDF content as bytes.

    Raises:
        ImportError: If typst package not available.
        TypstCompilationError: If compilation fails. ``source_location`` is
            the real ``typ_path`` (not a temporary filename), so error
            locations are actionable for users.

    Requirement 9.2: Execute Typst compilation within Python environment
    Requirement 9.4: Generate PDF from Typst markup
    Requirement 10.3: Error detection and handling
    """
    check_typst_available()

    import typst

    try:
        pdf_bytes = typst.compile(typ_path, root=root_dir, **(options or {}))
        return pdf_bytes
    except Exception as typst_error:
        error_msg = _parse_typst_error(typst_error)

        logger.error(f"Typst compilation failed at {typ_path}: {error_msg}")

        raise TypstCompilationError(
            message=error_msg, typst_error=typst_error, source_location=typ_path
        ) from typst_error


def _parse_typst_error(error: Exception) -> str:
    """
    Parse Typst compiler error to extract useful information.

    Args:
        error: Original exception from typst compiler

    Returns:
        Human-readable error message

    Requirement 10.4: Error message parsing
    """
    error_str = str(error)

    # Extract meaningful information from error
    # Typst errors often contain detailed information
    if not error_str:
        return f"{type(error).__name__}"

    # Return the error string with type information
    return f"{type(error).__name__}: {error_str}"
