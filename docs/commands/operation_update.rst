=============================
rhapsody-cli operation update
=============================

Parent command: :doc:`operation`

Update attributes of an existing operation.

Usage
-----

.. code-block:: text

   rhapsody-cli operation update [OPTIONS]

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
     - Operation GUID to update
   * - ``--name``
     - Operation name within classifier
   * - ``--input``
     - JSON file with operation attributes
   * - ``<ATTRIBUTES>``
     - Inline JSON or JSON file path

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

   rhapsody-cli operation update

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli operation update --path Sensors

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli operation update --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli operation update --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli operation update -v
