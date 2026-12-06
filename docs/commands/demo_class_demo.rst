============================
rhapsody-cli demo class-demo
============================

Parent command: :doc:`demo`

Run the class walkthrough against a throwaway project.

Background
----------


* ``IRPClass`` inherits from ``IRPClassifier``, so classifier-level methods are available on the classes used in this walkthrough.
* The sample creates a ``Cameras`` package with several classes, establishes inheritance with ``classifier.add_generalization(...)`` and removes it with ``cls.delete_superclass(...)``. Derived classes are located with ``classifier.find_derived_classifier(...)``.
* Attributes are created on a class and read through the ``classifier.attributes`` collection or ``classifier.find_attribute(name)``; flags such as ``is_constant`` can be changed on the returned ``IRPAttribute``.
* Operations follow the same pattern: ``classifier.add_operation(name)`` creates one, and flags such as ``is_final`` plus the return type can be set and read back.
* A closing class diagram is populated with the classes created during the walkthrough, mirroring the diagram techniques shown earlier in the guide.

Usage
-----

.. code-block:: text

   rhapsody-cli demo class-demo [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--keep``
     - Keep the throwaway project files

Inherited global options
------------------------

Every command and subcommand accepts these options, either before or after the command:

* ``--format {table,json,csv}`` — select the output format (default ``table``).
* ``-v``, ``--verbose`` — enable debug logging.

Examples
--------

Default (table) output
~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo class-demo

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo class-demo --keep

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo class-demo --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo class-demo --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo class-demo -v
