"""
Typst writer for docutils.

This module implements the TypstWriter class, which converts docutils
document trees to Typst markup.
"""

import posixpath
from pathlib import PurePosixPath
from types import MethodType
from typing import Any

from docutils import writers
from sphinx.util import logging

from typsphinx.pathfmt import quote_path
from typsphinx.template_engine import (
    TEMPLATE_SEARCH_SUBDIR,
    TemplateEngine,
    derive_typst_lang,
    resolve_package_for_engine,
)
from typsphinx.template_registry import (
    RESERVED_REGISTRY_KEY,
    TemplateRegistryEntry,
    resolve_template_registry,
)
from typsphinx.translator import TypstTranslator, render_include_edge_state
from typsphinx.typst_deps import deps_preamble_lines

logger = logging.getLogger(__name__)


def compute_content_include_path(
    wrapper_relative_dir: str, content_relative_path: str
) -> str:
    """Compute a wrapper's ``#include()`` argument for its own entry's
    content file (B-1/COMP-03 fix).

    This is a genuine two-endpoint ``posixpath.relpath`` computation, NOT
    a depth-only ``"../"`` counter like ``_compute_template_import_path``
    -- Typst's ``#include()`` resolves relative to the INCLUDING file's
    own directory (measured empirically; see 47-RESEARCH.md "Common
    Pitfalls" #3), so both the wrapper's resolved directory and the
    content file's own resolved path must be independently known. Reusing
    the depth-only shape for this job -- assuming the content file is
    always at the outdir root, and that the wrapper's directory equals
    its docname's directory -- is the literal root cause of B-1 and must
    not be reintroduced here.

    Args:
        wrapper_relative_dir: The wrapper's own resolved output
            directory, relative to the outdir root (``""`` for the
            outdir root itself).
        content_relative_path: The content file's own path, relative to
            the outdir root (e.g. ``"guide/index.typ"``).

    Returns:
        The relative path to hand to Typst's ``#include()``.

    Examples:
        >>> compute_content_include_path("", "index.typ")
        'index.typ'
        >>> compute_content_include_path("manuals", "guide/index.typ")
        '../guide/index.typ'
        >>> compute_content_include_path("guide", "guide/index.typ")
        'index.typ'
    """
    start = wrapper_relative_dir or "."
    return posixpath.relpath(content_relative_path, start=start)


# Phase 54 (OUT-04): the reserved top-level output directory every used
# registry key's template bundle is copied wholesale into, one
# subdirectory per key (`<outdir>/_template/<key>/`). Paired with
# `compute_template_import_path()` below -- the same literal must never
# be spelled out a second time at either call site.
TEMPLATE_OUTPUT_DIR = "_template"


def compute_template_import_path(key: str, template_filename: str) -> str:
    """Compute a wrapper's root-absolute import path for its own
    registry key's bundled template (OUT-06).

    Replaces the depth-counted ``"../"`` computation the previous
    per-wrapper-directory helper used to perform against a single
    shared file written at the outdir root. The returned string
    is IDENTICAL for the same key regardless of where the importing
    wrapper is written, because a leading ``/`` makes Typst resolve the
    path against the PROJECT ROOT rather than the importing file's own
    directory -- and the builder already fixes that root at the output
    directory for every compile call (``pdf.py``'s
    ``typst.compile(typ_path, root=root_dir)``), so no depth counting,
    and no dependence on the wrapper's own nesting, is needed at all.

    Args:
        key: The registry key the importing wrapper resolved (TPL-04) --
            the same key ``_copy_used_template_bundles()`` (builder.py)
            copies this bundle under.
        template_filename: The resolved template's own basename (e.g.
            ``"base.typ"``), exactly as copied into
            ``<outdir>/_template/<key>/`` alongside the rest of its
            bundle.

    Returns:
        The complete root-absolute import path, including the ``.typ``
        suffix, e.g. ``"/_template/typst/base.typ"``.

    Examples:
        >>> compute_template_import_path("typst", "base.typ")
        '/_template/typst/base.typ'
        >>> compute_template_import_path("report", "custom.typ")
        '/_template/report/custom.typ'
    """
    return f"/{TEMPLATE_OUTPUT_DIR}/{key}/{template_filename}"


def _entry_element_value(entry: tuple, index: int, default: str) -> str:
    """Read ``entry[index]`` positionally, off the SPECIFIC entry a
    wrapper is being generated for (D-08).

    A wrapper reads its title/author metadata off the specific entry it
    is being generated for, never by searching ``typst_documents`` for
    other entries that happen to share the same docname -- two entries
    naming one docname each keep their OWN title and author, so wrapper
    generation order can never decide metadata. (The docname first-match
    search that used to exist alongside this positional read was removed
    in 47-12-PLAN.md; see that plan and D-08 for the superseded shape and
    why it had no production consumer.)

    - Entry too short to have ``index``, or the element is ``None`` ->
      ``default`` (silent, D-02).
    - Element present and a ``str`` (including ``""``) -> returned
      verbatim (D-01: an empty string is a value, not a fallback signal).
    - Element present but not a ``str`` -> a logged warning naming the
      element index, the entry's docname and the value it is falling
      back to, then ``default`` (D-02).

    Args:
        entry: The specific ``typst_documents`` tuple this wrapper is
            being generated for.
        index: The tuple element to resolve (2 for title, 3 for author).
        default: The value to fall back to (``config.project`` or
            ``config.author``).

    Returns:
        The resolved ``str`` value.
    """
    if len(entry) <= index:
        return default
    value = entry[index]
    if value is None:
        return default
    if not isinstance(value, str):
        logger.warning(
            f"typst_documents element [{index}] for docname "
            f"{entry[0]!r} is not a str: {value!r} -- "
            f"falling back to {default!r}"
        )
        return default
    return value


class TypstWriter(writers.Writer):
    """
    Writer class for Typst output format.

    This writer converts docutils document trees to Typst markup files.
    """

    supported = ("typst",)
    """Formats this writer supports."""

    def __init__(self, builder: Any) -> None:
        """
        Initialize the writer.

        Args:
            builder: The Sphinx builder instance
        """
        super().__init__()
        self.builder = builder

    @staticmethod
    def _compute_template_import_path(docname: str) -> str:
        """
        DEAD CODE (confirmed zero non-docstring callers since Phase 53;
        see ``54-CONTEXT.md``'s Deferred Ideas -- Phase 54 does not chase
        its removal). Left in place, historical, unreachable from any
        production or test call site.

        Historically computed the master document's import path for the
        single shared ``_template.typ`` file that used to be written at
        the outdir root by a now-deleted ``builder.py`` method (Phase 54
        replaced that write entirely with the per-key bundle copied to
        ``<outdir>/_template/<key>/``, imported by the ROOT-ABSOLUTE path
        ``compute_template_import_path()`` in this module computes -- see
        that function instead for the live equivalent). This function's
        own depth-only climb-to-root shape is preserved below unchanged,
        purely as a historical artifact.

        Args:
            docname: Master document name (e.g. ``"index"``,
                ``"api/index"``, or ``"_template/index"``).

        Returns:
            The complete relative import path, including the ``.typ``
            suffix, e.g. ``"_template.typ"`` or ``"../_template.typ"``.

        Examples:
            >>> TypstWriter._compute_template_import_path("index")
            '_template.typ'
            >>> TypstWriter._compute_template_import_path("api/index")
            '../_template.typ'
            >>> TypstWriter._compute_template_import_path("_template/index")
            '../_template.typ'

        Notes:
            Closes gap ``G-22.1-4`` / review finding CR-01: the previous
            implementation relativized the master's docname against a
            synthetic sentinel target docname (the literal string
            ``"_template"``) via the translator's docname-to-docname
            relativization helper. When the master's own directory portion
            was ITSELF literally named ``_template``, that sentinel collided
            with a real path component, and the helper's same-directory
            resolution logic produced a stem-less result that, once
            concatenated with ``".typ"``, was malformed (e.g. a bare
            ``"..typ"`` or ``"../.typ"``). Computing the upward-segment count
            directly from the master's own directory depth removes the
            string-equality dependence entirely, so no directory name can
            ever collide with or impersonate the reserved basename.
        """
        depth = len(PurePosixPath(docname).parent.parts)
        return "".join(["../"] * depth) + "_template.typ"

    def _add_registered_handlers(self, visitor: TypstTranslator) -> None:
        """
        Put the handlers that extensions registered on the translator.

        Those of ``app.add_node(..., typst=...)`` hold for both builders. The
        ``typstpdf`` builder prefers its own, node by node; Sphinx would look for
        all of them under one name.

        A handler replaces the methods of typsphinx for the node. Without a
        function for the departure, nothing happens there. The methods of
        :class:`TypstTranslator` call each other through the class, so that a
        handler gets only nodes that it is registered for.

        Args:
            visitor: The translator of this document
        """
        # ``builder.app`` is deprecated.
        registry = getattr(self.builder, "_registry", None)
        registered = getattr(registry, "translation_handlers", None)
        if not isinstance(registered, dict):
            # Unit tests use a builder without Sphinx.
            return
        handlers = {
            **registered.get("typst", {}),
            **registered.get(self.builder.name, {}),
        }
        for name, (visit, depart) in handlers.items():
            setattr(visitor, f"visit_{name}", MethodType(visit, visitor))
            setattr(
                visitor,
                f"depart_{name}",
                MethodType(depart or (lambda _self, _node: None), visitor),
            )

    def translate(self) -> None:
        """
        Translate the document tree to the CONTENT file's Typst markup.

        Every docname's content file is written unconditionally (COMP-01/
        OUT-03), carrying no template application -- template application
        now belongs exclusively to ``render_wrapper()``, which the
        builder calls separately, once per ``typst_documents`` entry
        naming this docname. D-06 makes the shared ``deps.typ`` import
        plus ``typsphinx-init`` unconditional here: this is exact status-quo
        preservation for what used to be an "included document", and it
        is only a NEW preamble for a docname that used to be a master's
        single undivided file.
        """
        # Generate body content
        self.visitor = TypstTranslator(self.document, self.builder)
        self._add_registered_handlers(self.visitor)
        self.document.walkabout(self.visitor)
        body = self.visitor.astext()

        # WORKAROUND: For some Sphinx documents, visit_document may not be called
        # Ensure body is wrapped in code mode block
        if not body.startswith("#{"):
            body = "#{\n" + body
        if not body.endswith("}\n"):
            body = body + "}\n"

        # D-06: unconditional for EVERY content file. Typst's #include()
        # does not inherit imports from the parent file, so each content
        # file imports the shared /_typsphinx/deps.typ (written by
        # TypstBuilder.finish()) and applies its typsphinx-init show rule
        # itself, regardless of whether it is also #include()d by a wrapper.
        imports = deps_preamble_lines()
        imports.append("")
        self.output = "\n".join(imports) + "\n" + body

    def render_wrapper(
        self,
        entry: tuple,
        doctree: Any,
        wrapper_relative_dir: str,
        content_relative_path: str,
        edge_keys: tuple[str, ...] = (),
        template_entry: TemplateRegistryEntry | None = None,
    ) -> str:
        """
        Render a wrapper ``.typ`` document for one ``typst_documents``
        entry: the full template application plus this master's own
        include-edge state publication (Phase 49, COMP-05/COMP-06) and a
        single ``#include()`` of that entry's own content file.

        This is the surviving half of what ``translate()`` used to do
        for a "master document" -- template application never changes
        shape, only its trigger (per-entry, not per-docname) and its
        body (a state publication plus an ``#include()``, not the
        translated doctree).

        Args:
            entry: The specific ``typst_documents`` tuple this wrapper
                is being generated for
                (docname, target, title, author[, documentclass]); the
                optional fifth element is a key of
                ``typst_document_templates``.
            doctree: The master document's OWN doctree -- consulted only
                for ``extract_toctree_options()`` (toctree display
                options such as maxdepth/numbered/caption reach the
                template).
            wrapper_relative_dir: The wrapper's own resolved output
                directory, relative to the outdir root (``""`` for the
                outdir root itself).
            content_relative_path: The entry's content file's own path,
                relative to the outdir root (e.g. ``"guide/index.typ"``).
            edge_keys: This master's own derived edge keys, in discovery
                order (``TypstBuilder._build_include_edge_map()``'s
                return value for this master's docname). Defaults to an
                empty tuple so every EXISTING direct caller (several unit
                tests construct a ``TypstWriter`` and call this method
                without deriving a mapping first) keeps working
                unchanged -- an empty published array makes every
                compile-time guard in every content file false, which is
                the correct, safe default when no edge mapping was ever
                derived.
            template_entry: The resolved ``TemplateRegistryEntry`` this
                wrapper's template is built from (Phase 53, TPL-01/TPL-03).
                Defaults to ``None`` so every EXISTING direct caller keeps
                working unchanged -- when ``None``, the built-in ``"typst"``
                entry is derived through the same
                ``resolve_template_registry()`` function the builder's
                write path calls, never a second, independently-written
                config read.

        Returns:
            The complete wrapper ``.typ`` document text.
        """
        docname = entry[0]
        include_path = compute_content_include_path(
            wrapper_relative_dir, content_relative_path
        )
        # Phase 49 (COMP-06): the publication line comes FIRST, with
        # nothing between it and the existing content-include line (the
        # Emission contract's wrapper body shape) -- this master's own
        # edge keys must already be published by the time the included
        # content file's own compile-time guards are evaluated.
        state_line = render_include_edge_state(edge_keys)
        body = f'{state_line}\n#include("{include_path}")\n'

        config = self.builder.config

        # Phase 53 (TPL-01/TPL-03): build the TemplateEngine from a
        # resolved TemplateRegistryEntry -- never by re-reading
        # `typst_template` / `typst_template_package` / `typst_template_function`
        # off `config` directly. When no entry was threaded in (every
        # EXISTING direct caller), derive the built-in "typst" entry
        # through the SAME `resolve_template_registry()` function the
        # builder's write path calls -- one derivation point, never two.
        resolved_entry = template_entry
        if resolved_entry is None:
            resolved_entry = resolve_template_registry(
                config, str(self.builder.srcdir)
            )[RESERVED_REGISTRY_KEY]

        raw_template_path = resolved_entry.template
        typst_package = resolved_entry.package

        import os

        template_path = raw_template_path
        if template_path:
            # Resolve relative path from source directory
            source_dir = self.builder.srcdir
            template_path = os.path.join(source_dir, template_path)

        # D-01/D-03 routing decision -- see `resolve_package_for_engine()` for
        # the rule and why it lives in exactly one place (WR-04). The both-set
        # case is announced with a build warning in builder.py's
        # `_copy_used_template_bundles()` (which runs once per build, per
        # used key, unlike this per-document method).
        package_for_engine = resolve_package_for_engine(
            typst_package, raw_template_path
        )

        # D-11: global `typst_template_mapping` reaches ONLY the "typst"
        # key's engine -- every other key passes `None`, which
        # `TemplateEngine.__init__` then resolves to its own
        # `DEFAULT_PARAMETER_MAPPING` or `{}`-when-package rule
        # (template_engine.py:230-238), never an inherited global.
        parameter_mapping = None
        if resolved_entry.key == RESERVED_REGISTRY_KEY:
            parameter_mapping = getattr(config, "typst_template_mapping", None)

        # Phase 54 (D-14): the shadow-template search path is
        # <srcdir>/_typst, never srcdir itself -- leaving srcdir in as a
        # fallback member would republish the user's entire source tree
        # as the "typst" key's bundle the moment a stray base.typ sits
        # at srcdir's own root (Pitfall 0 / the resolved A-01 assumption
        # in 54-CONTEXT.md). See TEMPLATE_SEARCH_SUBDIR's own docstring
        # in template_engine.py.
        search_paths = [os.path.join(str(self.builder.srcdir), TEMPLATE_SEARCH_SUBDIR)]

        # Create template engine
        template_engine = TemplateEngine(
            template_path=template_path,
            search_paths=search_paths,
            parameter_mapping=parameter_mapping,
            typst_package=package_for_engine,
            typst_template_function=resolved_entry.template_function,
        )

        # Gather Sphinx metadata. "copyright" is deliberately NOT included --
        # nothing in DEFAULT_PARAMETER_MAPPING names it and typst_elements no
        # longer rides along in this dict (D-08), so it can never reach
        # project() (structural non-leak, CONF-04/SC#4).
        #
        # D-08: "project"/"author" are read POSITIONALLY off THIS
        # wrapper's own entry tuple, via `_entry_element_value()` --
        # never via a docname first-match search over `typst_documents`.
        # Two entries naming the same docname must each keep their own
        # title/author, so wrapper generation order never decides
        # metadata.
        sphinx_metadata = {
            "project": _entry_element_value(entry, 2, config.project),
            "author": _entry_element_value(entry, 3, config.author),
            "release": config.release,
        }

        # CONF-04: typst_elements is passed to map_parameters() as its OWN
        # keyword argument -- never merged into sphinx_metadata (D-05). This
        # keeps the curated allowlist merge structurally separate from
        # baseline Sphinx metadata all the way to map_parameters(), which is
        # what makes the copyright/baseline non-leak (SC#4) a structural
        # guarantee rather than a filter (Pitfall 3).
        typst_elements = getattr(config, "typst_elements", {})

        # CONF-12/D-I: auto-derive the Typst typesetting `lang` from
        # Sphinx's `language` config on EVERY non-package route --
        # uses_bundled_default_template() is the single judgment
        # (narrowed by D-I to `not self.typst_package`), so it is now True
        # for the bundled default template, an explicit typst_template, AND
        # a <srcdir>/_typst/base.typ shadow alike; it stays False only for the
        # package-alone path, where typsphinx cannot introspect a
        # third-party function's signature (D-C) and so never hands it a
        # `lang` parameter that function never declared (SC#3). Read
        # `language` defensively via getattr and let derive_typst_lang()
        # handle a missing/malformed value -- never pre-validate or raise
        # here (D-03).
        auto_lang = None
        if template_engine.uses_bundled_default_template():
            sphinx_language = getattr(config, "language", None)
            auto_lang = derive_typst_lang(sphinx_language)

        # D-05: pre-merge the auto-derived value UNDER the user's typst_elements
        # via a plain dict union whose right-hand operand is the config
        # value -- so an explicit typst_elements["lang"] always wins on
        # collision, structurally, with zero new precedence logic inside
        # map_parameters() itself. Deliberately NEW dict/NEW name
        # (effective_elements): never reuse the bare `typst_elements` name
        # for the merged result (a copy-paste that keeps the old name
        # silently drops auto-derivation), and never mutate `typst_elements`
        # itself (it is the user's own live config value; `update()`/
        # `setdefault()` here would leak state across wrapper documents in a
        # multi-master build). The right operand is normalized with `or {}`
        # because Sphinx only WARNS on a wrong-typed config value -- a
        # conf.py setting `typst_elements = None` reaches us as None, and
        # map_parameters() has always normalized it the same way. Without
        # this, the union would raise TypeError and abort the whole build.
        effective_elements = ({"lang": auto_lang} if auto_lang else {}) | (
            typst_elements or {}
        )

        # Map parameters
        params = template_engine.map_parameters(
            sphinx_metadata, typst_elements=effective_elements
        )

        # Extract toctree options and add to parameters. Still reads the
        # MASTER's own doctree -- toctree display options belong to the
        # document that declares the toctree, unaffected by the
        # content/wrapper split.
        toctree_options = template_engine.extract_toctree_options(doctree)
        params.update(toctree_options)

        # Render with template (using separate template file).
        #
        # Phase 54 (OUT-04/OUT-06): `_copy_used_template_bundles()`
        # (builder.py, finish()-time) copies this entry's resolved
        # registry key's bundle wholesale to
        # `<outdir>/_template/<key>/`. `compute_template_import_path()`
        # computes a ROOT-ABSOLUTE import path from the key and the
        # resolved template's own basename -- not from the wrapper's own
        # nesting depth -- so every wrapper naming the same key imports
        # the identical string regardless of where it is written
        # (OUT-06). Resolving here (rather than inside
        # compute_template_import_path() itself) reuses the SAME
        # TemplateEngine instance already constructed above, so the
        # write-time wrapper and the finish-time bundle copy can never
        # resolve to two different files for the same build.
        #
        # D-01: a package configured ALONE (no custom template) must not
        # reference a bundle -- `_copy_used_template_bundles()`
        # (builder.py) deliberately copies nothing for that case, and an
        # unconditional computation here would produce a wrapper that
        # imports a file the builder never copied, making the entire
        # package-alone path unbuildable.
        if typst_package and not raw_template_path:
            template_file = None
        else:
            resolution = template_engine.resolve_template()
            template_file = compute_template_import_path(
                resolved_entry.key, resolution.path.name
            )
        logger.debug(
            f"Rendering wrapper for docname {docname!r} at "
            f"wrapper_relative_dir={quote_path(wrapper_relative_dir)}, "
            f"include_path={quote_path(include_path)}, "
            f"template_file={quote_path(template_file)}"
        )
        return template_engine.render(params, body, template_file=template_file)
