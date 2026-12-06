============================
rhapsody-cli demo save-close
============================

Parent command: :doc:`demo`

Run the save-and-close walkthrough against a throwaway project.

Background
----------


* ``project.save()`` saves the whole model and mirrors the corresponding GUI command; ``project.close()`` closes it.
* The guide's ``HelloWorldModel`` example creates a project, adds a package and a class, calls ``project.save()`` and then ``project.close()``.
* A project changed through the API is not persisted automatically - without an explicit ``save()`` the modifications exist only in the running Rhapsody instance.

Usage
-----

.. code-block:: text

   rhapsody-cli demo save-close [OPTIONS]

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

   rhapsody-cli demo save-close

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo save-close --keep

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo save-close --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo save-close --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo save-close -v
