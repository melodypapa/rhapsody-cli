======================
rhapsody-cli operation
======================

Operation command group - handles operation subcommands (create, delete, view, list, update).

Usage
-----

.. code-block:: text

   rhapsody-cli operation <subcommand> [OPTIONS]

This command requires a subcommand; choose one from the list below.

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``(none)``
     - This command takes no additional options.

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

   rhapsody-cli operation create --path Sensors --input '{"name":"Example"}'

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli operation create --path Sensors --input '{"name":"Example"}' --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli operation create --path Sensors --input '{"name":"Example"}' --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli operation create --path Sensors --input '{"name":"Example"}' -v

Subcommands
-----------

.. toctree::
   :maxdepth: 1

   operation_create
   operation_delete
   operation_view
   operation_list
   operation_update
