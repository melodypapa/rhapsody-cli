=========================
rhapsody-cli demo reports
=========================

Parent command: :doc:`demo`

Run the report-and-export walkthrough against a throwaway project.

Background
----------


* Two report mechanisms are available. ``app.report("RTF", path)`` uses the basic generator with ``ASCII`` or ``RTF`` output; Rhapsody appends the extension and the report covers the scope of the active component.
* ``project.generate_report(scope, template, doc_type, path, show, silent)`` uses ReporterPLUS. ``scope`` is a package name or an empty string for the whole model, and ``doc_type`` is one of ``doc``, ``html``, ``ppt`` or ``txt``.
* Diagrams are exported with ``diagram.get_picture(path)`` or ``diagram.get_picture_as(path, "JPG", ...)``. The extra arguments allow multi-file export instead of shrinking a large diagram and can produce data for an HTML image map.
* The ``ExtractInfo`` sample creates a model, saves it, generates both a basic and a ReporterPLUS report, and exports an object model diagram. Point the template argument at the ReporterPLUS templates directory of your Rhapsody installation before running it.

Usage
-----

.. code-block:: text

   rhapsody-cli demo reports [OPTIONS]

Options
-------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Option
     - Description
   * - ``--keep``
     - Keep the throwaway project, report, and pictures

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

   rhapsody-cli demo reports

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo reports --keep

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo reports --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo reports --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo reports -v
