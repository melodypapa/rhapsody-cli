# Exchange Review Follow-ups: Structure and Readability Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Land the readability/structure findings from the 2026-12-07 export/import command review: close one silent-drop footgun and one latent shared-state trap, remove dead code, replace the importer's two dispatch if-chains with tables (matching the exporter's tested `_EXPORTERS` dict), finish the typed-handler migration the 2026-12-07 typed-exchange-handlers plan explicitly deferred (Argument, Generalization), deduplicate the twin port-interface blocks, apply the no-`getattr` rule to the two transfer actions, and align the exchange package with the project-wide `from __future__ import annotations` convention.

**Architecture:** The exchange document contract (schema v3) and both command CLIs are unchanged — every task is behavior-preserving except where explicitly listed in "Behavior changes shipped by this plan". The importer gains two module-level dispatch dicts (`_CREATORS`, `_WIRERS`) shaped like the exporter's existing `_EXPORTERS`, keeping the established "cast once at dispatch, typed handler body" invariant. Dead code removal targets symbols with zero production callers (verified 2026-12-07: `RhapsodyModelHelper.apply_stereotypes`/`apply_tags` are fully overridden by `RhapsodyImporter`; `exchange/document.py` is imported only by its own test module).

**Tech Stack:** Python 3.8+ (mypy target 3.9), pytest with `MagicMock`-based fakes, pywin32-generated wrappers under `src/rhapsody_cli/models/com/telelogic/rhapsody/core/`.

## Global Constraints

- Schema v3 document format is frozen: no key renames, no key removals, `SCHEMA_VERSION` stays 3. Both `actions/transfer/` CLIs keep identical arguments and output contracts; every change there is verified against the existing `tests/unit/actions/test_transfer.py` / `test_transfer_export.py` suites passing unchanged.
- No `getattr()`/`setattr()`/`hasattr()` in `src/**` (AGENTS.md). This constraint is *why* two planned consolidations stop where they stop: looping over attribute names or add-method names would need `getattr`, so the event base/super blocks stay duplicated and `_defer_interface_add` keeps its internal `provided` branch.
- No `Any` in type annotations. Use `cast()`, `Optional`, `Union`, `TypedDict`.
- Guard policy (SWR_XCH_009): one rejected field/element must warn-and-skip, never abort the import. Typed migration of Argument/Generalization writes adds the same per-field `try`/`except (AttributeError, RhapsodyRuntimeException)` → `self._warn(...)` guards the in-scope handlers already have.
- **Guarded-read rule:** a *property* read inside a curated exporter is bound in a lambda — `self._safe_read(lambda: op.returns)` — so it executes inside the guard; a *method* read is passed bare (`self._safe_read(view.get_scope)`).
- Wrapper members used by typed handlers are **pywin32-catalog-authoritative** (`docs/reports/pywin32_authority.json`). Any member the catalog does not expose (candidate risk: `IRPGeneralization.derived_class`) keeps a documented, guarded fallback instead of a typed write.
- The working tree is shared with parallel sync automation: **commit early with explicit `git add` paths** (never `git add -A`), per the 2026-12-06 sweep incident.
- Run the gate with `pytest tests/unit/` per task; run `scripts/ci-local.sh` (full ruff/black/mypy/unit/collect gate) once before the final commit.

## File Structure

- Modify: `src/rhapsody_cli/exchange/importer.py` — required `diagrams` parameter, per-instance `_deferred_interfaces`, dispatch tables, typed Argument/Generalization appliers, port-interface loop, single-apply for arguments, future annotations.
- Modify: `src/rhapsody_cli/exchange/exporter.py` — typed Argument/Generalization/common-description reads; delete `_safe_get`/`_safe_prop`; future annotations.
- Modify: `src/rhapsody_cli/exchange/core.py` — delete dead base `apply_stereotypes`/`apply_tags`; future annotations; unquote forward refs.
- Modify: `src/rhapsody_cli/exchange/schema.py` — add `COMMON_FIELDS_ONLY_TYPES`; future annotations.
- Modify: `src/rhapsody_cli/exchange/validation.py`, `src/rhapsody_cli/exchange/yaml_utils.py` — future annotations; `normalize_format` helper.
- Delete: `src/rhapsody_cli/exchange/document.py` (production-dead).
- Modify: `src/rhapsody_cli/exchange/__init__.py` — stale version docstring fix.
- Modify: `src/rhapsody_cli/actions/transfer/export.py`, `src/rhapsody_cli/actions/transfer/importer.py` — direct attribute access (drop `getattr(args, ...)`), collapse format ternaries.
- Test: `tests/unit/exchange/test_importer.py`, `tests/unit/exchange/test_core.py`, `tests/unit/exchange/test_yaml_utils.py`, `tests/unit/actions/test_transfer.py`, `tests/unit/actions/test_transfer_export.py`.
- Delete: `tests/unit/exchange/test_document.py` (tests only the deleted module).

---

### Task 1: Close the two traps — required `diagrams` parameter and per-instance `_deferred_interfaces`

**Files:**
- Modify: `src/rhapsody_cli/exchange/importer.py` (`_create_tree` signature, `RhapsodyImporter.__init__`)
- Test: `tests/unit/exchange/test_importer.py`

**Why:** `_create_tree(parent, spec)` with the default `diagrams=None` queues diagram specs into a throwaway local list that `_flush_diagrams` never sees — diagrams are lost with no warning. Both production call sites pass the list; the default only creates the failure mode. `_deferred_interfaces: List[...] = []` is a mutable class attribute shared by instances until `import_template` rebinds it.

**Interfaces:**
- Produces: `_create_tree(self, parent, spec, triples, diagrams)` — `diagrams` is a required positional parameter (no default).
- Produces: `RhapsodyImporter.__init__(self, app=None)` — calls `super().__init__(app)` then `self._deferred_interfaces: List[_DeferredInterface] = []`.

- [ ] **Step 1: Write the failing tests**

Add to `tests/unit/exchange/test_importer.py`:

```python
class TestCreateTreeRequiresDiagramsList:
    """The diagrams list is mandatory: omitting it must not silently drop diagrams."""

    def test_diagrams_parameter_has_no_default(self) -> None:
        signature = inspect.signature(RhapsodyImporter._create_tree)
        assert "diagrams" in signature.parameters
        assert signature.parameters["diagrams"].default is inspect.Parameter.empty


class TestDeferredInterfacesPerInstance:
    """Each importer owns its deferred-interface list; no class-level sharing."""

    def test_instances_do_not_share_deferred_interfaces(self) -> None:
        first = _make_importer()
        second = _make_importer()
        first._deferred_interfaces.append(("a",))
        assert second._deferred_interfaces == []
```

Add `import inspect` to the test module's imports.

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/unit/exchange/test_importer.py::TestCreateTreeRequiresDiagramsList tests/unit/exchange/test_importer.py::TestDeferredInterfacesPerInstance -v`
Expected: FAIL — the parameter currently defaults to `None`, and the class attribute is shared (`second._deferred_interfaces` contains `"a"`).

- [ ] **Step 3: Implement**

In `src/rhapsody_cli/exchange/importer.py`:

1. Change the signature to `def _create_tree(self, parent: IRPModelElement, spec: Dict[str, object], triples: List[_Triple], diagrams: List[_DiagramTask]) -> None:` and delete the `if diagrams is None: diagrams = []` body lines. All three existing call sites already pass both lists.
2. Add the constructor to `RhapsodyImporter`:

```python
    def __init__(self, app: Optional[RhapsodyApplication] = None) -> None:
        super().__init__(app)
        self._deferred_interfaces: List[_DeferredInterface] = []
```

Import `RhapsodyApplication` (already a quoted forward ref in `core.py`; import it directly here). Remove the `_deferred_interfaces: List[_DeferredInterface] = []` class attribute (keep `exchange_stats` and `_document_project_name` class attributes — they are immutable defaults).

- [ ] **Step 4: Run the exchange unit suite**

Run: `pytest tests/unit/exchange/ -q`
Expected: all pass, including the two new tests.

- [ ] **Step 5: Commit**

```bash
git add src/rhapsody_cli/exchange/importer.py tests/unit/exchange/test_importer.py
git commit -m "fix(exchange): require the diagrams list and own _deferred_interfaces per instance"
```

---

### Task 2: Remove dead code — base `apply_stereotypes`/`apply_tags` and `exchange/document.py`

**Files:**
- Modify: `src/rhapsody_cli/exchange/core.py` (delete two methods)
- Modify: `tests/unit/exchange/test_core.py` (delete the tests of the deleted methods)
- Delete: `src/rhapsody_cli/exchange/document.py`, `tests/unit/exchange/test_document.py`

**Why (verified 2026-12-07):** `RhapsodyModelHelper.apply_stereotypes` and `apply_tags` have zero callers — `RhapsodyImporter` overrides both, and the only `self.apply_*` call sites in `src/` resolve to those overrides. The base `apply_tags` documents the `set_property_value` strategy that the override deliberately replaced (it answers `OLE_E_ENUM_NOMORE`), so keeping it invites future misuse. `exchange/document.py` is imported by nothing in `src/` — both transfer actions call `RhapsodyYaml` directly; only `tests/unit/exchange/test_document.py` consumes it.

- [ ] **Step 1: Confirm the callers are still absent**

Run: `grep -rn "\.apply_tags\|\.apply_stereotypes" src/ | grep -v exchange/importer.py` and `grep -rn "exchange.document" src/ tests/ | grep -v test_document.py`
Expected: no hits in `src/` outside the importer's own override definitions; no non-test consumers of `document.py`.

- [ ] **Step 2: Delete**

1. Delete `RhapsodyModelHelper.apply_stereotypes` and `RhapsodyModelHelper.apply_tags` from `src/rhapsody_cli/exchange/core.py` (the "Property application" section — the section header goes too if nothing remains under it).
2. Delete the test classes annotated `UTS_XCH_00020`, `UTS_XCH_00021`, `UTS_XCH_00022` from `tests/unit/exchange/test_core.py` (they test exactly the deleted methods). The `test_importer.py:240` usage stays — it tests the importer override.
3. Delete `src/rhapsody_cli/exchange/document.py` and `tests/unit/exchange/test_document.py`.

- [ ] **Step 3: Verify nothing broke**

Run: `pytest tests/unit/ -q && pytest tests/unit tests/integration tests/system --collect-only -q | tail -3`
Expected: unit suite passes; collection succeeds (no dangling imports of the deleted modules).

- [ ] **Step 4: Commit**

```bash
git add src/rhapsody_cli/exchange/core.py tests/unit/exchange/test_core.py
git commit -m "refactor(exchange): drop dead base apply_stereotypes/apply_tags overridden by the importer"
git add src/rhapsody_cli/exchange/document.py tests/unit/exchange/test_document.py
git commit -m "refactor(exchange): remove production-dead document.py shim (actions use RhapsodyYaml directly)"
```

---

### Task 3: Importer dispatch tables `_CREATORS` / `_WIRERS` with parity tests

**Files:**
- Modify: `src/rhapsody_cli/exchange/importer.py` (`_create_element`, `_wire_element`, new module-level dicts)
- Modify: `src/rhapsody_cli/exchange/schema.py` (`COMMON_FIELDS_ONLY_TYPES`)
- Test: `tests/unit/exchange/test_importer.py`, `tests/unit/exchange/test_schema.py`

**Why:** The exporter dispatches through the module-level `_EXPORTERS` dict with a parity test (`set(_EXPORTERS) == CURATED_TYPES` in `test_exporter.py:952`); the importer still uses a 20-branch if-chain in `_create_element` and a 17-branch chain in `_wire_element`. Tables collapse both chains and let parity tests make the "no extras" set explicit instead of implicit by absence.

**Interfaces:**
- Produces (module level, `importer.py`):

```python
# Phase-1 creators by normalized exchange type: (importer, parent, spec, element_type) -> element.
# element_type is the document ``type`` verbatim (Object/Relation pass it through to
# find_or_create_*). Types absent from the table take _create_generic (Tag, HyperLink,
# TableView, diagrams, and every generic metaclass).
_CREATORS: Dict[str, Callable[["RhapsodyImporter", IRPModelElement, Dict[str, object], str], IRPModelElement]] = {...}

# Phase-2 appliers by normalized exchange type: (importer, element, spec, parent) -> None.
# The concrete-wrapper cast happens here at dispatch (registry/dispatch invariant),
# keeping handler bodies typed. Types absent from the table get common fields only.
_WIRERS: Dict[str, Callable[["RhapsodyImporter", IRPModelElement, Dict[str, object], IRPModelElement], None]] = {...}
```

- Produces (module level, `schema.py`):

```python
# Curated types whose import applies common fields (stereotypes/tags/description)
# and nothing else — declared so the dispatch-parity test documents the split.
COMMON_FIELDS_ONLY_TYPES: FrozenSet[str] = frozenset(
    {"Package", "Class", "EnumerationLiteral", "Actor", "UseCase", "Constraint"}
)
```

- `_create_element` collapses to: normalize the type, look up `_CREATORS`, call it, else `self._create_generic(parent, element_type, name)`.
- `_wire_element` collapses to: common fields (unchanged), then `_WIRERS` lookup, then the `is_diagram_type(element_type)` fallback calling `_apply_diagram_extras` (kept because *generic* `*Diagram` metaclasses are wired that way and are not curated dict keys).

- [ ] **Step 1: Write the failing parity tests**

Add to `tests/unit/exchange/test_importer.py`:

```python
from rhapsody_cli.exchange.importer import _CREATORS, _WIRERS  # noqa: F401 - used below
from rhapsody_cli.exchange.schema import COMMON_FIELDS_ONLY_TYPES, CURATED_DIAGRAM_TYPES, CURATED_TYPES


class TestDispatchTables:
    """The importer dispatch tables mirror the curated-type split declared in schema.py."""

    def test_creators_are_a_curated_subset(self) -> None:
        assert set(_CREATORS) <= CURATED_TYPES
        # Types with a special creation call only; everything else is addNewAggr-generic
        # (UTS_XCH_00097 already pins the generic set).
        assert "Tag" not in _CREATORS and "HyperLink" not in _CREATORS and "TableView" not in _CREATORS

    def test_wirers_plus_common_fields_cover_every_non_diagram_curated_type(self) -> None:
        assert set(_WIRERS) | COMMON_FIELDS_ONLY_TYPES == CURATED_TYPES - CURATED_DIAGRAM_TYPES

    def test_wirers_do_not_overlap_common_fields_only(self) -> None:
        assert not (set(_WIRERS) & COMMON_FIELDS_ONLY_TYPES)
```

Add to `tests/unit/exchange/test_schema.py`: assert `COMMON_FIELDS_ONLY_TYPES <= CURATED_TYPES` and `len(COMMON_FIELDS_ONLY_TYPES) == 6`.

- [ ] **Step 2: Run to verify they fail**

Run: `pytest tests/unit/exchange/test_importer.py::TestDispatchTables tests/unit/exchange/test_schema.py -v`
Expected: FAIL — `_CREATORS`/`_WIRERS`/`COMMON_FIELDS_ONLY_TYPES` do not exist yet.

- [ ] **Step 3: Implement the tables**

`_CREATORS` — one lambda per current branch; the three parameterized creators pass `element_type` through:

```python
_CREATORS: Dict[str, Callable[["RhapsodyImporter", IRPModelElement, Dict[str, object], str], IRPModelElement]] = {
    "Package": lambda imp, parent, spec, element_type: imp.find_or_create_package(parent, cast(str, spec[NAME_KEY])),
    "Class": lambda imp, parent, spec, element_type: imp.find_or_create_class(parent, cast(str, spec[NAME_KEY])),
    "Operation": lambda imp, parent, spec, element_type: imp.find_or_create_operation(parent, cast(str, spec[NAME_KEY])),
    "Attribute": lambda imp, parent, spec, element_type: imp.find_or_create_attribute(parent, cast(str, spec[NAME_KEY])),
    "Argument": lambda imp, parent, spec, element_type: imp.find_or_create_argument(parent, cast(str, spec[NAME_KEY])),
    "Type": lambda imp, parent, spec, element_type: imp.find_or_create_type(parent, cast(str, spec[NAME_KEY]), cast(Optional[str], spec.get("kind"))),
    "Object": lambda imp, parent, spec, element_type: imp.find_or_create_object(parent, cast(str, spec[NAME_KEY]), element_type),
    "EnumerationLiteral": lambda imp, parent, spec, element_type: imp.find_or_create_enumeration_literal(parent, cast(str, spec[NAME_KEY])),
    "Dependency": lambda imp, parent, spec, element_type: imp.find_or_create_dependency(parent, cast(str, spec[NAME_KEY])),
    "Generalization": lambda imp, parent, spec, element_type: imp.find_or_create_generalization(parent, cast(str, spec[NAME_KEY])),
    "Relation": lambda imp, parent, spec, element_type: imp.find_or_create_relation(parent, cast(str, spec[NAME_KEY]), element_type),
    "Port": lambda imp, parent, spec, element_type: imp.find_or_create_port(parent, cast(str, spec[NAME_KEY])),
    "Event": lambda imp, parent, spec, element_type: imp.find_or_create_event(parent, cast(str, spec[NAME_KEY])),
    "EventReception": lambda imp, parent, spec, element_type: imp.find_or_create_event_reception(parent, cast(str, spec[NAME_KEY])),
    "Actor": lambda imp, parent, spec, element_type: imp.find_or_create_actor(parent, cast(str, spec[NAME_KEY])),
    "UseCase": lambda imp, parent, spec, element_type: imp.find_or_create_use_case(parent, cast(str, spec[NAME_KEY])),
    "Statechart": lambda imp, parent, spec, element_type: imp.find_or_create_statechart(parent, cast(str, spec[NAME_KEY])),
    "Requirement": lambda imp, parent, spec, element_type: imp.find_or_create_requirement(parent, cast(str, spec[NAME_KEY])),
    "Constraint": lambda imp, parent, spec, element_type: imp.find_or_create_constraint(parent, cast(str, spec[NAME_KEY])),
}
```

`_WIRERS` — casts move to the dispatch boundary (registry/dispatch invariant), so handler signatures do not change:

```python
_WIRERS: Dict[str, Callable[["RhapsodyImporter", IRPModelElement, Dict[str, object], IRPModelElement], None]] = {
    "Operation": lambda imp, element, spec, parent: imp._apply_operation_extras(cast(IRPOperation, element), spec),
    "Attribute": lambda imp, element, spec, parent: imp._apply_attribute_extras(cast(IRPAttribute, element), spec),
    "Argument": lambda imp, element, spec, parent: imp._apply_argument_extras(element, spec, parent),
    "Type": lambda imp, element, spec, parent: imp._apply_type_extras(cast(IRPType, element), spec),
    "Object": lambda imp, element, spec, parent: imp._apply_object_extras(cast(IRPInstance, element), spec),
    "Dependency": lambda imp, element, spec, parent: imp._apply_dependency_extras(cast(IRPDependency, element), spec, parent),
    "Generalization": lambda imp, element, spec, parent: imp._apply_generalization_extras(element, spec, parent),
    "Relation": lambda imp, element, spec, parent: imp._apply_relation_extras(cast(IRPRelation, element), spec, parent),
    "Port": lambda imp, element, spec, parent: imp._apply_port_extras(cast(IRPPort, element), spec),
    "Event": lambda imp, element, spec, parent: imp._apply_event_extras(cast(IRPEvent, element), spec),
    "EventReception": lambda imp, element, spec, parent: imp._apply_event_reception_extras(cast(IRPEventReception, element), spec),
    "Statechart": lambda imp, element, spec, parent: imp._apply_statechart_extras(cast(IRPStatechart, element), spec),
    "Requirement": lambda imp, element, spec, parent: imp._apply_requirement_extras(cast(IRPRequirement, element), spec),
    "Tag": lambda imp, element, spec, parent: imp._apply_tag_extras(cast(IRPTag, element), spec),
    "HyperLink": lambda imp, element, spec, parent: imp._apply_hyperlink_extras(cast(IRPHyperLink, element), spec),
    "TableView": lambda imp, element, spec, parent: imp._apply_table_view_extras(cast(IRPTableView, element), spec),
}
```

(The `Argument` and `Generalization` entries above pass `element` through untyped, matching their current `IRPModelElement` parameters — **Task 4 must update both lambdas** to cast at the dispatch boundary (`cast(IRPArgument, element)` / `cast(IRPGeneralization, element)`) once those handlers' parameters become concrete, or mypy will reject the untyped pass-through.)

New dispatch bodies:

```python
    def _create_element(self, parent: IRPModelElement, spec: Dict[str, object]) -> IRPModelElement:
        """Phase 1: dispatch a single spec to its curated creator or the generic one (no wiring)."""
        element_type = cast(str, spec[TYPE_KEY])
        creator = _CREATORS.get(normalize_exchange_type(element_type))
        if creator is not None:
            return creator(self, parent, spec, element_type)
        return self._create_generic(parent, element_type, cast(str, spec[NAME_KEY]))
```

```python
    def _wire_element(self, parent: IRPModelElement, spec: Dict[str, object], element: Optional[IRPModelElement]) -> None:
        """Phase 2: apply common properties and type-specific reference wiring."""
        if element is None:
            return
        element_type = cast(str, spec[TYPE_KEY])
        # Common properties
        self.apply_stereotypes(element, cast(List[str], spec.get("stereotypes", [])))
        self.apply_tags(element, cast(Dict[str, str], spec.get("tags", {})))
        if DESCRIPTION_KEY in spec:
            try:
                element.description = cast(str, spec[DESCRIPTION_KEY])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set description on '%s' (%s); skipped", element.name, exc)
        # Type-specific extras
        wiring = _WIRERS.get(normalize_exchange_type(element_type))
        if wiring is not None:
            wiring(self, element, spec, parent)
        elif is_diagram_type(element_type):
            self._apply_diagram_extras(element, spec)
```

Note: `_create_element` and `_wire_element` currently read `spec[TYPE_KEY]` and normalize it — the normalization stays exactly as today (`normalize_exchange_type` at dispatch, raw `element_type` passed where the verbatim string matters). Update the class docstring of `RhapsodyImporter` that still references "`_process_element`, which dispatches to find_or_create_<type>" if wording drifts.

- [ ] **Step 4: Run the exchange unit suite**

Run: `pytest tests/unit/exchange/ -q`
Expected: all pass unchanged — including UTS_XCH_00097 (generic-creator enumeration) and the `_process_element` dispatch tests, which exercise the tables through the same paths.

- [ ] **Step 5: Commit**

```bash
git add src/rhapsody_cli/exchange/importer.py src/rhapsody_cli/exchange/schema.py tests/unit/exchange/test_importer.py tests/unit/exchange/test_schema.py
git commit -m "refactor(exchange): replace importer if-chain dispatch with _CREATORS/_WIRERS tables and parity tests"
```

---

### Task 4: Type the deferred handlers (Argument, Generalization) and delete `_set_field` / `_safe_get` / `_safe_prop`

**Files:**
- Modify: `src/rhapsody_cli/exchange/exporter.py` (`_export_argument`, `_export_generalization`, `_attach_common_fields`, `_collection_names`; delete `_safe_get`/`_safe_prop`)
- Modify: `src/rhapsody_cli/exchange/importer.py` (`_apply_argument_extras`, `_apply_generalization_extras`; delete `_set_field`)
- Test: `tests/unit/exchange/test_importer.py`, `tests/unit/exchange/test_exporter.py`

**Why:** This completes the explicit out-of-scope remainder of the 2026-12-07 typed-exchange-handlers plan ("Argument, Generalization ... `_safe_get`/`_safe_prop`/`_set_field` remain for them"). Both helpers use `getattr` — on the AGENTS.md forbidden list for `src/**` — and `_set_field`'s string dispatch carries five `# type: ignore[attr-defined]` only because its parameter is typed `IRPModelElement`.

- [ ] **Step 1: Verify the wrapper members against the pywin32 catalog**

Read `docs/reports/pywin32_authority.json` and `src/rhapsody_cli/models/com/telelogic/rhapsody/core/irp_generalization.py` for: `IRPArgument.type`, `IRPArgument.argument_direction` (the wrapper property the exporter already reads), `IRPGeneralization.base_class`, `IRPGeneralization.visibility`, `IRPGeneralization.is_virtual`, and whether `IRPGeneralization` exposes any `derivedClass` member at all. Record the verdicts in the commit body. **If `derived_class` is catalog-absent:** keep the write in a guarded block with a docstring note ("derived_class has no pywin32 member; the derived side is implied by base_class wiring") and warn-and-skip — same precedent as `IRPRelation.visibility`.

- [ ] **Step 2: Write the failing tests**

In `tests/unit/exchange/test_importer.py`, adjust the UTS_XCH_00052/00053/00059 tests:

```python
def test_argument_rejected_type_write_warns_and_skips(self) -> None:
    """UTS_XCH_00105: a rejected argument data_type write warns instead of aborting."""
    importer = _make_importer(project=project)
    arg = _fake_argument()  # MagicMock whose .type setter raises RhapsodyRuntimeException
    type(arg).type = PropertyMock(side_effect=RhapsodyRuntimeException("reject"))
    importer._apply_argument_extras(arg, {"data_type": "int"}, parent)
    assert any("data_type" in w for w in importer.exchange_stats["warnings"])
```

(Use the module's existing MagicMock/PropertyMock patterns; mirror the generalization test for `visibility`/`is_virtual` writes.)

- [ ] **Step 3: Run to verify they fail**

Run: `pytest tests/unit/exchange/test_importer.py -k "argument or generalization" -v`
Expected: the new warn-and-skip tests FAIL (writes are currently unguarded and raise).

- [ ] **Step 4: Implement the exporter side**

`_export_argument`:

```python
    def _export_argument(self, element: IRPModelElement) -> Dict[str, object]:
        argument = cast(IRPArgument, element)  # registry guarantees IRPArgument
        spec: Dict[str, object] = {"name": argument.name, "type": "Argument"}
        type_classifier = cast(Optional[IRPModelElement], self._safe_read(lambda: argument.type))
        type_name = self._reference(type_classifier)
        if type_name:
            spec["data_type"] = type_name
        direction = self._safe_read(lambda: argument.argument_direction)
        if direction:
            spec["direction"] = direction
        return spec
```

`_export_generalization`: same shape with `gen = cast(IRPGeneralization, element)` and `self._safe_read(lambda: gen.base_class)` / `gen.visibility` / `gen.is_virtual`.
`_attach_common_fields`: `description = self._safe_read(lambda: element.description)`.
`_collection_names`: replace `self._scalar(self._safe_get(element, "name"))` with `self._scalar(self._safe_read(lambda: cast(IRPModelElement, element).name))`.
Delete `_safe_get` and `_safe_prop` — grep confirms zero remaining callers.

- [ ] **Step 5: Implement the importer side**

`_apply_argument_extras` — typed parameter and per-field guards:

```python
    def _apply_argument_extras(self, arg: IRPArgument, spec: Dict[str, object], parent: IRPModelElement) -> None:
        """Apply Argument-specific fields: data_type, direction (parent unused; uniform wiring signature)."""
        if "data_type" in spec:
            data_type = cast(str, spec["data_type"])
            classifier = self.resolve_classifier(data_type)
            if classifier is not None:
                try:
                    arg.type = cast(IRPClassifier, classifier)
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set data_type on '%s' (%s); skipped", arg.name, exc)
            else:
                self._warn("Cannot resolve data_type '%s' for argument '%s'", data_type, arg.name)
        if "direction" in spec:
            try:
                arg.argument_direction = cast(str, spec["direction"])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set direction on '%s' (%s); skipped", arg.name, exc)
```

Update the `_WIRERS["Argument"]` lambda to cast at dispatch — the parameter is now concrete, so the Task 3 pass-through would fail mypy:

```python
    "Argument": lambda imp, element, spec, parent: imp._apply_argument_extras(cast(IRPArgument, element), spec, parent),
```

`_apply_generalization_extras(self, generalization: IRPGeneralization, spec, parent)`: replace each `self._set_field(generalization, ...)` call with a direct guarded write (`generalization.derived_class = parent` / `generalization.base_class = cast(IRPModelElement, target)` / `generalization.visibility = ...` / `generalization.is_virtual = ...`, each in its own `try`/`except (AttributeError, RhapsodyRuntimeException)` → `self._warn(...)`; resolve-miss warnings unchanged), and update its `_WIRERS` entry the same way (`cast(IRPGeneralization, element)`). Delete `_set_field`. Existing direct test call sites of `_apply_argument_extras(mock, spec)` / `_apply_generalization_extras(mock, spec, parent)` gain the new `parent` argument where the signature changed.

- [ ] **Step 6: Run the suites**

Run: `pytest tests/unit/exchange/ -q` then `mypy src/ tests/` (or the full gate at the end).
Expected: unit suite passes; the five `# type: ignore[attr-defined]` disappear; mypy clean.

- [ ] **Step 7: Commit**

```bash
git add src/rhapsody_cli/exchange/exporter.py src/rhapsody_cli/exchange/importer.py tests/unit/exchange/test_importer.py tests/unit/exchange/test_exporter.py
git commit -m "refactor(exchange): type Argument/Generalization handlers, guarded writes, drop legacy getattr helpers"
```

---

### Task 5: Single-apply for arguments and the port-interface loop

**Files:**
- Modify: `src/rhapsody_cli/exchange/importer.py` (`_apply_operation_extras`, `_apply_argument_extras`, `_apply_port_extras`)
- Test: `tests/unit/exchange/test_importer.py`

**Why (two readability findings, one behavior fix):**

1. **Double-apply:** `_wire_element` applies stereotypes/tags to every element, then dispatches `Argument` → `_apply_argument_extras`, which applies them again. The apply is only needed for arguments *nested* under an Operation spec (created in `_apply_operation_extras`, which never passes through `_wire_element`). Move it there.
2. **Port twins:** `_apply_port_extras` has two 24-line blocks differing only in the spec key and the `provided` flag. A data loop over `(("provided_interfaces", True), ("required_interfaces", False))` halves it — `_defer_interface_add` already owns the provided/required method branch, so no `getattr` is needed.
3. **Event base/super twins stay duplicated by design:** looping over them would require dynamic attribute names (`setattr`/`getattr`), which the project forbids. Explicit static names win; note this in the handler docstring so the next reviewer does not re-flag it.

- [ ] **Step 1: Write the failing test**

```python
class TestArgumentCommonFieldsAppliedOnce:
    """Common fields reach a nested argument exactly once; the extras path does not re-apply."""

    def test_nested_argument_stereotypes_applied_once(self) -> None:
        importer = _make_importer(project=project)
        op_spec = {"name": "run", "type": "Operation", "arguments": [{"name": "speed", "type": "Argument", "stereotypes": [" Tunable"]}]}
        importer._apply_operation_extras(cast(IRPOperation, fake_op), op_spec)
        assert fake_op_arg.add_stereotype.call_count == 1
```

(Adapt to the module's existing fakes; assert `call_count == 1` against the nested argument mock.)

- [ ] **Step 2: Verify it fails**

Run: `pytest tests/unit/exchange/test_importer.py::TestArgumentCommonFieldsAppliedOnce -v`
Expected: FAIL with count `2` (operation extras + argument extras both apply).

- [ ] **Step 3: Implement**

In `_apply_argument_extras`, delete the trailing stereotype/tag application and the "(parity with _process_element path)" comment.
In `_apply_operation_extras`, before calling `_apply_argument_extras(arg, arg_spec)`:

```python
            self.apply_stereotypes(arg, cast(List[str], arg_spec.get("stereotypes", [])))
            self.apply_tags(arg, cast(Dict[str, str], arg_spec.get("tags", {})))
```

In `_apply_port_extras`, replace both interface blocks with:

```python
        for spec_key, provided in (("provided_interfaces", True), ("required_interfaces", False)):
            for iface_name in cast(List[str], spec.get(spec_key, [])):
                iface = self.resolve_classifier(iface_name, "Class")
                if iface is None:
                    self._warn(
                        "Cannot resolve %s '%s' for port '%s'",
                        spec_key,
                        iface_name,
                        port.name,
                    )
                    continue
                collection = port.provided_interfaces if provided else port.required_interfaces
                if self._has_element_named(collection, iface.name):
                    continue
                self._defer_interface_add(port, cast(IRPClass, iface), iface_name, provided)
```

(Warning messages change from "provided_interface"/"required_interface" to the spec-key form — check `tests/unit/exchange/test_importer.py` UTS_XCH_00061 and any `tests/unit/actions/` assertions on those exact strings and update them if they pin the old wording.)

- [ ] **Step 4: Run the suites**

Run: `pytest tests/unit/exchange/ tests/unit/actions/ -q`
Expected: all pass, including the new once-only test.

- [ ] **Step 5: Commit**

```bash
git add src/rhapsody_cli/exchange/importer.py tests/unit/exchange/test_importer.py
git commit -m "refactor(exchange): apply nested-argument common fields once and loop the port interface blocks"
```

---

### Task 6: Transfer actions — direct attribute access, collapsed format ternaries, `normalize_format` helper

**Files:**
- Modify: `src/rhapsody_cli/exchange/yaml_utils.py` (new `normalize_format`)
- Modify: `src/rhapsody_cli/actions/transfer/export.py`, `src/rhapsody_cli/actions/transfer/importer.py`
- Test: `tests/unit/exchange/test_yaml_utils.py`, existing `tests/unit/actions/test_transfer.py` / `test_transfer_export.py` (must pass unchanged)

**Why:** AGENTS.md prescribes direct attribute access given argparse defaults — all eight `getattr(args, ...)` occurrences read arguments these actions register themselves (`--force`, `--dry-run`, `--no-save`, `--strict` → `False`; `--file-format` → `None`; global `--format`). Two are pure redundancy: `RootCommandAction.run()` already sets `self.output_format` from the namespace (`abstract_action.py:240`), and `RhapsodyYaml.write`/`dumps` already accept exactly the `None`-or-format value the actions build with nested ternaries.

**Interfaces:**
- Produces (`yaml_utils.py`) — class-based per the architecture rule (behavior lives on the owning class, never a loose module-level function):

```python
class RhapsodyYaml:
    @staticmethod
    def normalize_format(value: Optional[str]) -> Optional[str]:
        """Return ``value`` when it names a supported document format, else ``None``."""
        return value if value in ("yaml", "json") else None
```

- Revised during execution: the I/O methods (`read`/`loads`/`dumps`/`write`) run their `document_format` argument through `normalize_format` internally, so the actions pass the **raw** `args.file_format` straight through instead of pre-normalizing on a second method call. This keeps the class patchable in tests without fabricated-child-mock leakage (the patched-`RhapsodyYaml` trap hit both iterations of this task).

- [ ] **Step 1: Write the failing test**

In `tests/unit/exchange/test_yaml_utils.py`:

```python
class TestNormalizeFormat:
    """UTS_XCH_00106: RhapsodyYaml.normalize_format validates the explicit --file-format value."""

    def test_valid_formats_pass_through(self) -> None:
        from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml

        assert RhapsodyYaml.normalize_format("yaml") == "yaml"
        assert RhapsodyYaml.normalize_format("json") == "json"

    def test_anything_else_is_none(self) -> None:
        from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml

        assert RhapsodyYaml.normalize_format(None) is None
        assert RhapsodyYaml.normalize_format("xml") is None
        assert RhapsodyYaml.normalize_format("") is None
```

- [ ] **Step 2: Verify it fails, then implement the helper**

Run: `pytest tests/unit/exchange/test_yaml_utils.py::TestNormalizeFormat -v` → FAIL (no such member). Add the static method to `RhapsodyYaml` and the internal normalization to `read`/`loads`/`dumps`/`write`, then re-run → pass.

- [ ] **Step 3: Apply to the actions**

`export.py` `execute()`:

```python
        super().execute(args)
        to_stdout = args.file == "-"
        if not to_stdout and Path(args.file).exists() and not args.force:
            ...  # unchanged overwrite guard
        try:
            app = self._connect_app()
            package = self._get_active_root() if not args.path else self._resolve_and_validate_package(args.path)
            exporter = RhapsodyExporter(app=app)
            data = exporter.export(package)
            yaml_io = RhapsodyYaml()
            if to_stdout:
                # dumps() normalizes the raw --file-format; unrecognizable → YAML.
                sys.stdout.write(yaml_io.dumps(data, args.file_format))
                self.logger.info("Exported package to stdout")
                return
            # write() normalizes the raw --file-format; unrecognizable → infer from extension.
            yaml_io.write(args.file, data, args.file_format)
            ...  # stats payload unchanged; self.output_format = args.format (direct access)
```

`importer.py` `execute()`: `yaml_io.loads(sys.stdin.read(), "<stdin>", args.file_format)` / `yaml_io.read(args.file, args.file_format)` (raw pass-through); `self.output_format = "plain" if args.format == "table" else args.format`; `args.dry_run`, `args.no_save`, `args.strict` direct. Tests asserting old read/write call shapes gain the explicit `file_format=None` and the extra `None` argument (mirrors the parser default).

- [ ] **Step 4: Verify the CLI behavior is unchanged**

Run: `pytest tests/unit/actions/test_transfer.py tests/unit/actions/test_transfer_export.py tests/unit/exchange/test_yaml_utils.py -q`
Expected: all pass **unchanged** — the actions' argument surface, stdout contract, and error messages are frozen by these suites.

- [ ] **Step 5: Commit**

```bash
git add src/rhapsody_cli/exchange/yaml_utils.py tests/unit/exchange/test_yaml_utils.py src/rhapsody_cli/actions/transfer/export.py src/rhapsody_cli/actions/transfer/importer.py
git commit -m "refactor(cli): direct argparse access and single format resolution in transfer actions"
```

---

### Task 7: Package alignment — `from __future__ import annotations` and stale docstring

**Files:**
- Modify: `src/rhapsody_cli/exchange/core.py`, `exporter.py`, `importer.py`, `schema.py`, `validation.py`, `yaml_utils.py`
- Modify: `src/rhapsody_cli/exchange/__init__.py`

**Why:** `models/` has 127 files on `from __future__ import annotations` with unquoted types (project convention since the annotations-policy reversal); the exchange package has none, leaving quoted forward refs (`Optional["RhapsodyApplication"]`, `Optional["IRPProject"]`, `"List[_Triple]"`) and a `# noqa: UP037` at `core.py:64`. Also `exchange/__init__.py:7` still says "SCHEMA_VERSION ... (currently 2)" — it is 3.

- [ ] **Step 1: Apply mechanically**

1. Add `from __future__ import annotations` as the first import in each of the six modules.
2. Unquote every quoted forward reference: `Optional["RhapsodyApplication"]` → `Optional[RhapsodyApplication]`, `Optional["IRPProject"]` → `Optional[IRPProject]` (delete the `# noqa: UP037`), `"List[_Triple]"`/`"Optional[List[_DiagramTask]]"` → unquoted, and the quoted names inside the `_CREATORS`/`_WIRERS` `Callable[["RhapsodyImporter", ...]]` annotations. Check `core.py` resolves `RhapsodyApplication` without a cycle (it already imports it at module top — no TYPE_CHECKING block needed).
3. Fix the `__init__.py` docstring to "currently 3".

- [ ] **Step 2: Verify**

Run: `ruff check src/rhapsody_cli/exchange/ && black --check src/rhapsody_cli/exchange/ && pytest tests/unit/exchange/ -q`
Expected: clean. (Full-tree mypy runs in the final gate — quoted-vs-unquoted is evaluated lazily under the future import, so 3.9-target mypy is unaffected.)

- [ ] **Step 3: Commit**

```bash
git add src/rhapsody_cli/exchange/
git commit -m "style(exchange): adopt future annotations and unquoted types; fix stale schema-version docstring"
```

---

### Task 8: Full CI gate and review checklist

- [ ] **Step 1: Run the exact CI gate locally**

Run: `scripts/ci-local.sh`
Expected: ruff clean, black clean, full-tree mypy clean, unit tests pass, integration collect-only passes. If mypy flags test call sites passing `MagicMock` into the newly typed `IRPArgument`/`IRPGeneralization` parameters, wrap them in `cast("IRPArgument", mock)`-style casts (the pattern already used throughout `tests/unit/exchange/`).

- [ ] **Step 2: Re-read the diff against the review findings**

Checklist (from the 2026-12-07 review):
- [ ] `_create_tree` has no optional `diagrams` default (silent-drop footgun closed)
- [ ] `_deferred_interfaces` is per-instance (shared-mutable trap closed)
- [ ] `RhapsodyModelHelper` no longer carries dead `apply_stereotypes`/`apply_tags`
- [ ] `exchange/document.py` deleted; no imports remain
- [ ] `_CREATORS`/`_WIRERS` tables exist with parity tests; `_create_element`/`_wire_element` are dispatch + fallback only
- [ ] `_set_field`, `_safe_get`, `_safe_prop` deleted; Argument/Generalization handlers typed with guarded writes
- [ ] Nested-argument common fields applied exactly once
- [ ] Port interface blocks are one loop; event twins documented as intentionally static
- [ ] Zero `getattr(args, ...)` in `actions/transfer/`; no redundant `output_format` assignment; `normalize_format` shared
- [ ] Exchange package on `from __future__ import annotations`; `__init__.py` docstring says version 3

- [ ] **Step 3: Push the branch and open the PR**

Branch: `refactor/exchange-review-followups` off up-to-date `origin/main` (`git fetch` first; merge `origin/main` in before opening the PR). PR body links this plan and the review findings.

---

## Behavior changes shipped by this plan (intentional)

1. **Argument writes are guarded** — previously unguarded (`arg.type = ...`, `arg.argument_direction = ...` could abort an import on a COM rejection); now warn-and-skip like every in-scope handler. This closes the last sentence of the typed-exchange-handlers plan's out-of-scope note.
2. **Generalization writes are guarded** — same change via `_set_field` inlining (previous behavior was already guarded at `_set_field`, so only the message wording may shift; verify UTS_XCH_00059 assertions).
3. **Port interface resolve-miss warnings** — message wording changes from `provided_interface`/`required_interface` to the spec-key form; if any test pins the old strings, update the test, not the CLI contract.
4. **`_create_tree` signature** — `diagrams` becomes required; only in-tree callers exist, but any external caller of the private method would now get a `TypeError` instead of silent diagram loss (that is the point).

## Explicitly out of scope (unchanged behavior)

- `RhapsodyYaml` rename (its YAML+JSON scope makes the name stale, but renaming churns every import for zero behavior).
- Exporter collection-reader consolidation (`_collection_names`/`_collection_references`/`_interface_names`, `_export_children`/`_export_collection`) — mixed iteration styles are cosmetic; fold into any future handler work.
- `_flush_diagrams` `pop(0)` — O(n²) at diagram counts that never matter.
- Relation `visibility` export/import asymmetry — both sides already document it (export comment, import warn); a semantic change would alter the document contract.
- The ~19 `find_or_create_*` creators in `core.py` — each carries a real delta (sanitization, global-function path, `kind`, creation-metaclass override) and is the declared SWR_XCH_010 public API; explicit beats table here.
- Schema v3 document format, both command CLIs' argument surface, and `confirm_or_dry_run` semantics.
