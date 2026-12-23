Diagram
=======

Before.

.. note::

   Words [#a]_ and words [#b]_.

   .. graphviz::

      digraph { rankdir=LR; node [width=0.3]; a -> b; }

   After.

Between.

.. list-table:: Table title
   :header-rows: 1

   * - Headline
     - Second
   * - Cell [#c]_
     - .. graphviz::

          digraph { rankdir=LR; node [width=0.3]; a -> b; }

   * - Row
     - Last

* Item

  .. tip::

     Words [#d]_.

     .. graphviz::

        digraph { rankdir=LR; node [width=0.3]; a -> b; }

.. topic:: Topic *title*

   Words [#e]_.

   .. graphviz::

      digraph { rankdir=LR; node [width=0.3]; a -> b; }

.. figure:: pic.svg

   Figure caption.

   Legend [#f]_.

   .. graphviz::

      digraph { rankdir=LR; node [width=0.3]; a -> b; }

.. list-table::

   * - Cell
     - .. graphviz::

          digraph { rankdir=LR; node [width=0.3]; a -> b; }


.. [#a] Footnote a.
.. [#b] Footnote b.
.. [#c] Footnote c.
.. [#d] Footnote d.
.. [#e] Footnote e.
.. [#f] Footnote f.

Lastline.
