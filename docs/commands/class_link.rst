=======================
rhapsody-cli class link
=======================

Parent command: :doc:`class`

Add or remove generalization relationships between classes.

Usage
-----

.. code-block:: text

   rhapsody-cli class link [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--path``
     - Class path to modify
   * - ``--guid``
     - Class GUID to modify
   * - ``--add``
     - Add a generalization to target class by name
   * - ``--remove``
     - Remove a generalization to target class by name
   * - ``--type``
     - Relationship type (v1 supports only generalization)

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

   rhapsody-cli class link

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class link --path Sensors

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class link --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class link --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class link -v
