===================================
rhapsody-cli demo collection-tricks
===================================

Parent command: :doc:`demo`

Run the collection-methods walkthrough against a throwaway project.

Background
----------


* There are two ways to populate a collection: ``add_item(element)`` appends one element and grows the collection by one, while ``set_size(n)`` followed by ``set_model_element(index, element)`` is more efficient for several elements at known positions.
* ``get_item`` and ``set_model_element`` use 1-based indexes; ``to_list()`` uses 0-based indexing. Mixing the two is the usual source of off-by-one errors.
* ``empty()`` clears a collection and ``count`` reports its current size.
* The diagram portion creates an object model diagram with ``package.add_object_model_diagram(name)``, builds a relation-type collection with ``set_string(index, "Inheritance")``, and calls ``diagram.populate_diagram(elements, relation_types, "fromto")`` to add the classes and draw their relations.

Usage
-----

.. code-block:: text

   rhapsody-cli demo collection-tricks [OPTIONS]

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

   rhapsody-cli demo collection-tricks

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo collection-tricks --keep

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo collection-tricks --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo collection-tricks --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo collection-tricks -v
