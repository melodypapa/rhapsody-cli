===========================
rhapsody-cli demo build-run
===========================

Parent command: :doc:`demo`

Run the build-and-run walkthrough against a throwaway project.

Background
----------


* Before building, set ``component.build_type`` to ``"executable"`` or ``"library"`` and ``configuration.build_set`` to ``"debug"`` or ``"release"``.
* Build operations are ``app.build()``, ``app.build_entire_project()`` and ``app.rebuild()``; ``app.run_application()`` then runs the built application.
* Rhapsody automatically creates a file containing a main method. ``configuration.add_initial_instance(element)`` creates objects in that main function, and ``configuration.initialization_code = ...`` adds extra code to it. An initial instance is referenced with a ``p_`` prefix followed by the class name.
* The sample creates a class with an operation that displays text, adds an initial instance and initialization code that calls it, then generates, builds and runs the application.

Usage
-----

.. code-block:: text

   rhapsody-cli demo build-run [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--keep``
     - Keep the throwaway project and build output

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

   rhapsody-cli demo build-run

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo build-run --keep

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo build-run --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo build-run --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo build-run -v
