===========================
rhapsody-cli diagram export
===========================

Parent command: :doc:`diagram`

Action for `rhapsody-cli diagram export`.

Usage
-----

.. code-block:: text

   rhapsody-cli diagram export --file <FILE> [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--file`` **(required)**
     - Base file name for the EMF output
   * - ``--path``
     - Path to the diagram element (e.g. Pkg/Diagram)
   * - ``--split``
     - Split large diagrams into multiple metafiles
   * - ``--dry-run``
     - Print the planned call without exporting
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

   rhapsody-cli diagram export --file <FILE>

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli diagram export --file <FILE> --path Sensors

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli diagram export --file <FILE> --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli diagram export --file <FILE> --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli diagram export --file <FILE> -v
