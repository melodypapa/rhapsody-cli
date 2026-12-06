===========================
rhapsody-cli package delete
===========================

Parent command: :doc:`package`

Delete a package.

Usage
-----

.. code-block:: text

   rhapsody-cli package delete --path Sensors [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--path`` **(required)**
     - Package path to delete
   * - ``--dry-run``
     - Preview what would be deleted without deleting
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

   rhapsody-cli package delete --path Sensors

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package delete --path Sensors --dry-run

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package delete --path Sensors --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package delete --path Sensors --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package delete --path Sensors -v
