:orphan:

* Item

  .. image:: box.png
     :align: right

  .. figure:: box.png
     :align: right

     In a list

  .. table::
     :align: right

     == ==
     1  2
     == ==

  End of the item

.. list-table::
   :align: center

   * - .. image:: box.png
          :align: right
     - .. figure:: box.png
          :align: left

          In a cell
   * - .. table::
          :align: right

          == ==
          1  2
          == ==
     - Text

.. _outer:

.. figure:: box.png
   :align: right
   :figwidth: 80%

   Outer

   Legend

   .. figure:: box.png
      :align: left

      Inner

   .. digraph:: inlegend
      :align: center

      a -> b;

.. table:: With a diagram
   :align: right

   +-----------------+------+
   | .. digraph:: d  | Text |
   |                 |      |
   |    a -> b;      |      |
   +-----------------+------+

:Field: |small| in a field

*x* |linked| y, see :ref:`outer`

.. |small| image:: box.png
   :height: 4pt
   :align: top

.. |linked| image:: box.png
   :height: 8pt
   :align: middle
   :target: https://example.com/
