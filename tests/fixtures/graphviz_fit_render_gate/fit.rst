Diagram
=======

Before.

.. graphviz::

   digraph {
     rankdir=LR; node [shape=box];
     start [label="Start", style=filled, color="#ff00ff"];
     end [label="End", style=filled, color="#00ffff"];
     start -> n1 -> n2 -> end;
   }

Between.

.. graphviz::
   :caption: Captioned

   digraph {
     rankdir=LR; node [shape=box];
     start [label="Start", style=filled, color="#ff00ff"];
     end [label="End", style=filled, color="#00ffff"];
     start -> n1 -> n2 -> end;
   }

Between.

.. graphviz::

   digraph {
     rankdir=TB; node [shape=box];
     start [label="Start", style=filled, color="#ff00ff"];
     end [label="End", style=filled, color="#00ffff"];
     start -> n1 -> n2 -> n3 -> n4 -> n5 -> n6 -> n7 -> n8 -> end;
   }

After.
