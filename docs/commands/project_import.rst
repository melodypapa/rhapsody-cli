===========================
rhapsody-cli project import
===========================

Parent command: :doc:`project`

Action for `project import` — imports a YAML file into the active project.

Usage
-----

.. code-block:: text

   rhapsody-cli project import --file <FILE> [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--file`` **(required)**
     - Input YAML/JSON file path (use '-' for stdin; format inferred from the extension)
   * - ``--file-format``
     - Exchange file format (``yaml`` or ``json``; default: inferred from --file extension)
   * - ``--dry-run``
     - Validate the YAML and summarize without importing
   * - ``--no-save``
     - Import without saving the project
   * - ``--strict``
     - Fail when any reference cannot be resolved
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

   rhapsody-cli project import --file <FILE>

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli project import --file <FILE> --dry-run

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli project import --file <FILE> --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli project import --file <FILE> --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli project import --file <FILE> -v
