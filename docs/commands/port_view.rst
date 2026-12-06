======================
rhapsody-cli port view
======================

Parent command: :doc:`port`

View port details.

Usage
-----

.. code-block:: text

   rhapsody-cli port view [OPTIONS]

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
     - Port GUID to view
   * - ``--name``
     - Port name within classifier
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

   rhapsody-cli port view

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli port view --path Sensors

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli port view --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli port view --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli port view -v
