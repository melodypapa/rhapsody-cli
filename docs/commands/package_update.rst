===========================
rhapsody-cli package update
===========================

Parent command: :doc:`package`

Update attributes of an existing package.

Usage
-----

.. code-block:: text

   rhapsody-cli package update [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--path``
     - Package path to update
   * - ``--guid``
     - GUID of the package to update
   * - ``--input``
     - JSON file with package attributes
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

   rhapsody-cli package update

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package update --path Sensors

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package update --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package update --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package update -v
