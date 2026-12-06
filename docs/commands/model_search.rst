=========================
rhapsody-cli model search
=========================

Parent command: :doc:`model`

Action for `rhapsody-cli model search` — search the whole model (or a scope).

Usage
-----

.. code-block:: text

   rhapsody-cli model search <TEXT> [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``<TEXT>`` **(required)**
     - Search text
   * - ``--scope``
     - Limit the search to this element's subtree (path)
   * - ``--type``
     - Filter by metaClass (e.g. Class, Package)
   * - ``--ignore-case``
     - Case-insensitive match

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

   rhapsody-cli model search <TEXT>

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli model search <TEXT> --scope <SCOPE>

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli model search <TEXT> --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli model search <TEXT> --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli model search <TEXT> -v
