=================
rhapsody-cli demo
=================

Demo command group - one subcommand per getting-started example.

Each demo is a self-contained walkthrough over application, project, element, diagram and code-generation workflows, run against a throwaway project.

Usage
-----

.. code-block:: text

   rhapsody-cli demo <subcommand> [OPTIONS]

This command requires a subcommand; choose one from the list below.

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``(none)``
     - This command takes no additional options.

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

   rhapsody-cli demo model-elements

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo model-elements --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo model-elements --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo model-elements -v

Subcommands
-----------

.. toctree::
   :maxdepth: 1

   demo_model_elements
   demo_collections
   demo_properties
   demo_collection_tricks
   demo_diagrams
   demo_codegen
   demo_build_run
   demo_save_close
   demo_statechart
   demo_reports
   demo_class_demo
   demo_classifier
   demo_set_tag
