Diagram
=======

.. figure:: pic.svg

   A caption

   Siblingone.

   .. graphviz::

      digraph {
        rankdir=LR; node [shape=box];
        start [label="Start", style=filled, color="#ff00ff"];
        end [label="End", style=filled, color="#00ffff"];
        start -> n1 -> n2 -> end;
      }

   .. graphviz::

      digraph {
        rankdir=LR; node [shape=box];
        start [label="Start", style=filled, color="#ff00ff"];
        end [label="End", style=filled, color="#00ffff"];
        start -> n1 -> n2 -> end;
      }

   Siblingtwo.
