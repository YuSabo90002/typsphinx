"""
The documentation site carries Open Graph tags and a share image.

``sphinxext-opengraph`` never checks that the static ``ogp_image`` exists or
reaches the output, and outside Read the Docs it writes relative URLs. So this
module checks two things:

* ``TestShareImageSource`` reads ``docs/source/conf.py`` without importing it. It
  needs no docs build and runs in every environment.
* The other classes build the real docs as Read the Docs does, for the English
  and the Japanese project. They skip when the ``docs`` extra is missing.
"""

import ast
import importlib.util
import os
import struct
import subprocess
import sys
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
DOCS_SOURCE_DIR = REPO_ROOT / "docs" / "source"
CONF_PY_PATH = DOCS_SOURCE_DIR / "conf.py"

EN_BASE_URL = "https://typsphinx.readthedocs.io/en/latest/"
JA_BASE_URL = "https://typsphinx.readthedocs.io/ja/latest/"

PAGES = ("index.html", "user_guide/configuration.html", "api/index.html")
# Sphinx generates these without a source document, so the extension skips them.
GENERATED_PAGES = ("genindex.html", "search.html")

OPENGRAPH_EXTENSION = "sphinxext.opengraph"
IMAGE_SIZE = (1200, 630)

_DOCS_EXTRA_MODULES = (
    "myst_parser",
    "sphinx_autodoc_typehints",
    "furo",
    OPENGRAPH_EXTENSION,
)

# The only variables a build takes from the caller: what the interpreter, the
# operating system and ``dot`` need. READTHEDOCS*, SPHINX* and locale variables
# would change the result.
_INHERITED_VARIABLES = (
    "PATH",
    "HOME",
    "USERPROFILE",
    "SYSTEMROOT",
    "TEMP",
    "TMP",
    "TMPDIR",
)


def _docs_extras_available() -> bool:
    for name in _DOCS_EXTRA_MODULES:
        # find_spec() raises for a dotted name whose parent package is missing.
        try:
            if importlib.util.find_spec(name) is None:
                return False
        except ModuleNotFoundError:
            return False
    return True


needs_docs_extra = pytest.mark.skipif(
    not _docs_extras_available(),
    reason="the `docs` extra is needed to build docs/source",
)


def _conf_literal(name: str):
    """Return the literal value assigned to ``name`` at the top of ``conf.py``."""
    tree = ast.parse(CONF_PY_PATH.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == name
            for target in node.targets
        ):
            return ast.literal_eval(node.value)
    raise AssertionError(f"docs/source/conf.py does not set {name}")


def _png_size(path: Path) -> tuple[int, int]:
    header = path.read_bytes()[:24]
    assert header[:8] == b"\x89PNG\r\n\x1a\n", f"{path} is not a PNG file"
    assert header[12:16] == b"IHDR", f"{path} has no PNG header"
    return struct.unpack(">II", header[16:24])


class _MetaTags(HTMLParser):
    """Collect ``(property or name, content)`` of every ``<meta>`` tag."""

    def __init__(self) -> None:
        super().__init__()
        self.tags: list[tuple[str, str]] = []

    def handle_starttag(self, tag, attrs):
        if tag != "meta":
            return
        attributes = dict(attrs)
        key = attributes.get("property") or attributes.get("name")
        if key:
            self.tags.append((key, attributes.get("content") or ""))


@dataclass
class Build:
    outdir: Path
    warnings: list[str]

    def meta(self, page: str) -> dict[str, str]:
        parser = _MetaTags()
        parser.feed((self.outdir / page).read_text(encoding="utf-8"))
        share_tags = [
            (key, content)
            for key, content in parser.tags
            if key.startswith(("og:", "twitter:"))
        ]
        tags = dict(share_tags)
        assert len(tags) == len(share_tags), f"{page} repeats a tag: {share_tags}"
        return tags


def _build_html(
    tmp_path: Path, *, base_url: str, language: str, without: tuple[str, ...] = ()
) -> Build:
    # intersphinx downloads inventories. A network failure would add a warning
    # to one build and not to the other, so no build here loads it.
    left_out = ("sphinx.ext.intersphinx", *without)
    extensions = [name for name in _conf_literal("extensions") if name not in left_out]
    env = {
        name: os.environ[name] for name in _INHERITED_VARIABLES if name in os.environ
    }
    env.update(
        LC_ALL="C",
        PYTHONUTF8="1",
        PYTHONDONTWRITEBYTECODE="1",
        READTHEDOCS="True",
        READTHEDOCS_CANONICAL_URL=base_url,
        READTHEDOCS_LANGUAGE=language,
    )
    outdir = tmp_path / "html"
    warning_file = tmp_path / "warnings.txt"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "sphinx",
            "-E",
            "-b",
            "html",
            "-d",
            str(tmp_path / "doctrees"),
            "-D",
            f"extensions={','.join(extensions)}",
            "-w",
            str(warning_file),
            str(DOCS_SOURCE_DIR),
            str(outdir),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    assert result.returncode == 0, (
        f"HTML build of docs/source failed\n--- stdout ---\n{result.stdout}"
        f"\n--- stderr ---\n{result.stderr}"
    )
    warnings = warning_file.read_text(encoding="utf-8").splitlines()
    return Build(outdir, sorted(line for line in warnings if line.strip()))


@pytest.fixture(scope="module")
def english(tmp_path_factory) -> Build:
    return _build_html(
        tmp_path_factory.mktemp("opengraph_en"), base_url=EN_BASE_URL, language="en"
    )


@pytest.fixture(scope="module")
def japanese(tmp_path_factory) -> Build:
    return _build_html(
        tmp_path_factory.mktemp("opengraph_ja"), base_url=JA_BASE_URL, language="ja"
    )


@pytest.fixture(scope="module")
def english_without_extension(tmp_path_factory) -> Build:
    return _build_html(
        tmp_path_factory.mktemp("opengraph_off"),
        base_url=EN_BASE_URL,
        language="en",
        without=(OPENGRAPH_EXTENSION,),
    )


class TestShareImageSource:
    def test_image_is_covered_by_html_static_path(self):
        ogp_image = _conf_literal("ogp_image")
        # Sphinx copies the contents of each html_static_path directory to
        # _static/ in the output.
        prefix = "_static/"
        assert ogp_image.startswith(prefix), (
            f"ogp_image must be a path below {prefix} without a leading slash, "
            f"got {ogp_image!r}"
        )
        candidates = [
            DOCS_SOURCE_DIR / directory / ogp_image.removeprefix(prefix)
            for directory in _conf_literal("html_static_path")
        ]
        found = [path for path in candidates if path.is_file()]
        assert found, f"{ogp_image} is in no html_static_path directory: {candidates}"
        assert _png_size(found[0]) == IMAGE_SIZE


@needs_docs_extra
class TestEnglishSite:
    @pytest.mark.parametrize("page", PAGES)
    def test_page_carries_the_tags(self, english, page):
        tags = english.meta(page)
        for name in (
            "og:title",
            "og:type",
            "og:site_name",
            "og:description",
            "og:image:alt",
        ):
            assert tags.get(name, "").strip(), f"{page} has no {name}: {tags}"
        assert tags.get("twitter:card") == "summary_large_image"
        assert tags.get("og:url") == EN_BASE_URL + page

    @pytest.mark.parametrize("page", PAGES)
    def test_image_url_names_a_file_in_the_output(self, english, page):
        _assert_image_in_output(english, page, EN_BASE_URL)

    @pytest.mark.parametrize("page", GENERATED_PAGES)
    def test_generated_page_has_no_open_graph_tag(self, english, page):
        assert not [name for name in english.meta(page) if name.startswith("og:")]

    def test_extension_adds_no_warning(self, english, english_without_extension):
        # The second build is a valid baseline only if the extension was off.
        assert "og:url" not in english_without_extension.meta("index.html")
        assert english.warnings == english_without_extension.warnings


@needs_docs_extra
class TestJapaneseSite:
    @pytest.mark.parametrize("page", PAGES)
    def test_urls_are_below_the_japanese_base(self, japanese, page):
        assert japanese.meta(page).get("og:url") == JA_BASE_URL + page
        _assert_image_in_output(japanese, page, JA_BASE_URL)


def _assert_image_in_output(build: Build, page: str, base_url: str) -> None:
    image_url = build.meta(page).get("og:image", "")
    assert image_url.startswith(base_url), f"{page}: og:image is {image_url!r}"
    relative = urlsplit(image_url).path.removeprefix(urlsplit(base_url).path)
    image = build.outdir.joinpath(*relative.split("/"))
    assert image.is_file(), f"{page}: {image_url} is not in the build output"
    assert _png_size(image) == IMAGE_SIZE
