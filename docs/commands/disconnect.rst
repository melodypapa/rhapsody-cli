=======================
rhapsody-cli disconnect
=======================

Action for `rhapsody-cli disconnect` — disconnect from Rhapsody.

Usage
-----

.. code-block:: text

   rhapsody-cli disconnect [OPTIONS]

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

   rhapsody-cli disconnect

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli disconnect --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli disconnect --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli disconnect -v
