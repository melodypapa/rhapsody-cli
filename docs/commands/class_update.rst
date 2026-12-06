=========================
rhapsody-cli class update
=========================

Parent command: :doc:`class`

Update attributes of an existing class.

Usage
-----

.. code-block:: text

   rhapsody-cli class update [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--path``
     - Class path to update
   * - ``--guid``
     - GUID of the class to update
   * - ``--input``
     - JSON file with class attributes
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

   rhapsody-cli class update

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class update --path Sensors

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class update --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class update --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class update -v
