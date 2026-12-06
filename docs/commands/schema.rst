===================
rhapsody-cli schema
===================

Action for `rhapsody-cli schema <Interface>.<member>` — offline member lookup.

Usage
-----

.. code-block:: text

   rhapsody-cli schema IRPApplication.checkModel [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``IRPApplication.checkModel`` **(required)**
     - Interface.member, e.g. IRPApplication.checkModel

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

   rhapsody-cli schema IRPApplication.checkModel

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli schema IRPApplication.checkModel --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli schema IRPApplication.checkModel --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli schema IRPApplication.checkModel -v
