===========================
rhapsody-cli package create
===========================

Parent command: :doc:`package`

Create one or multiple packages.

Usage
-----

.. code-block:: text

   rhapsody-cli package create [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--path``
     - Parent package path (optional; defaults to project root)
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

   rhapsody-cli package create

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package create --path Sensors '{"name":"Example"}'

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package create --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package create --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package create -v
