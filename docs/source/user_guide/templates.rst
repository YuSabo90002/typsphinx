Templates
=========

Customize the appearance and structure of your Typst output using templates.

Template System Overview
------------------------

typsphinx uses Typst templates to control document layout and styling.
There are three ways to customize templates:

1. **Default template**: Built-in template (no configuration needed)
2. **Configuration-based**: Use ``typst_template_function`` dict format
3. **Custom template file**: Provide your own ``.typ`` template

Default Template
----------------

The default template provides a clean, professional layout:

.. code-block:: python

   # No configuration needed - uses built-in template
   typst_documents = [
       ("index", "output", "Title", "Author", "typst"),
   ]

Features:

- Title page with project name and author
- Table of contents
- Index
- Section numbering
- Professional styling

Configuration-Based Templates
------------------------------

Use Typst Universe packages with configuration:

.. code-block:: python

   typst_template_package = "@preview/charged-ieee:0.1.4"

   typst_template_function = {
       "name": "ieee",
       "params": {
           "title": "My Paper",
           "authors": [{"name": "Author Name"}],
           "abstract": "This paper presents...",
           "index-terms": ["AI", "ML"],
           "paper-size": "us-letter",
       }
   }

A ``typst_template_package`` configuration **requires** ``typst_template_function`` in its
dictionary form with a ``params`` key: the ``params`` dict becomes the complete set of
named arguments passed to the package function (the same exclusivity rule
`Custom Parameters`_ below documents). Naming only the function -- the plain string
form, or a dict with no ``params`` key -- is **deprecated** and will be removed in
typsphinx 2.0.0: typsphinx cannot
introspect a third-party Typst Universe function's signature, so handing it the
default parameter set a custom template would receive is misuse, not a defect
typsphinx works around in code. A reader who ignores this rule reaches a real Typst
compile failure the first time the build supplies an argument the package function
never declared -- for example ``unexpected argument: toctree_maxdepth`` once the
master document has a toctree, or ``unexpected argument: papersize`` once
``typst_elements`` sets one.

Advantages:

- No custom files needed
- Declarative configuration
- Easy to maintain

See :doc:`/examples/advanced` for complete examples.

Custom Template Files
---------------------

For full control, create a custom template file.

Template Assets
~~~~~~~~~~~~~~~

When using custom templates, you often need additional assets like logos or images. typsphinx automatically copies these assets to the output directory.

**Automatic Bundle Copying**

Your template's whole bundle directory (the directory containing the resolved template file) is copied wholesale to the output directory -- no configuration needed. Each used registry key's bundle is copied into its own directory named after that key, so two different keys whose bundles each contain a file of the same name do not overwrite one another. The bundle is the template file's own parent directory, whatever that directory contains -- a template with no other files beside it copies just the template file itself:

.. code-block:: python

   # conf.py
   typst_template = "_typst/custom.typ"
   # Every file in _typst/ is automatically copied, including custom.typ itself

Directory structure:

.. code-block:: text

   _typst/
     ├── custom.typ          # Template file, automatically copied
     ├── logo.png            # Automatically copied
     └── icons/
         └── icon.svg        # Automatically copied

Reference assets in your template using paths relative to the template file,
**inside** the template function. Content at the top level of the file does not
reach the document, because the wrapper only imports the function. The same is true
for ``show`` and ``set`` rules: at the top level, they have no effect:

.. code-block:: typst

   // _typst/custom.typ
   #let project(
     title: "",
     authors: (),
     date: none,
     toctree_maxdepth: 2,
     toctree_numbered: false,
     toctree_caption: "Contents",
     papersize: "a4",
     fontsize: 11pt,
     lang: "en",
     body
   ) = {
     set text(font: "Libertinus Serif", size: fontsize, lang: lang)
     align(center)[
       #image("logo.png", width: 4cm)
       #image("icons/icon.svg", width: 1cm)
       #text(size: 24pt)[#title]
     ]
     body
   }

**Fonts.** Name a font by its family, not by its file. The font must be installed
on the system that builds the PDF, or be in a directory that ``font_paths`` in
``typst_compile_options`` names (see :doc:`configuration`): Typst does not find a
font file in the bundle by itself.
A missing font does not stop the build, Typst takes another one instead, without a
message in the build output. ``Libertinus Serif`` and ``New Computer Modern`` come
with Typst.

.. note::

   Bundle copying applies to every used registry key with no exceptions --
   including the built-in ``"typst"`` key, which is copied by the same rule
   as any custom key. A definition using a Typst Universe package
   (``typst_template_package``) instead has no local bundle to copy: the wrapper
   imports the package directly and Typst fetches its own assets, so there
   is nothing for typsphinx to copy.

Package Dependencies (``deps.typ``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

typsphinx's generated markup calls functions from five Typst Universe
packages. Their imports live in one file per build,
``<outdir>/_typsphinx/deps.typ``, and every content file and every wrapper
starts with the same two lines:

.. code-block:: typst

   #import "/_typsphinx/deps.typ": *
   #show: typsphinx-init

The path ``/_typsphinx/deps.typ`` is root-absolute: it resolves against
the compile root, which is the output directory -- the same rule as the
``/_template/`` bundle imports (see :doc:`output_layout`).

**The public contract.** The path ``/_typsphinx/deps.typ``, the names it
exports, and ``typsphinx-init`` are a public contract that template
authors may rely on. ``deps.typ`` exports these names:

.. list-table::
   :header-rows: 1
   :widths: 25 20 55

   * - Package
     - Default version
     - Exported names typsphinx relies on
   * - codly
     - 2.0.0
     - ``codly``, imported as a module (``codly.new``, ``codly.set_``,
       ``codly.lang-set_``, ...)
   * - codly-languages
     - 0.1.10
     - ``codly-languages``
   * - mitex
     - 0.2.8
     - ``mi``, ``mitex``
   * - gentle-clues
     - 1.3.3
     - ``abstract``, ``danger``, ``error``, ``info``, ``memo``,
       ``notify``, ``task``, ``tip``, ``warning``
   * - diagraph
     - 0.3.8
     - ``render``
   * - (defined by ``deps.typ`` itself)
     -
     - ``typsphinx-init``

``typsphinx-init`` is a show function that registers ``codly-languages``
as codly's language table for the content it wraps, through
``show: codly.lang-set_(languages: codly-languages)``. It sets no other
codly field and installs no rule that turns raw blocks into codly blocks:
typsphinx emits every code block as an explicit ``codly.new(raw(...))``
call, and a raw block you write yourself (in a template or a
``.. raw:: typst`` directive) is left to Typst's own rendering -- wrap it
in ``codly.new(...)`` to render it through codly. Imported names and
top-level show rules do not cross ``#include()``, so every content file
and every wrapper imports ``deps.typ`` and applies
``#show: typsphinx-init`` itself. A template does not need to apply
``typsphinx-init``; the wrapper already does.

``deps.typ`` also adds to some of these names what PDF/UA-1 needs: ``mi`` and
``mitex`` pass the LaTeX source to the equation as its alternative text, and
the icons of the clues in the table and of ``codly-languages`` are artifacts,
which a screen reader skips. An ``alt`` or an ``icon`` that you pass yourself
replaces these. An icon needs ``pdf.artifact(...)`` or an alternative text.

**Migrating from codly 1.3.** Earlier releases imported codly 1.3.0 with
``*`` and exported ``codly-init`` and the state-style ``codly``
configuration function. Both are gone. A template that used them changes
as follows:

- Remove ``#show: codly-init.with()`` -- codly 2.0 needs no
  initialisation.
- Replace a state-style ``codly`` configuration call with a scoped show
  rule, ``#show: codly.set_(...)``, or pass the fields to one block,
  ``#codly.new(raw(...), ...)``.
- A ``typst_dependencies`` file must import codly as a module,
  ``#import "@preview/codly:2.0.0" as codly``, because the generated
  markup calls ``codly.new``.

**Take package names from deps.typ, do not pin versions.** A template
that needs one of these functions imports it from the shared file instead
of pinning its own ``@preview/`` version:

.. code-block:: typst

   // _typst/custom.typ
   #import "/_typsphinx/deps.typ": info, codly

A template that pins its own version loads a second copy of the package
next to the one the generated markup uses: Typst has no version
resolution, so both load side by side with no error, and the document
mixes two versions.

**Drift warning.** typsphinx scans every ``.typ`` file of each used
template bundle after copying it. When a file pins one of the five
packages at a version different from the effective ``deps.typ``, the
build prints one warning per file and package, and still succeeds:

.. code-block:: text

   WARNING: template dependency drift: '_template/<key>/<file>.typ' pins @preview/<package>:<template version>, but _typsphinx/deps.typ has @preview/<package>:<deps.typ version>

The warning is a best-effort aid, not a guarantee. It reads literal
``@preview/<package>:<version>`` text with comments removed, so it cannot
see an import string built at run time or an import reached through a
file outside the bundle.

**Replacing deps.typ.** The ``typst_dependencies`` configuration value
(see :doc:`configuration`) replaces the generated file with your own,
copied verbatim. Only the default versions in the table above are
supported. The translator emits calls written against the APIs of those
default versions, so output built with a replaced ``deps.typ`` is not
guaranteed to compile or to render correctly; a replaced file is used at
your own risk. A replaced file must still export every name in the table
above.

.. _template-index:

Index (``index.typ``)
~~~~~~~~~~~~~~~~~~~~~

The default template prints an index with page numbers on a new page at the end of the
PDF. The entries come from the ``index`` directive and role, from the descriptions of
functions, classes and other objects, and from glossaries, as in the HTML output of Sphinx.
Only entries with a target in the same PDF are printed. If there are none, there is no
index.

A template of your own decides itself whether and where it prints the index. Call
``typsphinx-index()`` at that place, as you call ``outline()`` for the table of contents:

.. code-block:: typst

   // _typst/custom.typ
   #import "/_typsphinx/index.typ": typsphinx-index

   #let project(title: "", authors: (), date: none, body, ..rest) = {
     body
     typsphinx-index()
   }

To leave the index out, do not call the function. The function has two parameters:

- ``title``: the heading of the index. The default is "Index" in the language of the
  project. ``none`` prints no heading.
- ``columns``: the number of columns, 2 by default.

To change the look, put ``set`` and ``show`` rules around the call. Within the braces they
apply to the index only:

.. code-block:: typst

   {
     set text(size: 8pt)
     set columns(gutter: 1cm)
     // Explanations such as "in module m", and the word "see"
     show emph: it => text(fill: gray, it.body)
     // Page numbers
     show link: set text(fill: blue)
     // The heading of the index
     show heading: it => align(right, upper(it.body))
     typsphinx-index(title: [Words], columns: 3)
   }

``show pagebreak: none`` prints the index directly behind the text. The indentation and the
space between the entries are fixed.

The index starts with a page break, so Typst does not accept the call inside of a
container such as ``block()``. The page numbers of main entries (``.. index:: ! word``)
are bold.

With a template package from Typst Universe there is no index, unless you call the
function in a template that wraps the package, see `Wrapping External Packages`_.

Every build writes ``<outdir>/_typsphinx/index.typ``. Its path and ``typsphinx-index``
are a public contract like those of ``deps.typ``; the other names in the file are not.
``typst_dependencies`` does not replace this file.

.. _template-stub-columns:
.. _template-styles:

Default Styles (``style.typ``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Some elements have a default style, whichever template you use. typsphinx writes the
styles to ``<outdir>/_typsphinx/style.typ``, and every wrapper applies them before your
template. Each of these elements has a label:

.. list-table::
   :header-rows: 1

   * - Label
     - Element
     - Default style
   * - ``<typsphinx-external-link>``
     - Links to a URL
     - Blue and underlined
   * - ``<typsphinx-stub>``
     - Cells in the stub columns of tables (``:stub-columns:``)
     - Bold

The rules of your template are stronger. Put them inside the template function:

.. code-block:: typst

   // _typst/custom.typ
   #let project(title: "", authors: (), date: none, body, ..rest) = {
     // Another color, and no underline
     show <typsphinx-external-link>: set text(fill: purple)
     show <typsphinx-external-link>: set underline(stroke: 0pt)
     // Italic instead of bold
     show <typsphinx-stub>: set text(weight: "regular", style: "italic")
     body
   }

A rule for all links, such as ``show link: set text(fill: purple)``, also replaces the blue
of the external links, but keeps their underline. Typst does not apply settings of the cell
itself, such as ``set table.cell(fill: gray)``, in a rule for ``<typsphinx-stub>``.

With ``numfig = True``, the file also sets ``figure.numbering`` and ``figure.supplement``; see
:ref:`caption-numbers`.

Links that you write in Typst yourself, in a template or in a ``.. raw:: typst`` directive,
do not have the label and get no style. The cells of the header rows (``:header-rows:``)
outside of the stub columns have no style of their own.

The path ``/_typsphinx/style.typ``, the function ``typsphinx-style`` in it and the two labels
are a public contract like the names in ``deps.typ``. ``typst_dependencies`` does not replace
this file. If you compile a content file without its wrapper, apply the styles yourself:

.. code-block:: typst

   #import "/_typsphinx/style.typ": typsphinx-style
   #show: typsphinx-style

Basic Structure
~~~~~~~~~~~~~~~

Create a file ``_typst/custom.typ``:

.. code-block:: typst

   #let project(
     title: "",
     authors: (),
     date: none,
     toctree_maxdepth: 2,
     toctree_numbered: false,
     toctree_caption: "Contents",
     papersize: "a4",
     fontsize: 11pt,
     lang: "en",
     body
   ) = {
     // Title page
     align(center)[
       #text(size: 24pt, weight: "bold")[#title]
       #v(1em)
       #text(size: 14pt)[#authors.join(", ")]
       #if date != none {
         v(1em)
         text(size: 12pt)[#date]
       }
     ]

     pagebreak()

     // Table of contents
     outline(title: "Contents", indent: auto)

     pagebreak()

     // Document body
     body
   }

Configuration
~~~~~~~~~~~~~

Reference your custom template in ``conf.py``:

.. code-block:: python

   typst_template = "_typst/custom.typ"

Template Parameters
-------------------

Standard Parameters
~~~~~~~~~~~~~~~~~~~

When ``typst_template_function["params"]`` is **not** declared (see `Custom
Parameters`_ below for what changes once it is), your template function receives up
to nine named parameters plus a trailing positional ``body``, each under its own
emission condition:

- ``title`` -- the document title (from ``typst_documents``, or Sphinx's ``project``).
  Arrives unconditionally on every non-package route -- the bundled default, an
  explicit ``typst_template``, and a ``<srcdir>/_typst/base.typ`` shadow alike.
- ``authors`` -- always a Typst **array**, never a bare string. A string source
  (Sphinx's ``author``, or the entry's own author element) is split on commas: a
  single name becomes a one-element array, and ``"Alice Smith, Bob Jones"`` becomes a
  two-element array. Arrives unconditionally, on the same routes as ``title``.
- ``date`` -- the document date (Sphinx's ``release``). Arrives unconditionally, on
  the same routes as ``title``.
- ``papersize`` -- only when ``papersize`` is set in ``typst_elements``.
- ``fontsize`` -- only when ``fontsize`` is set in ``typst_elements``.
- ``lang`` -- on every non-package route, auto-derived from Sphinx's own ``language``
  setting; an explicit ``typst_elements["lang"]`` value always wins over the derived
  one. See :doc:`configuration` for the full derivation rule (Document Language
  section).
- ``toctree_maxdepth``, ``toctree_numbered``, ``toctree_caption`` -- only when the
  master document's own toctree is present. A master with no toctree receives none of
  these three. If the master has several toctrees, the values come from the first one.
  As in the LaTeX output of Sphinx, the bundled default template uses
  ``toctree_caption`` as the title of the whole table of contents. Without a caption, the
  title is the default one of ``outline()``.

A master document with **no toctree and no** ``typst_elements`` therefore receives
only the unconditional subset: ``title``, ``authors``, ``date``, and ``lang``, plus
the trailing positional ``body`` -- four named parameters, not nine. The bundled
default template (``typsphinx/templates/base.typ``) declares all nine plus ``body``,
with a default for every parameter that may be absent, which is why it works
regardless of which conditional parameters a given build supplies. A custom template
should do the same if it needs to work across every document a project builds, or
declare only the subset it knows it will always receive.

.. important::

   Adding a template parameter is a **breaking change** for a correctly-written
   custom template. Typst rejects a named argument a function never declared, so the
   day typsphinx passes a tenth parameter, every existing custom template that
   declares exactly today's nine stops compiling. This is what makes the next
   parameter addition a deliberate decision, not a routine one.

On the ``typst_template_package`` route with no ``params`` declared, the picture is different
again: ``title``/``authors``/``date`` are **not** back-filled -- a third-party Typst
Universe function's own signature decides what it accepts -- and ``lang`` is withheld
for the same reason. See `Configuration-Based Templates`_ above.

Custom Parameters
~~~~~~~~~~~~~~~~~

Add custom parameters using ``typst_template_function``:

.. code-block:: python

   typst_template_function = {
       "name": "project",  # Your template function name
       "params": {
           "subtitle": "A Technical Report",
           "version": "1.0",
           "confidential": True,
       }
   }

Access in template:

.. code-block:: typst

   #let project(
     title: "",
     subtitle: none,
     version: none,
     confidential: false,
     body
   ) = {
     // Use custom parameters
     if confidential {
       text(fill: red)[CONFIDENTIAL]
     }
     // ...
   }

Once ``params`` is declared -- even naming a single key -- it is the **complete**
parameter set: none of ``title``/``authors``/``date``,
``papersize``/``fontsize``/``lang``, or the ``toctree_*`` keys arrive unless the
``params`` dict names them itself. This example's ``params`` dict names only ``subtitle``, ``version`` and
``confidential``, so exactly those three named parameters reach the template above --
its ``title`` parameter keeps its own default (``""``) because nothing ever passes it
a value. See :doc:`configuration`'s precedence section for the full exclusivity rule.

Wrapping External Packages
---------------------------

You can wrap Typst Universe packages in custom templates:

.. code-block:: typst

   #import "@preview/charged-ieee:0.1.4": ieee

   #let project(
     title: "",
     authors: (),
     date: none,
     toctree_maxdepth: 2,
     toctree_numbered: false,
     toctree_caption: "Contents",
     papersize: "a4",
     fontsize: 11pt,
     lang: "en",
     body
   ) = {
     // Transform parameters
     let ieee_authors = authors.map(name => (
       name: name,
       department: "Engineering",
       organization: "My Org",
     ))

     // Apply IEEE template
     show: ieee.with(
       title: title,
       authors: ieee_authors,
     )

     body
   }

This approach gives you:

- Parameter transformation
- Custom preprocessing
- Multiple package integration

Examples
--------

Minimal Template
~~~~~~~~~~~~~~~~

This template declares only ``title``. Without ``params``, typsphinx would also pass
``authors``, ``date`` and ``lang``, and Typst would stop at the first argument that
the template does not declare. So the example needs a ``params`` dict that names
exactly ``title``.

.. code-block:: python

   # conf.py
   typst_template = "_typst/minimal.typ"
   typst_template_function = {
       "name": "project",
       "params": {
           "title": "Minimal Report",
       }
   }

.. code-block:: typst

   #let project(title: "", body) = {
     set page(paper: "a4", margin: 2.5cm)
     set text(font: "New Computer Modern", size: 11pt)

     align(center)[#text(20pt, weight: "bold")[#title]]
     v(2em)

     body
   }

Academic Paper Template
~~~~~~~~~~~~~~~~~~~~~~~

This template declares ``title``, ``authors``, ``abstract`` and ``keywords``.
typsphinx does not know ``abstract`` and ``keywords``, and the template does not
declare ``date`` and ``lang``. So the example needs a ``params`` dict that names all
four parameters.

.. code-block:: python

   # conf.py
   typst_template = "_typst/academic.typ"
   typst_template_function = {
       "name": "project",
       "params": {
           "title": "A Study of Typst Templates",
           "authors": ("Alice Smith", "Bob Jones"),
           "abstract": "This paper examines custom template parameter contracts.",
           "keywords": ("Typst", "Sphinx", "Templates"),
       }
   }

.. code-block:: typst

   #let project(
     title: "",
     authors: (),
     abstract: none,
     keywords: (),
     body
   ) = {
     // Two-column layout
     set page(
       paper: "us-letter",
       columns: 2,
       margin: (x: 2cm, y: 2.5cm),
     )

     // Title and authors in single column
     place(top + center, float: true)[
       #text(18pt, weight: "bold")[#title]
       #v(0.5em)
       #text(12pt)[#authors.join(", ")]
     ]

     // Abstract box
     if abstract != none {
       place(top + center, float: true, clearance: 3em)[
         #box(width: 100%, inset: 1em)[
           *Abstract:* #abstract
         ]
       ]
     }

     // Keywords
     if keywords.len() > 0 {
       place(top + center, float: true, clearance: 6em)[
         *Keywords:* #keywords.join(", ")
       ]
     }

     v(8em)

     // Two-column body
     body
   }

Best Practices
--------------

1. **Start simple**: Use the default template or configuration-based approach first
2. **Reuse packages**: Leverage Typst Universe packages when possible
3. **Test incrementally**: Build frequently to catch errors early
4. **Document parameters**: Comment your template parameters clearly
5. **Keep it maintainable**: Don't over-complicate templates

Debugging Templates
-------------------

If you encounter errors:

1. **Check syntax**: Typst errors are reported in build output
2. **Test standalone**: Compile your template with test data
3. **Use typst builder**: Generate ``.typ`` files to inspect output
4. **Simplify**: Remove customizations until it works

.. code-block:: bash

   # Generate .typ files for inspection
   sphinx-build -b typst source/ build/typst

   # Check the template usage in the wrapper -- with typst_documents
   # unset, project = "My Project" produces the wrapper myproject.typ
   cat build/typst/myproject.typ

The docname-named content file (``index.typ`` in this example) holds the
body only and carries no template application at all, so a template
problem is always visible in the wrapper -- see :doc:`output_layout` for
the full wrapper/content contract.

See Also
--------

- :doc:`output_layout` - The wrapper/content output contract
- :doc:`configuration` - Template configuration options
- :doc:`/examples/advanced` - Advanced template examples
- `Typst Documentation <https://typst.app/docs>`_ - Official Typst docs
- `Typst Universe <https://typst.app/universe>`_ - Template packages
