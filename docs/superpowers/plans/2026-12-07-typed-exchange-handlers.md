# Typed Exchange Handlers (Model-Class-Based Import/Export) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Restructure the exchange importer/exporter so every curated handler is statically typed against the concrete model wrapper class (`IRPRelation`, `IRPPort`, `IRPTableView`, ...), limited to the element types that appear in `testPkg.json`.

**Architecture:** The document contract (`exchange/schema.py` v3) stays unchanged. Each curated handler changes from "untyped `IRPModelElement` + string member name via `getattr`" to "concrete wrapper cast once at dispatch + typed property access verified by mypy". The wrapper registry (`IRPModelElement._WRAPPER_REGISTRY`) guarantees the cast: dispatch keys are normalized metaclass strings, and each metaclass maps to exactly one wrapper class. `RhapsodyModelHelper` find-or-create methods stay string-driven by nature (creation is metaclass-driven) and are not touched except for two typing fixes.

**Tech Stack:** Python 3.8+ (mypy target 3.9), pytest with `MagicMock`-based fakes, pywin32-generated wrappers under `src/rhapsody_cli/models/com/telelogic/rhapsody/core/`.

## Global Constraints

- Scope limit (user requirement): typed handlers **only** for element types present in `testPkg.json` — Package, Class, Operation, Attribute, Type, Object (`IRPInstance`), Dependency, Relation/AssociationEnd (`IRPRelation`), Port, Event, EventReception, Statechart, Requirement, Tag, HyperLink, TableView, ObjectModelDiagram, SequenceDiagram. Out-of-scope handlers (Argument, Generalization, EnumerationLiteral, Actor, UseCase, Constraint, Comment/generic) keep their current string-based behavior unchanged.
- Schema v3 document format is frozen: no key renames, no key removals, `SCHEMA_VERSION` stays 3.
- No `getattr()`/`setattr()`/`hasattr()` in `src/**` (AGENTS.md). Use explicit attribute access or `try`/`except AttributeError`.
- No `Any` in type annotations. Use `cast()`, `Optional`, `Union`, `TypedDict`.
- COM names are string arguments only (`set_com_property(self._com, "relationType", v)`), never Python identifiers — but exchange handlers sit on top of the *wrappers*, so they use the typed snake_case properties.
- Guard policy (SWR_XCH_009): one rejected field/element must warn-and-skip, never abort the import. Every optional COM write gets its own `try`/`except (AttributeError, RhapsodyRuntimeException)` → `self._warn(...)`.
- **Guarded-read rule:** a *property* read inside a curated exporter must be bound in a lambda — `self._safe_read(lambda: op.returns)` — because passing `op.returns` directly would evaluate the COM property *outside* the guard. A *method* read is passed bare as a bound callable — `self._safe_read(reception.get_event)` — since binding does not invoke it.
- Wrapper properties used by this plan are **pywin32-catalog-authoritative** (`docs/reports/pywin32_authority.json`); read-only members (`IRPRelation.visibility`, `IRPTag.base`, `IRPTag.from_profile`, `IRPStatechart.is_main_behavior`, and the absent `IRPRequirement.body`) are documented in-handler and warned, never assigned.

## Registry/dispatch invariant (why the casts are safe)

Both directions dispatch on the normalized exchange type (`normalize_exchange_type`). Export side: `_wrap_if_needed` → `ComHelper.wrap()` → registry → concrete wrapper (e.g. metaclass `AssociationEnd` → `IRPRelation`). Import side: `find_child_by_name` matches on normalized metaclass and `_create_child` passes the same metaclass to `addNewAggr`, so the found/created element is registry-wrapped as the concrete class. Therefore, at each handler entry, `cast(IRPRelation, element)` is exact, and the handler body may access `IRPRelation` members directly — verified by mypy instead of at runtime.

**In-scope wrapper→class map (from the registry, verified in this repo):**

| Exchange type | Wrapper class | Extra facts |
| --- | --- | --- |
| Package | `IRPPackage` | has `global_functions` / `global_variables` / `global_objects` (`IRPCollection`) |
| Class | `IRPClass` | container only |
| Operation | `IRPOperation` | `returns: IRPClassifier` (rw), `is_static: bool` (rw, setter takes int), `arguments: IRPCollection` |
| Attribute | `IRPAttribute` (extends `IRPVariable`) | `type: IRPClassifier` (rw, from `IRPVariable`), `visibility`, `multiplicity`, `is_static` all rw |
| Type | `IRPType` | `kind: str` (rw), `enumeration_literals: IRPCollection` |
| Object / Instance | `IRPInstance` (extends `IRPRelation`) | `of_class` (rw, inherited from `IRPRelation`) |
| Dependency | `IRPDependency` | `dependent`, `depends_on` (rw) |
| Relation / Association / AssociationEnd | `IRPRelation` | `of_class`, `other_class`, `relation_type`, `multiplicity`, `is_navigable`, `relation_role_name` (rw); `visibility` **read-only** |
| Port | `IRPPort` | `is_behavioral` (rw int), `is_reversed` (rw int), `port_contract: IRPClass` (rw), `provided_interfaces`/`required_interfaces` (ro), `add_provided_interface(IRPClass)`, `add_required_interface(IRPClass)` |
| Event | `IRPEvent` | `base_event`, `super_event` (rw) |
| EventReception | `IRPEventReception` | `get_event() -> Optional[IRPEvent]`, `set_event(IRPEvent)` |
| Statechart | `IRPStatechart` | `is_main_behavior` **read-only int**; `set_as_main_behavior()` method |
| Requirement | `IRPRequirement` | `requirement_id` (rw); **no `body` member at all in pywin32** |
| Tag | `IRPTag` | `value`, `multiplicity`, `tag_meta_class` (rw); `base`, `from_profile` **read-only** |
| HyperLink | `IRPHyperLink` | `url` (rw), `target` (rw) |
| TableView | `IRPTableView` | `include_descendants` (rw int); `use_owner_scope` exists **only as methods** `get_use_owner_scope()` / `set_use_owner_scope(int)` — not a property; `get_scope() -> IRPCollection`, `set_scope(IRPCollection)`, `get_content(str) -> str` |
| ObjectModelDiagram / SequenceDiagram | `IRPObjectModelDiagram` / `IRPSequenceDiagram` (both extend `IRPDiagram`) | `populate_diagram(IRPCollection, IRPCollection, str)`, `add_new_node_for_element(IRPModelElement, int, int, int, int)`, `get_elements_in_diagram() -> IRPCollection`, `graphical_elements -> IRPCollection` (items are `IRPGraphElement` with `model_object`) |

## File Structure

- Modify: `src/rhapsody_cli/exchange/core.py` — typed stats hook, typed `_set_type_kind`, `cast(IRPPackage, ...)` in `_collect_children`, no behavioral change otherwise.
- Modify: `src/rhapsody_cli/exchange/exporter.py` — `_safe_read` typed read helper; typed curated exporters for the 18 in-scope exchange types; `_wrap_if_needed` explicit probe; string-name helpers (`_safe_get`/`_safe_prop`) retained only for out-of-scope handlers.
- Modify: `src/rhapsody_cli/exchange/importer.py` — typed appliers with per-field guards; new `_apply_statechart_extras`; `_set_field` shrinks to the out-of-scope branches (Argument/Generalization); typed `_ImportStats`.
- Test: `tests/unit/exchange/test_core.py`, `tests/unit/exchange/test_exporter.py`, `tests/unit/exchange/test_importer.py` — casts at call sites, new tests for the behavior fixes.

---

### Task 1: Typed stats plumbing — remove `getattr(self, "exchange_stats", ...)`

**Files:**
- Modify: `src/rhapsody_cli/exchange/core.py` (`_record`)
- Modify: `src/rhapsody_cli/exchange/importer.py` (stats declaration, `_record` override, `_warn`, `_skip`, `resolve_classifier`)
- Modify: `src/rhapsody_cli/exchange/exporter.py` (stats declaration, `_record_skipped`)
- Test: `tests/unit/exchange/test_importer.py`

**Interfaces:**
- Consumes: existing `import_template` / `export` stats flows (unchanged signatures except return type below).
- Produces:
  - `RhapsodyImporter.exchange_stats: Optional[_ImportStats]` — class attribute, default `None`, where `_ImportStats` is a new `TypedDict` (`created: int`, `found: int`, `skipped: int`, `warnings: List[str]`, `unresolved: List[Dict[str, str]]`).
  - `import_template(...) -> _ImportStats` (was `Dict[str, object]`; the CLI action reads keys by name, so it is source-compatible).
  - `RhapsodyImporter._record(created: bool) -> None` override; `RhapsodyModelHelper._record(created: bool) -> None` becomes a documented no-op hook.
  - `RhapsodyExporter.exchange_stats: Optional[ExchangeStats]` — class attribute, default `None` (`ExchangeStats` TypedDict already exists in exporter.py).

- [x] **Step 1: Write the failing test**

Add to `tests/unit/exchange/test_importer.py` (near `_make_importer`):

```python
class TestWarnWithoutImportRun:
    """_warn degrades to log-only when no import run initialized the stats."""

    def test_warn_before_import_is_log_only(self) -> None:
        importer = _make_importer()

        # Must not raise even though exchange_stats is None.
        importer._warn("Cannot set %s", "field")

        assert importer.exchange_stats is None
```

- [x] **Step 2: Run test to verify it fails**

Run: `pytest tests/unit/exchange/test_importer.py::TestWarnWithoutImportRun -v`
Expected: FAIL with `AttributeError: 'RhapsodyImporter' object has no attribute 'exchange_stats'` — proving the attribute is currently dynamic.

- [x] **Step 3: Implement the typed stats**

In `src/rhapsody_cli/exchange/importer.py`, add `TypedDict` to the `typing` import, then add the TypedDict and the class attribute:

```python
class _ImportStats(TypedDict):
    """Import fidelity summary (command output only)."""

    created: int
    found: int
    skipped: int
    warnings: List[str]
    unresolved: List[Dict[str, str]]


class RhapsodyImporter(RhapsodyModelHelper):
    """...existing docstring..."""

    #: Initialized by import_template; None outside a full import (log-only warnings).
    exchange_stats: Optional[_ImportStats] = None
```

Replace the dynamic-attribute bodies (logic identical, access now typed):

```python
    def import_template(self, data: Dict[str, object], root_element: IRPModelElement) -> _ImportStats:
        # docstring: change "Returns: A stats dict" to "Returns: An _ImportStats dict".
        validate_document(data)
        self.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": []}
        self.project = root_element  # type: ignore[assignment]
        triples: List[_Triple] = []
        for spec in cast(List[Dict[str, object]], data.get(RHAPSODY_MODEL_KEY, [])):
            self._create_tree(root_element, spec, triples)
        for parent, spec, element in triples:
            self._wire_element(parent, spec, element)
        return self.exchange_stats

    def _warn(self, message: str, *args: object) -> None:
        """Log a warning and collect it into the import stats payload.

        Degrades to log-only when called outside a full import (no stats).
        """
        logger.warning(message, *args)
        if self.exchange_stats is not None:
            self.exchange_stats["warnings"].append(str(message) % args if args else str(message))

    def _record(self, created: bool) -> None:
        """Count created-vs-found for the exchange stats (importer hook)."""
        if self.exchange_stats is not None:
            self.exchange_stats["created" if created else "found"] += 1
```

In `_skip`, replace the tail block:

```python
        if self.exchange_stats is not None:
            self.exchange_stats["skipped"] += dropped
```

In `resolve_classifier`, replace the tail block:

```python
        if self.exchange_stats is not None:
            self.exchange_stats["unresolved"].append({"name": name})
```

In `src/rhapsody_cli/exchange/core.py`, turn `_record` into the documented hook:

```python
    def _record(self, created: bool) -> None:
        """Count found-vs-created for exchange stats.

        No-op on the base helper; ``RhapsodyImporter`` overrides it to bump
        its own ``exchange_stats`` payload.
        """
```

In `src/rhapsody_cli/exchange/exporter.py`, declare the attribute on the class (below the class docstring):

```python
class RhapsodyExporter(RhapsodyModelHelper):
    """Walks a Rhapsody container and produces a YAML-serializable dict."""

    #: Initialized by export(); None outside a full export (skips are not recorded).
    exchange_stats: Optional[ExchangeStats] = None
```

and in `_record_skipped`:

```python
    def _record_skipped(self, element: IRPModelElement, meta_class: Optional[str], error: Exception) -> None:
        """Record an element that could not be exported (no-op without stats)."""
        if self.exchange_stats is not None:
            self.exchange_stats["skipped"].append({"name": self._safe_name(element), "meta_class": meta_class, "error": str(error)})
```

- [x] **Step 4: Run the exchange suites**

Run: `pytest tests/unit/exchange/ -q`
Expected: all PASS (the new test passes; no existing test depended on the dynamic attribute).

- [x] **Step 5: Commit**

```bash
git add src/rhapsody_cli/exchange/core.py src/rhapsody_cli/exchange/importer.py src/rhapsody_cli/exchange/exporter.py tests/unit/exchange/test_importer.py
git commit -m "refactor(exchange): declare exchange_stats as typed optional attributes"
```

---

### Task 2: Exporter foundation — typed `_safe_read` and collection helpers

**Files:**
- Modify: `src/rhapsody_cli/exchange/exporter.py`
- Test: `tests/unit/exchange/test_exporter.py`

**Interfaces:**
- Consumes: nothing new.
- Produces (used by Tasks 3–5):
  - `RhapsodyExporter._safe_read(read: Callable[[], _T]) -> Optional[_T]` — invokes `read()` inside a try; returns `None` on any exception (exact `_safe_prop` semantics, statically named member).
  - `RhapsodyExporter._collection_names(collection: Optional[IRPCollection]) -> List[str]` (was `collection: object`).
  - `RhapsodyExporter._export_collection(collection: Optional[IRPCollection]) -> List[Dict[str, object]]` (replaces `_export_collection(element, member_name)`).
  - `RhapsodyExporter._interface_names(collection: Optional[IRPCollection]) -> List[str]` (replaces `_export_name_list(element, member_name)`).
  - `_safe_get`/`_safe_prop` keep their current signatures; docstring now marks them legacy for out-of-scope handlers (Argument, Generalization).

- [x] **Step 1: Write the failing tests**

Add to `tests/unit/exchange/test_exporter.py` (`IRPCollection` import: `from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection`):

```python
class TestSafeRead:
    """_safe_read returns None on any read failure instead of raising."""

    def test_returns_value(self) -> None:
        exporter = _make_exporter()

        assert exporter._safe_read(lambda: "abc") == "abc"

    def test_returns_none_on_exception(self) -> None:
        exporter = _make_exporter()

        def _boom() -> str:
            raise RhapsodyRuntimeException("COM said no")

        assert exporter._safe_read(_boom) is None


class TestCollectionNames:
    """_collection_names reads a 1-based IRPCollection statically."""

    def test_reads_names_from_collection(self) -> None:
        exporter = _make_exporter()
        collection = MagicMock()
        collection.count = 2
        collection.get_item.side_effect = [MagicMock(name="a"), MagicMock(name="b")]

        names = exporter._collection_names(cast("IRPCollection", collection))

        assert names == ["a", "b"]

    def test_returns_empty_for_none(self) -> None:
        exporter = _make_exporter()

        assert exporter._collection_names(None) == []
```

- [x] **Step 2: Run tests to verify they fail**

Run: `pytest tests/unit/exchange/test_exporter.py::TestSafeRead tests/unit/exchange/test_exporter.py::TestCollectionNames -v`
Expected: FAIL with `AttributeError: 'RhapsodyExporter' object has no attribute '_safe_read'` (and the None case fails on the old `object`-typed body touching `collection.count`).

- [x] **Step 3: Implement the helpers**

Imports at the top of `src/rhapsody_cli/exchange/exporter.py` — extend the `typing` import to `from typing import Callable, Dict, List, Optional, TypedDict, TypeVar, cast` and add:

```python
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection

_T = TypeVar("_T")
```

Add inside the class:

```python
    def _safe_read(self, read: Callable[[], _T]) -> Optional[_T]:
        """Read one typed wrapper member, returning None when it cannot be read.

        A COM-backed property whose getter raises ``RhapsodyRuntimeException``
        (for example ``relationType`` on a bare ``Association``) must not skip
        the whole element, so every curated read is guarded here. Pass a
        *property* read as a lambda (``self._safe_read(lambda: op.returns)``)
        so it executes inside the guard; pass a bound *method* bare
        (``self._safe_read(view.get_scope)``).
        """
        try:
            return read()
        except Exception:
            return None
```

Replace `_collection_names`:

```python
    def _collection_names(self, collection: Optional[IRPCollection]) -> List[str]:
        """Read element names from a 1-based IRPCollection."""
        names: List[str] = []
        if collection is None:
            return names
        try:
            count = int(collection.count)
            for index in range(1, count + 1):
                element = collection.get_item(index)
                name = self._scalar(self._safe_get(element, "name"))
                if name:
                    names.append(str(name))
        except Exception:
            pass
        return names
```

Replace `_export_collection(element, member_name)` with:

```python
    def _export_collection(self, collection: Optional[IRPCollection]) -> List[Dict[str, object]]:
        """Export every element of a typed collection (None or unreadable → [])."""
        if collection is None:
            return []
        result: List[Dict[str, object]] = []
        try:
            items = list(collection)
        except Exception:
            return []
        for item in items:
            spec = self._export_element(item)
            if spec is not None:
                result.append(spec)
        return result
```

Replace `_export_name_list(element, member_name)` with:

```python
    def _interface_names(self, collection: Optional[IRPCollection]) -> List[str]:
        """Read classifier names from a port interface collection."""
        if collection is None:
            return []
        result: List[str] = []
        try:
            items = list(collection)
        except Exception:
            return []
        for item in items:
            name = self._classifier_name(item)
            if name:
                result.append(name)
        return result
```

Update `_wrap_if_needed` to a probe without `getattr`:

```python
    def _wrap_if_needed(self, element: object) -> IRPModelElement:
        if isinstance(element, IRPModelElement):
            return element
        try:
            element.get_meta_class  # noqa: B018 - probe, not a value use
            return cast(IRPModelElement, element)
        except AttributeError:
            return cast(IRPModelElement, IRPModelElement.wrap(element))
```

Update the `_safe_get` docstring (body unchanged):

```python
    def _safe_get(self, element: object, member_name: str) -> Optional[object]:
        """Legacy string-name read for handlers outside the typed restructure scope.

        In-scope curated exporters read members through ``_safe_read`` with a
        statically named lambda; only Argument/Generalization still use this.
        """
```

- [x] **Step 4: Run the exporter suite**

Run: `pytest tests/unit/exchange/test_exporter.py -q`
Expected: the new helper tests PASS; curated-exporter tests that route through the old two-arg `_export_collection` / `_export_name_list` FAIL (TypeError) — Tasks 3–5 migrate those callers. The exporter suite returns to green at the end of Task 5; between tasks 2–5 those failures are expected sequencing, not regressions.

- [x] **Step 5: Commit**

```bash
git add src/rhapsody_cli/exchange/exporter.py tests/unit/exchange/test_exporter.py
git commit -m "refactor(exchange): add typed _safe_read and IRPCollection exporters"
```

---

### Task 3: Exporter — structural classifiers typed (Type, Operation, Attribute, Object)

**Files:**
- Modify: `src/rhapsody_cli/exchange/exporter.py` (`_export_type`, `_export_operation`, `_export_attribute`, `_export_object`)
- Test: `tests/unit/exchange/test_exporter.py`

**Interfaces:**
- Consumes: `_safe_read`, `_export_collection` from Task 2.
- Produces: same method names; parameter type stays `IRPModelElement` (the `_EXPORTERS` dict value type `Callable[[RhapsodyExporter, IRPModelElement], Dict[str, object]]` requires it — assigning narrower-parameter methods would fail mypy contravariance); each method casts once at entry.

- [x] **Step 1: Add a regression test**

```python
class TestExportOperationTyped:
    """The Operation exporter reads IRPOperation members statically."""

    def test_emits_return_type_static_read(self) -> None:
        classifier = MagicMock()
        classifier.name = "int"
        op = MagicMock()
        op.meta_class = "Operation"
        op.name = "run"
        op.returns = classifier
        op.is_static = True
        op.arguments = []
        op.stereotypes = []
        op.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_operation(cast("IRPModelElement", op))

        assert result["return_type"] == "int"
        assert result["is_static"] is True
```

- [x] **Step 2: Implement**

Imports to add at the top of `src/rhapsody_cli/exchange/exporter.py`:

```python
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance import IRPInstance
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_operation import IRPOperation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_type import IRPType
```

Replace the four methods:

```python
    def _export_type(self, element: IRPModelElement) -> Dict[str, object]:
        type_element = cast(IRPType, element)  # registry guarantees IRPType for metaclass "Type"
        spec: Dict[str, object] = {"name": type_element.name, "type": "Type"}
        kind = self._safe_read(lambda: type_element.kind)
        if kind:
            spec["kind"] = kind
        if kind == "Enumeration":
            literals = self._export_collection(self._safe_read(lambda: type_element.enumeration_literals))
            if literals:
                spec["literals"] = literals
        elif kind == "Structure":
            children = self._collect_children(type_element)
            child_specs = self._export_children(children)
            if child_specs:
                spec["children"] = child_specs
        return spec

    def _export_operation(self, element: IRPModelElement) -> Dict[str, object]:
        operation = cast(IRPOperation, element)  # registry guarantees IRPOperation
        spec: Dict[str, object] = {"name": operation.name, "type": "Operation"}
        return_classifier = self._safe_read(lambda: operation.returns)
        return_name = self.get_classifier_name(return_classifier) if return_classifier is not None else None
        if return_name:
            spec["return_type"] = return_name
        is_static = self._safe_read(lambda: operation.is_static)
        if is_static is not None:
            spec["is_static"] = bool(is_static)
        arguments = self._export_collection(self._safe_read(lambda: operation.arguments))
        if arguments:
            spec["arguments"] = arguments
        return spec

    def _export_attribute(self, element: IRPModelElement) -> Dict[str, object]:
        attribute = cast(IRPAttribute, element)  # registry guarantees IRPAttribute
        spec: Dict[str, object] = {"name": attribute.name, "type": "Attribute"}
        type_classifier = self._safe_read(lambda: attribute.type)
        type_name = self.get_classifier_name(type_classifier) if type_classifier is not None else None
        if type_name:
            spec["data_type"] = type_name
        visibility = self._safe_read(lambda: attribute.visibility)
        if visibility:
            spec["visibility"] = visibility
        multiplicity = self._safe_read(lambda: attribute.multiplicity)
        if multiplicity:
            spec["multiplicity"] = multiplicity
        is_static = self._safe_read(lambda: attribute.is_static)
        if is_static is not None:
            spec["is_static"] = bool(is_static)
        return spec

    def _export_object(self, element: IRPModelElement) -> Dict[str, object]:
        obj = cast(IRPInstance, element)  # registry maps Object/Instance to IRPInstance
        spec: Dict[str, object] = {"name": obj.name, "type": "Object"}
        classifier = self._safe_read(lambda: obj.of_class)
        classifier_name = self.get_classifier_name(classifier) if classifier is not None else None
        if classifier_name:
            spec["classifier"] = classifier_name
        return spec
```

Update the comment above the `_EXPORTERS` dict:

```python
#: Curated exporters by exchange type — exactly ``exchange.schema.CURATED_TYPES``.
#: Handler bodies cast the registry-wrapped element to its concrete wrapper
#: class (see the registry/dispatch invariant at the top of this file).
#: Every other metaclass takes the generic container walk in ``_export_element``.
```

- [x] **Step 3: Run the exporter suite**

Run: `pytest tests/unit/exchange/test_exporter.py -q`
Expected: the new test and all structural-exporter tests PASS. Argument/Generalization/Tag/HyperLink/TableView/diagram/port/event/reception/requirement tests still fail from the Task 2 signature migration — their tasks follow.

- [x] **Step 4: Commit**

```bash
git add src/rhapsody_cli/exchange/exporter.py tests/unit/exchange/test_exporter.py
git commit -m "refactor(exchange): type structural exporters against IRPType/IRPOperation/IRPAttribute/IRPInstance"
```

---

### Task 4: Exporter — dependencies, relations, ports, events typed

**Files:**
- Modify: `src/rhapsody_cli/exchange/exporter.py` (`_export_dependency`, `_export_relation`, `_export_port`, `_export_event`, `_export_event_reception`)
- Test: `tests/unit/exchange/test_exporter.py`

**Interfaces:**
- Consumes: `_safe_read`, `_interface_names` from Task 2.
- Produces: same method names, `IRPModelElement` parameter + entry cast, typed reads.

- [x] **Step 1: Add a regression test**

```python
class TestExportRelationTyped:
    """The Relation exporter reads IRPRelation members statically."""

    def test_emits_all_fields(self) -> None:
        source = MagicMock()
        source.name = "Src"
        target = MagicMock()
        target.name = "Dst"
        rel = MagicMock()
        rel.meta_class = "AssociationEnd"
        rel.name = "itsTask"
        rel.relation_type = "Composition"
        rel.of_class = source
        rel.other_class = target
        rel.multiplicity = "1"
        rel.is_navigable = True
        rel.relation_role_name = "itsTask"
        rel.stereotypes = []
        rel.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(rel)

        assert result is not None
        assert result["type"] == "AssociationEnd"  # live metaclass, per schema contract
        assert result["relation_type"] == "Composition"
        assert result["from"] == "Src"
        assert result["to"] == "Dst"
        assert result["multiplicity"] == "1"
        assert result["is_navigable"] is True
        assert result["role"] == "itsTask"
```

- [x] **Step 2: Implement**

Imports to add:

```python
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_dependency import IRPDependency
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event import IRPEvent
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event_reception import IRPEventReception
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_port import IRPPort
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_relation import IRPRelation
```

Replace the five methods:

```python
    def _export_dependency(self, element: IRPModelElement) -> Dict[str, object]:
        dependency = cast(IRPDependency, element)  # registry guarantees IRPDependency
        spec: Dict[str, object] = {"name": dependency.name, "type": "Dependency"}
        target = self._safe_read(lambda: dependency.depends_on)
        target_name = self._classifier_name(target)
        if target_name:
            spec["depends_on"] = target_name
        return spec

    def _export_relation(self, element: IRPModelElement) -> Dict[str, object]:
        rel = cast(IRPRelation, element)  # registry maps Relation/Association(End) here
        spec: Dict[str, object] = {"name": rel.name, "type": "Relation"}
        relation_type = self._safe_read(lambda: rel.relation_type)
        if relation_type:
            spec["relation_type"] = relation_type
        source = self._safe_read(lambda: rel.of_class)
        source_name = self._classifier_name(source)
        if source_name:
            spec["from"] = source_name
        target = self._safe_read(lambda: rel.other_class)
        target_name = self._classifier_name(target)
        if target_name:
            spec["to"] = target_name
        multiplicity = self._safe_read(lambda: rel.multiplicity)
        if multiplicity:
            spec["multiplicity"] = multiplicity
        is_navigable = self._safe_read(lambda: rel.is_navigable)
        if is_navigable is not None:
            spec["is_navigable"] = bool(is_navigable)
        role = self._safe_read(lambda: rel.relation_role_name)
        if role:
            spec["role"] = role
        # IRPRelation.visibility is read-only in pywin32 but still exported.
        visibility = self._safe_read(lambda: rel.visibility)
        if visibility:
            spec["visibility"] = visibility
        return spec

    def _export_port(self, element: IRPModelElement) -> Dict[str, object]:
        port = cast(IRPPort, element)  # registry guarantees IRPPort
        spec: Dict[str, object] = {"name": port.name, "type": "Port"}
        is_behavioral = self._safe_read(lambda: port.is_behavioral)
        if is_behavioral is not None:
            spec["is_behavioral"] = bool(is_behavioral)
        is_reversed = self._safe_read(lambda: port.is_reversed)
        if is_reversed is not None:
            spec["is_reversed"] = bool(is_reversed)
        contract = self._safe_read(lambda: port.port_contract)
        contract_name = self._classifier_name(contract)
        if contract_name:
            spec["contract"] = contract_name
        provided = self._interface_names(self._safe_read(lambda: port.provided_interfaces))
        if provided:
            spec["provided_interfaces"] = provided
        required = self._interface_names(self._safe_read(lambda: port.required_interfaces))
        if required:
            spec["required_interfaces"] = required
        return spec

    def _export_event(self, element: IRPModelElement) -> Dict[str, object]:
        event = cast(IRPEvent, element)  # registry guarantees IRPEvent
        spec: Dict[str, object] = {"name": event.name, "type": "Event"}
        base = self._safe_read(lambda: event.base_event)
        base_name = self._classifier_name(base)
        if base_name:
            spec["base_event"] = base_name
        sup = self._safe_read(lambda: event.super_event)
        sup_name = self._classifier_name(sup)
        if sup_name:
            spec["super_event"] = sup_name
        return spec

    def _export_event_reception(self, element: IRPModelElement) -> Dict[str, object]:
        reception = cast(IRPEventReception, element)  # registry guarantees IRPEventReception
        spec: Dict[str, object] = {"name": reception.name, "type": "EventReception"}
        event = self._safe_read(reception.get_event)  # bound method: no lambda needed
        event_name = self._classifier_name(event)
        if event_name:
            spec["event"] = event_name
        return spec
```

- [x] **Step 3: Run the exporter suite**

Run: `pytest tests/unit/exchange/test_exporter.py -q`
Expected: dependency/relation/port/event/reception tests PASS; only requirement/tag/hyperlink/table/diagram/statechart tests still fail from the Task 2 migration.

- [x] **Step 4: Commit**

```bash
git add src/rhapsody_cli/exchange/exporter.py tests/unit/exchange/test_exporter.py
git commit -m "refactor(exchange): type relation/port/dependency/event exporters"
```

---

### Task 5: Exporter — requirement, tag, hyperlink, table view, diagrams, statechart typed

**Files:**
- Modify: `src/rhapsody_cli/exchange/exporter.py` (`_export_requirement`, `_export_tag`, `_export_hyperlink`, `_export_table_view`, `_export_statechart`, `_export_diagram`, `_export_object_model_diagram`, `_export_sequence_diagram`, `_export_graphics`)
- Test: `tests/unit/exchange/test_exporter.py`

**Interfaces:**
- Consumes: `_safe_read`, `_collection_names` from Task 2.
- Produces: TableView documents may now include `"use_owner_scope": int` (new field, schema-compatible). Requirement documents no longer emit `"body"` (it was always None — the old read was dead code against a member pywin32 does not expose).

- [x] **Step 1: Write failing tests**

```python
class TestExportTableViewTyped:
    """The TableView exporter reads the method-shaped use_owner_scope member."""

    def test_emits_use_owner_scope_via_method(self) -> None:
        view = MagicMock()
        view.meta_class = "TableView"
        view.name = "SwPV09"
        view.include_descendants = 1
        view.get_use_owner_scope.return_value = 0
        view.get_scope.return_value = None
        view.get_content.return_value = ""
        view.stereotypes = []
        view.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(view)

        assert result is not None
        assert result["include_descendants"] == 1
        assert result["use_owner_scope"] == 0
        assert "content" not in result
        assert "scope" not in result


class TestExportRequirementTyped:
    """The Requirement exporter has no body member in pywin32 — never emits body."""

    def test_emits_requirement_id_only(self) -> None:
        requirement = MagicMock()
        requirement.meta_class = "Requirement"
        requirement.name = "swconfigreq_0"
        requirement.requirement_id = "REQ-1"
        requirement.body = "unused"  # MagicMock would answer any read; the typed code must not read it
        requirement.stereotypes = []
        requirement.all_tags = []
        exporter = _make_exporter()

        result = exporter._export_element(requirement)

        assert result is not None
        assert result["requirement_id"] == "REQ-1"
        assert "body" not in result
```

- [x] **Step 2: Run to verify failure**

Run: `pytest tests/unit/exchange/test_exporter.py::TestExportTableViewTyped tests/unit/exchange/test_exporter.py::TestExportRequirementTyped -v`
Expected: `TestExportTableViewTyped` FAIL (`use_owner_scope` key missing — old code reads a nonexistent property name string); `TestExportRequirementTyped` FAIL (`body` present — old code reads it via `_safe_prop` and MagicMock answers).

- [x] **Step 3: Implement**

Imports to add:

```python
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_element import IRPGraphElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_hyperlink import IRPHyperLink
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_requirement import IRPRequirement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart import IRPStatechart
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_view import IRPTableView
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_tag import IRPTag
```

Replace the methods:

```python
    def _export_statechart(self, element: IRPModelElement) -> Dict[str, object]:
        """Export a statechart shell (name/type/main-behavior flag)."""
        chart = cast(IRPStatechart, element)  # registry guarantees IRPStatechart
        spec: Dict[str, object] = {"name": chart.name, "type": "Statechart"}
        is_main = self._safe_read(lambda: chart.is_main_behavior)
        if is_main is not None:
            spec["is_main_behavior"] = bool(is_main)
        return spec

    def _export_requirement(self, element: IRPModelElement) -> Dict[str, object]:
        """Export a requirement's ID.

        The pywin32 interface exposes no ``body`` member on ``IRPRequirement``,
        so the document carries ``requirement_id`` only; requirement text lives
        in ``description`` (exported as a common field).
        """
        requirement = cast(IRPRequirement, element)  # registry guarantees IRPRequirement
        spec: Dict[str, object] = {"name": requirement.name, "type": "Requirement"}
        requirement_id = self._safe_read(lambda: requirement.requirement_id)
        if requirement_id:
            spec["requirement_id"] = requirement_id
        return spec

    def _export_tag(self, element: IRPModelElement) -> Dict[str, object]:
        tag = cast(IRPTag, element)  # registry guarantees IRPTag
        spec: Dict[str, object] = {"name": tag.name, "type": "Tag"}
        for key, read in (
            ("value", lambda: tag.value),
            ("multiplicity", lambda: tag.multiplicity),
            ("tag_meta_class", lambda: tag.tag_meta_class),
        ):
            value = self._scalar(self._safe_read(read))
            if value not in (None, ""):
                spec[key] = value
        base = self._safe_read(lambda: tag.base)
        base_name = self._scalar(self._safe_read(lambda: base.name)) if base is not None else None
        if base_name:
            spec["base"] = base_name
        from_profile = self._safe_read(lambda: tag.from_profile)
        profile_name = self._scalar(self._safe_read(lambda: from_profile.name)) if from_profile is not None else None
        if profile_name:
            spec["from_profile"] = profile_name
        return spec

    def _export_hyperlink(self, element: IRPModelElement) -> Dict[str, object]:
        link = cast(IRPHyperLink, element)  # registry guarantees IRPHyperLink
        spec: Dict[str, object] = {"name": link.name, "type": "HyperLink"}
        url = self._scalar(self._safe_read(lambda: link.url))
        if url:
            spec["url"] = url
        target = self._safe_read(lambda: link.target)
        target_name = self._scalar(self._safe_read(lambda: target.name)) if target is not None else None
        if target_name:
            spec["target"] = target_name
        return spec

    def _export_table_view(self, element: IRPModelElement) -> Dict[str, object]:
        view = cast(IRPTableView, element)  # registry guarantees IRPTableView
        spec: Dict[str, object] = {"name": view.name, "type": "TableView"}
        include_descendants = self._safe_read(lambda: view.include_descendants)
        if include_descendants is not None:
            spec["include_descendants"] = int(include_descendants)
        # ``use_owner_scope`` exists only as methods on the pywin32 surface.
        use_owner_scope = self._safe_read(view.get_use_owner_scope)
        if use_owner_scope is not None:
            spec["use_owner_scope"] = int(use_owner_scope)
        scope = self._safe_read(view.get_scope)
        names = self._collection_names(scope)
        if names:
            spec["scope"] = names
        content = self._safe_read(lambda: view.get_content("ASCII"))
        if isinstance(content, str) and content:
            spec["content"] = content
        return spec

    def _export_graphics(self, element: IRPModelElement) -> List[Dict[str, object]]:
        """Export one graphics entry per graphical element of a diagram."""
        diagram = cast(IRPDiagram, element)
        entries: List[Dict[str, object]] = []
        graphics = self._safe_read(lambda: diagram.graphical_elements)
        if graphics is None:
            return entries
        try:
            count = int(graphics.count)
            for index in range(1, count + 1):
                item = cast(IRPGraphElement, graphics.get_item(index))
                entry: Dict[str, object] = {"type": type(item).__name__}
                model = self._safe_read(lambda item=item: item.model_object)
                if model is not None:
                    name = self._scalar(self._safe_read(lambda model=model: model.name))
                    if name:
                        entry["model_element"] = name
                entries.append(entry)
        except Exception:
            pass
        return entries

    def _export_diagram(self, element: IRPModelElement, type_name: str) -> Dict[str, object]:
        diagram = cast(IRPDiagram, element)  # both diagram wrappers extend IRPDiagram
        spec: Dict[str, object] = {"name": diagram.name, "type": type_name}
        description = self._scalar(self._safe_read(lambda: diagram.description))
        if description:
            spec["description"] = description
        elements = self._safe_read(diagram.get_elements_in_diagram)  # bound method
        spec["elements"] = self._collection_names(elements)
        spec["graphics"] = self._export_graphics(diagram)
        return spec

    def _export_object_model_diagram(self, element: IRPModelElement) -> Dict[str, object]:
        return self._export_diagram(element, "ObjectModelDiagram")

    def _export_sequence_diagram(self, element: IRPModelElement) -> Dict[str, object]:
        return self._export_diagram(element, "SequenceDiagram")
```

- [x] **Step 4: Run the full exporter suite**

Run: `pytest tests/unit/exchange/test_exporter.py -q`
Expected: ALL PASS (the Task 2 signature migration is complete; `_safe_get`/`_safe_prop` now serve only Argument and Generalization).

- [x] **Step 5: Type-check the exporter**

Run: `mypy src/rhapsody_cli/exchange/exporter.py`
Expected: no errors. The `base.name` / `from_profile.name` reads type as `IRPTag.name` / `IRPProfile.name` — both resolve on `IRPModelElement`.

- [x] **Step 6: Commit**

```bash
git add src/rhapsody_cli/exchange/exporter.py tests/unit/exchange/test_exporter.py
git commit -m "refactor(exchange): type requirement/tag/hyperlink/tableview/diagram exporters"
```

---

### Task 6: Importer — common fields + structural appliers typed and guarded

**Files:**
- Modify: `src/rhapsody_cli/exchange/importer.py` (`_wire_element`, `_apply_operation_extras`, `_apply_attribute_extras`, `_apply_type_extras`, `_apply_object_extras`)
- Modify: `src/rhapsody_cli/exchange/core.py` (`_set_type_kind` typed, `find_or_create_type` cast)
- Test: `tests/unit/exchange/test_importer.py`

**Interfaces:**
- Consumes: registry invariant, `_warn`.
- Produces:
  - `_apply_operation_extras(self, operation: IRPOperation, spec: Dict[str, object]) -> None`
  - `_apply_attribute_extras(self, attribute: IRPAttribute, spec: Dict[str, object]) -> None`
  - `_apply_type_extras(self, type_element: IRPType, spec: Dict[str, object]) -> None`
  - `_apply_object_extras(self, obj: IRPInstance, spec: Dict[str, object]) -> None`
  - `_set_type_kind(self, type_element: IRPType, kind: str) -> None` on the helper.
  - Guard policy: rejected writes warn-and-skip (previously `operation.returns`/`operation.is_static` and friends could abort the whole import).

- [x] **Step 1: Extend the rejection fake and write failing guard tests**

In `tests/unit/exchange/test_importer.py`, extend `_UnsupportedFieldElement` so it rejects the Operation/Attribute member names:

```python
class _UnsupportedFieldElement:
    """Fake element whose COM surface rejects specific field assignments."""

    name = "limited"

    def __setattr__(self, key: str, value: object) -> None:
        if key in {"derived_class", "base_class", "visibility", "is_virtual", "multiplicity", "is_static", "returns", "type"}:
            raise AttributeError(f"object has no attribute '{key}'")
        object.__setattr__(self, key, value)
```

Add the tests (each test assigns an initialized stats payload first, because these appliers are exercised outside a full import run):

```python
class TestGuardedOperationExtras:
    """Rejected Operation field writes warn-and-skip instead of aborting (SWR_XCH_009)."""

    def test_rejected_return_type_warns_and_continues(self) -> None:
        classifier = MagicMock()
        classifier.name = "int"
        project = MagicMock()
        project.get_nested_elements.return_value = [classifier]
        importer = _make_importer()
        importer.project = cast("IRPProject", project)
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": []}
        operation = _UnsupportedFieldElement()

        importer._apply_operation_extras(cast("IRPOperation", operation), {"return_type": "int", "is_static": True})

        stats = importer.exchange_stats
        assert stats is not None
        assert any("is_static" in warning for warning in stats["warnings"])

    def test_rejected_is_static_warns_and_continues(self) -> None:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": []}
        operation = _UnsupportedFieldElement()

        importer._apply_operation_extras(cast("IRPOperation", operation), {"is_static": True})

        stats = importer.exchange_stats
        assert stats is not None
        assert any("is_static" in warning for warning in stats["warnings"])
```

(Each test assigns `exchange_stats` directly because the appliers are exercised outside a full `import_template` run.)

- [x] **Step 2: Run to verify failure**

Run: `pytest tests/unit/exchange/test_importer.py::TestGuardedOperationExtras -v`
Expected: FAIL/ERROR — `_apply_operation_extras` currently assigns `operation.is_static` directly, so `AttributeError` propagates out of the applier instead of being collected as a warning.

- [x] **Step 3: Implement**

Imports to add in `src/rhapsody_cli/exchange/importer.py`:

```python
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance import IRPInstance
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_operation import IRPOperation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_type import IRPType
```

Replace the four appliers:

```python
    def _apply_operation_extras(self, operation: IRPOperation, spec: Dict[str, object]) -> None:
        """Apply Operation-specific fields: return_type, is_static, arguments."""
        if "return_type" in spec:
            return_type = cast(str, spec["return_type"])
            classifier = self.resolve_classifier(return_type)
            if classifier is not None:
                try:
                    operation.returns = classifier
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set return_type on '%s' (%s); skipped", operation.name, exc)
            else:
                self._warn("Cannot resolve return_type '%s' for operation '%s'", return_type, operation.name)
        if "is_static" in spec:
            try:
                operation.is_static = cast(bool, spec["is_static"])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set is_static on '%s' (%s); skipped", operation.name, exc)
        for arg_spec in cast(List[Dict[str, object]], spec.get("arguments", [])):
            arg = self.find_or_create_argument(operation, cast(str, arg_spec["name"]))
            self._apply_argument_extras(arg, arg_spec)

    def _apply_attribute_extras(self, attribute: IRPAttribute, spec: Dict[str, object]) -> None:
        """Apply Attribute-specific fields: data_type, visibility, multiplicity, is_static."""
        if "data_type" in spec:
            data_type = cast(str, spec["data_type"])
            classifier = self.resolve_classifier(data_type)
            if classifier is not None:
                try:
                    attribute.type = classifier
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set data_type on '%s' (%s); skipped", attribute.name, exc)
            else:
                self._warn("Cannot resolve data_type '%s' for attribute '%s'", data_type, attribute.name)
        if "visibility" in spec:
            try:
                attribute.visibility = cast(str, spec["visibility"])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set visibility on '%s' (%s); skipped", attribute.name, exc)
        if "multiplicity" in spec:
            try:
                attribute.multiplicity = cast(str, spec["multiplicity"])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set multiplicity on '%s' (%s); skipped", attribute.name, exc)
        if "is_static" in spec:
            try:
                attribute.is_static = cast(bool, spec["is_static"])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set is_static on '%s' (%s); skipped", attribute.name, exc)

    def _apply_type_extras(self, type_element: IRPType, spec: Dict[str, object]) -> None:
        """Apply Type-specific fields: enumeration literals (kind already set in find_or_create_type)."""
        if spec.get("kind") == "Enumeration":
            for literal_spec in cast(List[Dict[str, object]], spec.get("literals", [])):
                literal = self.find_or_create_enumeration_literal(type_element, cast(str, literal_spec["name"]))
                self.apply_stereotypes(literal, cast(List[str], literal_spec.get("stereotypes", [])))
                self.apply_tags(literal, cast(Dict[str, str], literal_spec.get("tags", {})))

    def _apply_object_extras(self, obj: IRPInstance, spec: Dict[str, object]) -> None:
        """Apply Object-specific fields: classifier."""
        if "classifier" in spec:
            classifier_name = cast(str, spec["classifier"])
            classifier = self.resolve_classifier(classifier_name)
            if classifier is not None:
                try:
                    obj.of_class = classifier
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set classifier on '%s' (%s); skipped", obj.name, exc)
            else:
                self._warn("Cannot resolve classifier '%s' for object '%s'", classifier_name, obj.name)
```

Update `_wire_element`: the description assignment becomes direct and guarded, and the four structural branches cast at dispatch:

```python
        # Common properties
        self.apply_stereotypes(element, cast(List[str], spec.get("stereotypes", [])))
        self.apply_tags(element, cast(Dict[str, str], spec.get("tags", {})))
        if DESCRIPTION_KEY in spec:
            try:
                element.description = cast(str, spec[DESCRIPTION_KEY])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set description on '%s' (%s); skipped", element.name, exc)

        # Type-specific extras
        if element_type == "Operation":
            self._apply_operation_extras(cast(IRPOperation, element), spec)
        elif element_type == "Attribute":
            self._apply_attribute_extras(cast(IRPAttribute, element), spec)
        elif element_type == "Argument":
            self._apply_argument_extras(element, spec)
        elif element_type == "Type":
            self._apply_type_extras(cast(IRPType, element), spec)
        elif element_type == "Object":
            self._apply_object_extras(cast(IRPInstance, element), spec)
```

In `src/rhapsody_cli/exchange/core.py`, type the kind helper and cast at its single caller:

```python
    def _set_type_kind(self, type_element: IRPType, kind: str) -> None:
        """Set a Type's kind (Enumeration, Structure, Language, Typedef, Union)."""
        type_element.kind = kind
```

```python
        element = self._create_child(parent, "Type", name)
        if kind is not None:
            self._set_type_kind(cast(IRPType, element), kind)
        return element
```

Add to core.py imports:

```python
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_type import IRPType
```

- [x] **Step 4: Run the importer and core suites**

Run: `pytest tests/unit/exchange/test_importer.py tests/unit/exchange/test_core.py -q`
Expected: PASS. Existing applier tests keep passing (MagicMock serves typed reads/writes); if any existing test calls `_apply_attribute_extras(attr, ...)` etc. with a raw MagicMock, wrap the argument in `cast("IRPAttribute", attr)` (pattern already used in this file). If `test_core.py` calls `_set_type_kind` directly, cast its argument to `IRPType`.

- [x] **Step 5: Commit**

```bash
git add src/rhapsody_cli/exchange/core.py src/rhapsody_cli/exchange/importer.py tests/unit/exchange/test_importer.py tests/unit/exchange/test_core.py
git commit -m "refactor(exchange): guard and type structural importer appliers"
```

---

### Task 7: Importer — dependency, relation, port, event, reception appliers typed and guarded

**Files:**
- Modify: `src/rhapsody_cli/exchange/importer.py`
- Test: `tests/unit/exchange/test_importer.py`

**Interfaces:**
- Consumes: registry invariant, `_warn`, `_try_call`.
- Produces:
  - `_apply_dependency_extras(self, dependency: IRPDependency, spec: Dict[str, object], parent: IRPModelElement) -> None`
  - `_apply_relation_extras(self, relation: IRPRelation, spec: Dict[str, object], parent: IRPModelElement) -> None`
  - `_apply_port_extras(self, port: IRPPort, spec: Dict[str, object]) -> None`
  - `_apply_event_extras(self, event: IRPEvent, spec: Dict[str, object]) -> None`
  - `_apply_event_reception_extras(self, reception: IRPEventReception, spec: Dict[str, object]) -> None`

- [x] **Step 1: Update existing test call sites**

Tests `TestApplyRelationExtras`, `TestApplyPortExtras`, `TestApplyEventExtras`, `TestApplyEventReceptionExtras` pass `MagicMock()` elements. Wrap each element argument in the matching cast — `cast("IRPRelation", relation)`, `cast("IRPPort", port)`, `cast("IRPEvent", event)`, `cast("IRPEventReception", reception)` — and add the missing import at the top of the test file (`IRPDependency`, `IRPEvent`, `IRPEventReception`, `IRPRelation` are already imported; add `from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_port import IRPPort`).

- [x] **Step 2: Implement**

Imports to add to `src/rhapsody_cli/exchange/importer.py` (dedupe with existing):

```python
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_dependency import IRPDependency
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event import IRPEvent
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event_reception import IRPEventReception
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_port import IRPPort
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_relation import IRPRelation
```

Replace the appliers. Each field gets its own explicit guarded assignment (no loops over member names — the touched member must be a named identifier):

```python
    def _apply_dependency_extras(self, dependency: IRPDependency, spec: Dict[str, object], parent: IRPModelElement) -> None:
        """Apply Dependency-specific fields: source (parent) and target (depends_on)."""
        try:
            dependency.dependent = parent
        except (AttributeError, RhapsodyRuntimeException) as exc:
            self._warn("Cannot set dependency source on '%s' (%s); skipped", dependency.name, exc)
        if "depends_on" in spec:
            depends_on = cast(str, spec["depends_on"])
            target = self.resolve_classifier(depends_on)
            if target is not None:
                try:
                    dependency.depends_on = target
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set depends_on on '%s' (%s); skipped", dependency.name, exc)
            else:
                self._warn("Cannot resolve depends_on '%s' for dependency '%s'", depends_on, dependency.name)

    def _apply_relation_extras(self, relation: IRPRelation, spec: Dict[str, object], parent: IRPModelElement) -> None:
        """Apply Relation-specific fields: from (source), to (target), relation_type, multiplicity, etc."""
        if "from" in spec:
            from_name = cast(str, spec["from"])
            source = self.resolve_classifier(from_name)
            if source is None:
                self._warn("Cannot resolve from '%s' for relation '%s'; using parent", from_name, relation.name)
                source = parent
        else:
            source = parent
        try:
            relation.of_class = source
        except (AttributeError, RhapsodyRuntimeException) as exc:
            self._warn("Cannot set relation source on '%s' (%s); skipped", relation.name, exc)
        if "to" in spec:
            to_name = cast(str, spec["to"])
            target = self.resolve_classifier(to_name)
            if target is not None:
                try:
                    relation.other_class = target
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set relation target on '%s' (%s); skipped", relation.name, exc)
            else:
                self._warn("Cannot resolve to '%s' for relation '%s'", to_name, relation.name)
        if "relation_type" in spec:
            try:
                relation.relation_type = cast(str, spec["relation_type"])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set relation_type on '%s' (%s); skipped", relation.name, exc)
        if "multiplicity" in spec:
            try:
                relation.multiplicity = cast(str, spec["multiplicity"])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set multiplicity on '%s' (%s); skipped", relation.name, exc)
        if "is_navigable" in spec:
            try:
                relation.is_navigable = cast(bool, spec["is_navigable"])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set is_navigable on '%s' (%s); skipped", relation.name, exc)
        if "role" in spec:
            try:
                relation.relation_role_name = cast(str, spec["role"])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set role on '%s' (%s); skipped", relation.name, exc)
        if "visibility" in spec:
            self._warn(
                "pywin32 exposes IRPRelation.visibility read-only; skipped visibility for relation '%s'",
                relation.name,
            )

    def _apply_port_extras(self, port: IRPPort, spec: Dict[str, object]) -> None:
        """Apply Port-specific fields: is_behavioral, is_reversed, contract, provided/required_interfaces."""
        if "is_behavioral" in spec:
            try:
                port.is_behavioral = cast(bool, spec["is_behavioral"])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set is_behavioral on '%s' (%s); skipped", port.name, exc)
        if "is_reversed" in spec:
            try:
                port.is_reversed = cast(bool, spec["is_reversed"])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set is_reversed on '%s' (%s); skipped", port.name, exc)
        if "contract" in spec:
            contract_name = cast(str, spec["contract"])
            classifier = self.resolve_classifier(contract_name)
            if classifier is not None:
                try:
                    port.port_contract = classifier
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set contract on '%s' (%s); skipped", port.name, exc)
            else:
                self._warn("Cannot resolve contract '%s' for port '%s'", contract_name, port.name)
        for iface_name in cast(List[str], spec.get("provided_interfaces", [])):
            iface = self.resolve_classifier(iface_name)
            if iface is not None:
                self._try_call(f"add provided interface '{iface_name}'", partial(port.add_provided_interface, iface))
            else:
                self._warn("Cannot resolve provided_interface '%s' for port '%s'", iface_name, port.name)
        for iface_name in cast(List[str], spec.get("required_interfaces", [])):
            iface = self.resolve_classifier(iface_name)
            if iface is not None:
                self._try_call(f"add required interface '{iface_name}'", partial(port.add_required_interface, iface))
            else:
                self._warn("Cannot resolve required_interface '%s' for port '%s'", iface_name, port.name)

    def _apply_event_extras(self, event: IRPEvent, spec: Dict[str, object]) -> None:
        """Apply Event-specific fields: base_event, super_event."""
        if "base_event" in spec:
            base_event_name = cast(str, spec["base_event"])
            target = self.resolve_classifier(base_event_name)
            if target is not None:
                try:
                    event.base_event = target
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set base_event on '%s' (%s); skipped", event.name, exc)
            else:
                self._warn("Cannot resolve base_event '%s' for event '%s'", base_event_name, event.name)
        if "super_event" in spec:
            super_event_name = cast(str, spec["super_event"])
            target = self.resolve_classifier(super_event_name)
            if target is not None:
                try:
                    event.super_event = target
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set super_event on '%s' (%s); skipped", event.name, exc)
            else:
                self._warn("Cannot resolve super_event '%s' for event '%s'", super_event_name, event.name)

    def _apply_event_reception_extras(self, reception: IRPEventReception, spec: Dict[str, object]) -> None:
        """Apply EventReception-specific fields: event reference."""
        if "event" in spec:
            event_name = cast(str, spec["event"])
            target = self.resolve_classifier(event_name)
            if target is not None:
                try:
                    reception.set_event(target)
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set event '%s' on reception '%s' (%s); skipped", event_name, reception.name, exc)
            else:
                self._warn("Cannot resolve event '%s' for reception '%s'", event_name, reception.name)
```

Update the `_wire_element` dispatch branches:

```python
        elif element_type == "Dependency":
            self._apply_dependency_extras(cast(IRPDependency, element), spec, parent)
        elif element_type == "Generalization":
            self._apply_generalization_extras(element, spec, parent)
        elif element_type == "Relation":
            self._apply_relation_extras(cast(IRPRelation, element), spec, parent)
        elif element_type == "Port":
            self._apply_port_extras(cast(IRPPort, element), spec)
        elif element_type == "Event":
            self._apply_event_extras(cast(IRPEvent, element), spec)
        elif element_type == "EventReception":
            self._apply_event_reception_extras(cast(IRPEventReception, element), spec)
```

- [x] **Step 3: Run the importer suite**

Run: `pytest tests/unit/exchange/test_importer.py -q`
Expected: PASS (guard tests from Task 6 still pass; relation/port/event assertions unchanged — MagicMock still serves typed writes).

- [x] **Step 4: Commit**

```bash
git add src/rhapsody_cli/exchange/importer.py tests/unit/exchange/test_importer.py
git commit -m "refactor(exchange): guard and type relation/port/dependency/event appliers"
```

---

### Task 8: Importer — tag, hyperlink, table view, diagram, requirement, statechart; shrink `_set_field`

**Files:**
- Modify: `src/rhapsody_cli/exchange/importer.py` (`_apply_tag_extras`, `_apply_hyperlink_extras`, `_apply_table_view_extras`, `_apply_diagram_extras`, `_apply_requirement_extras`, NEW `_apply_statechart_extras`, `_wire_element`, `_set_field`)
- Test: `tests/unit/exchange/test_importer.py`

**Interfaces:**
- Consumes: registry invariant, `_warn`, `_try_call`, `self.app.create_new_collection() -> IRPCollection` (`RhapsodyApplication` extends `IRPApplication`).
- Produces:
  - NEW `_apply_statechart_extras(self, chart: IRPStatechart, spec: Dict[str, object]) -> None` — truthy `is_main_behavior` calls `chart.set_as_main_behavior()` (guarded).
  - `_apply_requirement_extras(self, requirement: IRPRequirement, spec) -> None` — `body` now warns (pywin32 exposes no body member) instead of raising AttributeError and aborting the import.
  - `_apply_table_view_extras(self, view: IRPTableView, spec) -> None` — `use_owner_scope` wired through the real `set_use_owner_scope(int)` method (previously silently never applied).
  - `_set_field` retains only the out-of-scope branches: `description`, `type`, `visibility`, `is_virtual`, `derived_class`, `base_class` (Argument + Generalization).

- [x] **Step 1: Write failing tests**

```python
class TestApplyStatechartExtras:
    """is_main_behavior=true promotes the statechart via setAsMainBehavior."""

    def test_main_behavior_calls_set_as_main_behavior(self) -> None:
        importer = _make_importer()
        chart = MagicMock()
        chart.name = "SwPV03"

        importer._apply_statechart_extras(cast("IRPStatechart", chart), {"is_main_behavior": True})

        chart.set_as_main_behavior.assert_called_once_with()

    def test_non_main_chart_does_nothing(self) -> None:
        importer = _make_importer()
        chart = MagicMock()
        chart.name = "other"

        importer._apply_statechart_extras(cast("IRPStatechart", chart), {"is_main_behavior": False})

        assert not chart.set_as_main_behavior.called


class TestApplyRequirementExtrasGuarded:
    """body warns (pywin32 has no IRPRequirement.body); requirement_id is guarded."""

    def test_body_warns_without_crashing(self) -> None:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": []}
        requirement = MagicMock()
        requirement.name = "swconfigreq_0"

        importer._apply_requirement_extras(cast("IRPRequirement", requirement), {"requirement_id": "REQ-1", "body": "text"})

        assert requirement.requirement_id == "REQ-1"
        stats = importer.exchange_stats
        assert stats is not None
        assert any("body" in warning for warning in stats["warnings"])


class TestApplyTableViewUseOwnerScope:
    """use_owner_scope goes through the real set_use_owner_scope method."""

    def test_use_owner_scope_is_applied_via_method(self) -> None:
        importer = _make_importer()
        view = MagicMock()
        view.name = "SwPV09"

        importer._apply_table_view_extras(cast("IRPTableView", view), {"include_descendants": 1, "use_owner_scope": 1})

        view.set_use_owner_scope.assert_called_once_with(1)


class TestApplyTagReadOnlyMembers:
    """base/from_profile are read-only in pywin32 — import warns instead of assigning."""

    def test_base_and_from_profile_warn(self) -> None:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": []}
        tag = MagicMock()
        tag.name = "InputPackage"

        importer._apply_tag_extras(cast("IRPTag", tag), {"base": "InputPackage", "from_profile": "CSW_Workbench"})

        stats = importer.exchange_stats
        assert stats is not None
        assert any("base" in warning for warning in stats["warnings"])
        assert any("from_profile" in warning for warning in stats["warnings"])
```

- [x] **Step 2: Run to verify failure**

Run: `pytest tests/unit/exchange/test_importer.py::TestApplyStatechartExtras tests/unit/exchange/test_importer.py::TestApplyRequirementExtrasGuarded tests/unit/exchange/test_importer.py::TestApplyTableViewUseOwnerScope tests/unit/exchange/test_importer.py::TestApplyTagReadOnlyMembers -v`
Expected: FAIL — `_apply_statechart_extras` does not exist (AttributeError); requirement `body` currently crashes with AttributeError; `set_use_owner_scope` is never called (old code assigns a nonexistent `use_owner_scope` property, which MagicMock silently accepts — the assertion on the method call fails); tag `base` path currently assigns through the generic helper without a read-only message.

- [x] **Step 3: Implement**

Imports to add to `src/rhapsody_cli/exchange/importer.py` (dedupe with existing):

```python
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_hyperlink import IRPHyperLink
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_requirement import IRPRequirement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart import IRPStatechart
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_view import IRPTableView
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_tag import IRPTag
```

New Statechart applier (add after `_apply_event_reception_extras`):

```python
    def _apply_statechart_extras(self, chart: IRPStatechart, spec: Dict[str, object]) -> None:
        """Apply Statechart-specific fields: main-behavior promotion.

        ``isMainBehavior`` is read-only in pywin32; the writable counterpart is
        the ``setAsMainBehavior`` method, exposed as ``set_as_main_behavior()``.
        """
        if spec.get("is_main_behavior"):
            self._try_call(f"promote statechart '{chart.name}' to main behavior", chart.set_as_main_behavior)
```

Replace the other appliers:

```python
    def _apply_requirement_extras(self, requirement: IRPRequirement, spec: Dict[str, object]) -> None:
        """Apply Requirement-specific fields: requirement_id (body is pywin32-unavailable)."""
        if "requirement_id" in spec:
            try:
                requirement.requirement_id = cast(str, spec["requirement_id"])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set requirement_id on '%s' (%s); skipped", requirement.name, exc)
        if "body" in spec:
            self._warn(
                "pywin32 exposes no IRPRequirement.body member; skipped body for requirement '%s'",
                requirement.name,
            )

    def _apply_tag_extras(self, tag: IRPTag, spec: Dict[str, object]) -> None:
        """Apply Tag-specific fields.

        ``value``/``multiplicity``/``tag_meta_class`` are writable. ``base`` and
        ``from_profile`` are read-only in the pywin32 interface, so those keys
        warn instead of assigning (the export side still reads them).
        """
        if "value" in spec:
            try:
                tag.value = cast(str, spec["value"])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set value on '%s' (%s); skipped", tag.name, exc)
        if "multiplicity" in spec:
            try:
                tag.multiplicity = cast(str, spec["multiplicity"])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set multiplicity on '%s' (%s); skipped", tag.name, exc)
        if "tag_meta_class" in spec:
            try:
                tag.tag_meta_class = cast(str, spec["tag_meta_class"])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set tag_meta_class on '%s' (%s); skipped", tag.name, exc)
        for key in ("base", "from_profile"):
            if key in spec:
                self._warn("pywin32 exposes IRPTag.%s read-only; skipped %s for tag '%s'", key, key, tag.name)

    def _apply_hyperlink_extras(self, link: IRPHyperLink, spec: Dict[str, object]) -> None:
        """Apply HyperLink-specific fields: url, target."""
        if "url" in spec:
            try:
                link.url = cast(str, spec["url"])
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set url on '%s' (%s); skipped", link.name, exc)
        if "target" in spec:
            target_name = cast(str, spec["target"])
            target = self.resolve_classifier(target_name)
            if target is None:
                self._warn("Cannot resolve target '%s' for hyperlink '%s'", target_name, link.name)
                return
            try:
                link.target = target
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set target on '%s' (%s); skipped", link.name, exc)

    def _apply_table_view_extras(self, view: IRPTableView, spec: Dict[str, object]) -> None:
        """Apply TableView-specific fields.

        ``use_owner_scope`` has no property on the pywin32 surface; it is read
        and written through the ``get/set_use_owner_scope`` methods.
        """
        if "include_descendants" in spec:
            try:
                view.include_descendants = int(cast(int, spec["include_descendants"]))
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set include_descendants on '%s' (%s); skipped", view.name, exc)
        if "use_owner_scope" in spec:
            try:
                view.set_use_owner_scope(int(cast(int, spec["use_owner_scope"])))
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set use_owner_scope on '%s' (%s); skipped", view.name, exc)
        scope_names = cast(List[str], spec.get("scope", []))
        if not scope_names:
            return
        try:
            view.set_use_owner_scope(0)
        except (AttributeError, RhapsodyRuntimeException) as exc:
            self._warn("Cannot reset use_owner_scope on '%s' (%s); skipped", view.name, exc)
        try:
            collection = self.app.create_new_collection()
        except Exception:
            self._warn("Cannot create scope collection for table view '%s'; skipped", view.name)
            return
        for name in scope_names:
            target = self.resolve_classifier(name)
            if target is not None:
                self._try_call(f"add table scope '{name}'", partial(collection.add_item, target))
        self._try_call(f"set table scope on '{view.name}'", partial(view.set_scope, collection))

    def _apply_diagram_extras(self, diagram: IRPModelElement, spec: Dict[str, object]) -> None:
        """Populate a diagram with resolved elements and restore graphics."""
        typed_diagram = cast(IRPDiagram, diagram)
        resolved = [
            resolved_element
            for name in cast(List[str], spec.get("elements", []))
            if (resolved_element := self.resolve_classifier(name)) is not None
        ]
        if resolved:
            try:
                elements = self.app.create_new_collection()
                relations = self.app.create_new_collection()
                for resolved_element in resolved:
                    elements.add_item(resolved_element)
                self._try_call(
                    f"populate diagram '{typed_diagram.name}'",
                    partial(typed_diagram.populate_diagram, elements, relations, "among"),
                )
            except Exception as exc:
                self._warn("Cannot populate diagram '%s' (%s); skipped", typed_diagram.name, exc)
        for graphic in cast(List[Dict[str, object]], spec.get("graphics", [])):
            graphic_name = graphic.get("model_element")
            if not graphic_name:
                continue
            name = str(graphic_name)
            model_element = self.resolve_classifier(name)
            if model_element is None:
                continue
            self._try_call(
                f"restore graphic for '{name}'",
                partial(typed_diagram.add_new_node_for_element, model_element, 20, 20, 80, 50),
            )
```

Update `_wire_element`: shrink `_set_field`'s role for description (already done in Task 6), add the Statechart branch, and cast the Tag/HyperLink/TableView branches:

```python
        elif element_type == "Statechart":
            self._apply_statechart_extras(cast(IRPStatechart, element), spec)
        elif element_type == "Requirement":
            self._apply_requirement_extras(cast(IRPRequirement, element), spec)
        elif element_type == "Tag":
            self._apply_tag_extras(cast(IRPTag, element), spec)
        elif element_type == "HyperLink":
            self._apply_hyperlink_extras(cast(IRPHyperLink, element), spec)
        elif element_type == "TableView":
            self._apply_table_view_extras(cast(IRPTableView, element), spec)
        elif element_type in ("ObjectModelDiagram", "SequenceDiagram"):
            self._apply_diagram_extras(element, spec)
```

Shrink `_set_field` to the out-of-scope branches:

```python
    def _set_field(self, element: IRPModelElement, field: str, value: Union[str, bool, int, IRPModelElement], description: str) -> None:
        """Assign an optional COM field with explicit named access; skip rejections.

        Legacy helper for the handlers outside the typed restructure scope
        (Generalization, Argument). In-scope handlers assign wrapper properties
        directly under their own guarded try/except blocks.
        """
        try:
            if field == "description":
                element.description = cast(str, value)
            elif field == "type":
                element.type = value  # type: ignore[attr-defined]
            elif field == "visibility":
                element.visibility = value  # type: ignore[attr-defined]
            elif field == "is_virtual":
                element.is_virtual = cast(bool, value)  # type: ignore[attr-defined]
            elif field == "derived_class":
                element.derived_class = cast(IRPModelElement, value)  # type: ignore[attr-defined]
            elif field == "base_class":
                element.base_class = cast(IRPModelElement, value)  # type: ignore[attr-defined]
            else:
                self._warn("Cannot set %s on '%s' (field '%s' has no named setter); skipped", description, element.name, field)
        except (AttributeError, RhapsodyRuntimeException) as exc:
            self._warn("Cannot set %s on '%s' (%s); skipped", description, element.name, exc)
```

`_apply_generalization_extras` and `_apply_argument_extras` stay exactly as they are (out of scope; still call `_set_field`). Update existing tests that asserted the removed behavior:
- Any Tag/HyperLink/TableView test funneling through `_set_field` must target the new typed applier or assert the read-only warning.
- The round-trip helper at the file bottom (`importer._apply_relation_extras(relation, ...)  # type: ignore[arg-type]`) becomes `importer._apply_relation_extras(cast("IRPRelation", relation), ...)`.

- [x] **Step 4: Run the full exchange suites**

Run: `pytest tests/unit/exchange/ -q`
Expected: ALL PASS.

- [x] **Step 5: Commit**

```bash
git add src/rhapsody_cli/exchange/importer.py tests/unit/exchange/test_importer.py
git commit -m "feat(exchange): wire statechart main-behavior and tableview use_owner_scope; type tag/hyperlink/requirement/diagram appliers"
```

---

### Task 9: Core package cast + full quality gate

**Files:**
- Modify: `src/rhapsody_cli/exchange/core.py` (`_collect_children`)
- Test: `tests/unit/exchange/test_core.py`

**Interfaces:**
- Produces: `_collect_children(self, container: IRPModelElement) -> List[IRPModelElement]` — unchanged signature; the package-globals branch uses `cast(IRPPackage, container)` + typed member access (registry guarantees `IRPPackage` for metaclass "Package").

- [x] **Step 1: Implement the `_collect_children` cast**

In `src/rhapsody_cli/exchange/core.py` (imports: add `from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage`):

```python
    def _collect_children(self, container: IRPModelElement) -> List[IRPModelElement]:
        """Collect all children of a container.

        For Package containers, merges get_nested_elements() with package-level
        globals (global_functions, global_variables, global_objects)
        since getNestedElements() excludes them.

        For other containers, returns list(get_nested_elements()).
        """
        try:
            children = list(container.get_nested_elements())
        except Exception:
            children = []
        if container.meta_class == "Package":
            package = cast(IRPPackage, container)  # registry guarantees IRPPackage
            for collection in (package.global_functions, package.global_variables, package.global_objects):
                try:
                    children.extend(collection)
                except Exception:
                    continue
        return children
```

- [x] **Step 2: Run core tests**

Run: `pytest tests/unit/exchange/test_core.py -q`
Expected: PASS (MagicMock packages still answer the typed member reads).

- [x] **Step 3: Forbidden-pattern audit**

Run: `rg -n "getattr\(|setattr\(|hasattr\(" src/rhapsody_cli/exchange/`
Expected remaining hits, all intentional:
- `exporter.py` `_safe_get`/`_safe_prop` bodies (legacy readers for Argument/Generalization and raw collection items) — the only getattr sites left.
- Nothing else. If `getattr(self, "exchange_stats", ...)` appears anywhere, Task 1 was incomplete — fix before proceeding.

- [x] **Step 4: Run the full CI gate**

Run: `scripts/ci-local.sh`
Expected: ruff clean, black clean, full-tree mypy `src/ tests/` clean, unit tests pass, integration collect-only passes.

If mypy flags test call sites passing `MagicMock` into typed parameters, wrap them in `cast("IRPRelation", mock)`-style casts (the pattern already used throughout `tests/unit/exchange/`). If black reformats, include the formatting in this commit.

- [x] **Step 5: Commit**

```bash
git add src/rhapsody_cli/exchange/core.py tests/unit/exchange/test_core.py
git commit -m "refactor(exchange): type the package-globals merge in _collect_children"
```

---

## Behavior changes shipped by this plan (intentional)

1. **Guard policy unified** — previously unguarded writes (`operation.returns`, `operation.is_static`, `dependency.dependent`/`depends_on`, `event.base_event`/`super_event`, `requirement.requirement_id`/`body`) were abort-prone → now warn-and-skip. (Argument writes remain unguarded — out of scope.)
2. **TableView `use_owner_scope` round-trips** — previously never applied on import (property-name write against a method-shaped member) and never exported (nonexistent property-name read); now the real `get_use_owner_scope`/`set_use_owner_scope` methods are used on both sides.
3. **Statechart `is_main_behavior` imports** — previously silently dropped (no Statechart wiring in `_wire_element`); now `set_as_main_behavior()` via the guarded funnel.
4. **Requirement `body`** — import previously crashed with AttributeError (pywin32 has no body member); now warns. Export previously emitted a dead always-None read; now omits the key entirely.
5. **Tag `base`/`from_profile`** — same net behavior (warn-and-skip on import) but now explicit static documentation instead of a runtime AttributeError.
6. **`_apply_diagram_extras`** — the silent `except Exception: pass` around population now warns (report-what-was-skipped contract).

## Explicitly out of scope (unchanged behavior)

- Argument, Generalization, EnumerationLiteral, Actor, UseCase, Constraint curated handlers and the generic (Comment & friends) path — no signature or policy changes; `_safe_get`/`_safe_prop`/`_set_field` remain for them.
- `RhapsodyModelHelper` find-or-create creators — metaclass strings are their contract.
- `schema.py`, `validation.py`, `document.py`, `yaml_utils.py`, both `actions/transfer/` action files.
