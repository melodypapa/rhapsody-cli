===================
rhapsody-cli export
===================

Action for the root ``export`` command — exports a package to a YAML file.

Usage
-----

.. code-block:: text

   rhapsody-cli export --file <FILE> [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--path``
     - Path to package (defaults to root)
   * - ``--file`` **(required)**
     - Output YAML/JSON file path (use '-' for stdout; format inferred from the extension)
   * - ``--file-format``
     - Exchange file format (``yaml`` or ``json``; default: inferred from --file extension)
   * - ``--force``
     - Overwrite an existing file

Element types
-------------

Every element below the target container is exported; no metaclass is skipped.
Without ``--path`` the target is the project root.

* **Curated types** carry their type-specific fields: Package, Class,
  Operation, Argument, Attribute, Type, Object (also reported by Rhapsody as
  ``Instance``), EnumerationLiteral, Dependency, Generalization, Relation
  (reported as ``Association`` or ``AssociationEnd``), Port, Event,
  EventReception, Actor, UseCase, Statechart, Requirement and Constraint.
* **Every other metaclass** (Comment, HyperLink, diagrams, states,
  transitions, ...) is exported as ``name``, ``type`` and nested ``children``.
  ``type`` is the metaclass string Rhapsody reports — the same string
  ``import`` passes back to ``addNewAggr``.
* Every element carries ``stereotypes``, ``tags`` and ``description`` when set.

An element that cannot be read is listed in ``skipped`` together with the
error, and the export continues.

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

   rhapsody-cli export --file <FILE>

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli export --file <FILE> --path Sensors

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli export --file <FILE> --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli export --file <FILE> --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli export --file <FILE> -v
