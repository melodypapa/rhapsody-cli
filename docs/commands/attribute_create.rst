=============================
rhapsody-cli attribute create
=============================

Parent command: :doc:`attribute`

Create one or multiple attributes.

Usage
-----

.. code-block:: text

   rhapsody-cli attribute create --path Sensors --input '{"name":"Example"}' [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--path`` **(required)**
     - Parent classifier path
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

   rhapsody-cli attribute create --path Sensors --input '{"name":"Example"}'

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli attribute create --path Sensors '{"name":"Example"}'

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli attribute create --path Sensors --input '{"name":"Example"}' --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli attribute create --path Sensors --input '{"name":"Example"}' --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli attribute create --path Sensors --input '{"name":"Example"}' -v
