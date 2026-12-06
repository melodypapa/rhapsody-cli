============================
rhapsody-cli demo statechart
============================

Parent command: :doc:`demo`

Run the statechart walkthrough against a throwaway project.

Background
----------


* Top-level states are added to the root state returned by ``statechart.root_state``. Termination states and condition connectors are added there as well.
* Every statechart has a default transition, created with ``state.create_default_transition(rootState)``.
* Timeout transitions are created with ``transition.set_its_trigger("tm(10000)")``, where the number is a duration in milliseconds.
* Diagrams created through the API do not get a graphical representation automatically. The first time one is opened in Rhapsody you are asked whether graphics should be created; call ``statechart.create_graphics()`` to avoid that prompt.
* The sample models the behaviour of an American football coach during a game, using states, connectors, triggers and guards.

Usage
-----

.. code-block:: text

   rhapsody-cli demo statechart [OPTIONS]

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

   rhapsody-cli demo statechart

With a command option
~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo statechart --keep

JSON output
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo statechart --format json

CSV output
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo statechart --format csv

Verbose logging
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli demo statechart -v
