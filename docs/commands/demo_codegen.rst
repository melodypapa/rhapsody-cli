=========================
rhapsody-cli demo codegen
=========================

Parent command: :doc:`demo`

Run the code-generation walkthrough against a throwaway project.

Background
----------


* The application wrapper exposes ``app.generate()`` for the active configuration, ``app.generate_elements(collection)`` for selected elements, ``app.generate_entire_project()``, ``app.generate_main_and_make_files()`` and ``app.generate_with_dependencies()``.
* ``app.regenerate()`` and the matching regenerate variants always run the generation process but do not overwrite source files when nothing changed.
* ``generate()`` acts on the active configuration, so select the component and configuration first with ``app.set_component(...)`` and ``app.set_configuration(...)`` or ``project.set_active_configuration(...)``.
* The sample generates code for a selection of classes first, then calls ``generate()`` to cover the whole active configuration - illustrating element-scoped versus configuration-scoped generation.

Usage
-----

.. code-block:: text

   rhapsody-cli demo codegen [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--keep``
     - Keep the throwaway project and generated code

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

   rhapsody-cli demo codegen

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo codegen --keep

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo codegen --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo codegen --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo codegen -v
