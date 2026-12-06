====================
rhapsody-cli connect
====================

Action for `rhapsody-cli connect` — connect to Rhapsody.

Usage
-----

.. code-block:: text

   rhapsody-cli connect [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--timeout``
     - Session timeout in minutes (default: 0, 0=no timeout)
   * - ``--attach-only``
     - Only attach to existing instance (same as --as attach)
   * - ``--as``
     - Explicit connection intent; 'attach' never launches, 'launch' never attaches
   * - ``--no-gui``
     - Keep GUI hidden when launching new instance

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

   rhapsody-cli connect

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli connect --timeout 30

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli connect --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli connect --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli connect -v
