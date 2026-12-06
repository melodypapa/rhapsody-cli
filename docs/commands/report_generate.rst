============================
rhapsody-cli report generate
============================

Parent command: :doc:`report`

Action for `rhapsody-cli report generate` — run ReporterPLUS.

Usage
-----

.. code-block:: text

   rhapsody-cli report generate --template Template --file <FILE> [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--template`` **(required)**
     - Path to the ReporterPLUS template
   * - ``--file`` **(required)**
     - Report file to create
   * - ``--doc-type``
     - Output document type (default: html)
   * - ``--scope``
     - Package name to report on (default: active project)
   * - ``--show``
     - Open the report after generation
   * - ``--dry-run``
     - Print the planned call without generating
   * - ``--yes``
     - Proceed without an interactive confirmation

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

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli report generate --template Template --file <FILE> --doc-type <DOC_TYPE>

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
