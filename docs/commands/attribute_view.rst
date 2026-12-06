===========================
rhapsody-cli attribute view
===========================

Parent command: :doc:`attribute`

View attribute details.

Usage
-----

.. code-block:: text

   rhapsody-cli attribute view [OPTIONS]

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
     - Attribute GUID to view
   * - ``--name``
     - Attribute name within classifier
   * - ``--output``
     - Write output to file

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

   rhapsody-cli attribute view

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli attribute view --path Sensors

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli attribute view --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli attribute view --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli attribute view -v
