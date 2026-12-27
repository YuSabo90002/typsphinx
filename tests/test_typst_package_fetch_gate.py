"""
Gate for the package fetch in `tests/conftest.py`.

On Windows, processes that download the same Typst package at once can fail, so the
packages are fetched one after another before pytest-xdist starts its workers. Most
tests here run pytest on a small project with a stand-in for the `typst` module, which
has its own package cache and writes down what it does. The last ones use the real
module and a proxy that does not exist, so they need no network either.
"""

import json
import os
import shutil
import subprocess
import sys
import warnings
from pathlib import Path

import pytest
from conftest import REPO_ROOT, fetch_typst_packages, typst_packages

from typsphinx.typst_deps import DEFAULT_PACKAGES

FAKE_TYPST = """
import itertools, json, os, pathlib, re

ROOT = pathlib.Path(__file__).parent
ERRORS = json.loads(os.environ["FAKE_TYPST_ERRORS"])


class TypstError(Exception):
    pass


def log(event):
    # One file per event: on Windows, two processes that append can lose a line.
    (ROOT / "log").mkdir(exist_ok=True)
    for number in itertools.count():
        try:
            with (ROOT / "log" / f"{number:03}").open("x", encoding="utf-8") as file:
                file.write(event)
            return
        except FileExistsError:
            pass


def compile(source, **options):
    package = re.search("@preview/(.*):", source.decode())[1]
    stored = ROOT / "cache" / package
    if stored.exists():
        return
    log("download " + package)
    errors = ERRORS.get(package, [])
    error = errors.pop(0) if errors else ""
    if "failed to" not in error and "not found" not in error:
        stored.parent.mkdir(exist_ok=True)
        stored.touch()
    if error:
        raise TypstError(error)
"""
# Each test starts several builds at once, as some test files here do.
STUB = """
import pathlib, subprocess, sys
import pytest, typst

BUILD = "import typst; [typst.compile(f'@preview/{n}:'.encode()) for n in ('aa', 'cc')]"


@pytest.mark.parametrize("n", range(4))
def test_stub(n):
    typst.log("test")
    if (pathlib.Path(typst.__file__).parent / "cache").exists():
        builds = [subprocess.Popen([sys.executable, "-c", BUILD]) for _ in range(3)]
        assert [build.wait() for build in builds] == [0, 0, 0]
"""
NETWORK_ERROR = "failed to download package (Connection Failed)"
# Both were seen on Windows.
WINDOWS_ERRORS = [
    "failed to decompress package (failed to unpack `x`)",
    "failed to load package (failed to move downloaded package directory: Access is "
    "denied. (os error 5))",
]


def _run(root: Path, *args: str, **errors: list[str]) -> tuple[list[str], str]:
    """Run pytest on a small project; return what happened in order, and the output."""
    for folder in ("tests/fixtures/one", "examples/two", "typsphinx"):
        (root / folder).mkdir(parents=True)
    shutil.copy(REPO_ROOT / "tests" / "conftest.py", root / "tests")
    for name, text in {
        "pytest.ini": "[pytest]\n",
        "typst.py": FAKE_TYPST,
        "tests/test_stub.py": STUB,
        "tests/fixtures/one/conf.py": 'typst_template_package = "@preview/aa:1.0.0"',
        "examples/two/main.typ": '#import "@preview/bb:0.10.0": *',
        "typsphinx/typst_deps.py": 'spec="@preview/cc:2.0.0"',
    }.items():
        (root / name).write_text(text, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST_")}
    env |= {
        "PYTHONPATH": str(root),
        "PYTHONIOENCODING": "utf-8",
        "FAKE_TYPST_ERRORS": json.dumps(errors),
    }
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", *args, "tests"],
        cwd=root,
        env=env,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    lines = [p.read_text(encoding="utf-8") for p in sorted((root / "log").glob("*"))]
    return lines, result.stdout + result.stderr


AA, BB, CC = "download aa", "download bb", "download cc"
TESTS = ["test"] * 4
RUNS = pytest.mark.parametrize("options", [(), ("-n", "2")], ids=["serial", "workers"])


@RUNS
def test_each_package_is_fetched_once_before_the_tests(tmp_path, options) -> None:
    lines, output = _run(tmp_path, *options)
    assert lines == [AA, BB, CC, *TESTS]
    assert "could not fetch" not in output


@RUNS
def test_a_filled_cache_needs_no_network(tmp_path, options) -> None:
    (tmp_path / "cache").mkdir()
    for package in ("aa", "bb", "cc"):
        (tmp_path / "cache" / package).touch()
    lines, output = _run(tmp_path, *options, aa=[NETWORK_ERROR] * 9)
    assert lines == TESTS
    assert "could not fetch" not in output


@RUNS
@pytest.mark.parametrize("strict", [(), ("-W", "error")], ids=["", "W-error"])
def test_tests_run_without_a_network(tmp_path, options, strict) -> None:
    offline = {package: [NETWORK_ERROR] * 9 for package in ("aa", "bb", "cc")}
    lines, output = _run(tmp_path, *options, *strict, **offline)
    # After the second package it is clear that the network is missing.
    assert lines == [AA] * 3 + [BB] * 3 + TESTS
    assert output.count("UserWarning: could not fetch") == 1


@pytest.mark.parametrize("error", [NETWORK_ERROR, *WINDOWS_ERRORS])
def test_a_failed_download_is_tried_again(tmp_path, error) -> None:
    lines, output = _run(tmp_path, bb=[error])
    assert lines == [AA, BB, BB, CC, *TESTS]
    assert "could not fetch" not in output


def test_a_package_that_cannot_be_stored_does_not_stop_the_others(tmp_path) -> None:
    lines, output = _run(tmp_path, bb=[WINDOWS_ERRORS[0]] * 3)
    assert lines == [AA, BB, BB, BB, CC, *TESTS]
    assert output.count("UserWarning: could not fetch") == 1
    assert "@preview/bb:0.10.0" in output


@pytest.mark.parametrize(
    "error",
    [
        "unknown variable: kai",
        "package not found (searched for @preview/bb:0.10.0)",
        "package found, but version 0.10.0 does not exist (latest is 0.2.0)",
    ],
)
def test_other_errors_are_ignored(tmp_path, error) -> None:
    """The package does not compile with this Typst, or a fixture invented it."""
    lines, output = _run(tmp_path, bb=[error])
    assert lines == [AA, BB, CC, *TESTS]
    assert "could not fetch" not in output


def test_collecting_fetches_nothing(tmp_path) -> None:
    assert _run(tmp_path, "--collect-only")[0] == []


def test_the_default_packages_are_among_the_fetched() -> None:
    packages = set(typst_packages(REPO_ROOT))
    assert {package.spec for package in DEFAULT_PACKAGES} <= packages


@pytest.fixture
def no_network(monkeypatch) -> None:
    for name in ("http_proxy", "https_proxy", "all_proxy"):
        monkeypatch.setenv(name, "http://127.0.0.1:9")
        monkeypatch.setenv(name.upper(), "http://127.0.0.1:9")
    for name in ("no_proxy", "NO_PROXY"):
        monkeypatch.delenv(name, raising=False)


def test_a_missing_network_is_recognised_in_the_real_error(no_network) -> None:
    pytest.importorskip("typst")
    specs = [f"@preview/typsphinx-does-not-exist-{n}:0.0.1" for n in range(3)]
    with pytest.warns(UserWarning, match="could not fetch") as caught:
        fetch_typst_packages(specs, attempts=1)
    (warning,) = caught
    assert [spec in str(warning.message) for spec in specs] == [True, True, False]


def test_the_stored_packages_need_no_network(no_network) -> None:
    pytest.importorskip("typst")
    with warnings.catch_warnings(record=True) as caught:
        fetch_typst_packages([p.spec for p in DEFAULT_PACKAGES], attempts=1)
    assert [str(warning.message) for warning in caught] == []
