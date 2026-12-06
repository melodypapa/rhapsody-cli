===================
rhapsody-cli import
===================

Action for the root ``import`` command — imports a YAML file into a package.

Usage
-----

.. code-block:: text

   rhapsody-cli import --file <FILE> [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--path``
     - Path to target package (defaults to root)
   * - ``--file`` **(required)**
     - Input YAML/JSON file path (use '-' for stdin; format inferred from the extension)
   * - ``--file-format``
     - Exchange file format (``yaml`` or ``json``; default: inferred from --file extension)
   * - ``--dry-run``
     - Validate the YAML and summarize without importing
   * - ``--no-save``
     - Import without saving the project
   * - ``--strict``
     - Fail when any reference cannot be resolved
   * - ``--yes``
     - Proceed without confirmation prompt

Element types
-------------

``type`` is the metaclass Rhapsody reports. The 19 curated types keep their
type-specific creators and wiring; every other ``type`` is created through
``addNewAggr`` under its parent in the document, together with its
``children``. ``stereotypes``, ``tags`` and ``description`` are applied to
every element.

When Rhapsody refuses a ``type`` under its parent, the element and its nested
specs are reported in ``warnings``, counted in ``skipped``, and the rest of the
document is still imported.

Validation
----------

The whole document is checked before anything is created: the schema version
must be in the accepted range, and every element document — nested ones
included — needs a string ``name`` and ``type``. ``--dry-run`` runs the same
check and prints the element counts per type.

The result payload reports ``created``, ``found``, ``skipped``, ``warnings``,
``unresolved`` and ``saved``.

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

   rhapsody-cli import --file <FILE>

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli import --file <FILE> --path Sensors

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli import --file <FILE> --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli import --file <FILE> --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli import --file <FILE> -v
