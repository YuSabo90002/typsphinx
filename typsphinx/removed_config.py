"""
Detection for removed ``typst_*`` configuration values.

Sphinx has no built-in mechanism for announcing that a ``conf.py`` sets a
configuration name the extension no longer registers: ``add_config_value()``
only ever adds names, and there is no reverse "this name used to be
registered" lookup. A ``conf.py`` that still sets one of these values
therefore builds successfully today, with zero diagnostic, while doing
something materially different than it did before -- silently.

Two of the names below (``typst_authors``, removed at v0.7.1;
``typst_toctree_defaults``, removed at v0.6.3) had already been
unregistered for two milestones when this module was written, so a
sentinel-default re-registration
(``app.add_config_value("typst_authors", None, ...)`` purely so Sphinx would
raise on an unknown name) cannot see either of them -- Sphinx only validates
names it currently owns. And re-registering ``typst_template_assets`` as an
inert sentinel, solely to make detection easier, would contradict this
project's own rule against leaving inert configuration registered (see
PROJECT.md). The only mechanism that reaches all of these names through one
path is reading the raw, pre-lookup ``conf.py`` namespace directly.
``typst_debug`` (removed at v0.9.8) joined the list later through the
same path, as did ``typst_use_mitex`` and ``typst_package_imports``
(removed at v1.0.0).

The same raw-namespace read also carries the one RENAMED value:
``typst_package`` became ``typst_template_package`` at v1.0.0. The old name
is no longer registered, so Sphinx would otherwise drop it silently and an
existing project would lose its template; ``check_config_at_init()`` copies
it onto the new name (unless the new name is set too) and warns once, naming
both names.

This module exists to be that one path.
"""

from typing import Any

from sphinx.application import Sphinx
from sphinx.config import Config
from sphinx.util import logging

logger = logging.getLogger(__name__)

# D-09: each value gets its own bespoke message -- not one template with a
# substituted replacement -- because the replacement relationship is
# asymmetric and one value has no replacement at all.
REMOVED_CONFIG_VALUES: dict[str, str] = {
    "typst_template_assets": (
        "'typst_template_assets' was removed in v0.9.0 and is now ignored. "
        "Every used template's bundle directory (the resolved template "
        "file's parent) is copied wholesale to the output tree, so MORE "
        "files now reach the output than the explicit list used to select "
        "-- no asset list is needed any more."
    ),
    "typst_authors": (
        "'typst_authors' was removed in v0.7.1 and is now ignored. Rich "
        "author structure (department, organization, location, email) is "
        "expressed through 'typst_template_function's 'params' route "
        "instead, so author department, organization, and email do not "
        "reach the output unless supplied that way."
    ),
    "typst_toctree_defaults": (
        "'typst_toctree_defaults' was removed in v0.6.3 and has no "
        "replacement. It was registered but never read even when it "
        "existed, so deleting it changes no build output."
    ),
    "typst_debug": (
        "'typst_debug' was removed in v0.9.8 and has no replacement. It "
        "was registered but never read, so deleting it changes no build "
        "output."
    ),
    "typst_use_mitex": (
        "'typst_use_mitex' was removed in v1.0.0 and is now ignored. Math "
        "is always rendered through mitex (mi(...) inline, mitex(...) "
        "block); give a math node the 'typst-native' class to write native "
        "Typst math instead. Delete the setting from conf.py."
    ),
    "typst_package_imports": (
        "'typst_package_imports' was removed in v1.0.0 and is now ignored. "
        "The template package import is generated automatically from "
        "'typst_template_package' and 'typst_template_function' "
        '(#import "<package>": <function>). Delete the setting from conf.py.'
    ),
}

# M012 (owner ruling 2A): the one renamed value, old name -> new name. The
# old name keeps working in v1.0.0, with a warning naming both names.
RENAMED_CONFIG_VALUES: dict[str, str] = {
    "typst_package": "typst_template_package",
}


def check_config_at_init(app: Sphinx, config: Config) -> None:
    """
    Warn, by name, about any removed configuration value still present in
    the raw ``conf.py`` namespace.

    D-06: reads ``config._raw_config`` -- the pre-lookup ``conf.py``
    namespace -- defensively via ``getattr(..., {})``, so a future Sphinx
    dropping this private attribute degrades to no-detection at runtime
    rather than raising. The loud failure for that disappearance is a
    test's job (``tests/test_removed_config_deprecation_gate.py``), not a
    runtime crash here.

    A-03: presence of the name in the raw namespace is the trigger,
    regardless of the value assigned to it -- a ``conf.py`` setting a removed
    value to ``None`` or an empty list still means the author wrote the
    line and still holds a wrong belief about what it does.

    D-07/D-08: severity is a bare ``logger.warning`` call carrying no
    keyword arguments at all -- the build continues, matching every other
    warning this extension emits (none of them is individually
    suppressible via ``suppress_warnings``, and this one does not become
    the exception). A user running ``sphinx-build -W`` gets a hard failure
    for free.

    D-10: this handler is connected to the ``config-inited`` event, which
    fires for every builder -- including ``-b html`` -- because
    ``app.builder`` does not exist yet at this point in the build
    lifecycle and the handler cannot narrow itself to the Typst builders.
    This is recorded behaviour, not a defect.
    """
    raw: dict[str, Any] = getattr(config, "_raw_config", {})
    for name, message in REMOVED_CONFIG_VALUES.items():
        if name in raw:
            logger.warning(message)
    _apply_renamed_config_values(config, raw)


def _apply_renamed_config_values(config: Config, raw: dict[str, Any]) -> None:
    """
    Honour a renamed configuration value still set under its old name.

    Old name only: its value is copied onto the new (registered) name, so
    the build behaves exactly as it did before the rename. Both names set:
    the new name wins and the old value is ignored. Either way exactly one
    warning names both names; neither set means no warning. "Set" for the
    new name means present in the raw ``conf.py`` namespace or given as a
    ``-D`` command-line override.
    """
    overrides: dict[str, Any] = getattr(config, "_overrides", {})
    for old_name, new_name in RENAMED_CONFIG_VALUES.items():
        if old_name not in raw:
            continue
        if new_name in raw or new_name in overrides:
            logger.warning(
                f"Both '{old_name}' and '{new_name}' are set; "
                f"'{new_name}' is used and '{old_name}' is ignored. "
                f"'{old_name}' was renamed to '{new_name}' in v1.0.0 -- "
                f"delete '{old_name}' from conf.py."
            )
            continue
        logger.warning(
            f"'{old_name}' was renamed to '{new_name}' in v1.0.0. The old "
            f"name still works in 1.x and will be removed in v2.0.0; rename "
            f"the setting in conf.py to '{new_name}'."
        )
        setattr(config, new_name, raw[old_name])
