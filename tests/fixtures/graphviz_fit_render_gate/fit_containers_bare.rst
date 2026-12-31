Diagram
=======

Before.

Line 0.

Line 1.

Line 2.

Line 3.

Line 4.

Line 5.

Line 6.

Line 7.

Line 8.

Line 9.

Line 10.

Line 11.

Line 12.

Line 13.

Line 14.

Line 15.

Heading
-------

.. note::

   Words [#n]_.

   .. raw:: typst

      // The comment ends the line that comes before.
      render("digraph {\n  rankdir=TB; node [shape=box];\n  start [label=\"Start\", style=filled, color=\"#ff00ff\"];\n  end [label=\"End\", style=filled, color=\"#00ffff\"];\n  start -> n1 -> n2 -> end;\n}", math-mode: "text")

   After.

.. topic:: Topic *title*

   .. raw:: typst

      // The comment ends the line that comes before.
      render("digraph {\n  rankdir=TB; node [shape=box];\n  start [label=\"Start\", style=filled, color=\"#ff00ff\"];\n  end [label=\"End\", style=filled, color=\"#00ffff\"];\n  start -> n1 -> n2 -> end;\n}", math-mode: "text")

* Item

  .. tip::

     .. raw:: typst

        // The comment ends the line that comes before.
        render("digraph {\n  rankdir=TB; node [shape=box];\n  start [label=\"Start\", style=filled, color=\"#ff00ff\"];\n  end [label=\"End\", style=filled, color=\"#00ffff\"];\n  start -> n1 -> n2 -> end;\n}", math-mode: "text")

  .. warning::

     .. danger::

        .. raw:: typst

           // The comment ends the line that comes before.
           render("digraph {\n  rankdir=TB; node [shape=box];\n  start [label=\"Start\", style=filled, color=\"#ff00ff\"];\n  end [label=\"End\", style=filled, color=\"#00ffff\"];\n  start -> n1 -> n2 -> end;\n}", math-mode: "text")

.. list-table::
   :header-rows: 1

   * - | Headline
       | more
       | more
       | more
     - Second
   * - Row 0
     - .. raw:: typst

          // The comment ends the line that comes before.
          render("digraph {\n  rankdir=TB; node [shape=box];\n  start [label=\"Start\", style=filled, color=\"#ff00ff\"];\n  end [label=\"End\", style=filled, color=\"#00ffff\"];\n  start -> n1 -> n2 -> end;\n}", math-mode: "text")
   * - Row 1
     - .. raw:: typst

          // The comment ends the line that comes before.
          render("digraph {\n  rankdir=TB; node [shape=box];\n  start [label=\"Start\", style=filled, color=\"#ff00ff\"];\n  end [label=\"End\", style=filled, color=\"#00ffff\"];\n  start -> n1 -> n2 -> end;\n}", math-mode: "text")
   * - Row 2
     - .. raw:: typst

          // The comment ends the line that comes before.
          render("digraph {\n  rankdir=TB; node [shape=box];\n  start [label=\"Start\", style=filled, color=\"#ff00ff\"];\n  end [label=\"End\", style=filled, color=\"#00ffff\"];\n  start -> n1 -> n2 -> end;\n}", math-mode: "text")
   * - Row 3
     - .. raw:: typst

          // The comment ends the line that comes before.
          render("digraph {\n  rankdir=TB; node [shape=box];\n  start [label=\"Start\", style=filled, color=\"#ff00ff\"];\n  end [label=\"End\", style=filled, color=\"#00ffff\"];\n  start -> n1 -> n2 -> end;\n}", math-mode: "text")

.. list-table:: Table title
   :header-rows: 1

   * - | Headline
     - Second
   * - Cell
     - .. raw:: typst

          // The comment ends the line that comes before.
          render("digraph {\n  rankdir=TB; node [shape=box];\n  start [label=\"Start\", style=filled, color=\"#ff00ff\"];\n  end [label=\"End\", style=filled, color=\"#00ffff\"];\n  start -> n1 -> n2 -> end;\n}", math-mode: "text")

.. figure:: pic.svg

   Figure caption.

   Legend.

   .. raw:: typst

      // The comment ends the line that comes before.
      render("digraph {\n  rankdir=TB; node [shape=box];\n  start [label=\"Start\", style=filled, color=\"#ff00ff\"];\n  end [label=\"End\", style=filled, color=\"#00ffff\"];\n  start -> n1 -> n2 -> end;\n}", math-mode: "text")

.. [#n] Footnote.

Lastline.
