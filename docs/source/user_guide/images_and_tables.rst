Images and Tables
=================

The ``:align:`` option of images, figures, tables and diagrams works in Typst and PDF
output. Without the option, the template decides.

Left, Center and Right
----------------------

.. code-block:: rst

   .. image:: logo.svg
      :align: center

   .. table:: Results
      :align: right

      == ==
      a  b
      == ==
      1  2
      == ==

- **Images and diagrams** move to the given side.
- **Figures**, and diagrams with a ``:caption:``, move together with the caption and the
  legend. With ``:figwidth:``, the figure moves as a block, and its content stays centered
  in it.
- **Tables** move, but the text in the cells keeps its alignment. The caption stays
  centered, as in Sphinx's LaTeX output.

Text does not flow around an image or a figure with ``left`` or ``right``. HTML and LaTeX
output do this for figures, but Typst has no function for it.

The Width of an Aligned Table
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Normally a table is as wide as the line. With ``:align:``, it is only as wide as its
content, as in the LaTeX output, so that you can see the alignment. There are three
exceptions:

- With ``:width:``, the table has that width. A caption moves with it.
- With ``:widths:``, the table stays as wide as the line, and ``:align:`` has no visible
  effect unless there is also a ``:width:``.
- The same holds for a table that contains a diagram.

Top, Middle and Bottom
----------------------

These values are for inline images, which are written as substitutions:

.. code-block:: rst

   Press |save| to save.

   .. |save| image:: save.svg
      :height: 1em
      :align: middle

- ``top``: the top of the image is at the top of the line.
- ``middle``: the middle of the image is at the middle of the lowercase letters.
- ``bottom``: the bottom of the image is at the bottom of the line, below letters such as
  "g".

Without the option, the image stands on the baseline, like a letter.

This is how docutils defines the values in its own style sheet. Sphinx's LaTeX output is
different: ``top`` has no effect there, and ``bottom`` puts the image below the line.
