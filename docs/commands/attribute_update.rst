=============================
rhapsody-cli attribute update
=============================

Parent command: :doc:`attribute`

Update attributes of an existing attribute.

Usage
-----

.. code-block:: text

   rhapsody-cli attribute update [OPTIONS]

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
     - Attribute GUID to update
   * - ``--name``
     - Attribute name within classifier
   * - ``--input``
     - JSON file with attribute attributes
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

   rhapsody-cli attribute update

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli attribute update --path Sensors

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli attribute update --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli attribute update --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli attribute update -v
