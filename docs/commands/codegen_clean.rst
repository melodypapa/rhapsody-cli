==========================
rhapsody-cli codegen clean
==========================

Parent command: :doc:`codegen`

Action for `rhapsody-cli codegen clean` — clean generated artifacts.

Usage
-----

.. code-block:: text

   rhapsody-cli codegen clean [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--scope``
     - Not supported for clean (whole project only)
   * - ``--dry-run``
     - Print the planned COM call without cleaning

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

   rhapsody-cli codegen clean

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli codegen clean --scope <SCOPE>

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli codegen clean --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli codegen clean --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli codegen clean -v
