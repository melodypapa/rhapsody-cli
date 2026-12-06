===========================
rhapsody-cli project export
===========================

Parent command: :doc:`project`

Action for `project export` — exports the active project to a YAML file.

Usage
-----

.. code-block:: text

   rhapsody-cli project export --file <FILE> [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--file`` **(required)**
     - Output YAML/JSON file path (use '-' for stdout; format inferred from the extension)
   * - ``--file-format``
     - Exchange file format (``yaml`` or ``json``; default: inferred from --file extension)
   * - ``--force``
     - Overwrite an existing file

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

   rhapsody-cli project export --file <FILE>

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli project export --file <FILE> --force

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli project export --file <FILE> --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli project export --file <FILE> --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli project export --file <FILE> -v
