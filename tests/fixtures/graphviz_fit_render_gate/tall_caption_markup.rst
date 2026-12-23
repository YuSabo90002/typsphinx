Diagram
=======

Before, see :numref:`tall-diagram`.

.. graphviz::
   :caption: Captionstart with a footnote [#note]_, *emphasis*, _`a target` and Captionend
   :name: tall-diagram

   digraph {
     rankdir=TB; node [shape=box];
     start [label="Start", style=filled, color="#ff00ff"];
     end [label="End", style=filled, color="#00ffff"];
     start -> n1 -> n2 -> n3 -> n4 -> n5 -> n6 -> n7 -> n8 -> n9 -> n10 -> n11 -> n12 -> n13 -> n14 -> n15 -> n16 -> n17 -> n18 -> n19 -> n20 -> n21 -> n22 -> end;
   }

After, back to `a target`_.

.. [#note] Footnotetext.
