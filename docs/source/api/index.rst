API Reference
=============

This section provides detailed API documentation for typsphinx.

.. note::

   **Stable API scope.** From 1.0.0, typsphinx follows Semantic Versioning for its
   public interface, which is:

   - the ``typst_*`` configuration values (see :doc:`/user_guide/configuration`);
   - the ``typst`` and ``typstpdf`` builders;
   - the ``/_typsphinx/deps.typ`` contract -- its path, its exported names and
     ``typsphinx-init`` (see :doc:`/user_guide/templates`).

   The Python modules documented below are internal: their classes, functions and
   signatures may change in a minor release. Configure typsphinx through ``conf.py``
   and run it through ``sphinx-build``, not by importing these modules.

Builders
--------

.. automodule:: typsphinx.builder
   :members:
   :undoc-members:
   :show-inheritance:

.. automodule:: typsphinx.pdf
   :members:
   :undoc-members:
   :show-inheritance:

Writer and Translator
---------------------

.. automodule:: typsphinx.writer
   :members:
   :undoc-members:
   :show-inheritance:

.. automodule:: typsphinx.translator
   :members:
   :undoc-members:
   :show-inheritance:

Template Engine
---------------

.. automodule:: typsphinx.template_engine
   :members:
   :undoc-members:
   :show-inheritance:

Configuration
-------------

Configuration values are registered in the main ``__init__.py`` module.

See :doc:`/user_guide/configuration` for detailed usage of each option.

Indices and Tables
==================

* :ref:`genindex`
* :ref:`modindex`
