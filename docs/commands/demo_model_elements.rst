================================
rhapsody-cli demo model-elements
================================

Parent command: :doc:`demo`

Run the model-elements walkthrough against a throwaway project.

Background
----------


* A script first obtains the Rhapsody application with ``RhapsodyApplication.connect()``, which attaches to a running instance or launches one.
* Projects are created with ``app.create_new_project(location, name)``, opened with ``app.open_project(pathToRpy)``, or retrieved with ``app.active_project()``. A new project takes a directory and a name; opening takes the full ``.rpy`` file path.
* Elements are normally added to packages. The specific ``add*`` methods (``project.add_package(...)``, ``package.add_class(...)``) return the typed wrapper that was created. ``element.add_new_aggr(meta_type, name)`` is generic, returns ``IRPModelElement`` and raises when the parent cannot contain the child.
* Existing elements are found with ``element.find_nested_element(name, meta_class)`` for direct children or ``element.find_nested_element_recursive(...)`` for the whole subtree. Both return a generic element that must be narrowed to the wrapper you need.
* ``IRPModelElement`` is the base of most wrappers, so the generic find/add methods are available on nearly every model element.

Usage
-----

.. code-block:: text

   rhapsody-cli demo model-elements [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--keep``
     - Keep the throwaway project under %TEMP%\rhapsody-cli-demo\model-elements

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

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo model-elements --keep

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
