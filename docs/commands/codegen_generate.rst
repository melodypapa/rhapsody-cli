=============================
rhapsody-cli codegen generate
=============================

Parent command: :doc:`codegen`

Action for `rhapsody-cli codegen generate` — run code generation.

Usage
-----

.. code-block:: text

   rhapsody-cli codegen generate [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--scope``
     - 'element' path to generate one element (default: whole project)
   * - ``--dry-run``
     - Print the planned COM call without generating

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

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli codegen generate --scope <SCOPE>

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
