PEP 695
=======

.. py:function:: func[T, U: int = str](x: T) -> U

   Function with type parameters.

.. py:class:: Box[T]

   Class with no parameter list.

.. py:type:: Alias[T]

   Type alias.

.. py:function:: f[T]()

   Empty parameter list.

.. py:function:: g[*Ts, **P](*args: *Ts, **kwargs: P.kwargs)

   Variadic type parameters.

.. py:function:: bound_only[T: int](x: T)

   Bound only.

.. py:function:: default_only[T = str](x: T)

   Default only.

Paragraph after.
