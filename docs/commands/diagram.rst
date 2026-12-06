====================
rhapsody-cli diagram
====================

Diagram command group - handles diagram subcommands (export).

Usage
-----

.. code-block:: text

   rhapsody-cli diagram <subcommand> [OPTIONS]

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

   rhapsody-cli diagram export --file <FILE>

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli diagram export --file <FILE> --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli diagram export --file <FILE> --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli diagram export --file <FILE> -v

Subcommands
-----------

.. toctree::
   :maxdepth: 1

   diagram_export
