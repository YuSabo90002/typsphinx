"""
pytest configuration and fixtures for typsphinx tests.
"""

import re
import time
import warnings
import zlib
from pathlib import Path
from typing import Any

import pytest
from docutils import nodes
from sphinx.testing.util import SphinxTestApp

pytest_plugins = "sphinx.testing.fixtures"


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--shard",
        default="1/1",
        metavar="K/N",
        help="run only the test files of shard K of N (default: all files)",
    )


def _parse_shard(value: str) -> tuple[int, int]:
    match = re.fullmatch(r"([1-9][0-9]*)/([1-9][0-9]*)", value)
    if match is None or int(match[1]) > int(match[2]):
        raise pytest.UsageError(f"--shard must be K/N with 1 <= K <= N, got {value!r}")
    return int(match[1]), int(match[2])


def pytest_configure(config: pytest.Config) -> None:
    _parse_shard(config.getoption("--shard"))


def pytest_collection_modifyitems(
    config: pytest.Config, items: list[pytest.Item]
) -> None:
    """Keep the test files of one shard, chosen by a checksum of the file name.

    A file is never split and always belongs to exactly one shard, whatever the
    platform, the options or the other files are.
    """
    shard, count = _parse_shard(config.getoption("--shard"))
    kept, dropped = [], []
    for item in items:
        mine = zlib.crc32(item.path.name.encode()) % count == shard - 1
        (kept if mine else dropped).append(item)
    if dropped:
        config.hook.pytest_deselected(items=dropped)
        items[:] = kept


REPO_ROOT = Path(__file__).resolve().parents[1]


def typst_packages(root: Path) -> list[str]:
    """Every Typst package that the default `deps.typ`, a fixture or an example names."""
    files = [root / "typsphinx" / "typst_deps.py"]
    for folder in (root / "tests" / "fixtures", root / "examples"):
        files += [p for p in folder.rglob("*") if p.suffix in {".typ", ".py", ".rst"}]
    specs: set[str] = set()
    for path in files:
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace")
            specs.update(re.findall(r"@preview/[\w-]+:\d+\.\d+\.\d+", text))
    return sorted(specs)


def fetch_typst_packages(specs: list[str], attempts: int = 3) -> None:
    """Put the packages, and those they import, into Typst's package cache.

    Each package gets several attempts, because a download, and on Windows also the
    unpacking and the moving of it, can fail once. A package that still fails does not
    stop the others. After a second one the network is probably missing, and the rest is
    skipped. The tests run in any case; those that need a missing package fail.
    """
    try:
        import typst
    except ImportError:
        return
    failures: list[str] = []
    for spec in specs:
        for attempt in range(1, attempts + 1):
            try:
                # Without the system fonts, which take longer than the import.
                typst.compile(
                    f'#import "{spec}"'.encode(), format="svg", ignore_system_fonts=True
                )
            except typst.TypstError as error:
                # Other errors do not come from the download: the version does not
                # exist, or the package does not compile with this Typst.
                if not re.match(
                    r"failed to (download|decompress|load) package", str(error)
                ):
                    break
                if attempt == attempts:
                    failures.append(f"{spec}: {error}")
                else:
                    time.sleep(1)
            else:
                break
        if len(failures) == 2:
            break
    if failures:
        # Without the filter, `python -W error` would turn this into a crash of pytest.
        with warnings.catch_warnings():
            warnings.simplefilter("always")
            warnings.warn(
                "could not fetch all Typst packages, so tests that need them will fail: "
                + "; ".join(failures),
                stacklevel=2,
            )


@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart(session: pytest.Session) -> None:
    """Fetch the Typst packages one after another before any test runs.

    Several processes that download the same package at once are not safe on Windows:
    Typst moves its download over the finished one, which Windows can refuse with
    "Access is denied". pytest-xdist starts its workers after this hook.
    """
    is_worker = hasattr(session.config, "workerinput")
    if not is_worker and not session.config.option.collectonly:
        fetch_typst_packages(typst_packages(REPO_ROOT))


@pytest.fixture(scope="session")
def rootdir():
    """Root directory for test files."""
    return Path(__file__).parent.absolute() / "roots"


@pytest.fixture
def sample_doctree() -> nodes.document:
    """Create a sample doctree for testing."""
    from docutils.parsers.rst import states
    from docutils.utils import Reporter

    # Create a minimal reporter for the document
    reporter = Reporter("", 2, 4)

    doc = nodes.document("", reporter=reporter)
    doc.settings = states.Struct()
    doc.settings.env = None
    doc.settings.language_code = "en"
    doc.settings.strict_visitor = False

    section = nodes.section()
    title = nodes.title(text="Test Section")
    section += title
    para = nodes.paragraph(text="Test paragraph")
    section += para
    doc += section
    return doc


@pytest.fixture
def temp_sphinx_app(tmp_path: Path) -> SphinxTestApp:
    """
    Create a temporary Sphinx application for testing.

    Args:
        tmp_path: Pytest temporary path fixture

    Returns:
        SphinxTestApp instance
    """
    srcdir = tmp_path / "source"
    srcdir.mkdir()

    # Create minimal conf.py
    conf_py = srcdir / "conf.py"
    conf_py.write_text(
        "extensions = ['typsphinx']\n"
        "project = 'Test Project'\n"
        "author = 'Test Author'\n"
    )

    # Create minimal index.rst
    index_rst = srcdir / "index.rst"
    index_rst.write_text(
        "Test Document\n" "=============\n" "\n" "This is a test document.\n"
    )

    builddir = tmp_path / "build"

    app = SphinxTestApp(
        srcdir=srcdir,
        builddir=builddir,
    )

    return app


@pytest.fixture
def sphinx_config() -> dict[str, Any]:
    """Sample Sphinx configuration for testing."""
    return {
        "project": "Test Project",
        "author": "Test Author",
        "version": "1.0",
        "release": "1.0.0",
        "typst_documents": [
            ("index", "output.typ", "Test Document", "Test Author"),
        ],
    }


@pytest.fixture
def mock_builder():
    """Create a mock builder for testing."""

    class MockConfig:
        pass

    class MockDomains:
        pass

    class MockEnv:
        domains = MockDomains()

    class MockBuilder:
        config = MockConfig()
        env = MockEnv()

    return MockBuilder()
