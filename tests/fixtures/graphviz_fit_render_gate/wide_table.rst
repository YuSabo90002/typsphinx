Diagram
=======

.. list-table::

   * - Cell
     - .. graphviz::

          digraph {
            rankdir=LR; node [shape=box];
            start [label="Start", style=filled, color="#ff00ff"];
            end [label="End", style=filled, color="#00ffff"];
            start -> n1 -> n2 -> n3 -> n4 -> n5 -> n6 -> n7 -> n8 -> n9 -> n10 -> n11 -> n12 -> end;
          }

       .. raw:: typst

          rect(width: 100%, height: 3pt, fill: rgb("#00ff00"))
   * - Third
     - Fourth
