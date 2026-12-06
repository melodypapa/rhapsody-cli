===========================
rhapsody-cli operation view
===========================

Parent command: :doc:`operation`

View operation details.

Usage
-----

.. code-block:: text

   rhapsody-cli operation view [OPTIONS]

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
     - Operation GUID to view
   * - ``--name``
     - Operation name within classifier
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

   rhapsody-cli operation view

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli operation view --path Sensors

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli operation view --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli operation view --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli operation view -v
