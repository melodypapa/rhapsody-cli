====================
rhapsody-cli codegen
====================

Codegen command group - handles codegen subcommands (generate, build, clean).

Usage
-----

.. code-block:: text

   rhapsody-cli codegen <subcommand> [OPTIONS]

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

   rhapsody-cli codegen generate

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli codegen generate --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli codegen generate --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli codegen generate -v

Subcommands
-----------

.. toctree::
   :maxdepth: 1

   codegen_generate
   codegen_build
   codegen_clean
