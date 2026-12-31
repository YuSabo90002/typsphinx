Stub columns
============

.. list-table::
   :header-rows: 1
   :stub-columns: 1

   * - StubHead
     - PlainHead
   * - ``StubLiteral``
     - PlainOne
   * - StubText
     - PlainTwo

.. _captioned:

.. csv-table:: Caption
   :stub-columns: 2
   :width: 80%

   StubCsvA, StubCsvB, PlainCsv

.. list-table::
   :stub-columns: 1

   * - StubOuter
     - .. list-table::

          * - PlainInnerA
            - PlainInnerB
   * - StubAfter
     - .. list-table::
          :stub-columns: 1

          * - StubInner
            - PlainInnerC
   * - StubLast
     - PlainLast

.. list-table::

   * - PlainOuterA
     - .. list-table::
          :stub-columns: 1

          * - StubInnerOnly
            - PlainInnerD

* PlainItem

  .. list-table::
     :stub-columns: 1

     * - StubInList
       - PlainInList

.. list-table::
   :header-rows: 1
   :stub-columns: 1

   * - StubDiagramHead
     - PlainDiagramHead
   * - StubDiagram
     - .. graphviz::

          digraph { a -> b }

.. list-table::
   :header-rows: 1

   * - PlainNoStubA
     - PlainNoStubB
   * - PlainNoStubC
     - PlainNoStubD
