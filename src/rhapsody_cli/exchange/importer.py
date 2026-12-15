"""RhapsodyImporter: YAML dict -> Rhapsody model.
from typing import Optional

SWR_XCH_002: Import Command (root ``import``)
SWR_XCH_006: Element Find-or-Create (uses RhapsodyModelHelper)
SWR_XCH_008: Core Type-Specific Fields
SWR_XCH_009: Error Handling and Skip-on-Unsupported
SWR_XCH_014: Generic Element Exchange
SWR_XCH_015: Diagram exchange order and graphical geometry
"""

from functools import partial
from typing import Callable, Dict, List, Optional, Set, Tuple, TypedDict, TypeVar, cast

from rhapsody_cli.exceptions import RhapsodyRuntimeException
from rhapsody_cli.exchange.core import RhapsodyModelHelper
from rhapsody_cli.exchange.schema import ExchangeSchema
from rhapsody_cli.exchange.validation import ExchangeDocumentValidator
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_argument import IRPArgument
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_dependency import IRPDependency
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event import IRPEvent
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event_reception import IRPEventReception
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_generalization import IRPGeneralization
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_element import IRPGraphElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_hyperlink import IRPHyperLink
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance import IRPInstance
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_operation import IRPOperation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_port import IRPPort
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_relation import IRPRelation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_requirement import IRPRequirement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart import IRPStatechart
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_view import IRPTableView
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_tag import IRPTag
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_type import IRPType

# (owning container, element document, found/created element — None when skipped,
# created flag — False when the element already existed)
_Triple = Tuple[IRPModelElement, Dict[str, object], Optional[IRPModelElement], bool]
_DeferredInterface = Tuple[IRPPort, IRPClass, str, bool]
_DeferredClassifier = Tuple[IRPInstance, IRPClassifier, str]
_DeferredContract = Tuple[IRPPort, IRPClass, str]
_DiagramTask = Tuple[IRPModelElement, Dict[str, object]]

_T = TypeVar("_T")


class _ImportStats(TypedDict):
    """Import fidelity summary (command output only)."""

    created: int
    found: int
    skipped: int
    filled: int
    warnings: List[str]
    unresolved: List[Dict[str, str]]


class RhapsodyImporter(RhapsodyModelHelper):
    """Imports a YAML dict into a Rhapsody model container.

    Each element spec is processed via _process_element, which dispatches
    to find_or_create_<type>, applies common properties (stereotypes, tags),
    then applies type-specific extras and recurses into children.
    """

    #: Initialized by import_template; None outside a full import (log-only warnings).
    exchange_stats: Optional[_ImportStats] = None

    #: Interface adds Rhapsody rejects until the wiring pass ends are retried there.
    _deferred_interfaces: List[_DeferredInterface] = []
    #: Classifier/contract writes rejected during wiring are retried in the final pass.
    _deferred_classifiers: List[_DeferredClassifier] = []
    _deferred_contracts: List[_DeferredContract] = []

    #: Document project name; references to it are container metadata, not elements.
    _document_project_name: str = ""

    #: Set by _wire_element; merge tallies only fill writes on pre-existing elements.
    _wiring_created: bool = True

    #: Progress counters (set by import_template; 0 outside a full import).
    _progress_total: int = 0
    _progress_top_total: int = 0
    _progress_top_done: int = 0

    #: Wiring semantics: "apply" overwrites fields and replaces matching diagrams
    #: (legacy behavior); "merge" keeps live values and only fills gaps.
    #: Class default is "apply" so direct API users keep legacy semantics; the
    #: CLI selects merge behavior; direct API users retain legacy apply semantics.
    import_mode: str = "apply"

    def import_template(self, data: Dict[str, object], root_element: IRPModelElement) -> _ImportStats:
        """Import elements from data['rhapsody-model'] as children of root_element.

        The document is validated before anything is created, so a malformed
        spec never leaves a half-imported model behind.

        Two-phase (Task 10c): phase 1 creates the whole structure in file
        order; phase 2 applies the type-specific reference wiring — by then
        every name the file declares exists, so forward references (a Type
        declared after the Operation using it) bind instead of silently
        dropping.

        Args:
            data: Parsed YAML dict (must have version and rhapsody-model keys).
            root_element: Container to import into (project root or package).

        Returns:
            An _ImportStats dict: ``created``, ``found``, ``skipped`` counts,
            the collected ``warnings`` list, and ``unresolved`` references.

        Raises:
            CliExecutionError: If the schema version does not match ExchangeSchema.SCHEMA_VERSION
                or an element document is malformed.
        """
        ExchangeDocumentValidator.validate_document(data)
        project_name = data.get(ExchangeSchema.PROJECT_KEY)
        self._document_project_name = str(project_name) if isinstance(project_name, str) else ""
        self.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        self._deferred_interfaces = []
        self._deferred_classifiers = []
        self._deferred_contracts = []
        self.project = root_element  # type: ignore[assignment]
        triples: List[_Triple] = []
        diagrams: List[_DiagramTask] = []
        top_specs = cast(List[Dict[str, object]], data.get(ExchangeSchema.RHAPSODY_MODEL_KEY, []))
        self._progress_total = sum(ExchangeDocumentValidator.count_elements(spec) for spec in top_specs)
        self._progress_top_total = len(top_specs)
        self._progress_top_done = 0
        for spec in top_specs:
            self._create_tree(root_element, spec, triples, diagrams, top_level=True)
        for parent, spec, element, created in triples:
            self._wire_element(parent, spec, element, created)
        for port, iface, name, provided in self._deferred_interfaces:
            call = partial(port.add_provided_interface if provided else port.add_required_interface, iface)
            self._try_call(f"add {'provided' if provided else 'required'} interface '{name}'", call)
        for obj, classifier, name in self._deferred_classifiers:
            self._try_call(f"set classifier '{name}' on '{obj.name}'", partial(self._assign_classifier, obj, classifier))
        for port, classifier, name in self._deferred_contracts:
            self._try_call(f"set contract '{name}' on '{port.name}'", partial(self._assign_contract, port, classifier))
        self._flush_diagrams(diagrams, triples)
        self._deferred_interfaces = []
        self._deferred_classifiers = []
        self._deferred_contracts = []
        return self.exchange_stats

    def _warn(self, message: str, *args: object) -> None:
        """Log a warning and collect it into the import stats payload.

        Degrades to log-only when called outside a full import (no stats).
        """
        self.logger.warning(message, *args)
        if self.exchange_stats is not None:
            self.exchange_stats["warnings"].append(str(message) % args if args else str(message))

    def _record(self, created: bool) -> None:
        """Count created-vs-found for the exchange stats (importer hook)."""
        if self.exchange_stats is not None:
            self.exchange_stats["created" if created else "found"] += 1

    def _read_current(self, read: Callable[[], "_T"]) -> Optional["_T"]:
        """Read one live value for the merge gate; unreadable counts as unset."""
        try:
            return read()
        except (AttributeError, RhapsodyRuntimeException):
            return None

    def _should_fill(self, current: object) -> bool:
        """Merge gate for plain fields: apply always writes; merge writes only when live is unset."""
        if self.import_mode != "merge":
            return True
        if current is None or current == "":
            self._tally_fill()
            return True
        return False

    def _should_fill_bool(self, current: object, value: object) -> bool:
        """Merge gate for bool fields: upgrade-only (False is the unset state)."""
        if self.import_mode != "merge":
            return True
        if value is not True:
            return False
        if not current:
            self._tally_fill()
            return True
        return False

    def _tally_fill(self) -> None:
        """Count one gate-opened write on a pre-existing element (merge mode only)."""
        if self.import_mode == "merge" and not self._wiring_created and self.exchange_stats is not None:
            self.exchange_stats["filled"] += 1

    def apply_tags(self, element: IRPModelElement, tags: Dict[str, str]) -> None:
        """Apply tags one by one, so one rejected key cannot abort the import.

        Mirrors the Java helper ``setModelElementTagVaue``: resolve the tag
        with ``getTag`` and write it with ``setTagValue``. When ``getTag``
        returns null the tag is not defined on this element in the target
        model, so the write is skipped silently; relying on
        ``setPropertyValue`` for a bare tag name answers
        ``OLE_E_ENUM_NOMORE (0x80040002)``. Keys may be full ``::`` paths from
        the source document; only their leaf name is needed for ``getTag``.
        """
        for key, value in tags.items():
            name = key.split("::")[-1]
            try:
                tag = element.get_tag(name)
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot resolve tag '%s' on '%s' (%s); skipped", key, element.name, exc)
                continue
            if tag is None:
                continue
            if self.import_mode == "merge":
                try:
                    current_value = tag.value
                except (AttributeError, RhapsodyRuntimeException):
                    current_value = None
                if current_value not in (None, ""):
                    continue  # live tag value wins (spec §3)
            try:
                element.set_tag_value(tag, str(value))
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set tag '%s' on '%s' (%s); skipped", key, element.name, exc)

    def apply_stereotypes(self, element: IRPModelElement, stereotypes: List[str]) -> None:
        """Apply stereotypes one by one, so one rejection cannot abort the import.

        Rhapsody rejects ``addStereotype`` when the stereotype is not defined
        for the element's metaclass in the target project (for example a
        profile that is not applied there). The element stays valid, so warn
        and keep going; rejections land in the stats ``warnings`` payload.
        """
        if not stereotypes:
            return
        meta_type = element.meta_class
        already_applied = set()
        try:
            existing = element.stereotypes
            for st in existing:
                try:
                    already_applied.add(st.name)
                except Exception:
                    continue
        except Exception:
            # Existing stereotypes unreadable: treat as none applied (defensive).
            already_applied = set()
        for name in stereotypes:
            if name in already_applied:
                continue
            try:
                element.add_stereotype(name, meta_type)
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot apply stereotype '%s' on '%s' (%s); skipped", name, element.name, exc)

    def _try_call(self, description: str, call: Callable[[], object]) -> None:
        """Run an optional COM call, warning and skipping when the server rejects it."""
        try:
            call()
        except (AttributeError, RhapsodyRuntimeException) as exc:
            self._warn("Cannot %s (%s); skipped", description, exc)

    @staticmethod
    def _assign_classifier(obj: IRPInstance, classifier: IRPClassifier) -> None:
        """Write the Object's other-class reference used for composition parts."""
        obj.other_class = classifier

    @staticmethod
    def _assign_contract(port: IRPPort, classifier: IRPClass) -> None:
        """Write a Port contract (kept as a method for the deferred pass)."""
        port.port_contract = classifier

    def _defer_interface_add(self, port: IRPPort, iface: IRPClass, name: str, provided: bool) -> None:
        """Add an interface now, or defer it to the retry pass after wiring.

        Rhapsody rejects interface adds while the referenced Class has just
        been created in the same import; the same call succeeds once the
        wiring pass has finished.
        """
        try:
            if provided:
                port.add_provided_interface(iface)
            else:
                port.add_required_interface(iface)
        except (AttributeError, RhapsodyRuntimeException):
            self._deferred_interfaces.append((port, iface, name, provided))

    def _has_element_named(self, collection: IRPCollection, name: str) -> bool:
        """Check a 1-based COM collection for an element with the given name."""
        try:
            for index in range(1, collection.count + 1):
                if collection.get_item(index).name == name:
                    return True
        except (AttributeError, RhapsodyRuntimeException):
            return False
        return False

    def resolve_classifier(self, name: str, meta_class: Optional[str] = None) -> Optional[IRPModelElement]:
        """Resolve a classifier by name, recording misses in the stats payload.

        Overrides the helper so every reference site (return_type, data_type,
        relations, ports, …) reports unresolved names instead of only logging.
        The metaclass preference (Package/Class name collisions) is inherited.
        The document's project name is container metadata, not an element
        reference, so it is ignored rather than reported as unresolved.
        """
        if self._document_project_name and name == self._document_project_name:
            return None
        element = super().resolve_classifier(name, meta_class)
        if element is None:
            if self.exchange_stats is not None:
                self.exchange_stats["unresolved"].append({"name": name})
        return element

    def _create_tree(self, parent: IRPModelElement, spec: Dict[str, object], triples: "List[_Triple]", diagrams: "Optional[List[_DiagramTask]]" = None, top_level: bool = False) -> None:
        """Phase 1: create non-diagram elements; queue diagrams for the last pass."""
        if diagrams is None:
            diagrams = []
        if ExchangeSchema.is_diagram_type(cast(str, spec.get(ExchangeSchema.TYPE_KEY, ""))):
            diagrams.append((parent, spec))
            return
        created_before = self.exchange_stats["created"] if self.exchange_stats is not None else 0
        found_before = self.exchange_stats["found"] if self.exchange_stats is not None else 0
        try:
            element = self._create_element(parent, spec)
        except RhapsodyRuntimeException as exc:
            # Rhapsody refused this type under this container: report it, drop
            # its subtree and keep importing the siblings.
            self._skip(parent, spec, exc)
            triples.append((parent, spec, None, False))
            return
        created = not (self.exchange_stats is not None and self.exchange_stats["found"] > found_before and self.exchange_stats["created"] == created_before)
        triples.append((parent, spec, element, created))
        if top_level:
            self._progress_top_done += 1
            done_elements = 0
            if self.exchange_stats is not None:
                done_elements = self.exchange_stats["created"] + self.exchange_stats["found"]
            self.logger.info(
                "Processing %d/%d top-level (%d/%d elements): %s %s",
                self._progress_top_done,
                self._progress_top_total,
                done_elements,
                self._progress_total,
                spec.get(ExchangeSchema.TYPE_KEY),
                spec.get(ExchangeSchema.NAME_KEY),
            )
        for child_spec in cast(List[Dict[str, object]], spec.get(ExchangeSchema.CHILDREN_KEY, [])):
            self._create_tree(element, child_spec, triples, diagrams)

    def _flush_diagrams(self, diagrams: List[_DiagramTask], triples: "List[_Triple]") -> None:
        """Last import pass: merge or replace diagrams, then create and wire new ones."""
        while diagrams:
            parent, spec = diagrams.pop(0)
            element_type = cast(str, spec[ExchangeSchema.TYPE_KEY])
            name = cast(str, spec[ExchangeSchema.NAME_KEY])
            try:
                existing = self.find_child_by_name(parent, element_type, name)
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._skip(parent, spec, exc)
                continue
            if existing is not None and self.import_mode == "merge":
                # Merge mode: the live diagram stays; wiring fills missing nodes.
                self._record(False)
                triples.append((parent, spec, existing, False))
                self._wire_element(parent, spec, existing, False)
                continue
            if existing is not None:
                try:
                    existing.delete_from_project()
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._skip(parent, spec, exc)
                    continue
            try:
                element = self._create_element(parent, spec)
            except RhapsodyRuntimeException as exc:
                self._skip(parent, spec, exc)
                triples.append((parent, spec, None, False))
                continue
            start = len(triples)
            triples.append((parent, spec, element, True))
            for child_spec in cast(List[Dict[str, object]], spec.get(ExchangeSchema.CHILDREN_KEY, [])):
                self._create_tree(element, child_spec, triples, diagrams)
            for triple in triples[start:]:
                self._wire_element(*triple)

    def _skip(self, parent: IRPModelElement, spec: Dict[str, object], error: Exception) -> None:
        """Record an element that was not created, together with its nested specs."""
        stats_dropped = ExchangeDocumentValidator.count_elements(spec)
        try:
            parent_name = parent.name
        except AttributeError:
            parent_name = "?"  # container name unreadable (raw COM object)
        self._warn(
            "Cannot create %s '%s' under '%s' (%s); skipped with %d nested element(s)",
            spec.get(ExchangeSchema.TYPE_KEY),
            spec.get(ExchangeSchema.NAME_KEY),
            parent_name,
            error,
            stats_dropped - 1,
        )
        if self.exchange_stats is not None:
            self.exchange_stats["skipped"] += stats_dropped

    def _create_generic(self, parent: IRPModelElement, meta_class: str, name: str) -> IRPModelElement:
        """Find or create any element type that has no curated creator.

        Args:
            parent: Container to own the element.
            meta_class: The document ``type`` verbatim — the string the exporter
                read from ``getMetaClass()``, passed straight to ``addNewAggr``.
            name: Element name.

        Returns:
            The found or created element.

        Raises:
            RhapsodyRuntimeException: If Rhapsody rejects the metaclass under
                this container or returns no element.
        """
        existing = self.find_child_by_name(parent, meta_class, name)
        if existing is not None:
            self._record(False)
            return existing
        return self._create_child(parent, meta_class, name)

    def _create_element(self, parent: IRPModelElement, spec: Dict[str, object]) -> IRPModelElement:
        """Phase 1: dispatch a single spec to its curated creator or the generic one (no wiring)."""
        element_type = cast(str, spec[ExchangeSchema.TYPE_KEY])
        name = cast(str, spec[ExchangeSchema.NAME_KEY])
        exchange_type = ExchangeSchema.normalize_type(element_type)

        if exchange_type == "Package":
            return self.find_or_create_package(parent, name)
        if exchange_type == "Class":
            return self.find_or_create_class(parent, name)
        if exchange_type == "Operation":
            return self.find_or_create_operation(parent, name)
        if exchange_type == "Attribute":
            return self.find_or_create_attribute(parent, name)
        if exchange_type == "Argument":
            return self.find_or_create_argument(parent, name)
        if exchange_type == "Type":
            return self.find_or_create_type(parent, name, cast(Optional[str], spec.get("kind")))
        if exchange_type == "Object":
            return self.find_or_create_object(parent, name, element_type)
        if exchange_type == "EnumerationLiteral":
            return self.find_or_create_enumeration_literal(parent, name)
        if exchange_type == "Dependency":
            return self.find_or_create_dependency(parent, name)
        if exchange_type == "Generalization":
            return self.find_or_create_generalization(parent, name)
        if exchange_type == "Relation":
            return self.find_or_create_relation(parent, name, element_type)
        if exchange_type == "Port":
            return self.find_or_create_port(parent, name)
        if exchange_type == "Event":
            return self.find_or_create_event(parent, name)
        if exchange_type == "EventReception":
            return self.find_or_create_event_reception(parent, name)
        if exchange_type == "Actor":
            return self.find_or_create_actor(parent, name)
        if exchange_type == "UseCase":
            return self.find_or_create_use_case(parent, name)
        if exchange_type == "Statechart":
            return self.find_or_create_statechart(parent, name)
        if exchange_type == "Requirement":
            return self.find_or_create_requirement(parent, name)
        if exchange_type == "Constraint":
            return self.find_or_create_constraint(parent, name)
        return self._create_generic(parent, element_type, name)

    def _wire_element(self, parent: IRPModelElement, spec: Dict[str, object], element: Optional[IRPModelElement], created: bool = True) -> None:
        """Phase 2: apply common properties and type-specific reference wiring."""
        if element is None:
            return
        self._wiring_created = created
        element_type = ExchangeSchema.normalize_type(cast(str, spec[ExchangeSchema.TYPE_KEY]))

        # Common properties
        self.apply_stereotypes(element, cast(List[str], spec.get("stereotypes", [])))
        self.apply_tags(element, cast(Dict[str, str], spec.get("tags", {})))
        if ExchangeSchema.DESCRIPTION_KEY in spec:
            current_description = self._read_current(lambda: element.description)
            if self._should_fill(current_description):
                try:
                    element.description = cast(str, spec[ExchangeSchema.DESCRIPTION_KEY])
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
        elif ExchangeSchema.is_diagram_type(element_type):
            self._apply_diagram_extras(element, spec)

    def _process_element(self, parent: IRPModelElement, spec: Dict[str, object]) -> Optional[IRPModelElement]:
        """Create and fully wire one spec subtree (single-spec convenience path).

        ``import_template`` no longer uses this — it walks three passes over
        the whole document. Kept for callers/tests that import one spec at a
        time; it runs the same three passes on just this subtree.
        """
        triples: List[_Triple] = []
        diagrams: List[_DiagramTask] = []
        self._create_tree(parent, spec, triples, diagrams)
        for triple_parent, triple_spec, element, created in triples:
            self._wire_element(triple_parent, triple_spec, element, created)
        self._flush_diagrams(diagrams, triples)
        return triples[0][2] if triples else None

    def _apply_operation_extras(self, operation: IRPOperation, spec: Dict[str, object]) -> None:
        """Apply Operation-specific fields: return_type, is_static, arguments."""
        if "return_type" in spec:
            current_returns = self._read_current(lambda: operation.returns)
            if current_returns is not None and current_returns.name == "void":
                # Rhapsody's creation default is a placeholder, not a live value.
                current_returns = None
            if self._should_fill(current_returns):
                return_type = cast(str, spec["return_type"])
                classifier = self.resolve_classifier(return_type, "Type")
                if classifier is not None:
                    try:
                        operation.returns = cast(IRPClassifier, classifier)
                    except (AttributeError, RhapsodyRuntimeException) as exc:
                        self._warn("Cannot set return_type on '%s' (%s); skipped", operation.name, exc)
                else:
                    self._warn(
                        "Cannot resolve return_type '%s' for operation '%s'",
                        return_type,
                        operation.name,
                    )
        if "is_static" in spec:
            current_is_static = self._read_current(lambda: operation.is_static)
            if self._should_fill_bool(current_is_static, cast(bool, spec["is_static"])):
                try:
                    operation.is_static = cast(bool, spec["is_static"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set is_static on '%s' (%s); skipped", operation.name, exc)
        for arg_spec in cast(List[Dict[str, object]], spec.get("arguments", [])):
            arg = self.find_or_create_argument(operation, cast(str, arg_spec["name"]))
            self._apply_argument_extras(arg, arg_spec)

    def _apply_argument_extras(self, arg: IRPModelElement, spec: Dict[str, object]) -> None:
        """Apply Argument-specific fields: data_type, direction, stereotypes, tags."""
        argument = cast(IRPArgument, arg)
        if "data_type" in spec:
            current_type = self._read_current(lambda: argument.type)
            if self._should_fill(current_type):
                data_type = cast(str, spec["data_type"])
                classifier = self.resolve_classifier(data_type)
                if classifier is not None:
                    argument.type = cast(IRPClassifier, classifier)
                else:
                    self._warn(
                        "Cannot resolve data_type '%s' for argument '%s'",
                        data_type,
                        argument.name,
                    )
        if "direction" in spec:
            current_direction = self._read_current(lambda: argument.argument_direction)
            if self._should_fill(current_direction):
                argument.argument_direction = cast(str, spec["direction"])
        # Common properties (parity with the nested-argument path)
        self.apply_stereotypes(arg, cast(List[str], spec.get("stereotypes", [])))
        self.apply_tags(arg, cast(Dict[str, str], spec.get("tags", {})))

    def _apply_attribute_extras(self, attribute: IRPAttribute, spec: Dict[str, object]) -> None:
        """Apply Attribute-specific fields: data_type, visibility, multiplicity, is_static."""
        if "data_type" in spec:
            current_type = self._read_current(lambda: attribute.type)
            if self._should_fill(current_type):
                data_type = cast(str, spec["data_type"])
                classifier = self.resolve_classifier(data_type, "Type")
                if classifier is not None:
                    try:
                        attribute.type = cast(IRPClassifier, classifier)
                    except (AttributeError, RhapsodyRuntimeException) as exc:
                        self._warn("Cannot set data_type on '%s' (%s); skipped", attribute.name, exc)
                else:
                    self._warn(
                        "Cannot resolve data_type '%s' for attribute '%s'",
                        data_type,
                        attribute.name,
                    )
        if "visibility" in spec:
            current_visibility = self._read_current(lambda: attribute.visibility)
            if self._should_fill(current_visibility):
                try:
                    attribute.visibility = cast(str, spec["visibility"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set visibility on '%s' (%s); skipped", attribute.name, exc)
        if "multiplicity" in spec:
            current_multiplicity = self._read_current(lambda: attribute.multiplicity)
            if self._should_fill(current_multiplicity):
                try:
                    attribute.multiplicity = cast(str, spec["multiplicity"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set multiplicity on '%s' (%s); skipped", attribute.name, exc)
        if "is_static" in spec:
            current_is_static = self._read_current(lambda: attribute.is_static)
            if self._should_fill_bool(current_is_static, cast(bool, spec["is_static"])):
                try:
                    attribute.is_static = cast(bool, spec["is_static"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set is_static on '%s' (%s); skipped", attribute.name, exc)

    def _apply_type_extras(self, type_element: IRPType, spec: Dict[str, object]) -> None:
        """Apply Type-specific fields: kind (merge-only fill), enumeration literals."""
        if "kind" in spec and self.import_mode == "merge":
            current_kind = self._read_current(lambda: type_element.kind)
            if current_kind in (None, ""):
                try:
                    type_element.kind = cast(str, spec["kind"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set kind on '%s' (%s); skipped", type_element.name, exc)
                self._tally_fill()
        if spec.get("kind") == "Enumeration":
            for literal_spec in cast(List[Dict[str, object]], spec.get("literals", [])):
                literal = self.find_or_create_enumeration_literal(type_element, cast(str, literal_spec["name"]))
                self.apply_stereotypes(literal, cast(List[str], literal_spec.get("stereotypes", [])))
                self.apply_tags(literal, cast(Dict[str, str], literal_spec.get("tags", {})))

    def _apply_object_extras(self, obj: IRPInstance, spec: Dict[str, object]) -> None:
        """Apply Object-specific fields: classifier.

        The Java tool models a typed composition Object with ``setOtherClass``:
        ``ofClass`` is fixed by the owning Class at creation and cannot be
        reassigned, while ``otherClass`` is the reference to the component's
        Class. Apply it in the final pass, after every Class exists.
        Merge mode always reapplies the explicit classifier reference; apply
        mode only writes when the live classifier name differs.
        """
        if "classifier" in spec:
            classifier_name = cast(str, spec["classifier"])
            classifier = self.resolve_classifier(classifier_name, "Class")
            if classifier is not None:
                if self.import_mode == "merge":
                    self._tally_fill()
                    self._deferred_classifiers.append((obj, cast(IRPClassifier, classifier), classifier_name))
                    return
                try:
                    current = obj.other_class
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot read other class on '%s' (%s); skipped", obj.name, exc)
                    return
                if current is None or current.name != classifier.name:
                    self._tally_fill()
                    self._deferred_classifiers.append((obj, cast(IRPClassifier, classifier), classifier_name))
            else:
                self._warn(
                    "Cannot resolve classifier '%s' for object '%s'",
                    classifier_name,
                    obj.name,
                )

    def _apply_dependency_extras(self, dependency: IRPDependency, spec: Dict[str, object], parent: IRPModelElement) -> None:
        """Apply Dependency-specific fields: source (parent) and target (depends_on)."""
        try:
            dependency.dependent = parent
        except (AttributeError, RhapsodyRuntimeException) as exc:
            self._warn("Cannot set dependency source on '%s' (%s); skipped", dependency.name, exc)
        if "depends_on" in spec:
            current_target = self._read_current(lambda: dependency.depends_on)
            if self._should_fill(current_target):
                depends_on = cast(str, spec["depends_on"])
                target = self.resolve_classifier(depends_on)
                if target is not None:
                    try:
                        dependency.depends_on = target
                    except (AttributeError, RhapsodyRuntimeException) as exc:
                        self._warn("Cannot set depends_on on '%s' (%s); skipped", dependency.name, exc)
                else:
                    self._warn(
                        "Cannot resolve depends_on '%s' for dependency '%s'",
                        depends_on,
                        dependency.name,
                    )

    def _apply_generalization_extras(self, generalization: IRPModelElement, spec: Dict[str, object], parent: IRPModelElement) -> None:
        """Apply Generalization-specific fields: derived_class (parent), base_class, visibility, is_virtual.

        Typed against IRPGeneralization with merge gates; ``derived_class`` is
        structural (the owning parent) and is written unconditionally in both modes.
        """
        typed_generalization = cast(IRPGeneralization, generalization)
        try:
            typed_generalization.derived_class = cast(IRPClassifier, parent)
        except (AttributeError, RhapsodyRuntimeException) as exc:
            self._warn("Cannot set derived_class on '%s' (%s); skipped", typed_generalization.name, exc)
        if "base_class" in spec:
            current_base = self._read_current(lambda: typed_generalization.base_class)
            if self._should_fill(current_base):
                base_class = cast(str, spec["base_class"])
                target = self.resolve_classifier(base_class)
                if target is not None:
                    try:
                        typed_generalization.base_class = cast(IRPClassifier, target)
                    except (AttributeError, RhapsodyRuntimeException) as exc:
                        self._warn("Cannot set base_class on '%s' (%s); skipped", typed_generalization.name, exc)
                else:
                    self._warn(
                        "Cannot resolve base_class '%s' for generalization '%s'",
                        base_class,
                        typed_generalization.name,
                    )
        if "visibility" in spec:
            current_visibility = self._read_current(lambda: typed_generalization.visibility)
            if self._should_fill(current_visibility):
                try:
                    typed_generalization.visibility = cast(str, spec["visibility"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set visibility on '%s' (%s); skipped", typed_generalization.name, exc)
        if "is_virtual" in spec:
            current_is_virtual = self._read_current(lambda: typed_generalization.is_virtual)
            if self._should_fill_bool(current_is_virtual, cast(bool, spec["is_virtual"])):
                try:
                    typed_generalization.is_virtual = int(cast(bool, spec["is_virtual"]))
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set is_virtual on '%s' (%s); skipped", typed_generalization.name, exc)

    def _apply_relation_extras(self, relation: IRPRelation, spec: Dict[str, object], parent: IRPModelElement) -> None:
        """Apply Relation-specific fields: from (source), to (target), relation_type, multiplicity, etc."""
        if "from" in spec:
            from_name = cast(str, spec["from"])
            source = self.resolve_classifier(from_name)
            if source is None:
                self._warn(
                    "Cannot resolve from '%s' for relation '%s'; using parent",
                    from_name,
                    relation.name,
                )
                source = parent
        else:
            source = parent
        current_source = self._read_current(lambda: relation.of_class)
        if self._should_fill(current_source):
            try:
                relation.of_class = cast(IRPClassifier, source)
            except (AttributeError, RhapsodyRuntimeException) as exc:
                self._warn("Cannot set relation source on '%s' (%s); skipped", relation.name, exc)
        if "to" in spec:
            current_target = self._read_current(lambda: relation.other_class)
            if self._should_fill(current_target):
                to_name = cast(str, spec["to"])
                target = self.resolve_classifier(to_name)
                if target is not None:
                    try:
                        relation.other_class = cast(IRPClassifier, target)
                    except (AttributeError, RhapsodyRuntimeException) as exc:
                        self._warn("Cannot set relation target on '%s' (%s); skipped", relation.name, exc)
                else:
                    self._warn(
                        "Cannot resolve to '%s' for relation '%s'",
                        to_name,
                        relation.name,
                    )
        if "relation_type" in spec:
            current_relation_type = self._read_current(lambda: relation.relation_type)
            if self._should_fill(current_relation_type):
                try:
                    relation.relation_type = cast(str, spec["relation_type"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set relation_type on '%s' (%s); skipped", relation.name, exc)
        if "multiplicity" in spec:
            current_multiplicity = self._read_current(lambda: relation.multiplicity)
            if self._should_fill(current_multiplicity):
                try:
                    relation.multiplicity = cast(str, spec["multiplicity"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set multiplicity on '%s' (%s); skipped", relation.name, exc)
        if "is_navigable" in spec:
            current_is_navigable = self._read_current(lambda: relation.is_navigable)
            if self._should_fill_bool(current_is_navigable, cast(bool, spec["is_navigable"])):
                try:
                    relation.is_navigable = cast(bool, spec["is_navigable"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set is_navigable on '%s' (%s); skipped", relation.name, exc)
        if "role" in spec:
            current_role = self._read_current(lambda: relation.relation_role_name)
            if self._should_fill(current_role):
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
            current_is_behavioral = self._read_current(lambda: port.is_behavioral)
            if self._should_fill_bool(current_is_behavioral, cast(bool, spec["is_behavioral"])):
                try:
                    port.is_behavioral = cast(bool, spec["is_behavioral"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set is_behavioral on '%s' (%s); skipped", port.name, exc)
        if "is_reversed" in spec:
            current_is_reversed = self._read_current(lambda: port.is_reversed)
            if self._should_fill_bool(current_is_reversed, cast(bool, spec["is_reversed"])):
                try:
                    port.is_reversed = cast(bool, spec["is_reversed"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set is_reversed on '%s' (%s); skipped", port.name, exc)
        if "contract" in spec:
            current_contract = self._read_current(lambda: port.port_contract)
            if self._should_fill(current_contract):
                contract_name = cast(str, spec["contract"])
                classifier = self.resolve_classifier(contract_name, "Class")
                if classifier is not None:
                    try:
                        port.port_contract = cast(IRPClass, classifier)
                    except (AttributeError, RhapsodyRuntimeException):
                        # The contract Class may still be mid-wiring; retry at the end.
                        self._deferred_contracts.append((port, cast(IRPClass, classifier), contract_name))
                else:
                    self._warn(
                        "Cannot resolve contract '%s' for port '%s'",
                        contract_name,
                        port.name,
                    )
        for iface_name in cast(List[str], spec.get("provided_interfaces", [])):
            iface = self.resolve_classifier(iface_name, "Class")
            if iface is None:
                self._warn(
                    "Cannot resolve provided_interface '%s' for port '%s'",
                    iface_name,
                    port.name,
                )
                continue
            if self._has_element_named(port.provided_interfaces, iface.name):
                continue
            self._defer_interface_add(port, cast(IRPClass, iface), iface_name, True)
        for iface_name in cast(List[str], spec.get("required_interfaces", [])):
            iface = self.resolve_classifier(iface_name, "Class")
            if iface is None:
                self._warn(
                    "Cannot resolve required_interface '%s' for port '%s'",
                    iface_name,
                    port.name,
                )
                continue
            if self._has_element_named(port.required_interfaces, iface.name):
                continue
            self._defer_interface_add(port, cast(IRPClass, iface), iface_name, False)

    def _apply_event_extras(self, event: IRPEvent, spec: Dict[str, object]) -> None:
        """Apply Event-specific fields: base_event, super_event."""
        if "base_event" in spec:
            current_base = self._read_current(lambda: event.base_event)
            if self._should_fill(current_base):
                base_event_name = cast(str, spec["base_event"])
                target = self.resolve_classifier(base_event_name, "Event")
                if target is not None:
                    try:
                        event.base_event = cast(IRPEvent, target)
                    except (AttributeError, RhapsodyRuntimeException) as exc:
                        self._warn("Cannot set base_event on '%s' (%s); skipped", event.name, exc)
                else:
                    self._warn(
                        "Cannot resolve base_event '%s' for event '%s'",
                        base_event_name,
                        event.name,
                    )
        if "super_event" in spec:
            current_super = self._read_current(lambda: event.super_event)
            if self._should_fill(current_super):
                super_event_name = cast(str, spec["super_event"])
                target = self.resolve_classifier(super_event_name, "Event")
                if target is not None:
                    try:
                        event.super_event = cast(IRPEvent, target)
                    except (AttributeError, RhapsodyRuntimeException) as exc:
                        self._warn("Cannot set super_event on '%s' (%s); skipped", event.name, exc)
                else:
                    self._warn(
                        "Cannot resolve super_event '%s' for event '%s'",
                        super_event_name,
                        event.name,
                    )

    def _apply_event_reception_extras(self, reception: IRPEventReception, spec: Dict[str, object]) -> None:
        """Apply EventReception-specific fields: event reference."""
        if "event" in spec:
            current_event = self._read_current(reception.get_event)
            if self._should_fill(current_event):
                event_name = cast(str, spec["event"])
                target = self.resolve_classifier(event_name, "Event")
                if target is not None:
                    try:
                        reception.set_event(cast(IRPEvent, target))
                    except (AttributeError, RhapsodyRuntimeException) as exc:
                        self._warn("Cannot set event '%s' on reception '%s' (%s); skipped", event_name, reception.name, exc)
                else:
                    self._warn(
                        "Cannot resolve event '%s' for reception '%s'",
                        event_name,
                        reception.name,
                    )

    def _apply_tag_extras(self, tag: IRPTag, spec: Dict[str, object]) -> None:
        """Apply Tag-specific fields.

        ``value``/``multiplicity``/``tag_meta_class`` are writable. ``base`` and
        ``from_profile`` are derived from the tag's profile definition — they
        have no setter in JavaDoc or pywin32 — so those document keys are
        informational and ignored on import (the export side still reads them).
        """
        if "value" in spec:
            current_value = self._read_current(lambda: tag.value)
            if self._should_fill(current_value):
                try:
                    tag.value = cast(str, spec["value"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set value on '%s' (%s); skipped", tag.name, exc)
        if "multiplicity" in spec:
            current_multiplicity = self._read_current(lambda: tag.multiplicity)
            if self._should_fill(current_multiplicity):
                try:
                    tag.multiplicity = cast(str, spec["multiplicity"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set multiplicity on '%s' (%s); skipped", tag.name, exc)
        if "tag_meta_class" in spec:
            current_meta_class = self._read_current(lambda: tag.tag_meta_class)
            if self._should_fill(current_meta_class):
                try:
                    tag.tag_meta_class = cast(str, spec["tag_meta_class"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set tag_meta_class on '%s' (%s); skipped", tag.name, exc)

    def _apply_hyperlink_extras(self, link: IRPHyperLink, spec: Dict[str, object]) -> None:
        """Apply HyperLink-specific fields: url, target."""
        if "url" in spec:
            current_url = self._read_current(lambda: link.url)
            if self._should_fill(current_url):
                try:
                    link.url = cast(str, spec["url"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set url on '%s' (%s); skipped", link.name, exc)
        if "target" in spec:
            current_target = self._read_current(lambda: link.target)
            if self._should_fill(current_target):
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

        ``use_owner_scope`` is not exposed by pywin32 at all — the wrapper's
        ``get/set_use_owner_scope`` are JavaDoc-only stubs (documented
        unavailable), so the key is warned and skipped, never invoked.
        Merge mode unions the live scope with the YAML scope instead of
        replacing it.
        """
        if "include_descendants" in spec:
            current_include = self._read_current(lambda: view.include_descendants)
            if self.import_mode != "merge" or current_include in (None, 0):
                try:
                    view.include_descendants = int(cast(int, spec["include_descendants"]))
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set include_descendants on '%s' (%s); skipped", view.name, exc)
                self._tally_fill()
        if "use_owner_scope" in spec:
            self._warn(
                "pywin32 does not expose IRPTableView.useOwnerScope (JavaDoc-only stub); skipped use_owner_scope for table view '%s'",
                view.name,
            )
        scope_names = list(cast(List[str], spec.get("scope", [])))
        if self.import_mode == "merge":
            live_scope = self._read_current(view.get_scope)
            if live_scope is not None:
                try:
                    for index in range(1, int(live_scope.count) + 1):
                        live_name = cast(str, live_scope.get_item(index).name)
                        if live_name not in scope_names:
                            scope_names.append(live_name)
                except (AttributeError, RhapsodyRuntimeException, TypeError):
                    pass
        targets = [target for name in scope_names if (target := self.resolve_classifier(name)) is not None]
        if not targets:
            return
        try:
            collection = self.app.create_new_collection()
        except Exception:
            self._warn("Cannot create scope collection for table view '%s'; skipped", view.name)
            return
        for target in targets:
            self._try_call(f"add table scope '{target.name}'", partial(collection.add_item, target))
        self._try_call(f"set table scope on '{view.name}'", partial(view.set_scope, collection))

    def _geometry_tuple(self, graphic: Dict[str, object], name: str, diagram_name: str) -> Tuple[int, int, int, int]:
        """Read optional graphic geometry, using defaults when absent/invalid."""
        defaults = (20, 20, 80, 50)
        geometry = graphic.get(ExchangeSchema.GEOMETRY_KEY)
        if geometry is None:
            return defaults
        try:
            if not isinstance(geometry, dict):
                raise ValueError("geometry must be a mapping")
            values = tuple(int(str(geometry[key]).strip()) for key in ("x", "y", "width", "height"))
        except (KeyError, TypeError, ValueError):
            self._warn("Invalid geometry for graphic '%s' in diagram '%s'; using defaults", name, diagram_name)
            return defaults
        return cast(Tuple[int, int, int, int], values)

    def _live_node_names(self, typed_diagram: IRPDiagram) -> Set[str]:
        """Collect the element names that already have nodes in a live diagram.

        Compared by leaf name (conservative): an unresolved path or a name
        collision skips the YAML graphic instead of duplicating a node.
        """
        names: Set[str] = set()
        graphics = self._read_current(lambda: typed_diagram.graphical_elements)
        if graphics is None:
            return names
        try:
            count = int(graphics.count)
        except (AttributeError, TypeError, RhapsodyRuntimeException):
            return names
        for index in range(1, count + 1):
            try:
                node = cast(IRPGraphElement, graphics.get_item(index))
                model = node.model_object
                names.add(model.name)
            except (AttributeError, TypeError, RhapsodyRuntimeException):
                continue
        return names

    def _populate(self, typed_diagram: IRPDiagram, elements: List[IRPModelElement]) -> None:
        """Add ``elements`` to a diagram via populate_diagram (guarded)."""
        if not elements:
            return
        try:
            element_collection = self.app.create_new_collection()
            relations = self.app.create_new_collection()
            for resolved_element in elements:
                element_collection.add_item(resolved_element)
            self._try_call(
                f"populate diagram '{typed_diagram.name}'",
                partial(typed_diagram.populate_diagram, element_collection, relations, "among"),
            )
        except Exception as exc:
            self._warn("Cannot populate diagram '%s' (%s); skipped", typed_diagram.name, exc)

    def _apply_diagram_extras(self, diagram: IRPModelElement, spec: Dict[str, object]) -> None:
        """Populate a diagram with resolved elements and restore graphics.

        Merge mode on an existing diagram (any live nodes): live geometry wins,
        YAML graphics add nodes only for elements the diagram does not show,
        and ``populate_diagram`` fills elements that have neither a live node
        nor a YAML graphic. A diagram without live nodes takes today's path.
        """
        typed_diagram = cast(IRPDiagram, diagram)
        existing_nodes: Set[str] = set()
        if self.import_mode == "merge":
            existing_nodes = self._live_node_names(typed_diagram)
        merging = self.import_mode == "merge" and bool(existing_nodes)
        resolved: List[IRPModelElement] = []
        for name in cast(List[str], spec.get("elements", [])):
            resolved_element = self.resolve_classifier(name)
            if resolved_element is None:
                self._warn("Cannot resolve diagram element '%s' for diagram '%s'; skipped", name, typed_diagram.name)
                continue
            resolved.append(resolved_element)
        graphics = cast(List[Dict[str, object]], spec.get(ExchangeSchema.GRAPHICS_KEY, []))
        graphic_names = {str(graphic.get("model_element")).split("::")[-1] for graphic in graphics if graphic.get("model_element")}
        has_geometry = any(isinstance(g, dict) and g.get(ExchangeSchema.GEOMETRY_KEY) is not None for g in graphics)
        if merging:
            missing = [resolved_element for resolved_element in resolved if resolved_element.name not in existing_nodes and resolved_element.name not in graphic_names]
            self._populate(typed_diagram, missing)
        elif resolved and not has_geometry:
            self._populate(typed_diagram, resolved)
        for graphic in graphics:
            if graphic.get("type") == "IRPGraphEdge":
                # Edges are relations between restored nodes; Rhapsody rejects
                # adding their model element as a standalone graph node.
                continue
            graphic_name = graphic.get("model_element")
            if not graphic_name:
                continue
            name = str(graphic_name)
            model_element = self.resolve_classifier(name)
            if model_element is None:
                self._warn("Cannot resolve graphic model element '%s' for diagram '%s'; skipped", name, typed_diagram.name)
                continue
            if merging and model_element.name in existing_nodes:
                continue  # live geometry wins (spec §5)
            x, y, width, height = self._geometry_tuple(graphic, name, typed_diagram.name)
            self._try_call(
                f"restore graphic for '{name}'",
                partial(typed_diagram.add_new_node_for_element, model_element, x, y, width, height),
            )

    def _apply_statechart_extras(self, chart: IRPStatechart, spec: Dict[str, object]) -> None:
        """Apply Statechart-specific fields: main-behavior promotion.

        ``isMainBehavior`` is read-only in pywin32; the writable counterpart is
        the ``setAsMainBehavior`` method, exposed as ``set_as_main_behavior()``.
        """
        if spec.get("is_main_behavior"):
            self._try_call(f"promote statechart '{chart.name}' to main behavior", chart.set_as_main_behavior)

    def _apply_requirement_extras(self, requirement: IRPRequirement, spec: Dict[str, object]) -> None:
        """Apply Requirement-specific fields: requirement_id (body is pywin32-unavailable)."""
        if "requirement_id" in spec:
            current_id = self._read_current(lambda: requirement.requirement_id)
            if self._should_fill(current_id):
                try:
                    requirement.requirement_id = cast(str, spec["requirement_id"])
                except (AttributeError, RhapsodyRuntimeException) as exc:
                    self._warn("Cannot set requirement_id on '%s' (%s); skipped", requirement.name, exc)
        if "body" in spec:
            self._warn(
                "pywin32 exposes no IRPRequirement.body member; skipped body for requirement '%s'",
                requirement.name,
            )
