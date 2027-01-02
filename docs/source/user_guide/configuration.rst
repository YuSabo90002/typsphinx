Configuration
=============

This page documents all configuration options available for typsphinx.

Basic Configuration
-------------------

Add these settings to your ``conf.py`` file:

Project Information
~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   project = "My Project"
   copyright = "2025, Author Name"
   author = "Author Name"
   release = "1.0.0"

These are standard Sphinx settings that typsphinx uses for document metadata.

Typst Documents
~~~~~~~~~~~~~~~

Define which documents to build:

Setting ``typst_documents`` is optional. When it is absent, typsphinx
derives a single entry from ``root_doc``, ``project``, and ``author``, with
the target stem produced by the same ``make_filename_from_project`` helper
Sphinx's own LaTeX builder uses. An explicitly-set value always wins,
including an explicit empty list, because Sphinx resolves a raw user-set
config value before falling back to a callable default. The derived entry
makes the root document a master, so its emitted ``.typ`` receives the full
template wrapper.

.. code-block:: python

   typst_documents = [
       ("index", "output", "Title", "Author", "typst"),
   ]

Each tuple contains:

1. **Source file** (without ``.rst`` extension)
2. **Wrapper output target** -- names the entry's **wrapper** file only; it
   does not govern the entry's content file, which is written separately
   under the entry's own source docname. A literal trailing ``.typ`` is
   stripped if present, and nothing else is, so a stem containing a period
   such as ``v1.2-manual`` is preserved intact. A path in the target is
   honoured relative to the output directory: a target of
   ``"manuals/guide.typ"`` writes the wrapper to ``manuals/guide.typ``
   under the output directory. Three shapes are still refused, each with a
   build warning and a basename fallback written at the output root
   instead: a target with a ``..`` path segment, an absolute target, and a
   drive-qualified target -- the drive-qualified check is a pure
   string-shape test, so a Windows-shaped target (``"C:manual"``) is
   refused identically on every platform. See :doc:`output_layout` for
   worked examples of both the honoured-path and the refused shapes.
3. **Document title** -- the entry's own value is used when present,
   including an empty string, which renders as an empty title: an empty
   string is a *value*, not a signal to fall back. When the element is
   absent or ``None``, typsphinx falls back to ``project``. A non-``str``
   value emits a build warning and then falls back to ``project`` as well.
4. **Author** -- resolved the same way as the title: a present value wins
   (including ``""``); an absent, ``None``, or non-``str`` value falls back
   to ``author``, with a build warning for the non-``str`` case. Whether
   this resolved value reaches the template's ``authors`` parameter is
   settled by whether the active parameter mapping sends ``"author"`` to
   the template parameter named ``authors``, which is what the default
   mapping does. `Author Information`_ below states the full mapping rule,
   including the two cases this summary does not cover: a mapping that
   sends ``"author"`` to a different parameter, and a mapping that sends a
   different key to ``authors``. That mapping-stage outcome is itself
   subordinate to whether ``typst_template_function``'s dict-form
   ``params`` is declared at all -- a user who has named both the template
   function and its arguments has already made a more specific decision
   than either, and when ``params`` is present it is the *complete*
   parameter set, discarding whatever the mapping stage produced.
5. **Document registry key** -- the registry key into
   ``typst_document_templates`` that this entry's wrapper resolves its
   template, package, and template function through. An absent
   element [4] resolves to the reserved ``"typst"`` registry key, which
   typsphinx synthesizes on every build from the global
   ``typst_template`` / ``typst_template_package`` / ``typst_template_function``
   settings -- so a four-element entry and a five-element entry naming
   ``"typst"`` behave identically. The lookup is exact string equality
   and is never case-folded: a registry declaring ``"Paper"`` does not
   satisfy an entry naming ``"paper"``. See `Per-Document Templates`_
   below for the registry itself, including what happens when a named
   key is not registered. Real five-element tuples already exist in this
   repository -- ``docs/source/conf.py`` and both ``examples/charged-ieee``
   configs (``approach1`` and ``approach2``) all set one -- so this is not
   merely a hypothetical shape.

Template Configuration
----------------------

Template Function
~~~~~~~~~~~~~~~~~

Specify the Typst template function:

.. code-block:: python

   # Only the name: a function of your own template
   typst_template_function = "project"

.. code-block:: python

   # Name and arguments: here a function of a template package
   typst_template_package = "@preview/charged-ieee:0.1.4"
   typst_template_function = {
       "name": "ieee",
       "params": {
           "title": "My Paper",
           "authors": [{"name": "Author Name"}],
           "abstract": "This paper presents...",
           "index-terms": ["AI", "ML"],
       }
   }

``params`` holds **all** arguments of the function. typsphinx adds none, so
name the title and the authors there too.

Custom Template File
~~~~~~~~~~~~~~~~~~~~

Use a custom Typst template file:

.. code-block:: python

   typst_template = "_typst/custom.typ"

The template file should define a ``project`` function (or the function
specified in ``typst_template_function``).

The template's own directory must not also be named in Sphinx's own
``templates_path`` -- since the whole bundle directory is copied to the
output, doing so would republish the project's Sphinx template directory
in the build output. This repository uses ``_typst/`` for exactly that
reason.

Template Parameter Mapping
~~~~~~~~~~~~~~~~~~~~~~~~~~

``typst_template_mapping`` maps Sphinx metadata to template parameters:

.. code-block:: python

   typst_template = "_typst/mapped.typ"
   typst_template_mapping = {
       "project": "doc_title",
       "author": "doc_authors",
       "release": "version",
   }

Keys are Sphinx metadata names; values are the template parameter names
they map to. When the value is unset, the default mapping sends
``project`` to ``title``, ``author`` to ``authors`` and ``release`` to
``date``.

Other names than these need a template of your own, because the default
template does not know them. The template must also declare ``title``,
``authors``, ``date`` and ``lang``: typsphinx still passes them, and Typst
stops at an argument that a function does not declare. If the mapping does
not name them, ``title`` and ``authors`` are empty and ``date`` is
``none``.

.. code-block:: typst

   // _typst/mapped.typ
   #let project(
     doc_title: "",
     doc_authors: (),
     version: none,
     title: "",
     authors: (),
     date: none,
     lang: "en",
     body
   ) = {
     set text(lang: lang)
     align(center)[
       #text(size: 24pt, weight: "bold")[#doc_title]

       #doc_authors.join(", ")

       Version #version
     ]
     body
   }

This template fits a master document without a toctree and a ``conf.py``
without ``typst_elements``. Otherwise it needs more parameters; see the
Standard Parameters section of :doc:`templates`.

Typst Dependencies
~~~~~~~~~~~~~~~~~~

Every ``typst`` and ``typstpdf`` build writes one dependencies file,
``<outdir>/_typsphinx/deps.typ``. It holds the Typst Universe package
imports (codly, codly-languages, mitex, gentle-clues and diagraph) and the
``typsphinx-init`` show function. Every content file and every wrapper
imports it as ``/_typsphinx/deps.typ``; see :doc:`templates` for the full
list of names it exports.

``typst_dependencies`` replaces that generated file with your own:

.. code-block:: python

   # Default: typsphinx generates _typsphinx/deps.typ itself
   typst_dependencies = None

   # Use your own file instead
   typst_dependencies = "_typst/deps.typ"

- **Path rule.** The value is a path relative to the source directory
  (the directory holding ``conf.py``), or an absolute path. It is
  resolved the same way as ``typst_template``.
- **One global file.** The value applies to the whole build. There is
  one dependencies file per build, never one per template or per
  ``typst_documents`` entry, because every wrapper includes the same
  shared content files.
- **Verbatim copy.** The named file is copied byte-identical to
  ``<outdir>/_typsphinx/deps.typ``. typsphinx does not read, rewrite or
  re-encode it, and generates no default file next to it.
- **Default when unset.** When the value is ``None`` (the default),
  typsphinx generates the default file with the package versions it
  ships with.
- **Build stop.** An empty string, a non-string value, or a path that
  does not name an existing file stops the build before any ``.typ`` file
  is written. The message starts with ``typst_dependencies:`` and names
  the configured value; see `When the Build Stops`_.

.. warning::

   Only the default package versions are supported. The translator emits
   calls written against the APIs of the default versions, so output
   built with a replaced ``deps.typ`` is not guaranteed to compile or to
   render correctly -- a replaced file is used at your own risk. A
   replaced file must still export every name listed in
   :doc:`templates`, or the generated ``.typ`` files will not compile.

Template Package
~~~~~~~~~~~~~~~~

Use a template package from Typst Universe as the document template:

.. code-block:: python

   typst_template_package = "@preview/charged-ieee:0.1.4"
   typst_template_function = {
       "name": "ieee",
       "params": {
           "title": "My Paper",
           "authors": [{"name": "Author Name"}],
       }
   }

The wrapper imports the template function from the package
(``#import "@preview/charged-ieee:0.1.4": ieee``) and applies it with the
arguments in ``params``. A package always needs a
``typst_template_function`` that names one of its functions; without it, the
PDF build fails. The import line is always generated -- there is no setting that replaces
it. ``typst_template_package`` applies only when ``typst_template`` is not
set: an explicit ``typst_template`` wins and the package is ignored, with a
warning. This setting selects a *template*; the packages every generated
file imports (codly, mitex and so on) come from ``deps.typ`` instead -- see
`Typst Dependencies`_ above.

.. note::

   Before v1.0.0 this setting was named ``typst_package``. The old name
   still works in v1.0.0, but every build that sets it prints a warning
   naming both names; when both are set, ``typst_template_package`` is
   used. Rename the setting in ``conf.py`` to migrate. The
   ``typst_package_imports`` setting was removed in v1.0.0: delete it, the
   template function import is generated automatically.

Template Assets
~~~~~~~~~~~~~~~

Every used template's bundle directory (the resolved template file's own
parent directory) is copied wholesale to the output tree automatically --
images, logos, and any other file alongside the template file all
reach the output with no configuration needed.

Fonts are an exception: Typst does not look for fonts in this directory. A
font must be installed on the system that builds the PDF, or be in a directory
that `Compiler Options`_ names.

See :doc:`templates` for detailed examples.

Per-Document Templates
~~~~~~~~~~~~~~~~~~~~~~

Every ``typst_documents`` entry's registry key (element [4], or the
reserved ``"typst"`` key when the element is absent) selects a
definition from ``typst_document_templates`` -- the dict mapping a
registry key to its own ``template``, ``package``, and
``template_function`` settings, so each master document can use a
different Typst template, Typst Universe package, or template-function
arguments instead of one globally-configured template being applied to
every master.

Setting ``typst_document_templates`` is entirely additive: a ``conf.py``
that never sets it behaves exactly as before, using only the synthesized
reserved key.

**Definition schema.** A definition is a dict with either ``template`` or
``package``, not both. A definition with neither of them uses the default
template. ``template_function`` is optional for a template and required for
a package. It has the same forms as `Template Function`_ above. The key
``typst`` is reserved and may not be declared in
``typst_document_templates``.

**Worked example.** ``typst_document_templates`` declaring one key on the
``template`` route, and a ``typst_documents`` list with two entries --
one resolving to the reserved key, one naming the declared key:

.. code-block:: python

   typst_document_templates = {
       "report": {
           "template": "_typst/report.typ",
       },
   }

   typst_documents = [
       ("index", "manual", "Manual", "Author Name"),
       ("summary", "report", "Report", "Author Name", "report"),
   ]

The first entry has no element [4], so its wrapper resolves through the
synthesized reserved ``typst`` key -- using whatever ``typst_template`` /
``typst_template_package`` / ``typst_template_function`` are globally configured.
The second entry's element [4] names ``report``, so its wrapper instead
uses ``report``'s own ``_typst/report.typ`` template, independent of the
global settings.

**Package route.** A definition may use ``package`` instead of
``template``:

.. code-block:: python

   typst_document_templates = {
       "ieee": {
           "package": "@preview/charged-ieee:0.1.4",
           "template_function": {
               "name": "ieee",
               "params": {
                   "title": "My Paper",
                   "authors": [{"name": "Author Name"}],
               },
           },
       },
   }

   typst_documents = [
       ("index", "paper", "My Paper", "Author Name", "ieee"),
   ]

The wrapper for a key using ``package`` imports the Typst Universe
package directly, matching the shape shown in `Template Package`_ above --
and no bundle is copied for that key.

**Which bundles reach the output.** Every key some ``typst_documents``
entry actually names has its bundle -- the resolved template file's own
parent directory -- copied wholesale to the output tree; a key that is
declared but that no entry names is still validated, but its bundle is
not copied. See :doc:`output_layout` for where the copies land. Nothing
under the output directory is ever deleted, so a file removed from a
source bundle can linger at the destination across an incremental
rebuild.

**Empty registry.** An empty ``typst_document_templates`` dict is
accepted, and leaves only the synthesized reserved key -- the same state
as not setting the value at all.

Registry Key Naming Rules
^^^^^^^^^^^^^^^^^^^^^^^^^^

A registry key becomes a directory name under the output tree's reserved
``_template/`` directory, so it must be a single, portable path segment.
The seven shapes below are refused, in the order they are checked:

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - Rejected key shape
     - Why
   * - Empty or whitespace-only
     - A key becomes a directory name, so it must contain at least one
       non-whitespace character.
   * - Exactly ``.`` or ``..``
     - These are reserved by every filesystem for the current and parent
       directory.
   * - Contains a path separator (``/`` or ``\``)
     - A registry key is a single path segment; a separator would split
       it into more than one.
   * - A Windows reserved device name, matched case-insensitively
       against everything before the first ``.`` -- ``CON.txt`` is
       reserved, ``ICONIC`` is not
     - Some of these names cannot be created as an ordinary file or
       directory on Windows.
   * - Ends with a trailing dot
     - Windows silently strips a trailing dot from a directory name, so
       the written directory would not match the declared key.
   * - Ends with a trailing space
     - Windows silently strips a trailing space from a directory name,
       for the same reason.
   * - Differs from another declared key only by case
     - Two keys that fold to the same directory name would collide when
       their bundles are copied to the output tree.

The case comparison in the last row folds ``/``/``\`` separators,
normalizes path shape, then applies Python's ``casefold()`` -- and
applies no Unicode normalization at all, so the composed (NFC) and
decomposed (NFD) spellings of one accented character are two DIFFERENT
keys, on every platform, with no ``sys.platform`` branch.

A declared key that folds onto the reserved ``typst`` key the same way is
also refused, before any file is written -- reported by the
``pre-write template path failure(s):`` shape below, not by this
key-shape check itself, since the comparison there is against the
synthesized built-in key rather than another declared key.

The ``typst_documents`` element [4] lookup itself, in contrast, is exact
``str`` equality and is never case-folded, so a key must be spelled in an
entry exactly as it was declared.

When the Build Stops
^^^^^^^^^^^^^^^^^^^^^

A misconfigured registry, an unwritable template bundle, or a bad
``typst_dependencies`` value stops the build with an ``ExtensionError``. The table below identifies each
config-caused shape by the leading clause of the message it raises;
column three names what to change.

.. list-table::
   :header-rows: 1
   :widths: 30 35 35

   * - What went wrong
     - What the build says
     - What to change
   * - ``typst_document_templates`` is set to a truthy value that is
       not a dict
     - ``typst_document_templates must be a dict mapping registry key to definition,``
     - Set ``typst_document_templates`` to a dict mapping each registry
       key to its own definition.
   * - One or more registry definitions are invalid -- this single
       shape aggregates every per-definition failure into one message:
       a non-``str`` key, a rejected key shape, a declaration of the
       reserved key, a non-``dict`` definition, a definition setting
       both ``template`` and ``package``, a ``template`` value that is
       neither a path string nor ``os.PathLike``, a template directly in
       the source directory or in one of its parent directories, or a
       template file that does not exist
     - ``invalid definition(s):``
     - See `Registry Key Naming Rules`_ for the key-shape cases; for
       the others, correct the named definition's ``template`` or
       ``package`` value.
   * - A ``typst_documents`` entry's element [4] is set to a
       non-string value
     - ``which is not a string -- registered typst_document_templates keys:``
     - Set element [4] to a string naming one of the registered keys
       the message lists.
   * - A ``typst_documents`` entry names a registry key that was
       never declared in ``typst_document_templates``
     - ``which is not a registered typst_document_templates key -- registered keys:``
     - Either declare the named key in ``typst_document_templates`` or
       point element [4] at one of the registered keys the message
       lists.
   * - Two things claim the same output path, including the reserved
       template-bundle directory
     - ``output path collision(s):``
     - Rename one of the colliding wrapper targets, or move a
       definition out of the reserved bundle directory.
   * - A used registry key's template path fails validation before
       anything is written: the template lies directly in the source
       directory or in one of its parent directories, or its directory
       is also named in Sphinx's ``templates_path``
     - ``pre-write template path failure(s):`` -- in the first case the
       message also says ``put the template in its own subdirectory (CONF-17, A-01)``
     - Put the template in a subdirectory of its own, for example
       ``_typst/`` in the source directory, and do not name that
       directory in ``templates_path``.
   * - Two used registry keys resolve to the same bundle destination
     - ``bundle destination collision(s):``
     - Give the colliding keys' definitions distinct template paths so
       their bundles do not land at the same ``_template/<key>/``
       destination.
   * - ``typst_dependencies`` is set to a value that is neither a
       string nor ``None``
     - ``typst_dependencies: expected a file path (str) or None``
     - Set ``typst_dependencies`` to a file path string, or to ``None``
       to use the generated default.
   * - ``typst_dependencies`` is set to the empty string
     - ``typst_dependencies: empty path``
     - Set a file path, or ``None`` to use the generated default.
   * - ``typst_dependencies`` names a path that does not exist
     - ``typst_dependencies: file not found:``
     - Correct the path. A relative path is resolved against the source
       directory; the message also shows the resolved path.
   * - ``typst_dependencies`` names a path that exists but is not a
       regular file (for example a directory)
     - ``typst_dependencies: not a regular file:``
     - Point ``typst_dependencies`` at the one file to copy, not at its
       directory.

.. note::

   The two remaining shapes report a filesystem failure at copy time,
   not a ``conf.py`` mistake.
   ``typst_document_templates: failed to copy the resolved template for registry key``
   means the source template file could not be read, or the
   destination could not be written.
   ``was never copied from`` means the resolved template file was
   expected inside its own bundle directory but never arrived there,
   so a wrapper naming this key would import a file that does not
   exist.
   Neither names a ``suppress_warnings`` route, because neither is a
   warning -- both abort the build.

Math Rendering
--------------

mitex Support
~~~~~~~~~~~~~

Math is rendered from its LaTeX source through the mitex package: inline
math becomes ``mi(`...`)`` and display math becomes ``mitex(`...`)``. No
configuration is needed -- mitex is imported by the generated
``deps.typ``. The only exception is math that you mark as native Typst
math, see `Native Typst Math`_ below.

.. note::

   The ``typst_use_mitex`` setting was removed in v1.0.0. Setting it no
   longer changes the output (math still goes through mitex) and prints a
   warning naming it; delete it from ``conf.py``.

Native Typst Math
~~~~~~~~~~~~~~~~~

Math with the class ``typst-native`` is written in Typst's own math syntax
instead of LaTeX. typsphinx copies it to the output as it is:

.. code-block:: rst

   .. role:: typst-math(math)
      :class: typst-native

   Inline math: :typst-math:`sum_(i=1)^n i`

   .. math::
      :class: typst-native

      integral_0^oo e^(-x^2) dif x = sqrt(pi) / 2

Use the class only in documents that you build with the ``typst`` and
``typstpdf`` builders. Other builders, such as ``html``, read the same
text as LaTeX.

Author Information
------------------

Detailed Author Structure
~~~~~~~~~~~~~~~~~~~~~~~~~~

Rich per-author structure -- department, organization, location, email -- is
expressed through ``typst_template_function``'s dict-form ``params`` route,
the same route used for any other custom parameter:

.. code-block:: python

   ieee_authors = [
       {
           "name": "John Doe",
           "department": "Computer Science",
           "organization": "MIT",
           "email": "john@mit.edu",
       },
       {
           "name": "Jane Smith",
           "department": "Engineering",
           "organization": "Stanford",
           "email": "jane@stanford.edu",
       },
   ]

   typst_template_package = "@preview/charged-ieee:0.1.4"
   typst_template_function = {
       "name": "ieee",
       "params": {
           "title": "My Paper",
           "authors": ieee_authors,
       }
   }

The template must accept a dictionary for each author, as charged-ieee
does. The default template takes names only: with dictionaries, the PDF
build stops with ``expected string, found dictionary``.

**Precedence.** One question decides the parameter set your template
function receives: **is a** ``params`` **key present in**
``typst_template_function``'s dictionary form?

If it is, ``params`` is the **complete, exclusive** parameter set, on
every route (``typst_template``, ``typst_template_package``, and the bundled
default alike): the auto-derived ``title``/``authors``/``date``, the
``typst_elements`` allowlist merge, and the three ``toctree_*`` keys are
all discarded wholesale, not merged key-by-key. An explicitly empty
``params: {}`` passes **nothing at all** -- the predicate is the presence
of the ``params`` key, not the truthiness of the dict it holds, so a
zero-named-parameter custom template (``#let project(body) = {...}``) is a
legitimate configuration.

If ``params`` is **not** present, the parameter mapping decides what
reaches ``authors`` instead: **does the active parameter mapping send
some Sphinx metadata key to the template parameter named** ``authors``?
The default mapping sends ``author`` to ``authors``, so on an ordinary
build the entry's own author element (the fourth position in
`Typst Documents`_ above) -- or the ``author`` fallback it resolves to --
reaches the template, converted to a Typst array (:doc:`templates`'s
Standard Parameters section states the array shape and the comma-split
rule). It is the *target* key that decides, not whether ``"author"``
appears in the mapping at all:

* A mapping that sends ``"author"`` somewhere other than ``authors`` --
  for example ``typst_template_mapping = {"author": "doc_authors"}``, for
  a custom template whose function names its author parameter
  differently -- leaves ``authors`` unset by the mapping stage; the
  non-package back-fill then supplies an empty array instead.
* A mapping that sends some other key to ``authors`` -- for example
  ``typst_template_mapping = {"project": "authors"}`` -- writes
  ``authors`` from that key instead, in the same array shape an author
  value would take.

With ``typst_template_package`` there is no default mapping. If you set
neither ``params`` nor ``typst_template_mapping``, the package function
gets no ``title``, no ``authors`` and no ``date``. Use ``params`` with a
package; see the Configuration-Based Templates section of
:doc:`templates`.

.. warning::

   A **partial** migration to the ``params`` route is a silent trap.
   Declaring ``params`` with only one key -- for example
   ``params: {"authors": [...]}`` -- to add rich author structure while
   expecting ``title`` and ``date`` to keep arriving from the auto-derived
   set does **not** work: declaring ``params`` at all replaces the entire
   set. The build does not error -- it renders with the template's own
   defaults, typically an empty title and no author, because every
   parameter ``params`` does not name is simply absent and Typst applies
   the function's own default for an absent named argument. If you want
   one extra parameter beyond the auto-derived set, declare the **full**
   set you need inside ``params``; there is no partial-override
   mechanism.

Paper Size and Format
---------------------

.. code-block:: python

   typst_elements = {"papersize": "us-letter", "fontsize": "20pt"}

``papersize`` and ``fontsize`` set the paper size and the base font size.
``typst_elements`` supports three keys in total; the third, ``lang``, is
documented in `Document Language`_ below.

Document Language
------------------

The ``lang`` key controls the language Typst uses when generating its own
labels -- most notably the figure and table supplement text (for example
"Figure" / "Table" in English). It is passed through to the template's
``project()`` function and reaches Typst's text setup. The effect is
concrete: with a Japanese setting, a captioned table renders as
「表 1」 and a figure as 「図 1」, where the default English setting
renders "Table 1" and "Figure 1". With ``numfig = True``, this text comes from
``numfig_format`` instead; see :ref:`caption-numbers`.

Automatic derivation
~~~~~~~~~~~~~~~~~~~~~

On every non-package template route, ``lang`` is derived automatically
from Sphinx's own ``language`` setting -- no explicit configuration is
needed. The derivation rule is simple: take the part of the value before
the first underscore, hyphen, or at-sign, and lowercase it. For example:

- ``ja`` becomes ``ja``
- ``zh_CN`` becomes ``zh``
- ``pt_BR`` becomes ``pt``

If a ``language`` value cannot be reduced to a two- or three-letter code,
typsphinx emits a build warning naming the value and leaves the parameter
unset, so the template's own default applies and the build still
succeeds.

Scope: every non-package route
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Automatic derivation applies on every route **except** ``typst_template_package``:
the bundled default template, an explicit ``typst_template``, and a
``<srcdir>/_typst/base.typ`` shadow of the bundled template all receive the
auto-derived ``lang`` argument unconditionally. It is withheld only when
``typst_template_package`` is configured, because typsphinx never introspects a
third-party Typst Universe function's signature and would otherwise hand
it an argument it never declared.

This means declaring a ``lang`` parameter in a custom template is not an
opt-in -- on every non-package route it is **mandatory**: an existing
custom template that omits it fails to compile with a Typst
``unexpected argument: lang`` abort the next time it is built. See
:doc:`templates`'s nine-parameter contract for the full parameter list.

To set the language for a template package, write a template of your own
that wraps the package, and use it with ``typst_template`` instead of
``typst_template_package``; see the Wrapping External Packages section of
:doc:`templates`. Your template gets ``lang`` and can set it with
``set text(lang: lang)``. Do not set ``typst_elements["lang"]`` for a
package: without ``params`` it is passed to the package function, which
usually does not know it, and with ``params`` it is ignored.

Precedence and known limitation
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

An explicit ``typst_elements`` ``lang`` entry always wins over the value
derived from ``language``, on every template path, and an explicit value
is passed through to Typst exactly as written with no validation.

.. code-block:: python

   language = "ja"
   typst_elements = {"lang": "de"}

Here the derived value would be ``ja``, but the explicit entry wins, so
Typst typesets in German and renders 「Tabelle 1」.

**Known limitation:** region subtags are not supported, so a ``zh_TW``
project resolves to ``zh`` and renders simplified-Chinese supplement text
「图 1」 rather than the traditional 「圖 1」. If you need traditional
Chinese, set the value explicitly through your own template.

.. _caption-numbers:

Numbers in Captions
-------------------

With ``numfig = True``, the captions of figures, tables and code blocks follow Sphinx's own
settings, as in the LaTeX output:

.. code-block:: python

   numfig = True
   numfig_secnum_depth = 1  # the default: start again at each chapter
   numfig_format = {"figure": "Abb. %s", "table": "Tab. %s", "code-block": "Code %s"}

``numfig_secnum_depth``
   The numbers start again at each heading down to this depth, and the number of the heading
   is in front. Depth 1 are the chapters, the headings directly below the title of the
   document. With ``0``, the captions are numbered through the whole document. The setting
   also changes the HTML and LaTeX output.

``numfig_format``
   The text around the number. The default is ``Fig. %s``, ``Table %s`` and ``Listing %s``,
   in the language of the project.

The number in front is the one that the heading has in the PDF, without words such as
"Chapter". The default template also numbers the title of the document, so the second chapter
is 1.2, and its first figure is "Fig. 1.2.1". HTML has "Fig. 2.1" there. If your template
does not number the headings, the captions are numbered through the whole document. The
toctree does not need the ``:numbered:`` option.

``:numref:`` shows the same numbers. Without ``numfig = True``, Typst numbers the captions
through the whole document and writes "Figure", "Table" and "Listing" in the language of the
document.

The rules of your template are stronger. To number the captions yourself, set the numbering,
the supplement or both inside the template function:

.. code-block:: typst

   set figure(numbering: "1", supplement: [Figure])

Compiler Options
----------------

``typst_compile_options`` sets options of the Typst compiler. Only the
``typstpdf`` builder uses it, for every document in ``typst_documents``:

.. code-block:: python

   typst_compile_options = {
       "font_paths": ["_fonts"],
       "pdf_standards": ["a-2b"],
       "sys_inputs": {"draft": "true"},
   }

All keys are optional. An unknown key, a value of the wrong type or a font
directory that does not exist stops the build before a file is written.

``font_paths``
   A list of directories with font files, including their subdirectories. A
   relative path starts at the source directory. With the fonts in the project,
   nobody has to install them. The fonts are only made available: the template
   must select them, for example with ``set text(font: "Noto Sans JP")``.

``ignore_system_fonts``
   ``True`` leaves out the fonts that are installed on the system. Then only
   ``font_paths`` and the fonts that come with Typst are used, and a font that is
   missing in the project does not go unnoticed on the machine where it is
   installed. The default is ``False``.

``pdf_standards``
   A list of standards that the PDF must meet, such as ``"a-2b"`` for PDF/A-2b
   or ``"ua-1"`` for PDF/UA-1. Typst checks the document and the build fails if
   it does not meet them. The `Typst documentation
   <https://typst.app/docs/reference/pdf/>`__ describes the standards.

   PDF/UA-1 needs an alternative text for each image, diagram and equation. Write
   it in the ``:alt:`` option of each image and each Graphviz diagram. If one is
   missing, the build fails and names the place. For an equation, typsphinx uses
   its source, which is LaTeX, or Typst with the class ``typst-native``. The icons
   of admonitions and code blocks are marked as decoration, which a screen reader
   skips.

   With a ``typst_dependencies`` file of your own, equations, admonitions and code
   blocks fail with ``missing alt text``, unless the file has the same definitions
   as the generated ``deps.typ``.

``sys_inputs``
   A dict of values that a template can read from ``sys.inputs``. The keys and
   the values must be strings: write ``"true"``, not ``True``. Give a default in
   the template for builds without the value:

   .. code-block:: typst

      #let draft = sys.inputs.at("draft", default: "false") == "true"

If you compile the output of the ``typst`` builder with the Typst CLI, use its
options ``--font-path``, ``--ignore-system-fonts``, ``--pdf-standard`` and
``--input`` instead.

Complete Example
----------------

Here's a complete ``conf.py`` example:

.. code-block:: python

   # Project information
   project = "My Documentation"
   copyright = "2025, My Name"
   author = "My Name"
   release = "1.0.0"

   # General configuration
   extensions = ["typsphinx"]

   # Typst documents
   typst_documents = [
       ("index", "mydoc", project, author, "typst"),
   ]

   # Template configuration. params holds all arguments of the template
   # function, also the title, the authors and the paper size.
   typst_template_package = "@preview/charged-ieee:0.1.4"
   typst_template_function = {
       "name": "ieee",
       "params": {
           "title": project,
           "authors": [
               {
                   "name": author,
                   "department": "Engineering",
                   "organization": "My Organization",
                   "email": "me@example.com",
               },
           ],
           "abstract": "This document demonstrates...",
           "index-terms": ["Documentation", "Typst"],
           "paper-size": "us-letter",
       }
   }

``typst_elements`` is not set here: it has no effect when ``params`` is
declared.

Third-Party Extension Nodes
---------------------------

typsphinx has no output for a node that an extension defines itself. You
can add it with Sphinx's ``app.add_node()``, in the same way as for HTML.
This extension defines a ``box`` directive that puts its content in a frame:

.. code-block:: python

   # _ext/box.py
   from docutils import nodes
   from docutils.parsers.rst import Directive


   class box(nodes.General, nodes.Element):
       pass


   class BoxDirective(Directive):
       has_content = True

       def run(self):
           node = box()
           self.state.nested_parse(self.content, self.content_offset, node)
           return [node]


   def visit_box_html(self, node):
       self.body.append(self.starttag(node, "div", CLASS="box"))


   def depart_box_html(self, node):
       self.body.append("</div>\n")


   def visit_box_typst(self, node):
       self.add_text("\nrect({\n")


   def depart_box_typst(self, node):
       self.add_text("})\n")


   def setup(app):
       app.add_node(
           box,
           html=(visit_box_html, depart_box_html),
           typst=(visit_box_typst, depart_box_typst),
       )
       app.add_directive("box", BoxDirective)

.. code-block:: python

   # conf.py
   import os
   import sys

   sys.path.insert(0, os.path.abspath("_ext"))
   extensions = ["typsphinx", "box"]

.. code-block:: rst

   .. box::

      This paragraph stands in a **frame**.

How it works:

- ``typst=`` takes a function for the start of the node and one for its end.
  The second one can be ``None``. The content of the node is written between
  them. To leave the content out, raise ``docutils.nodes.SkipNode`` in the
  first function; then the second one is not called.
- Both builders use the ``typst=`` functions. If the ``typstpdf`` builder
  needs other ones, add them with ``typstpdf=``.
- Write the output with ``self.add_text()``. It must be Typst **code**, not
  markup: ``rect(...)``, not ``#rect(...)``.
- Start and end the output with a line break, as in the example. typsphinx
  does not separate it from the text before and after it, and Typst stops at
  two expressions on one line.
- Do not use such a node in a link text or in the term of a definition list.
  The PDF build can stop there.
- For a node of another extension, call ``app.add_node()`` in the
  ``setup(app)`` function of your ``conf.py``. Import the node class from the
  extension, and add ``override=True``, because the node is already
  registered.
- A node without Typst functions gives an ``unknown node type`` warning. Its
  content still reaches the output.

For more details, see the `Sphinx Extension API documentation
<https://www.sphinx-doc.org/en/master/extdev/appapi.html#sphinx.application.Sphinx.add_node>`_.

Removed Configuration Values
-----------------------------

typsphinx detects a removed configuration name still present in
``conf.py`` and emits one build warning per name. The warning fires for
every builder, including ``-b html``, because the check runs on Sphinx's
``config-inited`` event before a builder even exists. Setting a removed
name to ``None`` or an empty list still warns, because writing the line
at all means holding a wrong belief about what it does. Detection is
exact name matching, so a differently-spelled or differently-cased name
is not detected at all. There is no per-warning suppression route -- the
warning carries no warning type -- so the only lever is
``sphinx-build -W``, which turns it into a build failure.

.. list-table::
   :header-rows: 1
   :widths: 25 15 60

   * - Removed value
     - Removed in
     - What to do instead
   * - ``typst_template_assets``
     - v0.9.0
     - Delete the setting. Every used template's bundle directory is now
       copied wholesale, so MORE files reach the output than the
       explicit list used to select -- no asset list is needed.
   * - ``typst_authors``
     - v0.7.1
     - Express rich author structure through
       ``typst_template_function``'s ``params`` route (see
       `Author Information`_ above). Author department, organization,
       and email do not reach the output unless supplied that way.
   * - ``typst_toctree_defaults``
     - v0.6.3
     - No replacement -- it was registered but never read even when it
       existed, so deleting it changes no build output.
   * - ``typst_debug``
     - v0.9.8
     - Delete the setting. There is no replacement -- it was registered
       but never read, so deleting it changes no build output.
   * - ``typst_use_mitex``
     - v1.0.0
     - Delete the setting. Math is always rendered through mitex (see
       `Math Rendering`_ above), whatever value it held.
   * - ``typst_package_imports``
     - v1.0.0
     - Delete the setting. The template package import
       (``#import "<package>": <function>``) is always generated from
       ``typst_template_package`` and ``typst_template_function``.

A ``conf.py`` setting more than one of these emits one separate warning
per name, in the order listed above, never a single combined warning.

**Renamed value.** ``typst_package`` was renamed to
``typst_template_package`` in v1.0.0. Unlike the removed values above,
the old name still works in v1.0.0: a ``conf.py`` setting only
``typst_package`` builds exactly as before and prints one warning naming
both names; one setting both uses ``typst_template_package`` and prints
one warning naming both. The old name is removed in v2.0.0. Rename the
setting to migrate (see `Template Package`_ above).

See Also
--------

- :doc:`output_layout` - The wrapper/content output contract
- :doc:`builders` - Understanding the typst and typstpdf builders
- :doc:`templates` - Customizing Typst templates
- :doc:`/examples/advanced` - Advanced configuration examples
