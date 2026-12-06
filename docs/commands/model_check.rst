========================
rhapsody-cli model check
========================

Parent command: :doc:`model`

Action for `rhapsody-cli model check` — a scriptable model-check gate.

Usage
-----

.. code-block:: text

   rhapsody-cli model check [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--wait``
     - Reserved: wait for completion (checkModel is synchronous today)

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

   rhapsody-cli model check

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli model check --wait

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli model check --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli model check --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli model check -v
