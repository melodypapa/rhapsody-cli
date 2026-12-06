==================
rhapsody-cli class
==================

Class command group - handles class subcommands (create, delete, view, list, link, update).

Usage
-----

.. code-block:: text

   rhapsody-cli class <subcommand> [OPTIONS]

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

   rhapsody-cli class create --path Sensors --input '{"name":"Example"}'

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class create --path Sensors --input '{"name":"Example"}' --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class create --path Sensors --input '{"name":"Example"}' --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class create --path Sensors --input '{"name":"Example"}' -v

Subcommands
-----------

.. toctree::
   :maxdepth: 1

   class_create
   class_delete
   class_view
   class_list
   class_link
   class_update
