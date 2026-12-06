=========================
rhapsody-cli class create
=========================

Parent command: :doc:`class`

Create one or multiple classes.

Usage
-----

.. code-block:: text

   rhapsody-cli class create --path Sensors --input '{"name":"Example"}' [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--path`` **(required)**
     - Parent package path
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

   rhapsody-cli class create --path Sensors --input '{"name":"Example"}'

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class create --path Sensors '{"name":"Example"}'

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class create --path Sensors --input '{"name":"Example"}' --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class create --path Sensors --input '{"name":"Example"}' --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class create --path Sensors --input '{"name":"Example"}' -v
