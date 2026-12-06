=============================
rhapsody-cli demo collections
=============================

Parent command: :doc:`demo`

Run the recursive-collection walkthrough against a throwaway project.

Background
----------


* ``IRPCollection`` wraps a set of model elements. ``collection.count`` and ``collection.get_item(index)`` are used together to iterate over them.
* Some calls return typed collections (for example ``get_ports()`` and ``get_events()``); others return mixed ones. ``element.get_nested_elements()`` gives direct children, while ``element.get_nested_elements_recursive()`` gives every descendant.
* The guide's sample walks a recursive collection and builds a map from each element's ``meta_class`` to its interface name - a quick way to see what kinds of elements a model contains.
* ``IRPCollection`` indexes are 1-based, while ``collection.to_list()`` returns an ordinary Python list with 0-based indexing. Adjust indexes when moving between the two.

Usage
-----

.. code-block:: text

   rhapsody-cli demo collections [OPTIONS]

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

   rhapsody-cli demo collections

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo collections --keep

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo collections --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo collections --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo collections -v
