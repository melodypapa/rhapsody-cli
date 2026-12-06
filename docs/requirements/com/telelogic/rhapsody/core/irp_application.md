## SWR_CORE_00011: IRPApplication Wrapper

**ID:** SWR_CORE_00011
**Title:** IRPApplication wraps IRPApplication, the Rhapsody application entry point
**Status:** Implemented
**Priority:** High
**Description:**
The `IRPApplication` JavaDoc interface represents the Rhapsody application. The
canonical Python wrapper `IRPApplication` (model layer, Java-derived package
path) exposes the COM-bound surface: project access (`projects`,
`open_project`, `create_new_project`, `active_project`), UI control
(`is_hidden_ui`, `set_hidden_ui`, `bring_window_to_top`), application
information (`version`, `build_no`, `omroot`), code generation
(`generate`, `generate_elements`, `generate_entire_project`, `regenerate`),
model import (`add_to_model`, `add_to_model_ex`), diagnostics
(`check_model`, `set_log`), collection creation (`create_new_collection`),
`quit`, and the support-manager accessors (`get_search_manager`,
`get_selection`, `get_code_gen_simplifiers_registry`, `get_diag_synth_api`,
`get_external_checker_registry`, `get_external_ide_registry`,
`get_external_roundtrip_invoker`, `get_ow_pane_mgr`).
`active_project()` preserves a `None` result from COM when no project is open;
`create_new_project()` may also return `None` if Rhapsody does not report an
active project after creation. CLI operations that require a project convert
that case to `CliExecutionError` at the action boundary. COM failures continue
to be translated by `call_com()`.
The connection lifecycle is pure Python orchestration with no COM member of
its own and lives on the `RhapsodyApplication` facade
(`src/rhapsody_cli/application.py`), which **subclasses** `IRPApplication`:
`connect` (attach-first with launch fallback), `_attach`/`_launch`, and
`disconnect` (a cleanup hook delegating to the inherited `quit`). COM calls
inside `_attach`/`_launch` (`GetActiveObject`/`Dispatch` on the Rhapsody2
Prog ID) are connection plumbing, not interface members.
Every catalog-backed COM call targets exactly one pywin32 member from
`docs/reports/pywin32_authority.json`: every member listed as `property` in the
report (`projects`, `isHiddenUI`, `BuildNo`, `OMROOT`, `ApplicationRoot`,
`interfaceName`, `isLoadOnDemand`, `Language`, `LogRoot`, `SerialNo`, `ToolSet`,
`UserDataRoot`, `UserOMROOT`) is exposed as a Python `@property` (with a setter
where Java declares both accessors) backed by `get_com_property` /
`set_com_property`; every other member is a **method** called via `call_com`
(shape confirmed by the regenerated `IRPApplication_api_report.md` MATCH rows).
The Python-facing names are recorded in `documented_aliases` under
`IRPApplication` so the validator accepts the dropped `get_`/`set_` prefix.
Fifteen Design Manager methods now raise `RhapsodyDeprecatedException` before
dispatch, with `java-api-deprecated` evidence in the sync ledger and
unit/integration exception assertions. Fourteen were promoted from live Java
API probes returning the exact `Rhapsody deprecated API` message; `set_dm_property`
was promoted by the 2026-12-04 user decision that all deprecated members fail
consistently instead of warning, even though its probe returned `Unspecified error`.
The wrapper now covers the full JavaDoc surface: all 156 previously unwrapped
members have Python bindings plus `get_plug_in_window` (the Java
`getPlugInWindow` / pywin32 `GetPlugInWindow` case-insensitive alias). The
regenerated report records zero deviations (0 actionable, 0 expected binding
differences, 0 wrapper backlog), 192 Python members against 195 Java members
(the three Java getter/setter pairs on COM properties fold into single Python
properties).
COM calls use exactly the member and argument shape captured in
`pywin32_authority.json`; pywin32 `com`-typed parameters are exposed as
`IRPModelElement` (or the specific wrapper when one exists) and `object`-typed
parameters as `object`, so declared types match the type library.
`close_all_projects` and `get_rhapsody_dir` were python-only conveniences that
could never succeed at runtime (their COM members do not exist and the live
integration tests pinned `AttributeError`); they were removed in the
2026-11-22 review fix — the integration teardown closes each project through
the exposed `IRPProject.close()` member instead.
**Implementation:** src/rhapsody_cli/models/com/telelogic/rhapsody/core/irp_application.py:IRPApplication; facade src/rhapsody_cli/application.py:RhapsodyApplication (subclass)
**Last Changed:** 2026-12-04
