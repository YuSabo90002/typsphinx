Diagram
=======

Before.

See :numref:`inside` and `the note <named_>`_.

.. admonition:: A *title* with a note [#title]_
   :name: named

   Textbefore. These words fill a few lines before the diagram. These words fill a few lines before the diagram. These words fill a few lines before the diagram. These words fill a few lines before the diagram. These words fill a few lines before the diagram. These words fill a few lines before the diagram. These words fill a few lines before the diagram. These words fill a few lines before the diagram. [#body]_

   .. graphviz::
      :caption: Captionstart and so many more words that it takes several lines and so many more words that it takes several lines and so many more words that it takes several lines and so many more words that it takes several lines and so many more words that it takes several lines and so many more words that it takes several lines and so many more words that it takes several lines Captionend
      :name: inside

      digraph {
        rankdir=TB; node [shape=box];
        start [label="Start", style=filled, color="#ff00ff"];
        end [label="End", style=filled, color="#00ffff"];
        start -> n1 -> n2 -> n3 -> n4 -> n5 -> n6 -> n7 -> n8 -> n9 -> n10 -> n11 -> n12 -> n13 -> n14 -> n15 -> n16 -> n17 -> n18 -> n19 -> n20 -> n21 -> n22 -> n23 -> n24 -> end;
      }

   Textafter.

.. figure:: pic.svg

   Figureafter

.. [#title] Titlefootnote.
.. [#body] Bodyfootnote.

Lastline.
