========================
rhapsody-cli port delete
========================

Parent command: :doc:`port`

Delete a port.

Usage
-----

.. code-block:: text

   rhapsody-cli port delete [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--path``
     - Parent classifier path
   * - ``--guid``
     - Port GUID to delete
   * - ``--name``
     - Port name within classifier
   * - ``--dry-run``
     - Preview what would be done without acting
   * - ``--yes``
     - Proceed without confirmation prompt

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

   rhapsody-cli port delete

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli port delete --path Sensors

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli port delete --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli port delete --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli port delete -v
