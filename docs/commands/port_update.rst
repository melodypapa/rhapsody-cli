========================
rhapsody-cli port update
========================

Parent command: :doc:`port`

Update attributes of an existing port.

Usage
-----

.. code-block:: text

   rhapsody-cli port update [OPTIONS]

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
     - Port GUID to update
   * - ``--name``
     - Port name within classifier
   * - ``--input``
     - JSON file with port attributes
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

   rhapsody-cli port update

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli port update --path Sensors

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli port update --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli port update --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli port update -v
