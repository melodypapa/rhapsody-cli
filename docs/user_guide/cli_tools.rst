CLI Tools
=========

Overview
--------

rhapsody-cli exposes the Rhapsody COM API as a scriptable command line. The
command surface is registry-driven: every top-level entry is declared in
``rhapsody_cli.cli.cli.build_registry()``, so ``rhapsody-cli help`` and the
parser can never drift apart.

The CLI is designed for both humans and agents:

* every command accepts the global ``--format {table,json,csv}`` flag;
* success payloads are written to **stdout** as bare data (no wrapper);
* failures are written to **stderr**, as a JSON envelope under ``--format json``;
* destructive commands support ``--dry-run`` and ``--yes`` and never block an
  agent on an interactive prompt.

Command Model
-------------

There are two command shapes:

* **Root commands** — one action, no subcommand, e.g. ``status``, ``doctor``,
  ``export``, ``import``, ``schema``.
* **Command groups** — a group with subcommands, e.g. ``class create``,
  ``codegen generate``, ``project open``.

The full top level is:

``connect``, ``disconnect``, ``status``, ``version``, ``config``, ``help``,
``schema``, ``doctor``, ``export``, ``import``, ``class``, ``attribute``,
``operation``, ``package``, ``port``, ``codegen``, ``model``, ``project``,
``report``, ``requirement``, ``history``, ``diagram``.

Global Options
--------------

======================  =====================================================
Option                  Meaning
======================  =====================================================
``--format FORMAT``     ``table`` (default), ``json`` or ``csv``.
``-v, --verbose``       Enable debug logging.
``-h, --help``          Show help for the current command.
======================  =====================================================

.. important::

   ``--format`` and ``--verbose`` are **global** and may appear after the
   command or subcommand, following the preferred
   ``command [subcommand] [options]`` grammar::

      rhapsody-cli class list --path Sensors --format json
      rhapsody-cli status -v
      rhapsody-cli model search Widget --format json -v

   The legacy leading form (``rhapsody-cli --format json class list ...``)
   is still accepted for backwards compatibility. Every command reads the
   value from the parsed namespace, so placement is uniform.

Output Contract
---------------

Success
~~~~~~~

Result data goes to stdout only, using the selected format. Nothing else is
interleaved, so stdout can be piped or redirected safely::

   rhapsody-cli --format json package view --path Sensors > sensors.json

.. note::

   ``export --file -`` is the one case where stdout carries a YAML (or JSON)
   document instead of a JSON/table payload; the summary is deliberately
   omitted so the stream stays a valid document.

Failures
~~~~~~~~

With ``--format json``, a failure emits exactly one JSON object on **stderr**::

   {"ok": false, "error": {"category": "validation", "message": "...", "hint": "..."}}

``category`` is one of ``execution``, ``validation``, ``diagnostics`` or
``internal``. The hint is a suggested next step (usually the exact command to
re-run with ``--yes`` or the missing flag). In table mode the same message is
logged to stderr without the envelope.

Exit Codes
~~~~~~~~~~

========  ==============================================================
Code      Meaning
========  ==============================================================
``0``     Success.
``1``     Execution failure (COM error, unresolved reference under
          ``--strict``, model-check errors, nothing to undo/redo).
``2``     Usage or validation error (bad arguments, missing ``--yes``,
          overwrite without ``--force``, unknown ``schema`` member).
``3``     ``doctor`` critical failure (Rhapsody not reachable).
``130``   Interrupted (Ctrl+C).
========  ==============================================================

Session Commands
----------------

``connect``
~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli connect [--timeout MINUTES] [--attach-only] [--as {attach,launch}] [--no-gui]

Connect to a running Rhapsody instance or launch a new one.

* ``--timeout MINUTES`` — session timeout (default: ``0`` = no timeout).
* ``--attach-only`` — never launch; equivalent to ``--as attach``.
* ``--as {attach,launch}`` — explicit connection intent.
* ``--no-gui`` — keep the GUI hidden when launching.

``disconnect``
~~~~~~~~~~~~~~

Disconnects the CLI session. It does not quit a Rhapsody instance the CLI did
not launch.

``status``
~~~~~~~~~~

Shows the CLI session and, when connected, the live Rhapsody details.

``--format json`` returns::

   {
     "connected": true,
     "session": {"instance_type": "...", "connected_at": "...", "last_activity": "...", "timeout_minutes": 30},
     "rhapsody": {"running": true, "version": "...", "active_project": "...", "hidden_ui": false}
   }

Table mode keeps the legacy human-readable output
(``Connected to Rhapsody (instance type: ...)``, timestamps, timeout,
``Rhapsody version: ...``).

``status`` never fails when Rhapsody is stopped; it reports
``running: false`` instead.

``version``
~~~~~~~~~~~

Prints the installed rhapsody-cli version.

Diagnostics and Introspection
-----------------------------

``doctor``
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli --format json doctor

Runs offline and live checks and prints ``{"checks": {...}}``. Each check is
``{"ok": bool, "detail": str}``; keys are ``python``, ``session_file``,
``session_valid``, ``rhapsody_running``, ``version``, ``active_project`` and
``license_hint``.

Exit code is ``0`` when the critical checks pass and ``3`` otherwise. ``doctor``
does **not** throw when Rhapsody is stopped — it reports the failure and lets
the exit code carry it.

``help``
~~~~~~~~

Prints the command catalog derived from the live registry. Use the global flag
for machine-readable output::

   rhapsody-cli --format json help

Each entry contains ``name``, ``help`` and ``arguments``.

``schema``
~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli schema IRPApplication.checkModel

Looks up one COM member **offline** in the packaged pywin32 authority catalog
(``pywin32_authority.json``) and reports::

   {"interface": "IRPApplication", "member": "checkModel", "kind": "method", "source": "pywin32_authority.json"}

``kind`` is ``method``, ``property`` or ``unavailable`` (documented in the Java
API but not exposed by the registered pywin32 interface). Unknown interfaces,
unknown members and malformed targets exit ``2``.

``config init``
~~~~~~~~~~~~~~~

Writes connection defaults to ``config.json``::

   rhapsody-cli config init [--attach-only] [--timeout MINUTES] [--hidden-ui] [--default-format FORMAT] [--force]

Resolution order is CLI flag > ``~/.rhapsody-cli/config.json`` >
``RHAPSODY_CLI_TIMEOUT`` > built-in default. ``--force`` overwrites an existing
file.

Project Commands
----------------

``project new``
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli project new <PROJECT_LOCATION> <PROJECT_NAME>

Creates an empty project and makes it active.

``project open``
~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli project open <PROJECT_PATH>

Opens an existing project file.

``project list``
~~~~~~~~~~~~~~~~

Lists the open projects.

``project close``
~~~~~~~~~~~~~~~~~

Closes the active project. Supports ``--dry-run`` and ``--yes``; without
``--yes`` a non-interactive run exits ``2`` instead of hanging on a prompt.

``export`` / ``import``
~~~~~~~~~~~~~~~~~~~~~~~~

Export a package subtree — or the whole project root when ``--path`` is
omitted — as YAML or JSON, and import such a document back::

   rhapsody-cli export --file model.yaml [--path Package] [--force]
   rhapsody-cli export --file model.json [--path Package] [--force]
   rhapsody-cli import --file model.json [--path Package] [--dry-run] [--no-save] [--strict] [--yes]

.. deprecated:: ``project export`` / ``project import``

   These subcommands were removed. ``rhapsody-cli export --file model.yaml``
   and ``rhapsody-cli import --file model.yaml`` cover the same scope: without
   ``--path`` both target the project root.

The interchange format is chosen by the ``--file`` extension: ``.json`` uses
JSON, everything else uses YAML. Both formats carry the same schema.
``--file-format {yaml,json}`` overrides the inference and is needed for
``--file -``, where there is no extension.

* ``--file -`` writes a document to stdout on export and reads one from stdin
  on import (YAML by default; add ``--file-format json`` for JSON).
* ``--force`` is required to overwrite an existing export file.
* Import saves the project by default; ``--no-save`` opts out and reports
  ``saved: false``.
* The document is validated before anything is created. ``--dry-run`` runs
  that validation and reports the element types without touching the model.
* A ``type`` Rhapsody refuses is reported in ``warnings`` and ``skipped``; the
  remaining elements are still imported.
* ``--strict`` fails (exit ``1``) when any reference in the YAML cannot be
  resolved. Without it, unresolved references are reported in the payload.

Package Commands
----------------

All package commands except ``create`` require ``--path``. ``package create``
defaults to the project root when ``--path`` is omitted.

``package create``
~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package create '{"name": "Sensors"}'
   rhapsody-cli package create --path pkg '{"name": "Sensors"}'
   rhapsody-cli package create --path pkg --input packages.json

``ATTRIBUTES``/``--input`` accepts inline JSON (one object or an array) or a
JSON file path. Recognized keys: ``name`` (required), ``description``,
``description_html``, ``description_rtf``, ``display_name``,
``display_name_rtf``, ``properties``, ``stereotypes``, ``tags``.

``package view | list | update | delete``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli package view --path pkg
   rhapsody-cli package list --path pkg
   rhapsody-cli package update --path pkg '{"description": "Updated"}'
   rhapsody-cli package delete --path pkg [--dry-run] [--yes]

Model Element Groups
--------------------

``class``, ``attribute``, ``operation`` and ``port`` share the same CRUD shape:

.. code-block:: bash

   rhapsody-cli class create --path pkg '{"name": "Widget"}'
   rhapsody-cli class view --path pkg/Widget
   rhapsody-cli class list --path pkg
   rhapsody-cli class update --path pkg/Widget '{"description": "Updated"}'
   rhapsody-cli class delete --path pkg/Widget [--dry-run] [--yes]

   rhapsody-cli attribute create --path pkg/Widget '{"name": "count", "type": "int"}'
   rhapsody-cli operation create --path pkg/Widget '{"name": "reset"}'
   rhapsody-cli port create --path pkg/Widget '{"name": "pOut"}'

``view`` and ``update`` accept an element path (``--path``) or a GUID
(``--guid``). For ``attribute``, ``operation`` and ``port``, the parent
classifier is given with ``--path`` and the member with ``--name``.

``class link`` adds or removes a generalization::

   rhapsody-cli class link --path pkg/Child --add Base
   rhapsody-cli class link --path pkg/Child --remove Base

Paths use ``/`` (or ``\``) separators. An optional leading ``Root`` segment is
ignored. The project name is not a path segment.

Model Commands
--------------

``model search``
~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli model search Widget [--scope pkg] [--type Class] [--ignore-case]

Searches the whole model (or the ``--scope`` subtree) and returns
``{name, meta_class, guid}`` rows. It never opens the Rhapsody search dialog.

``model check``
~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli model check

Runs the Rhapsody model check, clears the output window first, and parses the
result into ``{errors, warnings, raw}``. Errors are reported on stdout/stderr
and the command exits ``1`` when any error line is found.

Code Generation
---------------

.. code-block:: bash

   rhapsody-cli codegen generate [--scope pkg/Widget] [--dry-run]
   rhapsody-cli codegen build [--dry-run]
   rhapsody-cli codegen clean [--dry-run]

``generate`` regenerates the whole project by default, or one element via
``--scope``. ``build`` and ``clean`` are project-wide. ``--dry-run`` prints the
planned COM call and exits without touching Rhapsody, which is the safe default
for agents.

Report, Requirement, History and Diagram
----------------------------------------

``report generate``
~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli report generate --template report.tpl --file out.html \
       [--doc-type html] [--scope pkg] [--show] [--dry-run] [--yes]

``show_document`` is off and ``silent_mode`` on by default, so automation is
never blocked by the Rhapsody report viewer.

``requirement get-by-id``
~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli requirement get-by-id REQ-001 [--first]

Returns every requirement with that ID, or only the first match with
``--first``. Rows contain ``name``, ``meta_class`` and ``guid``.

``history undo`` / ``history redo``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Undo or redo the last model change. Both check ``can_undo()``/``can_redo()``
first and exit ``1`` with a clear message when there is nothing to do.

``diagram export``
~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   rhapsody-cli diagram export --path pkg/MyDiagram --file out.emf [--split] [--dry-run] [--yes]

Exports a diagram as EMF (the only image format the COM API writes). ``--file``
is the base file name; ``--path`` is required at run time (it is validated by
the action so ``--dry-run`` still works). ``--split`` uses
``getPictureAsDividedMetafiles`` for large diagrams; otherwise
``getPicturesWithImageMap`` is used and the command reports the produced
``files`` and ``image_map_entries``.

Destructive Command Safety
--------------------------

Commands that delete, overwrite, close or generate support an agent-safe gate:

* ``--dry-run`` prints what would happen and exits ``0`` without changing the
  model;
* ``--yes`` confirms non-interactively;
* on a TTY without either flag the CLI asks ``Proceed? [y/N]``;
* in a non-interactive session (piped or agent) without ``--yes`` the command
  refuses with exit ``2`` and a hint — it never blocks forever.

Export/import overwrite guards follow the same rule: an existing ``--file`` is
rejected with exit ``2`` until ``--force`` is passed.

Export and Import Scope
-----------------------

``rhapsody-cli export`` and ``rhapsody-cli import`` share one schema
(version 3), written as YAML or JSON. ``--path`` selects a package subtree;
without it both commands target the project root::

   rhapsody-cli export --path Sensors --file model.yaml
   rhapsody-cli export --file model.yaml
   rhapsody-cli import --file model.yaml --yes

Both read YAML or JSON according to the ``--file`` extension and accept
``--file -`` to write a document to stdout or read one from stdin for
pipe-friendly agent use::

   rhapsody-cli export --path Sensors --file - | ssh build-host 'rhapsody-cli import --file - --yes'

The document top level is ``{version, project, rhapsody-model}`` in both YAML
and JSON. Every element below the target container is exported: 19 curated
element types carry type-specific fields, and every other metaclass is
exchanged as ``name``, ``type`` and nested ``children`` with its stereotypes,
tags and description. ``type`` is always the metaclass Rhapsody reports. The
importer accepts v1, v2 and v3; an older CLI refuses a v3 file instead of
silently dropping the element types it does not know.

Scripting Examples
------------------

Check the exit code and read the JSON envelope on failure:

.. code-block:: bash

   if ! rhapsody-cli --format json model check > check.json 2> error.json; then
       cat error.json
       exit 1
   fi

Dry-run a destructive command before executing it:

.. code-block:: bash

   rhapsody-cli package delete --path Sensors --dry-run
   rhapsody-cli package delete --path Sensors --yes

System Test Coverage
--------------------

Every command above has a subprocess system test under ``tests/system/cli/``
(``test_doctor_cli.py``, ``test_status_cli.py``, ``test_schema_cli.py``,
``test_model_cli.py``, ``test_codegen_cli.py``, ``test_transfer_cli.py``,
``test_registry_cli.py``). They invoke the real CLI binary and assert on exit
codes and JSON payloads.

They require Windows plus a licensed Rhapsody instance and are skipped
elsewhere. Run them with the hidden UI::

   pytest tests/system/cli -v --rhapsody-hidden-ui

On macOS/Linux only the offline contract can be checked::

   pytest tests/system --collect-only -q

Troubleshooting
---------------

Command Not Found
~~~~~~~~~~~~~~~~~

**Problem**: ``rhapsody-cli: command not found``

**Solution**: Install the package (with the CLI extras):

.. code-block:: bash

   pip install -e ".[cli]"

Unrecognized Arguments
~~~~~~~~~~~~~~~~~~~~~~

**Problem**: ``error: unrecognized arguments: ...``

**Solution**: Put options after the command or subcommand
(``command [subcommand] [options]``). The global flags ``--format`` and
``-v`` are accepted in either position::

   rhapsody-cli class list --path Sensors --format json
   rhapsody-cli status -v

Project Not Found
~~~~~~~~~~~~~~~~~

**Problem**: ``Error: Project file not found``

**Solution**: Use the full path to the project file::

   rhapsody-cli project open "C:\full\path\to\project.rpy"

Refused Without ``--yes``
~~~~~~~~~~~~~~~~~~~~~~~~~

**Problem**: a destructive command exits ``2`` in a script.

**Solution**: This is intentional for non-interactive runs. Re-run with
``--yes``, or preview with ``--dry-run`` first.

See Also
--------

* :doc:`quickstart` - Quick start guide
* :doc:`connecting_to_rhapsody` - Connection information
