"""
The API page of the documentation shows the docstrings of typsphinx undamaged.

``docs/source/api/index.rst`` is built alone, because the whole documentation
needs the ``docs`` extra.
"""

import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

API_PAGE = Path(__file__).parents[1] / "docs" / "source" / "api" / "index.rst"

CONF = """\
extensions = ["sphinx.ext.autodoc", "sphinx.ext.napoleon", "typsphinx"]
project = "API"
html_theme = "basic"
"""

#: What is left of ``"\\n"``, ``})\\n`` and ``\\u{2192}`` outside of a literal.
LOST_BACKSLASH = re.compile(
    r"""["'“”‘’]n+["'“”‘’]|\}\)n\b|(?<!\\)\bu\{[0-9A-Fa-f]+\}"""
)


@pytest.fixture(scope="module")
def page(tmp_path_factory) -> str:
    """The HTML of the page."""
    tmp_path = tmp_path_factory.mktemp("api_page")
    source, out = tmp_path / "source", tmp_path / "html"
    source.mkdir()
    (source / "conf.py").write_text(CONF, encoding="utf-8")
    shutil.copy(API_PAGE, source / "index.rst")
    result = subprocess.run(
        [sys.executable, "-m", "sphinx", "-b", "html", str(source), str(out)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    assert result.returncode == 0, result.stderr
    text = (out / "index.html").read_text(encoding="utf-8")
    # The page is not empty.
    assert "typsphinx.translator.TypstTranslator.visit_desc_returns" in text
    return text


def test_no_docstring_has_single_backticks(page):
    """Single backticks make a title in italics, with curly quotes."""
    assert re.findall(r"<cite>.*?</cite>", page, re.DOTALL) == []


def test_no_docstring_loses_a_backslash_or_shows_backticks(page):
    """A backslash outside of a literal disappears."""
    text = html.unescape(re.sub(r"<[^>]+>", "", page))
    damaged = [
        text[max(0, match.start() - 40) : match.end() + 20]
        for match in re.finditer(rf"{LOST_BACKSLASH.pattern}|``", text)
    ]
    assert damaged == []
    # The forms are there, with their backslash.
    assert '"\\n"' in text
    assert "\\u{2192}" in text
