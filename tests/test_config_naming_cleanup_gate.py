"""
M012 config naming cleanup gate (SC1-SC4).

Before 1.0.0 three configuration values changed (owner rulings 1A/2A):

- ``typst_package`` was renamed to ``typst_template_package``. The old name
  keeps working in v1.0.0: old only -> used, plus exactly one warning naming
  both names; both set -> the new value wins, plus exactly one warning
  naming both; neither -> no such warning.
- ``typst_use_mitex`` was removed: math always renders through mitex
  (``mi(...)`` / ``mitex(...)``); a ``typst-native`` math node still renders
  as native Typst math; setting the removed value only warns, by name.
- ``typst_package_imports`` was removed: the package import line is always
  ``#import "<package>": <function>``; setting the removed value only warns.

Every case builds the same fixture project
(``tests/fixtures/config_naming_cleanup_gate/``: ``index.rst`` plus
``conf_base.py``) with one case-specific ``conf.py`` tail, through a real
``sys.executable -m sphinx -b typst`` subprocess into a temporary directory.
No Typst package is downloaded: assertions are on the emitted ``.typ`` files
and the build's warning lines. Warning lines are stripped of ANSI SGR
sequences before matching (colour-safe on every platform) and the build runs
under ``LC_ALL=C`` so the warning text is never localised.
"""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from typsphinx.removed_config import REMOVED_CONFIG_VALUES
from typsphinx.template_registry import RESERVED_REGISTRY_KEY, resolve_template_registry

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "config_naming_cleanup_gate"

PACKAGE = "@preview/charged-ieee:0.1.4"
OTHER_PACKAGE = "@preview/charged-ieee:0.0.1"
FUNCTION_TAIL = 'typst_template_function = "ieee"\n'
EXPECTED_IMPORT = f'#import "{PACKAGE}": ieee'

ANSI_SGR = re.compile(r"\x1b\[[0-9;]*m")
OLD_NAME = re.compile(r"\btypst_package\b")
NEW_NAME = re.compile(r"\btypst_template_package\b")


def _run_sphinx_build(source_dir: Path, build_dir: Path):
    """Run ``sphinx-build -b typst`` as a subprocess under ``LC_ALL=C``."""
    env = dict(os.environ, LC_ALL="C")
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "sphinx",
            "-b",
            "typst",
            str(source_dir),
            str(build_dir),
        ],
        capture_output=True,
        text=True,
        env=env,
    )


def _build(tmp_path: Path, case: str, tail: str):
    """
    Assemble the fixture project with ``tail`` appended to its base
    ``conf.py`` under ``<tmp_path>/<case>/src`` and build it into
    ``<tmp_path>/<case>/out``. Every case uses the same relative layout, so
    two cases' outputs are comparable byte for byte.
    """
    src = tmp_path / case / "src"
    src.mkdir(parents=True)
    shutil.copy(FIXTURE_DIR / "index.rst", src / "index.rst")
    base = (FIXTURE_DIR / "conf_base.py").read_text(encoding="utf-8")
    (src / "conf.py").write_text(base + "\n" + tail, encoding="utf-8")
    out = tmp_path / case / "out"
    result = _run_sphinx_build(src, out)
    assert result.returncode == 0, (
        f"sphinx-build -b typst failed for case {case!r}:\n"
        f"stdout: {result.stdout}\nstderr: {result.stderr}"
    )
    return result, out


def _warning_lines(result) -> list[str]:
    combined = result.stdout + "\n" + result.stderr
    lines = (ANSI_SGR.sub("", line) for line in combined.splitlines())
    return [line for line in lines if "WARNING" in line]


def _rename_warnings(result) -> list[str]:
    """Warning lines naming both the old and the new package setting."""
    return [
        line
        for line in _warning_lines(result)
        if OLD_NAME.search(line) and NEW_NAME.search(line)
    ]


def _removed_warnings(result, name: str) -> list[str]:
    pattern = re.compile(rf"\b{re.escape(name)}\b")
    return [
        line
        for line in _warning_lines(result)
        if pattern.search(line) and "removed" in line
    ]


def _wrapper(out: Path) -> str:
    return (out / "manual.typ").read_text(encoding="utf-8")


class TestRegistration:
    """SC1/SC3/SC4: only the new name is registered."""

    def test_only_new_name_is_registered(self, temp_sphinx_app):
        values = temp_sphinx_app.config.values
        assert "typst_template_package" in values
        for removed in ("typst_package", "typst_use_mitex", "typst_package_imports"):
            assert removed not in values, f"{removed!r} must not be registered"

    def test_registry_synthesizes_typst_entry_from_new_name(self):
        config = SimpleNamespace(
            typst_document_templates={},
            typst_template=None,
            typst_template_package=PACKAGE,
            typst_template_function="ieee",
        )
        entry = resolve_template_registry(config, "/nonexistent")[RESERVED_REGISTRY_KEY]
        assert entry.package == PACKAGE
        assert entry.template_function == "ieee"

    def test_removed_messages_name_their_values(self):
        assert "typst_use_mitex" in REMOVED_CONFIG_VALUES
        assert "typst_package_imports" in REMOVED_CONFIG_VALUES


class TestTemplatePackageRename:
    """SC1/SC2 (E1, E2, N1)."""

    def test_new_name_imports_and_applies_the_function(self, tmp_path):
        result, out = _build(
            tmp_path, "new", f'typst_template_package = "{PACKAGE}"\n' + FUNCTION_TAIL
        )
        wrapper = _wrapper(out)
        assert EXPECTED_IMPORT in wrapper.splitlines(), wrapper
        assert "#show: ieee.with(" in wrapper, wrapper
        assert _rename_warnings(result) == []

    def test_old_name_is_byte_identical_and_warns_once(self, tmp_path):
        _, new_out = _build(
            tmp_path, "new", f'typst_template_package = "{PACKAGE}"\n' + FUNCTION_TAIL
        )
        result, old_out = _build(
            tmp_path, "old", f'typst_package = "{PACKAGE}"\n' + FUNCTION_TAIL
        )
        assert (old_out / "manual.typ").read_bytes() == (
            new_out / "manual.typ"
        ).read_bytes()
        assert (old_out / "index.typ").read_bytes() == (
            new_out / "index.typ"
        ).read_bytes()
        warnings = _rename_warnings(result)
        assert len(warnings) == 1, _warning_lines(result)
        assert "v2.0.0" in warnings[0], warnings

    def test_both_set_uses_new_name_and_warns_once(self, tmp_path):
        result, out = _build(
            tmp_path,
            "both",
            f'typst_template_package = "{PACKAGE}"\n'
            f'typst_package = "{OTHER_PACKAGE}"\n' + FUNCTION_TAIL,
        )
        wrapper = _wrapper(out)
        assert EXPECTED_IMPORT in wrapper.splitlines(), wrapper
        assert OTHER_PACKAGE not in wrapper, wrapper
        warnings = _rename_warnings(result)
        assert len(warnings) == 1, _warning_lines(result)

    def test_neither_set_warns_nothing(self, tmp_path):
        result, out = _build(tmp_path, "neither", "")
        assert _rename_warnings(result) == []
        assert "@preview/charged-ieee" not in _wrapper(out)
        for name in ("typst_use_mitex", "typst_package_imports"):
            assert _removed_warnings(result, name) == []


class TestUseMitexRemoved:
    """SC3 (E3, N2)."""

    @pytest.mark.parametrize("value", ["True", "False"])
    def test_removed_value_warns_once_and_math_uses_mitex(self, tmp_path, value):
        result, out = _build(tmp_path, f"mitex_{value}", f"typst_use_mitex = {value}\n")
        assert len(_removed_warnings(result, "typst_use_mitex")) == 1, _warning_lines(
            result
        )
        content = (out / "index.typ").read_text(encoding="utf-8")
        assert "mi(`E = m c^2`)" in content, content
        assert "mitex(`\\frac{a}{b} = c`)" in content, content
        assert "$a + b$" in content, content
        assert "$ x = y $" in content, content

    def test_math_output_identical_with_and_without_removed_value(self, tmp_path):
        _, clean = _build(tmp_path, "clean", "")
        _, stale = _build(tmp_path, "stale", "typst_use_mitex = False\n")
        assert (stale / "index.typ").read_bytes() == (clean / "index.typ").read_bytes()

    def test_converter_is_gone(self):
        import typsphinx.translator as translator

        assert not hasattr(translator.TypstTranslator, "_convert_latex_to_typst")


class TestPackageImportsRemoved:
    """SC4 (E4)."""

    @pytest.mark.parametrize(
        "imports", ["['conference']", "['ieee', 'conference']"], ids=["without", "with"]
    )
    def test_removed_value_warns_once_and_import_is_generated(self, tmp_path, imports):
        result, out = _build(
            tmp_path,
            "imports",
            f'typst_template_package = "{PACKAGE}"\n'
            + FUNCTION_TAIL
            + f"typst_package_imports = {imports}\n",
        )
        assert (
            len(_removed_warnings(result, "typst_package_imports")) == 1
        ), _warning_lines(result)
        wrapper = _wrapper(out)
        import_lines = [
            line
            for line in wrapper.splitlines()
            if line.startswith(f'#import "{PACKAGE}"')
        ]
        assert import_lines == [EXPECTED_IMPORT], wrapper
        assert "conference" not in wrapper, wrapper

    def test_whole_module_import_without_function(self, tmp_path):
        result, out = _build(
            tmp_path,
            "module",
            f'typst_template_package = "{PACKAGE}"\n'
            "typst_package_imports = ['ieee']\n",
        )
        assert len(_removed_warnings(result, "typst_package_imports")) == 1
        import_lines = [
            line
            for line in _wrapper(out).splitlines()
            if line.startswith(f'#import "{PACKAGE}"')
        ]
        assert import_lines == [f'#import "{PACKAGE}"'], _wrapper(out)
