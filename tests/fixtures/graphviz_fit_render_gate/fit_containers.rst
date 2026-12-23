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

   .. graphviz::

      digraph {
        rankdir=TB; node [shape=box];
        start [label="Start", style=filled, color="#ff00ff"];
        end [label="End", style=filled, color="#00ffff"];
        start -> n1 -> n2 -> end;
      }

   After.

.. topic:: Topic *title*

   .. graphviz::

      digraph {
        rankdir=TB; node [shape=box];
        start [label="Start", style=filled, color="#ff00ff"];
        end [label="End", style=filled, color="#00ffff"];
        start -> n1 -> n2 -> end;
      }

* Item

  .. tip::

     .. graphviz::

        digraph {
          rankdir=TB; node [shape=box];
          start [label="Start", style=filled, color="#ff00ff"];
          end [label="End", style=filled, color="#00ffff"];
          start -> n1 -> n2 -> end;
        }

  .. warning::

     .. danger::

        .. graphviz::

           digraph {
             rankdir=TB; node [shape=box];
             start [label="Start", style=filled, color="#ff00ff"];
             end [label="End", style=filled, color="#00ffff"];
             start -> n1 -> n2 -> end;
           }

.. list-table::
   :header-rows: 1

   * - | Headline
       | more
       | more
       | more
     - Second
   * - Row 0
     - .. graphviz::

          digraph {
            rankdir=TB; node [shape=box];
            start [label="Start", style=filled, color="#ff00ff"];
            end [label="End", style=filled, color="#00ffff"];
            start -> n1 -> n2 -> end;
          }
   * - Row 1
     - .. graphviz::

          digraph {
            rankdir=TB; node [shape=box];
            start [label="Start", style=filled, color="#ff00ff"];
            end [label="End", style=filled, color="#00ffff"];
            start -> n1 -> n2 -> end;
          }
   * - Row 2
     - .. graphviz::

          digraph {
            rankdir=TB; node [shape=box];
            start [label="Start", style=filled, color="#ff00ff"];
            end [label="End", style=filled, color="#00ffff"];
            start -> n1 -> n2 -> end;
          }
   * - Row 3
     - .. graphviz::

          digraph {
            rankdir=TB; node [shape=box];
            start [label="Start", style=filled, color="#ff00ff"];
            end [label="End", style=filled, color="#00ffff"];
            start -> n1 -> n2 -> end;
          }

.. list-table:: Table title
   :header-rows: 1

   * - | Headline
     - Second
   * - Cell
     - .. graphviz::

          digraph {
            rankdir=TB; node [shape=box];
            start [label="Start", style=filled, color="#ff00ff"];
            end [label="End", style=filled, color="#00ffff"];
            start -> n1 -> n2 -> end;
          }

.. figure:: pic.svg

   Figure caption.

   Legend.

   .. graphviz::

      digraph {
        rankdir=TB; node [shape=box];
        start [label="Start", style=filled, color="#ff00ff"];
        end [label="End", style=filled, color="#00ffff"];
        start -> n1 -> n2 -> end;
      }

.. [#n] Footnote.

Lastline.
