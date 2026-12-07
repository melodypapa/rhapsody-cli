# Software Requirements - YAML Import/Export

**Category:** YAML Import/Export
**Prefix:** SWR_XCH
**Source:** Extracted from docs/superpowers/specs/2026-07-19-yaml-import-export-design.md
**Last Validated:** 2026-07-19

---

## SWR_XCH_001: Export Command

**ID:** SWR_XCH_001
**Title:** root export command exports a package subtree or the project root
**Status:** Implemented
**Priority:** High
**Description:**
The root ``export`` command
- SHALL export the children of the resolved container to a YAML or JSON file. Without ``--path`` the container is the active project root; with ``--path`` it is that Package.
- SHALL accept ``--file <path>`` (required; ``-`` writes the document to stdout and omits the summary), ``--file-format {yaml,json}`` (default inferred from the extension) and ``--force``.
- SHALL refuse an existing output file without ``--force`` (exit code 2).
- SHALL connect to the active Rhapsody application via `_connect_app()`.
- SHALL delegate to `RhapsodyExporter(app=app).export(container)` to produce the document dict.
- SHALL write the dict via `RhapsodyYaml().write(args.file, data)`.
- SHALL emit a payload of `{file, scope_path, elements, skipped}`.
- SHALL wrap errors as `CliExecutionError` (no `sys.exit()` in the action) and log a success message via `self.logger.info(...)`.
**Implementation:** src/rhapsody_cli/actions/transfer/export.py:ExportAction
**Last Changed:** 2026-12-06

---

## SWR_XCH_002: Import Command

**ID:** SWR_XCH_002
**Title:** root import command imports a document into a package or the project root
**Status:** Implemented
**Priority:** High
**Description:**
The root ``import`` command
- SHALL import the elements of the document as children of the resolved container. Without ``--path`` the container is the active project root; with ``--path`` it is that Package.
- SHALL accept ``--file <path>`` (required; ``-`` reads stdin), ``--file-format {yaml,json}``, ``--dry-run``, ``--no-save``, ``--strict`` and ``--yes``.
- SHALL validate the whole document before anything is created (SWR_XCH_014); a malformed document raises `CliExecutionError` and leaves the model untouched.
- With ``--dry-run``, SHALL run the same validation, report the element counts per type at every depth and create nothing.
- SHALL delegate to `RhapsodyImporter(app=app).import_template(data, container)`, then call `app.save_all()` unless ``--no-save`` is given.
- SHALL emit a payload of `{file, target_path, created, found, skipped, warnings, unresolved, saved}`.
- With ``--strict``, SHALL fail (exit code 1) when any reference is unresolved.
- SHALL wrap errors as `CliExecutionError` (no `sys.exit()` in the action) and log a success message via `self.logger.info(...)`.
**Implementation:** src/rhapsody_cli/actions/transfer/importer.py:ImportAction
**Last Changed:** 2026-12-06

---

## SWR_XCH_003: Package Export Command (withdrawn)

**ID:** SWR_XCH_003
**Title:** package export command (withdrawn)
**Status:** Withdrawn
**Priority:** —
**Description:**
Withdrawn 2026-11-28: the `package export` subcommand was promoted to the root `export` command. The package-subtree scope it described — ``--path`` resolving a Package — is now part of SWR_XCH_001.
**Last Changed:** 2026-12-06

---

## SWR_XCH_004: Package Import Command (withdrawn)

**ID:** SWR_XCH_004
**Title:** package import command (withdrawn)
**Status:** Withdrawn
**Priority:** —
**Description:**
Withdrawn 2026-11-28: the `package import` subcommand was promoted to the root `import` command. The package-subtree scope it described is now part of SWR_XCH_002.
**Last Changed:** 2026-12-06

---

## SWR_XCH_005: YAML Schema (version 3)

**ID:** SWR_XCH_005
**Title:** YAML schema for round-tripping Rhapsody model structure
**Status:** Implemented
**Priority:** High
**Description:**
The exchange module
- SHALL define `ExchangeSchema.SCHEMA_VERSION = 3` as an integer constant in `exchange/schema.py`.
- SHALL define `MIN_SCHEMA_VERSION = 1` as the oldest importable format version.
- SHALL define key constants `ExchangeSchema.VERSION_KEY = "version"`, `ExchangeSchema.PROJECT_KEY = "project"`, `ExchangeSchema.RHAPSODY_MODEL_KEY = "rhapsody-model"` and the element-document keys `ExchangeSchema.NAME_KEY`, `ExchangeSchema.TYPE_KEY`, `ExchangeSchema.CHILDREN_KEY`, `ExchangeSchema.STEREOTYPES_KEY`, `ExchangeSchema.TAGS_KEY`, `ExchangeSchema.DESCRIPTION_KEY`.
- SHALL produce documents whose top-level mapping contains `version`, `project`, and `rhapsody-model` keys, and set `version: 3` in every exported file.
- SHALL set `project` to the project name obtained by walking the owner chain from the export container.
- SHALL set `rhapsody-model` to a list of element documents, one per top-level child.
- SHALL use the element's real `getMetaClass()` string as the `type` discriminator of every element document.
- SHALL accept any integer `version` in `[ExchangeSchema.MIN_SCHEMA_VERSION, ExchangeSchema.SCHEMA_VERSION]` on import and raise `CliExecutionError` on mismatch (message reports the accepted range).
- SHALL define `ExchangeSchema.CURATED_TYPES` (the 19 element types with a curated exporter and importer), `ExchangeSchema.EXCHANGE_TYPE_ALIASES` (live metaclasses a curated handler also covers: `Association`, `AssociationEnd`, `AssociationRole` → `Relation`; `Instance` → `Object`) and `ExchangeSchema.CREATION_META_CLASS` (`Relation` → `Association`), and expose `ExchangeSchema.normalize_type()` used by both directions.
- Version 1 covered 14 metaclasses; version 2 adds `Actor`, `UseCase`, `Statechart`, `Requirement` and `Constraint`; version 3 exchanges every metaclass (SWR_XCH_014).
**Implementation:** src/rhapsody_cli/exchange/schema.py
**Last Changed:** 2026-12-06

---

## SWR_XCH_006: Element Find-or-Create (RhapsodyModelHelper)

**ID:** SWR_XCH_006
**Title:** RhapsodyModelHelper provides find-or-create dispatch for 19 curated element types plus a generic creator
**Status:** Implemented
**Priority:** High
**Description:**
The `RhapsodyModelHelper` base class in `exchange/core.py`
- SHALL expose `find_or_create_<type>(parent, name)` methods for 19 curated element types: Package, Class, Operation, Argument, Attribute, Type, Object, EnumerationLiteral, Dependency, Generalization, Relation, Port, Event, EventReception, Actor, UseCase, Statechart, Requirement, Constraint.
- SHALL use `find_child_by_name(parent, meta_class, name)` to locate an existing child; return it if found (idempotent re-import). The lookup walks the same children the exporter writes (`_collect_children`, which includes a package's global functions, variables and objects) and compares exchange types.
- SHALL create the element through `_create_child(parent, meta_class, name)` — `add_new_aggr(meta_class, name)` — for most types, `add_global_function(name)` for operations on packages and `add_argument(name)` for arguments, and count it as `created` only after Rhapsody returns the element.
- SHALL raise `RhapsodyRuntimeException` when `addNewAggr` returns no element.
- SHALL sanitize package names by replacing spaces with underscores.
- SHALL create a Relation under the metaclass `Association` (`ExchangeSchema.CREATION_META_CLASS`) and an Object under the metaclass named by the document (`Object` or `Instance`).
- SHALL expose public `find_child_by_name` and `_set_type_kind` helpers (other internals are private).
**Implementation:** src/rhapsody_cli/exchange/core.py:RhapsodyModelHelper
**Last Changed:** 2026-12-06

---

## SWR_XCH_007: Stereotype and Tag Round-Trip

**ID:** SWR_XCH_007
**Title:** Stereotypes and tags round-trip via apply_stereotypes / apply_tags
**Status:** Planned
**Priority:** High
**Description:**
The `RhapsodyModelHelper` base class
- SHALL expose `apply_stereotypes(element, stereotypes_list)` that infers the element's meta type via `get_meta_class()` and calls `element.add_stereotype(name, meta_type)` for each entry.
- SHALL skip stereotypes that are already applied (idempotent — no duplicate add).
- SHALL expose `apply_tags(element, tags_dict)` that calls `element.set_property_value(key, val)` for each entry.
- SHALL apply stereotypes and tags to ALL element types including Argument and EnumerationLiteral (routed through `_process_element` / `_export_element`).
- SHALL export stereotypes as a list of names and tags as a dict of name→string via `RhapsodyExporter._export_stereotypes` / `_export_tags`.
- SHALL export tags by enumerating `element.all_tags` and reading each tag's `name` and pywin32 `value` property (`IRPTag` exposes no `getValue`), and skip malformed tags with a warning during export (best-effort).
- SHALL export and re-apply the element `description` as a common field of every element document, curated or generic (SWR_XCH_014).
**Implementation:** src/rhapsody_cli/exchange/core.py:RhapsodyModelHelper (apply_stereotypes, apply_tags); src/rhapsody_cli/exchange/exporter.py:RhapsodyExporter (_export_stereotypes, _export_tags)
**Last Changed:** 2026-12-06

---

## SWR_XCH_008: Core Type-Specific Fields

**ID:** SWR_XCH_008
**Title:** Type-specific YAML fields for 8 core element types
**Status:** Planned
**Priority:** High
**Description:**
The importer and exporter SHALL round-trip the following type-specific fields:
- `Operation`: `return_type` (string, optional), `arguments` (list of Argument specs), `is_static` (bool, optional), `visibility` (string, optional).
- `Argument`: `direction` (string, optional — in/out/inout), `type` (string, optional — type name).
- `Attribute`: `type` (string, optional), `visibility` (string, optional), `multiplicity` (string, optional), `is_static` (bool, optional), `default_value` (string, optional).
- `Type`: `kind` (string — sets via `set_kind()`), `literals` (list of EnumerationLiteral specs, only when kind=Enumeration).
- `Object`: `classifier` (string, optional — class name to instantiate).
- `Class`: `is_abstract` (bool, optional), `is_active` (bool, optional), `is_final` (bool, optional), `visibility` (string, optional).
- `Package`: `children` (list of nested element specs).
- `EnumerationLiteral`: no type-specific fields (only common name/stereotypes/tags).
The importer SHALL use `_apply_<type>_extras` methods to set these fields; the exporter SHALL use `_export_<type>` methods to serialize them.
**Implementation:** src/rhapsody_cli/exchange/importer.py:RhapsodyImporter (_apply_*_extras); src/rhapsody_cli/exchange/exporter.py:RhapsodyExporter (_export_*)
**Last Changed:** 2026-07-19

---

## SWR_XCH_009: Error Handling and Skip-on-Unsupported

**ID:** SWR_XCH_009
**Title:** Skip unsupported element types and missing references with warnings
**Status:** Planned
**Priority:** High
**Description:**
The exchange module
- SHALL export every metaclass. An element that cannot be read is recorded in `exchange_stats['skipped']` (name, metaclass, error) with a WARNING log and the export continues.
- SHALL report an element Rhapsody refuses to create (`RhapsodyRuntimeException`, or no element returned): the element and its nested specs are counted in `skipped`, a WARNING is logged, and the siblings are still processed.
- SHALL reject a malformed document (bad version, missing or non-string `name`/`type`, malformed `children`/`stereotypes`/`tags`/`description`) with `CliExecutionError` before any element is created.
- SHALL skip missing type references (e.g. `data_type: "UnknownType"`) with a WARNING; the element is still created without the type set.
- SHALL skip missing relation targets (`to`, `base_class`, `depends_on`) with a WARNING; the relation/dependency/generalization is still created without the link.
- SHALL skip missing port contract / interface names with a WARNING; the port is still created.
- SHALL skip missing event references (`event`, `base_event`, `super_event`) with a WARNING; the reception/event is still created.
- SHALL raise `CliExecutionError` on schema version mismatch (with expected vs. actual version in the message).
- SHALL raise `CliExecutionError` on invalid YAML syntax, missing input file, or unwritable output file (via `RhapsodyYaml`).
- SHALL NOT call `sys.exit()` anywhere in the exchange module or actions.
**Implementation:** src/rhapsody_cli/exchange/importer.py, src/rhapsody_cli/exchange/exporter.py, src/rhapsody_cli/exchange/yaml_utils.py
**Last Changed:** 2026-12-06

---

## SWR_XCH_010: Reusable Model Manipulation API

**ID:** SWR_XCH_010
**Title:** RhapsodyModelHelper exposes reusable find/create/apply/resolve helpers
**Status:** Planned
**Priority:** Medium
**Description:**
The `RhapsodyModelHelper` base class
- SHALL expose `find_child_by_name(parent, name) -> Optional[IRPModelElement]` (PUBLIC) that iterates `parent.get_nested_elements()` and returns the first child whose `get_name()` matches, else `None`.
- SHALL expose `_set_type_kind(type_element, kind) -> None` (PRIVATE) that calls `type_element.set_kind(kind)` with try/except.
- SHALL expose `apply_stereotypes(element, stereotypes)` and `apply_tags(element, tags)` (PUBLIC).
- SHALL expose `resolve_classifier(name) -> Optional[IRPModelElement]` (PUBLIC) that recursively searches the project for a classifier by name.
- SHALL expose `get_classifier_name(classifier) -> Optional[str]` (PUBLIC) — None-safe wrapper around `classifier.get_name()`.
- SHALL expose private helpers `_collect_children(container)`, `_get_project_name(element)`, `_wrap_if_needed(element)`.
- SHALL be subclassed by `RhapsodyImporter` and `RhapsodyExporter`; the base class itself SHALL NOT perform YAML I/O.
**Implementation:** src/rhapsody_cli/exchange/core.py:RhapsodyModelHelper
**Last Changed:** 2026-07-19

---

## SWR_XCH_011: Relations Round-Trip

**ID:** SWR_XCH_011
**Title:** Dependency, Generalization, and Relation round-trip with source/target wiring
**Status:** Planned
**Priority:** High
**Description:**
The exchange module SHALL round-trip relation elements:
- `Dependency`: `from` (string, source classifier name), `to` (string, target classifier name), `stereotypes`, `tags`.
- `Generalization`: `subtype` (string, derived classifier name), `superclass` (string, base classifier name), `stereotypes`, `tags`.
- `Relation`: `from` (string), `to` (string), `relation_type` (string — one of "Association", "Aggregation", "Composition"), `multiplicity` (string, optional), `role` (string, optional), `visibility` (string, optional), `is_navigable` (bool, optional), `is_virtual` (bool, optional), `stereotypes`, `tags`.
The importer SHALL create the relation via `find_or_create_<type>(parent, name)` then wire source/target via `set_from()`/`set_to()` (Dependency, Relation) or `set_from()`/`set_to()` (Generalization) using classifiers resolved via `resolve_classifier(name)`.
The exporter SHALL serialize `from`/`to` via `get_from().get_name()` / `get_to().get_name()` and `relation_type` via `get_relation_type()`.
Missing references SHALL be skipped with a WARNING (per SWR_XCH_009).
**Implementation:** src/rhapsody_cli/exchange/importer.py:_apply_dependency_extras, _apply_generalization_extras, _apply_relation_extras; src/rhapsody_cli/exchange/exporter.py:_export_dependency, _export_generalization, _export_relation
**Last Changed:** 2026-07-19

---

## SWR_XCH_012: Ports Round-Trip

**ID:** SWR_XCH_012
**Title:** Port round-trip with interfaces and contract
**Status:** Planned
**Priority:** High
**Description:**
The exchange module SHALL round-trip `Port` elements with the following fields:
- `is_behavioral` (bool, optional) — set via `set_is_behavioral(1/0)`.
- `is_reversed` (bool, optional) — set via `set_is_reversed(1/0)`.
- `contract` (string, optional) — interface name resolved via `resolve_classifier(name)` and set via `set_contract(interface)`.
- `provided_interfaces` (list of strings, optional) — each resolved via `resolve_classifier(name)` and added via `add_provided_interface(interface)`.
- `required_interfaces` (list of strings, optional) — each resolved via `resolve_classifier(name)` and added via `add_required_interface(interface)`.
- `stereotypes`, `tags` (common fields).
The exporter SHALL serialize these fields via the corresponding getters; missing references SHALL be skipped with a WARNING (per SWR_XCH_009).
**Implementation:** src/rhapsody_cli/exchange/importer.py:_apply_port_extras; src/rhapsody_cli/exchange/exporter.py:_export_port
**Last Changed:** 2026-07-19

---

## SWR_XCH_013: Events and EventReceptions Round-Trip

**ID:** SWR_XCH_013
**Title:** Event and EventReception round-trip with event references
**Status:** Planned
**Priority:** High
**Description:**
The exchange module SHALL round-trip `Event` and `EventReception` elements:
- `Event`: `base_event` (string, optional — name of parent event), `super_event` (string, optional — name of super event), `stereotypes`, `tags`.
- `EventReception`: `event` (string, optional — name of referenced event, set via `set_event(event_element)` after resolution), `stereotypes`, `tags`.
The importer SHALL resolve event references via `resolve_classifier(name)`; missing references SHALL be skipped with a WARNING (per SWR_XCH_009).
The exporter SHALL serialize these fields via the corresponding getters (None-safe).
**Implementation:** src/rhapsody_cli/exchange/importer.py:_apply_event_extras, _apply_event_reception_extras; src/rhapsody_cli/exchange/exporter.py:_export_event, _export_event_reception
**Last Changed:** 2026-07-19

---

## SWR_XCH_014: Generic Element Exchange

**ID:** SWR_XCH_014
**Title:** Every metaclass is exchanged; curated types keep their type-specific fields
**Status:** Implemented
**Priority:** High
**Description:**
The exchange module
- SHALL dispatch both directions on the element's exchange type: `ExchangeSchema.normalize_type(type)` in `ExchangeSchema.CURATED_TYPES` selects the curated handler, anything else the generic path.
- SHALL export an element without a curated exporter as `name`, `type` and nested `children`, plus the common fields `stereotypes`, `tags` and `description`.
- SHALL write `type` as the element's real metaclass for curated and generic elements alike.
- SHALL import an element whose `type` has no curated creator by find-or-create: an existing child with the same metaclass and name is reused, otherwise `addNewAggr(type, name)` creates it under its parent in the document.
- SHALL recurse into `children` under every element type, not only a fixed list of containers.
- SHALL apply `stereotypes`, `tags` and `description` to every element, and run the type-specific wiring only for curated types.
- SHALL keep the exporter dispatch table and the importer dispatch in step with `ExchangeSchema.CURATED_TYPES`.
**Implementation:** src/rhapsody_cli/exchange/exporter.py:RhapsodyExporter._export_element; src/rhapsody_cli/exchange/importer.py:RhapsodyImporter._create_element, _create_generic; src/rhapsody_cli/exchange/schema.py
**Last Changed:** 2026-12-06

---

## SWR_XCH_015: Diagram Exchange Order and Graphical Geometry

**ID:** SWR_XCH_015
**Title:** Diagrams are imported last and graphical node geometry round-trips
**Status:** Implemented
**Priority:** High
**Description:**
The exchange module
- SHALL detect diagram specs by `type`: `ObjectModelDiagram`, `SequenceDiagram`, or a metaclass ending in `Diagram`, excluding bare `Diagram` and helper classes such as `DiagramView` and `DiagramElement`.
- SHALL create and wire all non-diagram specs at every depth before creating or wiring any diagram, regardless of document order, so referenced classes and objects exist first.
- SHALL delete an existing same-named diagram of the same metaclass under the same owner before creating the replacement; a deletion failure SHALL warn, count the subtree skipped and create nothing.
- SHALL export `Position`, `Width` and `Height` as an optional `geometry` mapping with integer `x`, `y`, `width` and `height` on each `graphics` entry; unreadable values SHALL omit `geometry`.
- SHALL import `geometry` into `addNewNodeForElement(element, x, y, width, height)`, falling back to `20, 20, 80, 50` when absent and warning once when malformed.
- SHALL skip `populateDiagram` when a diagram has geometry entries, so automatic layout does not duplicate the restored nodes.
- SHALL keep `ExchangeSchema.SCHEMA_VERSION = 3`; `geometry` is additive and optional.
**Implementation:** src/rhapsody_cli/exchange/importer.py:RhapsodyImporter.import_template, _create_tree, _apply_diagram_extras; src/rhapsody_cli/exchange/exporter.py:RhapsodyExporter._export_graphics; src/rhapsody_cli/exchange/schema.py:ExchangeSchema.is_diagram_type
**Last Changed:** 2026-12-07
