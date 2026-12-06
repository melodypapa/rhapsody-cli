========================
rhapsody-cli project new
========================

Parent command: :doc:`project`

New action - creates a new project.

Usage
-----

.. code-block:: text

   rhapsody-cli project new <PROJECT_LOCATION> ExampleProject [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``<PROJECT_LOCATION>`` **(required)**
     - Location for the project
   * - ``ExampleProject`` **(required)**
     - Name of the project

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

   rhapsody-cli project new <PROJECT_LOCATION> ExampleProject

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli project new <PROJECT_LOCATION> ExampleProject --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli project new <PROJECT_LOCATION> ExampleProject --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli project new <PROJECT_LOCATION> ExampleProject -v
