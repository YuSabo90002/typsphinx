Diagrams
========

typsphinx renders Graphviz DOT diagrams straight into Typst and PDF output, so a
diagram written once in your documentation appears as a real vector drawing in the
generated PDF.

.. graphviz::
   :caption: Thessomantic dogfood pipeline
   :alt: Directed graph with two nodes, Vorthaneglim pointing to Pellucidrane.

   digraph dogfood {
       "Vorthaneglim" -> "Pellucidrane";
   }

That diagram is part of this very page, and it is rendered by the same code path
your own documents use -- building this documentation to PDF is how the feature is
kept honest.

What Is Supported
-----------------

The three Graphviz directives Sphinx ships -- ``.. graphviz::``,
``.. digraph::`` and ``.. graph::`` -- all render as real vector diagrams in
Typst and PDF output. The DOT source is written **inline** in the directive body,
or, with ``.. graphviz::``, kept in a separate file.

No Graphviz Installation Is Needed
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Rendering goes through the Typst ``@preview/diagraph`` package, which carries
Graphviz itself compiled to WebAssembly. **No system Graphviz installation and no
dot binary are needed for Typst or PDF output.** That is typsphinx's defining
guarantee for diagrams: the Typst and PDF builders draw your graphs on a machine
that has never had Graphviz installed, and the package is fetched and cached by
Typst like any other ``@preview`` dependency.

External ``.dot`` Files
~~~~~~~~~~~~~~~~~~~~~~~

``.. graphviz::`` also takes the path of a file, relative to the document or, with a
leading ``/``, to the source directory. The diagram and its options work as they do
for inline DOT:

.. code-block:: rst

   .. graphviz:: diagrams/architecture.dot
      :caption: Architecture

The file must be UTF-8. An empty file draws nothing and gives a warning. A syntax
error in the file fails the PDF build, as described in
`Malformed DOT Fails the Build`_.

Labels Are Plain Text
~~~~~~~~~~~~~~~~~~~~~

Labels appear as they do in the HTML output: Typst syntax in them has no effect, so
``5"``, ``$x``, ``#a`` and ``x_1`` are drawn with exactly these characters. This also
means that a label cannot be a formula.

Captions and References
~~~~~~~~~~~~~~~~~~~~~~~

``:caption:`` renders as a Typst figure caption, and ``:name:`` gives the figure a
resolvable anchor, so ``:ref:`` and ``:numref:`` can point at it from anywhere in
the project. Note that ``:numref:`` resolves to an actual figure *number* only when
``numfig = True`` is set in your ``conf.py``; with numfig left at its default,
Sphinx warns that numbering is disabled and no number is produced.

.. code-block:: rst

   .. graphviz::
      :caption: Request lifecycle
      :name: request-lifecycle

      digraph lifecycle {
          "accept" -> "route" -> "respond";
      }

Size
~~~~

A diagram that fits is drawn at its natural size and is never enlarged. A diagram
that is wider than the space it is in (the text area, a list item, a table cell and
so on), or taller than the page, is **scaled down** until it fits, with its
proportions kept. A caption stays on the same page as its diagram.

The text in a diagram shrinks with it, so a very large diagram gets very small text,
possibly too small to read. **No warning is given** when that happens, so check large
diagrams in the finished PDF. If one is too small, split the graph into several
diagrams, or change its direction with ``rankdir``: ``rankdir=TB`` stacks a long
chain from top to bottom, and ``rankdir=LR`` runs it from left to right.

An admonition, a captioned table or a figure with a legend normally stays on one page.
If it contains a diagram and is too tall for that, it continues on the next page, so
that the diagram stays whole. In a table with a header row, the diagram also leaves
room for the header, which is repeated on every page: a tall header makes the diagram
smaller.

Layout Engine
~~~~~~~~~~~~~

``:layout:`` selects the Graphviz layout engine, and reaches diagraph's ``engine:``
parameter directly. Sphinx's older spelling ``:graphviz_dot:`` is accepted as an
alias for the same option. ``neato`` is the engine exercised end to end by the
test suite, and the others Graphviz provides are available on the same route.

Engine strings are passed through **unvalidated**. A misspelled engine name
produces no Sphinx-side warning at all; it surfaces later as a Typst compile error
when the document is built, so check the spelling if a PDF build fails on a
diagram that looks correct.

Alternative Text
~~~~~~~~~~~~~~~~

``:alt:`` reaches diagraph's ``alt:`` parameter, so the alternative text you write
for the HTML side is carried into the Typst output too.

Inheritance Diagrams
~~~~~~~~~~~~~~~~~~~~

The ``.. inheritance-diagram::`` directive of ``sphinx.ext.inheritance_diagram`` is
drawn in the same way, without a Graphviz installation:

.. code-block:: rst

   .. inheritance-diagram:: collections.OrderedDict

- A class name links to the description of the class if that is in the same PDF, or to
  the documentation of another project that ``sphinx.ext.intersphinx`` finds.
- The settings ``inheritance_graph_attrs``, ``inheritance_node_attrs`` and
  ``inheritance_edge_attrs`` apply. The ``size`` attribute has no effect: the diagram is
  scaled down only as described in `Size`_.
- The labels have the font of the document unless ``inheritance_node_attrs`` sets a
  ``fontname``.
- The alternative text is "Inheritance diagram of" and the names in the directive, as in
  the HTML output.

What Is Not Supported
---------------------

Each of the exclusions below is deliberate, not an oversight.

``:align:`` Is Discarded
~~~~~~~~~~~~~~~~~~~~~~~~

``:align:`` is discarded silently, with no warning. This matches the project-wide
state of alignment in typsphinx: alignment options are not carried into Typst
output for any node type, and diagrams are not treated as a special case.

Images in a Diagram
~~~~~~~~~~~~~~~~~~~

An image that the DOT code names, as in ``image="logo.png"``, is left out without a
warning, both in inline code and in an external file: the diagram is drawn without it.

Malformed DOT Fails the Build
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If the DOT source is syntactically broken, typsphinx's own translation stays
clean -- it writes the diagram out with no warning -- but the downstream Typst
compile **hard-fails**, carrying Graphviz's own diagnostic, for example::

   Diagraph error:
   Error: syntax error in line 2 near ';'

So a syntactically broken diagram currently fails the whole PDF build rather than
degrading to an error block inside the page. That is the honest current behaviour;
the intended handling of this case is still an open decision. Until it changes,
treat a Typst compile failure mentioning ``Diagraph error`` as a DOT syntax error
in your own source, at the line the diagnostic names. For an external file, that is
the line in the file.

HTML Output
-----------

HTML output remains ``sphinx.ext.graphviz``'s responsibility, and the HTML side
**does** require a real ``dot`` binary on the build machine. ``sphinx.ext.graphviz``
must therefore be present in your ``extensions`` list for the directives to be
recognised at all:

.. code-block:: python

   extensions = [
       "typsphinx",
       "sphinx.ext.graphviz",
   ]

On a machine without Graphviz installed, the HTML build logs::

   dot command 'dot' cannot be run (needed for graphviz output)

and the diagram is missing from the HTML pages, while the Typst and PDF build of
the very same sources is unaffected and renders the diagram normally. That
contrast is the practical point of this page: the PDF path needs no binary, and
the HTML path does.
