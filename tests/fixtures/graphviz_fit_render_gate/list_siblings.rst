Diagram
=======

* Siblingone, see :ref:`this <named>` and :ref:`that <target>`.

  .. graphviz::
     :name: named

     digraph {
       rankdir=LR; node [shape=box];
       start [label="Start", style=filled, color="#ff00ff"];
       end [label="End", style=filled, color="#00ffff"];
       start -> n1 -> n2 -> end;
     }

  .. _target:

  .. graphviz::

     digraph {
       rankdir=LR; node [shape=box];
       start [label="Start", style=filled, color="#ff00ff"];
       end [label="End", style=filled, color="#00ffff"];
       start -> n1 -> n2 -> end;
     }

  * Siblingtwo

  Siblingthree.

* Siblingfour
