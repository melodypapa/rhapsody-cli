=========================
rhapsody-cli package view
=========================

Parent command: :doc:`package`

View package details.

Usage
-----

.. code-block:: text

   rhapsody-cli package view --path Sensors [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--path`` **(required)**
     - Package path to view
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

   rhapsody-cli package view --path Sensors

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package view --path Sensors --output out.json

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package view --path Sensors --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package view --path Sensors --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package view --path Sensors -v
