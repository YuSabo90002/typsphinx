"""
Gate for `.github/renovate.json`: Renovate updates the default Typst packages, nothing
else.

It runs the patterns of the config on the real files, as Renovate does, so a change to
the layout of `DEFAULT_PACKAGES` or of the version table in the user guide cannot
silently stop the updates.
"""

import json
import re
from pathlib import Path

import pytest
import yaml

from typsphinx.typst_deps import DEFAULT_PACKAGES

REPO_ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads(
    (REPO_ROOT / ".github" / "renovate.json").read_text(encoding="utf-8")
)
FILES = ["typsphinx/typst_deps.py", "docs/source/user_guide/templates.rst"]


def _repository_files() -> list[str]:
    folders = ("typsphinx", "docs/source", "examples", "tests", ".github")
    paths = [p for f in folders for p in (REPO_ROOT / f).rglob("*") if p.is_file()]
    paths += [p for p in REPO_ROOT.iterdir() if p.is_file()]
    return [p.relative_to(REPO_ROOT).as_posix() for p in paths]


def _matching_files(manager: dict) -> list[str]:
    patterns = manager["managerFilePatterns"]
    assert all(p.startswith("/") and p.endswith("/") for p in patterns), patterns
    return [
        f for f in _repository_files() if any(re.search(p[1:-1], f) for p in patterns)
    ]


def _matches(index: int, text: str) -> list[re.Match[str]]:
    (pattern,) = CONFIG["customManagers"][index]["matchStrings"]
    # Named groups are written (?<name>...) in JavaScript.
    return list(re.finditer(pattern.replace("(?<", "(?P<"), text))


def _found(index: int, text: str) -> list[tuple[str, str]]:
    return [(m["depName"], m["currentValue"]) for m in _matches(index, text)]


def test_only_the_custom_managers_are_enabled() -> None:
    assert CONFIG["enabledManagers"] == ["custom.regex"]
    assert CONFIG["vulnerabilityAlerts"] == {"enabled": False}
    # A preset ("extends"), automerge or another manager needs a further key.
    assert set(CONFIG) == {
        "$schema",
        "description",
        "enabledManagers",
        "customManagers",
        "vulnerabilityAlerts",
        "semanticCommits",
        "commitMessageTopic",
    }


def test_dependabot_keeps_python_and_the_actions() -> None:
    text = (REPO_ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8")
    updates = yaml.safe_load(text)["updates"]
    assert [u["package-ecosystem"] for u in updates] == ["uv", "github-actions"]


def test_each_manager_reads_one_file() -> None:
    assert [_matching_files(m) for m in CONFIG["customManagers"]] == [
        [file] for file in FILES
    ]


@pytest.mark.parametrize("index", [0, 1], ids=FILES)
def test_patterns_find_the_default_packages(index: int) -> None:
    manager = CONFIG["customManagers"][index]
    assert manager["customType"] == "regex"
    assert manager["datasourceTemplate"] == "typst"
    assert manager["packageNameTemplate"] == "preview/{{{depName}}}"
    text = (REPO_ROOT / FILES[index]).read_text(encoding="utf-8")
    assert _found(index, text) == [(p.name, p.version) for p in DEFAULT_PACKAGES]


@pytest.mark.parametrize("package", DEFAULT_PACKAGES, ids=lambda p: p.name)
@pytest.mark.parametrize("index", [0, 1], ids=FILES)
def test_an_update_changes_one_package(index: int, package) -> None:
    """Renovate replaces the matched version; the patterns must read the result."""
    text = (REPO_ROOT / FILES[index]).read_text(encoding="utf-8")
    (match,) = [m for m in _matches(index, text) if m["depName"] == package.name]
    start, end = match.span("currentValue")
    assert _found(index, f"{text[:start]}10.20.30{text[end:]}") == [
        (p.name, "10.20.30" if p == package else p.version) for p in DEFAULT_PACKAGES
    ]
