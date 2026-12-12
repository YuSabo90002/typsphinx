HList
=====

Seven items in three columns:

.. hlist::
   :columns: 3

   * alpha
   * beta
   * gamma
   * delta
   * epsilon
   * zeta
   * eta

Two items in three columns:

.. hlist::
   :columns: 3

   * first-of-two
   * second-of-two

Inline markup inside an item:

.. hlist::
   :columns: 2

   * plain-item
   * item with *emphasis* and ``literal``

- Outer list item before the nested hlist.

  .. hlist::
     :columns: 2

     * nested-one
     * nested-two
     * nested-three

  Outer list item paragraph after the nested hlist.
- Second outer item.

Paragraph after all hlists.
