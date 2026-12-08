=========================
rhapsody-cli demo set-tag
=========================

Parent command: :doc:`demo`

Run the tag walkthrough against a throwaway project. It shows the supported way
to give a model element a tag and write its value, and why a tag name cannot be
written as an ordinary property.

Background
----------

* Tags are model elements with the ``Tag`` metaclass, nested under the element that owns them. A new project has no tags on its classes, so the demo first creates a local tag definition with ``element.add_new_aggr("Tag", "Supplier")``.
* A tag value is written in two steps: resolve the tag on the element with ``element.get_tag(name)``, which returns an ``IRPTag``, then pass that tag to ``element.set_tag_value(tag, value)``. This mirrors the order used by the importer when it applies tags from an exchange file.
* If ``get_tag`` returns ``None``, the tag is not defined for that element in the target model. The write is then skipped silently - there is nothing to set a value on.
* Passing a bare tag name to ``element.set_property_value(name, value)`` is a different operation. Rhapsody rejects it with ``OLE_E_ENUM_NOMORE (0x80040002)``. The demo attempts it once and records ``property_write_rejected`` so the contrast is visible without failing the run.
* To read a tag value back, resolve it again with ``get_tag`` and read the ``value`` property on the returned ``IRPTag``. The demo records the value before and after the write to prove the round-trip.

Results
-------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Result
     - Meaning
   * - ``project_file``
     - Location of the throwaway ``.rpyx`` project created for this run.
   * - ``tag_name``
     - Name of the locally defined tag (``Supplier``).
   * - ``value_before``
     - Tag value before the write; empty for a newly created tag.
   * - ``value_after``
     - Tag value read back after ``set_tag_value`` (``NXP``).
   * - ``property_write_rejected``
     - ``True`` when writing the bare name through ``set_property_value`` failed, as expected.
   * - ``skipped``
     - Empty when every step ran. A run is fully verified only when this list is empty.

Usage
-----

.. code-block:: text

   rhapsody-cli demo set-tag [OPTIONS]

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

   rhapsody-cli demo set-tag

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo set-tag --keep

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo set-tag --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo set-tag --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo set-tag -v
