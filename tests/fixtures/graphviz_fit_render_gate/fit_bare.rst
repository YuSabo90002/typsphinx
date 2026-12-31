Diagram
=======

Before.

.. raw:: typst

   render("digraph {\n  rankdir=LR; node [shape=box];\n  start [label=\"Start\", style=filled, color=\"#ff00ff\"];\n  end [label=\"End\", style=filled, color=\"#00ffff\"];\n  start -> n1 -> n2 -> end;\n}", math-mode: "text")

Between.

.. raw:: typst

   [#figure(render("digraph {\n  rankdir=LR; node [shape=box];\n  start [label=\"Start\", style=filled, color=\"#ff00ff\"];\n  end [label=\"End\", style=filled, color=\"#00ffff\"];\n  start -> n1 -> n2 -> end;\n}", math-mode: "text"), caption: {text("Captioned")})]

Between.

.. raw:: typst

   render("digraph {\n  rankdir=TB; node [shape=box];\n  start [label=\"Start\", style=filled, color=\"#ff00ff\"];\n  end [label=\"End\", style=filled, color=\"#00ffff\"];\n  start -> n1 -> n2 -> n3 -> n4 -> n5 -> n6 -> n7 -> n8 -> end;\n}", math-mode: "text")

After.
