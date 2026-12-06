# Annotation waivers

Reviewed, evidence-backed deviations from the wrapper type-annotation conformance
rule (SKILL §3/§8). Each row suppresses exactly one `(member, code)` finding of
`verify_sync.py`'s annotation check for the interface's section. A waiver is a
deliberate, documented Python-facing contract — never a shortcut for a missing
fix. Add a row only with evidence the wrapper's own docstring or the live COM
binding supports.

`verify_sync.py` validates this ledger the same way it validates the wrapper:
the Evidence cell is required, `Code` must be one of `RETURN_TYPE_MISMATCH`,
`PARAMETER_TYPE_MISMATCH`, `PARAMETER_COUNT_MISMATCH`, or
`COM_PARAMETER_TYPE_MISMATCH` (`MISSING_ANNOTATION` is never waived), and a row
that suppresses no finding is stale and fails Step 8 — remove it once the
wrapper is fixed.

## IRPApplication

| Member | Code | Evidence |
| --- | --- | --- |
| create_new_project | RETURN_TYPE_MISMATCH | Documented Python improvement: the wrapper returns the created active project (`IRPProject \| None`) although JavaDoc `createNewProject` declares `void`; docstring documents the contract. |
| open_active_x_view | RETURN_TYPE_MISMATCH | JavaDoc returns `IRPAXViewCtrl` but no Python wrapper class exists for `IRPAXViewCtrl` yet; the raw dispatch is surfaced as `object`. Creating the wrapper is its own future sync run. |
| open_diagram_view | RETURN_TYPE_MISMATCH | JavaDoc returns `IRPAXViewCtrl` but no Python wrapper class exists for `IRPAXViewCtrl` yet; the raw dispatch is surfaced as `object`. Creating the wrapper is its own future sync run. |
| get_plug_in_window | RETURN_TYPE_MISMATCH | JavaDoc returns `IRPPlugInWindow` but no Python wrapper class exists for `IRPPlugInWindow` yet; the raw dispatch is surfaced as `object`. Creating the wrapper is its own future sync run. |

## IRPAssociationRole

| Member | Code | Evidence |
| --- | --- | --- |
| role_type | RETURN_TYPE_MISMATCH | JavaDoc `getRoleType()` declares `String`, but the live COM `roleType` property returns an element; the wrapper resolves and wraps it as `IRPClassifier` (COM is authoritative for what the call actually yields). |

## IRPHyperLink

| Member | Code | Evidence |
| --- | --- | --- |
| get_display_option | PARAMETER_COUNT_MISMATCH | JavaDoc `getDisplayOption(String, String)` is a two-parameter accessor, but pywin32 exposes `displayOption` property-shaped; the method/property shape gate mandates a zero-argument `@property`, which cannot carry the two JavaDoc parameters. |
| set_display_option | PARAMETER_COUNT_MISMATCH | JavaDoc `setDisplayOption(String, String, String)` accessor shape cannot be exposed under the property-shaped pywin32 `displayOption` member; the wrapper's setter carries the value parameter only. |

## IRPProject

| Member | Code | Evidence |
| --- | --- | --- |
| import_package_from_rose | RETURN_TYPE_MISMATCH | Documented Python improvement: the wrapper returns the imported package (`IRPPackage`) although JavaDoc `importPackageFromRose` declares `void`; docstring documents the contract. |
