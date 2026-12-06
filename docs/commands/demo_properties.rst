============================
rhapsody-cli demo properties
============================

Parent command: :doc:`demo`

Run the property walkthrough against a throwaway project.

Background
----------


* Properties are read and written with ``element.get_property_value(key)``, ``element.get_property_value_explicit(key)`` and ``element.set_property_value(key, value)``.
* Property keys must be fully qualified with periods, for example ``CPP_CG.Class.GenerateDestructor``.
* ``get_property_value`` returns the effective value, including inherited defaults. ``get_property_value_explicit`` only returns a value that was actually overridden on that element and raises otherwise.
* The sample reads a default value, sets it to ``False``, then reads it back through both getters to show the difference.

Usage
-----

.. code-block:: text

   rhapsody-cli demo properties [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--keep``
     - Keep the throwaway project files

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

   rhapsody-cli demo properties

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo properties --keep

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo properties --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo properties --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo properties -v
