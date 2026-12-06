===================
rhapsody-cli report
===================

Report command group - handles report subcommands (generate).

Usage
-----

.. code-block:: text

   rhapsody-cli report <subcommand> [OPTIONS]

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

   rhapsody-cli report generate --template Template --file <FILE>

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli report generate --template Template --file <FILE> --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli report generate --template Template --file <FILE> --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli report generate --template Template --file <FILE> -v

Subcommands
-----------

.. toctree::
   :maxdepth: 1

   report_generate
