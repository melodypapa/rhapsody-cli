==========================
rhapsody-cli demo diagrams
==========================

Parent command: :doc:`demo`

Run the diagram walkthrough against a throwaway project.

Background
----------


* ``IRPPackage`` provides ``add*`` methods for activity, collaboration, component, deployment, object model, sequence and use case diagrams. Statechart and activity diagrams attached to a class use the classifier's ``add_statechart`` / ``add_activity_diagram`` methods instead.
* Every diagram wrapper extends ``IRPDiagram``, which offers the common operations: add elements, draw relations, list contained elements and export graphics.
* ``diagram.populate_diagram(elements, relation_types, scope)`` is the simplest way to fill a diagram. ``scope`` is one of ``among``, ``from``, ``to`` or ``fromto`` and controls which related elements are included.
* The sample creates three classes, two derived from the third, then places them on an object model diagram showing inheritance. With ``fromto``, related elements that were not named directly are pulled in too - for example a fourth class derived from one of the displayed classes.

Usage
-----

.. code-block:: text

   rhapsody-cli demo diagrams [OPTIONS]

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

   rhapsody-cli demo diagrams

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo diagrams --keep

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo diagrams --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo diagrams --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo diagrams -v
