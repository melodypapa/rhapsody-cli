========================
rhapsody-cli config init
========================

Parent command: :doc:`config`

Action for `rhapsody-cli config init` — persist connection defaults.

Usage
-----

.. code-block:: text

   rhapsody-cli config init [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--attach-only``
     - Default to attach-only connections
   * - ``--timeout``
     - Session timeout in minutes (0 = no timeout)
   * - ``--hidden-ui``
     - Default to launching with the GUI hidden
   * - ``--default-format``
     - Global --format default
   * - ``--force``
     - Overwrite an existing config file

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

   rhapsody-cli config init

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli config init --timeout 30

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli config init --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli config init --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli config init -v
