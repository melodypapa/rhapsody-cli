=======================
rhapsody-cli class view
=======================

Parent command: :doc:`class`

View class details.

Usage
-----

.. code-block:: text

   rhapsody-cli class view [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--path``
     - Class path to view
   * - ``--guid``
     - Class GUID to view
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

   rhapsody-cli class view

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class view --path Sensors

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class view --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class view --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli class view -v
