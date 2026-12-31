Diagram
=======

Before.

.. note::

   Words [#a]_ and words [#b]_.

   .. raw:: typst

      // The comment ends the line that comes before.
      render("digraph { rankdir=LR; node [width=0.3]; a -> b; }", math-mode: "text")

   After.

Between.

.. list-table:: Table title
   :header-rows: 1

   * - Headline
     - Second
   * - Cell [#c]_
     - .. raw:: typst

          // The comment ends the line that comes before.
          render("digraph { rankdir=LR; node [width=0.3]; a -> b; }", math-mode: "text")

   * - Row
     - Last

* Item

  .. tip::

     Words [#d]_.

     .. raw:: typst

        // The comment ends the line that comes before.
        render("digraph { rankdir=LR; node [width=0.3]; a -> b; }", math-mode: "text")

.. topic:: Topic *title*

   Words [#e]_.

   .. raw:: typst

      // The comment ends the line that comes before.
      render("digraph { rankdir=LR; node [width=0.3]; a -> b; }", math-mode: "text")

.. figure:: pic.svg

   Figure caption.

   Legend [#f]_.

   .. raw:: typst

      // The comment ends the line that comes before.
      render("digraph { rankdir=LR; node [width=0.3]; a -> b; }", math-mode: "text")

.. list-table::

   * - Cell
     - .. raw:: typst

          // The comment ends the line that comes before.
          render("digraph { rankdir=LR; node [width=0.3]; a -> b; }", math-mode: "text")


.. [#a] Footnote a.
.. [#b] Footnote b.
.. [#c] Footnote c.
.. [#d] Footnote d.
.. [#e] Footnote e.
.. [#f] Footnote f.

Lastline.
