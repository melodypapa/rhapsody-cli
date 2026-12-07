"""RhapsodyModelHelper: reusable model manipulation for exchange and beyond.

SWR_XCH_006: Element Find-or-Create (RhapsodyModelHelper)
SWR_XCH_007: Stereotype and Tag Round-Trip
SWR_XCH_010: Reusable Model Manipulation API
SWR_XCH_014: Generic Element Exchange
"""

import logging
from typing import Callable, Dict, Iterator, List, Optional, Set, Tuple, cast

from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.exceptions import RhapsodyRuntimeException
from rhapsody_cli.exchange.schema import CREATION_META_CLASS, normalize_exchange_type
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_actor import IRPActor
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_argument import IRPArgument
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_constraint import IRPConstraint
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_dependency import IRPDependency
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_enumeration_literal import IRPEnumerationLiteral
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event import IRPEvent
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event_reception import IRPEventReception
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_generalization import IRPGeneralization
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance import IRPInstance
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_operation import IRPOperation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_port import IRPPort
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_relation import IRPRelation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_requirement import IRPRequirement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart import IRPStatechart
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_tag import IRPTag
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_type import IRPType
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_use_case import IRPUseCase

logger = logging.getLogger(__name__)


class RhapsodyModelHelper:
    """Reusable model manipulation utilities.

    Provides idempotent find-or-create methods for the 19 curated element
    types (the importer creates every other metaclass through
    :meth:`find_child_by_name` plus ``addNewAggr``), plus stereotype/tag
    application, classifier resolution, and child lookup. Used by both
    RhapsodyImporter and RhapsodyExporter.

    Attributes:
        app: RhapsodyApplication instance (lazily connected if not provided).
        project: Active IRPProject, or None until set by caller.
    """

    def __init__(self, app: Optional["RhapsodyApplication"] = None) -> None:
        """Initialize with optional app; connect lazily if not provided.

        Args:
            app: Existing RhapsodyApplication, or None to trigger lazy connect.
        """
        if app is None:
            app = RhapsodyApplication.connect(attach_only=True)
        self.app = app
        self.project: Optional["IRPProject"] = None  # noqa: UP037
        self._tag_index: Optional[Dict[str, IRPTag]] = None

    # ------------------------------------------------------------------
    # Element find/create (idempotent)
    #
    # Curated creators declare the concrete wrapper as their return type:
    # ComHelper.wrap() dispatches the created/found COM object through the
    # meta-class registry, so the runtime class is exact. The casts only
    # narrow the statically-broad addNewAggr/getNestedElements boundary —
    # the creation metaclass is known statically here, and find_child_by_name
    # matched the same metaclass on the find path.
    # ------------------------------------------------------------------

    def _record(self, created: bool) -> None:
        """Count found-vs-created for exchange stats.

        No-op on the base helper; ``RhapsodyImporter`` overrides it to bump
        its own ``exchange_stats`` payload.
        """

    def _create_child(self, parent: IRPModelElement, meta_class: str, name: str) -> IRPModelElement:
        """Create a child through ``addNewAggr`` and count it once Rhapsody returns it.

        ``created`` is counted after the COM call, so an element Rhapsody refuses
        is reported as skipped only — never as both created and skipped.

        Raises:
            RhapsodyRuntimeException: If Rhapsody rejects the metaclass under
                this container or returns no element.
        """
        created = parent.add_new_aggr(meta_class, name)
        if created is None:
            raise RhapsodyRuntimeException(f"addNewAggr('{meta_class}', '{name}') returned no element")
        self._record(True)
        return created

    def find_or_create_package(self, parent: IRPModelElement, name: str) -> IRPPackage:
        """Find or create a Package under parent. Sanitizes name (spaces -> underscores)."""
        sanitized = name.replace(" ", "_")
        existing = self.find_child_by_name(parent, "Package", sanitized)
        if existing is not None:
            self._record(False)
            return cast(IRPPackage, existing)
        return cast(IRPPackage, self._create_child(parent, "Package", sanitized))

    def find_or_create_class(self, parent: IRPModelElement, name: str) -> IRPClass:
        """Find or create a Class under parent."""
        existing = self.find_child_by_name(parent, "Class", name)
        if existing is not None:
            self._record(False)
            return cast(IRPClass, existing)
        return cast(IRPClass, self._create_child(parent, "Class", name))

    def find_or_create_operation(self, parent: IRPModelElement, name: str) -> IRPOperation:
        """Find or create an Operation under parent.

        Uses add_global_function when parent is a Package (Rhapsody stores
        global functions in a hidden TopLevel class); otherwise add_new_aggr.
        """
        existing = self.find_child_by_name(parent, "Operation", name)
        if existing is not None:
            self._record(False)
            return cast(IRPOperation, existing)
        if parent.meta_class == "Package":
            global_function = cast(IRPPackage, parent).add_global_function(name)
            self._record(True)
            return global_function
        return cast(IRPOperation, self._create_child(parent, "Operation", name))

    def find_or_create_argument(self, parent: IRPModelElement, name: str) -> IRPArgument:
        """Find or create an Argument under an Operation."""
        existing = self.find_child_by_name(parent, "Argument", name)
        if existing is not None:
            self._record(False)
            return cast(IRPArgument, existing)
        argument = cast(IRPOperation, parent).add_argument(name)
        self._record(True)
        return argument

    def find_or_create_attribute(self, parent: IRPModelElement, name: str) -> IRPAttribute:
        """Find or create an Attribute under parent."""
        existing = self.find_child_by_name(parent, "Attribute", name)
        if existing is not None:
            self._record(False)
            return cast(IRPAttribute, existing)
        return cast(IRPAttribute, self._create_child(parent, "Attribute", name))

    def find_or_create_type(self, parent: IRPModelElement, name: str, kind: Optional[str] = None) -> IRPType:
        """Find or create a Type under parent, optionally setting its kind."""
        existing = self.find_child_by_name(parent, "Type", name)
        if existing is not None:
            self._record(False)
            return cast(IRPType, existing)
        element = cast(IRPType, self._create_child(parent, "Type", name))
        if kind is not None:
            self._set_type_kind(element, kind)
        return element

    def find_or_create_object(self, parent: IRPModelElement, name: str, meta_class: str = "Object") -> IRPInstance:
        """Find or create an Object (instance) under parent.

        Args:
            parent: Container that owns the instance.
            name: Instance name.
            meta_class: Metaclass to create when no child matches — the
                document ``type`` verbatim (``"Object"`` or ``"Instance"``);
                both registry-map to ``IRPInstance``.
        """
        existing = self.find_child_by_name(parent, "Object", name)
        if existing is not None:
            self._record(False)
            return cast(IRPInstance, existing)
        return cast(IRPInstance, self._create_child(parent, meta_class, name))

    def find_or_create_enumeration_literal(self, parent: IRPModelElement, name: str) -> IRPEnumerationLiteral:
        """Find or create an EnumerationLiteral under a Type (kind=Enumeration)."""
        existing = self.find_child_by_name(parent, "EnumerationLiteral", name)
        if existing is not None:
            self._record(False)
            return cast(IRPEnumerationLiteral, existing)
        return cast(IRPEnumerationLiteral, self._create_child(parent, "EnumerationLiteral", name))

    def find_or_create_dependency(self, parent: IRPModelElement, name: str) -> IRPDependency:
        """Find or create a Dependency under parent. Source/target wiring handled by importer."""
        existing = self.find_child_by_name(parent, "Dependency", name)
        if existing is not None:
            self._record(False)
            return cast(IRPDependency, existing)
        return cast(IRPDependency, self._create_child(parent, "Dependency", name))

    def find_or_create_generalization(self, parent: IRPModelElement, name: str) -> IRPGeneralization:
        """Find or create a Generalization under parent. Base class wiring handled by importer."""
        existing = self.find_child_by_name(parent, "Generalization", name)
        if existing is not None:
            self._record(False)
            return cast(IRPGeneralization, existing)
        return cast(IRPGeneralization, self._create_child(parent, "Generalization", name))

    def find_or_create_relation(self, parent: IRPModelElement, name: str, meta_class: Optional[str] = None) -> IRPRelation:
        """Find or create a Relation (Association/Aggregation/Composition) under parent.

        ``meta_class`` is the document's real metaclass. When it is a concrete
        Rhapsody relation type it is used verbatim so an ``AssociationEnd``
        round-trips as an AssociationEnd (which owns the relation fields) rather
        than a bare ``Association`` (which does not). Unknown or missing types
        fall back to ``CREATION_META_CLASS['Relation']``. All relation
        metaclasses registry-map to ``IRPRelation``.
        """
        existing = self.find_child_by_name(parent, "Relation", name)
        if existing is not None:
            self._record(False)
            return cast(IRPRelation, existing)
        creation_meta_class = meta_class if meta_class in ("AssociationEnd", "Association") else CREATION_META_CLASS["Relation"]
        return cast(IRPRelation, self._create_child(parent, creation_meta_class, name))

    def find_or_create_port(self, parent: IRPModelElement, name: str) -> IRPPort:
        """Find or create a Port under parent. Contract/interface wiring handled by importer."""
        existing = self.find_child_by_name(parent, "Port", name)
        if existing is not None:
            self._record(False)
            return cast(IRPPort, existing)
        return cast(IRPPort, self._create_child(parent, "Port", name))

    def find_or_create_event(self, parent: IRPModelElement, name: str) -> IRPEvent:
        """Find or create an Event under parent. Base/super event wiring handled by importer."""
        existing = self.find_child_by_name(parent, "Event", name)
        if existing is not None:
            self._record(False)
            return cast(IRPEvent, existing)
        return cast(IRPEvent, self._create_child(parent, "Event", name))

    def find_or_create_event_reception(self, parent: IRPModelElement, name: str) -> IRPEventReception:
        """Find or create an EventReception under parent. Event reference wiring handled by importer."""
        existing = self.find_child_by_name(parent, "EventReception", name)
        if existing is not None:
            self._record(False)
            return cast(IRPEventReception, existing)
        return cast(IRPEventReception, self._create_child(parent, "EventReception", name))

    def find_or_create_actor(self, parent: IRPModelElement, name: str) -> IRPActor:
        """Find or create an Actor under parent (classifier container)."""
        existing = self.find_child_by_name(parent, "Actor", name)
        if existing is not None:
            self._record(False)
            return cast(IRPActor, existing)
        return cast(IRPActor, self._create_child(parent, "Actor", name))

    def find_or_create_use_case(self, parent: IRPModelElement, name: str) -> IRPUseCase:
        """Find or create a UseCase under parent (classifier container)."""
        existing = self.find_child_by_name(parent, "UseCase", name)
        if existing is not None:
            self._record(False)
            return cast(IRPUseCase, existing)
        return cast(IRPUseCase, self._create_child(parent, "UseCase", name))

    def find_or_create_statechart(self, parent: IRPModelElement, name: str) -> IRPStatechart:
        """Find or create a Statechart under parent.

        Uses the generic ``addNewAggr`` contract; live confirmation of statechart
        creation semantics is part of the Windows verification pass.
        """
        existing = self.find_child_by_name(parent, "Statechart", name)
        if existing is not None:
            self._record(False)
            return cast(IRPStatechart, existing)
        return cast(IRPStatechart, self._create_child(parent, "Statechart", name))

    def find_or_create_requirement(self, parent: IRPModelElement, name: str) -> IRPRequirement:
        """Find or create a Requirement under parent. ID/body wiring handled by importer."""
        existing = self.find_child_by_name(parent, "Requirement", name)
        if existing is not None:
            self._record(False)
            return cast(IRPRequirement, existing)
        return cast(IRPRequirement, self._create_child(parent, "Requirement", name))

    def find_or_create_constraint(self, parent: IRPModelElement, name: str) -> IRPConstraint:
        """Find or create a Constraint under parent."""
        existing = self.find_child_by_name(parent, "Constraint", name)
        if existing is not None:
            self._record(False)
            return cast(IRPConstraint, existing)
        return cast(IRPConstraint, self._create_child(parent, "Constraint", name))

    # ------------------------------------------------------------------
    # Property application
    # ------------------------------------------------------------------

    def apply_stereotypes(self, element: IRPModelElement, stereotypes: List[str]) -> None:
        """Apply stereotypes to element, inferring meta_type from element's metaclass.

        Skips stereotypes already applied (idempotent).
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
            # If we can't read existing stereotypes, apply all (defensive)
            pass
        for name in stereotypes:
            if name in already_applied:
                continue
            try:
                element.add_stereotype(name, meta_type)
            except RhapsodyRuntimeException:
                logger.warning("Cannot apply stereotype '%s' on '%s'; skipped", name, element.name)

    def apply_tags(self, element: IRPModelElement, tags: Dict[str, str]) -> None:
        """Apply tags to element via set_property_value (idempotent).

        Uses set_property_value (existing convention from package_action.py)
        which creates the property if missing and updates if present.
        """
        for name, value in tags.items():
            element.set_property_value(name, str(value))

    # ------------------------------------------------------------------
    # Resolution
    # ------------------------------------------------------------------

    def resolve_by_path(self, path: str, meta_class: Optional[str] = None) -> Optional[IRPModelElement]:
        """Resolve a ``::``-separated reference by descending direct children.

        Full-path references written by the exporter avoid the recursive
        project walk that dominates import time. A leading segment equal to
        the import root's name is ignored; bare names return ``None`` so the
        caller keeps the legacy recursive lookup.
        """
        if self.project is None or "::" not in path:
            return None
        parts = path.split("::")
        if parts and parts[0] == self.project.name:
            parts = parts[1:]
        wanted = normalize_exchange_type(meta_class) if meta_class is not None else None
        for root in (self.project, self.app.active_project()):
            if root is None:
                continue
            found = self._descend_path(root, parts, wanted)
            if found is not None:
                return found
        return None

    def _descend_path(self, container: IRPModelElement, parts: List[str], wanted: Optional[str]) -> Optional[IRPModelElement]:
        """Walk path segments through direct children only."""
        current = container
        for index, part in enumerate(parts):
            try:
                children = current.get_nested_elements()
            except Exception:
                return None
            match: Optional[IRPModelElement] = None
            for child in children:
                if child.name != part:
                    continue
                if wanted is not None and index == len(parts) - 1 and normalize_exchange_type(child.meta_class) != wanted:
                    continue
                match = child
                break
            if match is None:
                return None
            current = match
        return current

    def resolve_classifier(self, name: str, meta_class: Optional[str] = None) -> Optional[IRPModelElement]:
        """Find a classifier by name in the import root, preferring a metaclass.

        Full-path references descend directly; bare names (older documents)
        still use the recursive search. Models legally contain a Package and
        a Class sharing one name (live case: Object.classifier
        ``SwSubSysName`` under a same-named root package — binding the Package
        made the COM ofClass setter answer 'Type mismatch'). When ``meta_class``
        is given (the exchange type the reference site expects), a typed match
        wins; without one the preorder-first name match is returned.

        Built-in primitive types (``void``, ``int``, ``bool``) are not nested
        under any package, so fall back to the root's ``findType`` — declared
        on ``IRPPackage`` and inherited by ``IRPProject``, so the fallback runs
        for package roots (``import --path <pkg>``) as well as project roots.
        """
        if self.project is None:
            return None
        by_path = self.resolve_by_path(name, meta_class)
        if by_path is not None:
            return by_path
        # A path-shaped name can only be resolved by descent; searching the
        # whole project for a literal "::" name is guaranteed to miss and is
        # the main source of slow imports for documents with full paths.
        if "::" in name:
            return None
        if meta_class is not None:
            typed = self._find_element_by_name_and_type(self.project, name, normalize_exchange_type(meta_class))
            if typed is not None:
                return typed
        found = self._find_element_by_name(self.project, name)
        if found is not None:
            return found
        if isinstance(self.project, IRPPackage):
            try:
                return self.project.find_type(name)
            except RhapsodyRuntimeException:
                return None
        return None

    def resolve_tag(self, name: str) -> Optional[IRPTag]:
        """Find a project-level Tag definition by name for ``setTagValue``.

        A tag applied to an element is not always returned by ``getTag``
        (profile-defined tags can be absent from the element's local tag
        collection). Rhapsody accepts the project-level ``Tag`` definition as
        the ``setTagValue`` argument. The project is walked once and the
        definitions indexed by name, since the walk is recursive and an import
        resolves many tags.
        """
        if self._tag_index is None:
            self._tag_index = {}
            project = self.app.active_project()
            if project is not None:
                for element in self._walk_elements(project):
                    try:
                        if normalize_exchange_type(element.meta_class) == "Tag":
                            self._tag_index[element.name] = cast(IRPTag, element)
                    except Exception:
                        continue
        return self._tag_index.get(name)

    def _walk_elements(self, container: IRPModelElement) -> Iterator[IRPModelElement]:
        """Yield ``container``'s nested elements and all their descendants."""
        try:
            children = container.get_nested_elements()
        except Exception:
            return
        for child in children:
            yield child
            yield from self._walk_elements(child)

    def get_classifier_name(self, classifier: Optional[IRPModelElement]) -> Optional[str]:
        """Return classifier's name, or None if classifier is None or unreadable."""
        if classifier is None:
            return None
        try:
            return classifier.name
        except Exception:
            return None

    # ------------------------------------------------------------------
    # Public lookup
    # ------------------------------------------------------------------

    def find_child_by_name(self, parent: IRPModelElement, meta_class: str, name: str) -> Optional[IRPModelElement]:
        """Find a direct child of parent by metaclass + name. Returns None if not found.

        Walks the same child set the exporter walks (``_collect_children``,
        which includes a package's global functions, variables and objects) and
        compares exchange types, so an association stored as ``AssociationEnd``
        is found by ``"Relation"`` and re-importing a document creates no
        duplicates.
        """
        wanted = normalize_exchange_type(meta_class)
        for child in self._collect_children(parent):
            try:
                if normalize_exchange_type(child.meta_class) == wanted and child.name == name:
                    return child
            except Exception:
                continue
        return None

    # ------------------------------------------------------------------
    # Private (exchange-specific internals)
    # ------------------------------------------------------------------

    def _set_type_kind(self, type_element: IRPType, kind: str) -> None:
        """Set a Type's kind (Enumeration, Structure, Language, Typedef, Union)."""
        type_element.kind = kind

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
            globals_readers: Tuple[Callable[[], IRPCollection], ...] = (
                lambda: package.global_functions,
                lambda: package.global_variables,
                lambda: package.global_objects,
            )
            for read_globals in globals_readers:
                try:
                    children.extend(read_globals())
                except Exception:
                    continue
        return children

    def _get_project_name(self, container: IRPModelElement) -> str:
        """Walk owner chain to find the Project; return its name, or '' if not found."""
        current: Optional[IRPModelElement] = container
        visited: Set[int] = set()
        max_depth = 1000
        depth = 0
        while current is not None:
            depth += 1
            if depth > max_depth:
                break
            try:
                meta = current.meta_class
            except Exception:
                break
            if meta == "Project":
                try:
                    return current.name
                except Exception:
                    return ""
            try:
                com_obj = current._com
            except AttributeError:
                com_obj = current
            key = id(com_obj)
            if key in visited:
                break  # cycle guard
            visited.add(key)
            try:
                current = current.owner
            except Exception:
                break
        return ""

    def _find_element_by_name(self, container: IRPModelElement, name: str) -> Optional[IRPModelElement]:
        """Recursively search container's nested elements for one with matching name."""
        try:
            children = container.get_nested_elements()
        except Exception:
            return None
        for child in children:
            try:
                if child.name == name:
                    return child  # type: ignore[no-any-return]
            except Exception:
                continue
            result = self._find_element_by_name(child, name)
            if result is not None:
                return result
        return None

    def _find_element_by_name_and_type(self, container: IRPModelElement, name: str, wanted: str) -> Optional[IRPModelElement]:
        """Preorder search for an element matching both name and exchange type."""
        try:
            children = container.get_nested_elements()
        except Exception:
            return None
        for child in children:
            try:
                if child.name == name and normalize_exchange_type(child.meta_class) == wanted:
                    return child  # type: ignore[no-any-return]
            except Exception:
                continue
            result = self._find_element_by_name_and_type(child, name, wanted)
            if result is not None:
                return result
        return None
