==========================
rhapsody-cli codegen build
==========================

Parent command: :doc:`codegen`

Action for `rhapsody-cli codegen build` — build the whole project.

Usage
-----

.. code-block:: text

   rhapsody-cli codegen build [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--scope``
     - Not supported for build (whole project only)
   * - ``--dry-run``
     - Print the planned COM call without building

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

   rhapsody-cli codegen build

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli codegen build --scope <SCOPE>

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli codegen build --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli codegen build --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli codegen build -v
