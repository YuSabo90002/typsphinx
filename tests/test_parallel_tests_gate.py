"""
Gate for how the test suite is split: four workers, and shards by test file.

tox and `release.yml` run pytest with `-n 4 --dist loadfile`; `ci.yml` gives the two
Windows jobs of a Python version `--shard 1/2` and `--shard 2/2`, an option of
`tests/conftest.py`. A mistake in either makes CI slow or, worse, drops tests
without a failure.

This module asserts:

- `--shard K/N`, through real pytest runs on stub files next to a copy of
  `tests/conftest.py`: the shards 1/N to N/N run every test exactly once and never
  split a file, with and without xdist; the same holds for the names of the real
  test files; a new file joins one shard and moves no other file; a file or test id
  given on the command line runs only in its own shard; a wrong value is a usage
  error.
- The two pytest commands of `tox.ini` and every pytest call in a workflow pass the
  parallel options.
- `addopts` holds none of these options, so that a plain `pytest` stays serial.

The results are read from the exit code and the JUnit file, not from the terminal
output. `ci.yml` passing every shard is checked in `tests/test_ci_matrix_gate.py`.
"""

import configparser
import os
import re
import shlex
import shutil
import subprocess
import sys
import tomllib
import xml.etree.ElementTree as ET
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
import yaml

TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent

PARALLEL_OPTIONS = ["-n", "4", "--dist", "loadfile"]
STUB_NAMES = [f"test_{name}.py" for name in ("a", "b", "c", "d", "e")]
STUB_TESTS = ("test_one", "test_two")


def _make_project(root: Path, names: Iterable[str]) -> Path:
    root.mkdir()
    (root / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
    shutil.copy(TESTS_DIR / "conftest.py", root / "conftest.py")
    for name in names:
        _add_stub(root, name)
    return root


def _add_stub(root: Path, name: str) -> None:
    body = "".join(f"def {test}():\n    pass\n\n\n" for test in STUB_TESTS)
    (root / name).write_text(body, encoding="utf-8")


def _pytest(
    root: Path, report: str, *args: str
) -> tuple[subprocess.CompletedProcess[str], list[tuple[str, str]]]:
    """Run pytest in `root`; return the process and the (file, test) pairs that ran."""
    # The worker variables and options of an outer run must not leak in.
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST_")}
    env["PYTHONIOENCODING"] = "utf-8"
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "--color=no"]
        + [f"--junitxml={report}", *args],
        cwd=root,
        env=env,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    if not (root / report).is_file():
        return result, []
    cases = ET.parse(root / report).iter("testcase")
    return result, [(f"{c.attrib['classname']}.py", c.attrib["name"]) for c in cases]


def _run_shards(root: Path, count: int, *args: str) -> list[list[tuple[str, str]]]:
    """Run the shards 1/count to count/count; return the tests each of them ran."""

    def run(shard: int) -> list[tuple[str, str]]:
        result, ran = _pytest(
            root, f"shard-{shard}.xml", *args, "--shard", f"{shard}/{count}"
        )
        expected = pytest.ExitCode.OK if ran else pytest.ExitCode.NO_TESTS_COLLECTED
        assert (
            result.returncode == expected
        ), f"shard {shard}/{count} failed:\n{result.stdout}\n{result.stderr}"
        return ran

    with ThreadPoolExecutor(max_workers=4) as pool:
        return list(pool.map(run, range(1, count + 1)))


def _files(shards: list[list[tuple[str, str]]]) -> list[set[str]]:
    return [{file for file, _ in shard} for shard in shards]


def _assert_complete(shards: list[list[tuple[str, str]]], names: Iterable[str]) -> None:
    ran = sorted(test for shard in shards for test in shard)
    assert ran == sorted(
        (name, test) for name in names for test in STUB_TESTS
    ), "the shards together do not run every test exactly once."
    files = _files(shards)
    assert sum(map(len, files)) == len(
        set().union(*files)
    ), "a test file is split over two shards; its module fixtures would run twice."


@pytest.mark.parametrize(
    ("count", "options"),
    [(1, []), (3, []), (3, ["-n", "2", "--dist", "loadfile"]), (7, [])],
    ids=["one", "three", "three-xdist", "more-than-files"],
)
def test_shards_run_every_test_once(
    tmp_path: Path, count: int, options: list[str]
) -> None:
    root = _make_project(tmp_path / "project", STUB_NAMES)
    _assert_complete(_run_shards(root, count, *options), STUB_NAMES)


def test_no_shard_option_runs_everything(tmp_path: Path) -> None:
    root = _make_project(tmp_path / "project", STUB_NAMES)
    result, ran = _pytest(root, "all.xml")
    assert result.returncode == pytest.ExitCode.OK, result.stdout + result.stderr
    _assert_complete([ran], STUB_NAMES)


@pytest.mark.parametrize("count", [2, 3])
def test_real_test_files_are_split_completely(tmp_path: Path, count: int) -> None:
    names = [path.name for path in TESTS_DIR.rglob("test_*.py")]
    assert len(names) > 100, f"only {len(names)} test files found in {TESTS_DIR}."
    assert len(names) == len(set(names)), "two test files share a name."
    root = _make_project(tmp_path / "project", names)
    shards = _run_shards(root, count)
    _assert_complete(shards, names)
    assert all(shards), "a shard of the real test files is empty."

    new = "test_file_that_does_not_exist_yet.py"
    _add_stub(root, new)
    after = _run_shards(root, count)
    _assert_complete(after, [*names, new])
    assert [files - {new} for files in _files(after)] == _files(
        shards
    ), "a new test file moves other files to another shard."


@pytest.mark.parametrize("target", ["test_a.py", "test_a.py::test_two"])
def test_shard_leaves_out_a_selected_file_of_another_shard(
    tmp_path: Path, target: str
) -> None:
    root = _make_project(tmp_path / "project", STUB_NAMES)
    selected = [("test_a.py", t) for t in STUB_TESTS if "::" not in target]
    selected = selected or [("test_a.py", "test_two")]
    home = [("test_a.py" in files) for files in _files(_run_shards(root, 2))]
    assert _run_shards(root, 2, target) == [
        selected if is_home else [] for is_home in home
    ], f"{target} must run in the shard of its file and in no other."


@pytest.mark.parametrize("value", ["0/2", "3/2", "1/0", "a/b", ""])
def test_wrong_shard_is_a_usage_error(tmp_path: Path, value: str) -> None:
    root = _make_project(tmp_path / "project", STUB_NAMES[:1])
    result, ran = _pytest(root, "wrong.xml", f"--shard={value}")
    assert result.returncode == pytest.ExitCode.USAGE_ERROR, result.stdout
    assert "--shard must be K/N" in result.stderr
    assert not ran


def test_tox_runs_pytest_with_four_workers() -> None:
    tox = configparser.ConfigParser(interpolation=None)
    tox.read(REPO_ROOT / "tox.ini", encoding="utf-8")
    commands = {
        section: line.split()
        for section in tox.sections()
        for line in tox.get(section, "commands", fallback="").splitlines()
        if "pytest" in line
    }
    assert set(commands) == {"testenv", "testenv:cov"}
    for section, words in commands.items():
        assert words[:5] == ["pytest", *PARALLEL_OPTIONS], (
            f"[{section}] runs {' '.join(words)!r} — without {PARALLEL_OPTIONS} the "
            "CI jobs run the tests one after another, or build module fixtures in "
            "several workers."
        )
        assert words[-1] == "{posargs:tests/}"


def test_workflows_call_pytest_with_four_workers() -> None:
    calls: dict[str, list[str]] = {}
    for path in sorted((REPO_ROOT / ".github" / "workflows").glob("*.yml")):
        workflow = yaml.safe_load(path.read_text(encoding="utf-8"))
        for job in workflow["jobs"].values():
            for step in job.get("steps") or []:
                for line in str(step.get("run", "")).splitlines():
                    if re.search(r"\bpytest\b", line):
                        calls.setdefault(path.name, []).append(line.strip())
    assert calls == {
        "release.yml": [f"uv run pytest {' '.join(PARALLEL_OPTIONS)} tests/ -v"]
    }, "only release.yml calls pytest without tox, and with the options of tox.ini."


def test_plain_pytest_stays_serial() -> None:
    config = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    addopts = config["tool"]["pytest"]["ini_options"]["addopts"]
    words = shlex.split(addopts) if isinstance(addopts, str) else addopts
    found = [
        word
        for word in words
        if re.match(r"-n|--(numprocesses|maxprocesses|dist|tx|shard)\b", word)
    ]
    assert not found, (
        f"addopts contains {found} — these options belong in tox.ini; here they "
        "would change every local `pytest <file>`."
    )
