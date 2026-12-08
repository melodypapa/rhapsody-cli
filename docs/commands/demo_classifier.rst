=============================
rhapsody-cli demo classifier
=============================

Parent command: :doc:`demo`

Run the object-classifier walkthrough against a throwaway project. It shows how
a composition Object keeps the class it was created with while its separate
``other_class`` reference is pointed at another Class.

Background
----------

* An Object added as a composition part - ``owner.add_new_aggr("Object", "compositionObject")`` - is an ``IRPInstance``. Its ``of_class`` is fixed by the owning Class when the part is created. Assigning a different class to ``of_class`` is rejected by Rhapsody (``0x80040001``), so the example redirects the composition target through ``other_class`` instead.
* ``other_class`` is a writable property on ``IRPInstance`` (inherited from ``IRPRelation``). Assigning ``obj.other_class = target`` is the supported way to point the part at another Class; it does **not** rewrite ``of_class``.
* Before the assignment, Rhapsody does not report ``None`` for ``other_class``. It resolves to an auto-created Class named after the Object itself (here ``compositionObject``). The demo records this as ``other_class_before`` so the transition is visible.
* After the write, ``obj.other_class`` reads back the ``Target`` Class while ``obj.of_class`` still reports ``Owner``. The two references are independent: ``of_class`` is the Object's type fixed at creation, ``other_class`` is the composition target that can be redirected.
* The demo creates a throwaway project containing the ``ClassifierPkg`` package, the ``Owner`` and ``Target`` Classes and one ``compositionObject`` part under ``Owner``. ``--keep`` preserves its files so the result can be inspected in the Rhapsody GUI.

Results
-------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Result
     - Meaning
   * - ``project_file``
     - Location of the throwaway ``.rpyx`` project created for this run.
   * - ``of_class``
     - Class that fixed the Object's type at creation (``Owner``); unchanged by the demo.
   * - ``other_class_before``
     - Default composition target, an auto-created Class named after the Object (``compositionObject``).
   * - ``other_class_after``
     - Target Class read back after ``obj.other_class = target`` (``Target``).
   * - ``skipped``
     - Empty when every step ran. A run is fully verified only when this list is empty.

Usage
-----

.. code-block:: text

   rhapsody-cli demo classifier [OPTIONS]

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

   rhapsody-cli demo classifier

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo classifier --keep

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo classifier --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo classifier --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo classifier -v
