====================
rhapsody-cli project
====================

Project command group - handles project subcommands (open, list, close, new, export, import).

Usage
-----

.. code-block:: text

   rhapsody-cli project <subcommand> [OPTIONS]

This command requires a subcommand; choose one from the list below.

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

   rhapsody-cli project open "C:/Models/Example.rpy"

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli project open "C:/Models/Example.rpy" --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli project open "C:/Models/Example.rpy" --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli project open "C:/Models/Example.rpy" -v

Subcommands
-----------

.. toctree::
   :maxdepth: 1

   project_open
   project_list
   project_close
   project_new
   project_export
   project_import
