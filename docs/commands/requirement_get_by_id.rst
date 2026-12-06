==================================
rhapsody-cli requirement get-by-id
==================================

Parent command: :doc:`requirement`

Action for `rhapsody-cli requirement get-by-id`.

Usage
-----

.. code-block:: text

   rhapsody-cli requirement get-by-id <REQUIREMENT_ID> [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``<REQUIREMENT_ID>`` **(required)**
     - Requirement identifier to look up
   * - ``--first``
     - Return only the first match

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

   rhapsody-cli requirement get-by-id <REQUIREMENT_ID>

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli requirement get-by-id <REQUIREMENT_ID> --first

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli requirement get-by-id <REQUIREMENT_ID> --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli requirement get-by-id <REQUIREMENT_ID> --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli requirement get-by-id <REQUIREMENT_ID> -v
