"""Rhapsody model -> YAML dict exporter.

SWR_XCH_001: Export Command (root ``export``)
SWR_XCH_014: Generic Element Exchange
SWR_XCH_015: Diagram exchange order and graphical geometry
"""

from typing import Callable, Dict, List, Optional, Protocol, TypedDict, TypeVar, cast

from rhapsody_cli.exchange.core import RhapsodyModelHelper
from rhapsody_cli.exchange.schema import ExchangeSchema
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_argument import IRPArgument
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute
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

_T = TypeVar("_T")


class _WrappedElement(Protocol):
    """Duck type of an already-wrapped or Java-bridge element (probed, not enforced)."""

    def get_meta_class(self) -> str:
        """Return the element's metaclass string."""
        ...


class SkippedElement(TypedDict):
    """An element the exporter could not read (command output only)."""

    name: Optional[str]
    meta_class: Optional[str]
    error: str


class ExchangeStats(TypedDict):
    """Export fidelity summary (command output only; never written to the YAML)."""

    elements: int
    skipped: List[SkippedElement]


class RhapsodyExporter(RhapsodyModelHelper):
    """Walks a Rhapsody container and produces a YAML-serializable dict."""

    #: Initialized by export(); None outside a full export (skips are not recorded).
    exchange_stats: Optional[ExchangeStats] = None

    #: Full path of the export root; reference paths are written relative to it.
    _root_path: str = ""

    def export(self, container: IRPModelElement) -> Dict[str, object]:
        """Export the container's children to a YAML dict.

        Args:
            container: A wrapped IRPModelElement (Project or Package) whose
                children will be exported.

        Returns:
            A dict with keys: version, project, rhapsody-model.
        """
        wrapped = self._wrap_if_needed(container)
        self.exchange_stats = {"elements": 0, "skipped": []}
        root_path = self._safe_read(lambda: wrapped.get_full_path_name())
        self._root_path = root_path if isinstance(root_path, str) else ""
        project_name = self._get_project_name(wrapped)
        children = self._collect_children(wrapped)
        self.logger.info("Exporting package '%s'", self._root_path or "(unnamed)")
        model_list: List[Dict[str, object]] = []
        total = len(children)
        for index, child in enumerate(children, start=1):
            spec = self._export_element(child)
            if spec is not None:
                self.exchange_stats["elements"] += 1
                model_list.append(spec)
            child_wrapper = self._wrap_if_needed(child)
            try:
                child_meta: Optional[str] = child_wrapper.meta_class
            except Exception:
                child_meta = None
            self.logger.info(
                "Exporting %d/%d: %s %s",
                index,
                total,
                child_meta or "?",
                self._safe_name(child_wrapper) or "?",
            )
        return {
            ExchangeSchema.VERSION_KEY: ExchangeSchema.SCHEMA_VERSION,
            ExchangeSchema.PROJECT_KEY: project_name,
            ExchangeSchema.RHAPSODY_MODEL_KEY: model_list,
        }

    def _export_element(self, element: object) -> Optional[Dict[str, object]]:
        """Serialize one element: its curated exporter, or the generic container walk.

        Args:
            element: A wrapped or raw model element.

        Returns:
            A YAML dict for the element, or None when the element cannot be
            read (recorded in ``exchange_stats['skipped']``).
        """
        if element is None:
            return None
        wrapped = self._wrap_if_needed(element)
        meta_class: Optional[str] = None
        try:
            meta_class = wrapped.meta_class
            exporter = _EXPORTERS.get(ExchangeSchema.normalize_type(meta_class))
            spec = self._export_container(wrapped, meta_class) if exporter is None else exporter(self, wrapped)
            # The document ``type`` is always the element's real metaclass — the
            # string ``addNewAggr`` takes — even when a curated exporter spells
            # its dispatch key ("Relation" for an element stored as "AssociationEnd").
            spec[ExchangeSchema.TYPE_KEY] = meta_class
            self._attach_common_fields(spec, wrapped)
        except Exception as exc:
            self.logger.warning("Skipping %s '%s': %s", meta_class, self._safe_name(wrapped), exc)
            self._record_skipped(wrapped, meta_class, exc)
            return None
        return spec

    def _record_skipped(self, element: IRPModelElement, meta_class: Optional[str], error: Exception) -> None:
        """Record an element that could not be exported (no-op without stats)."""
        if self.exchange_stats is not None:
            self.exchange_stats["skipped"].append({"name": self._safe_name(element), "meta_class": meta_class, "error": str(error)})

    def _safe_name(self, element: IRPModelElement) -> Optional[str]:
        """Return element's name, or None if it cannot be read."""
        try:
            return element.name
        except Exception:
            return None

    def _export_package(self, pkg: IRPModelElement) -> Dict[str, object]:
        return self._export_container(pkg, "Package")

    def _export_class(self, cls: IRPModelElement) -> Dict[str, object]:
        return self._export_container(cls, "Class")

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
        return_name = self._reference(return_classifier)
        if return_name:
            spec["return_type"] = return_name
        is_static = self._safe_read(lambda: operation.is_static)
        if is_static is not None:
            spec["is_static"] = bool(is_static)
        arguments = self._export_collection(self._safe_read(lambda: operation.arguments))
        if arguments:
            spec["arguments"] = arguments
        return spec

    def _export_argument(self, arg: IRPModelElement) -> Dict[str, object]:
        argument = cast(IRPArgument, arg)  # registry guarantees IRPArgument (type via IRPVariable)
        spec: Dict[str, object] = {"name": argument.name, "type": "Argument"}
        type_classifier = cast(Optional[IRPModelElement], self._safe_read(lambda: argument.type))
        type_name = self._reference(type_classifier)
        if type_name:
            spec["data_type"] = type_name
        direction = self._safe_read(lambda: argument.argument_direction)
        if direction:
            spec["direction"] = direction
        return spec

    def _export_attribute(self, element: IRPModelElement) -> Dict[str, object]:
        attribute = cast(IRPAttribute, element)  # registry guarantees IRPAttribute
        spec: Dict[str, object] = {"name": attribute.name, "type": "Attribute"}
        type_classifier = self._safe_read(lambda: attribute.type)
        type_name = self._reference(type_classifier)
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
        classifier = self._safe_read(lambda: obj.other_class)
        classifier_name = self._reference(classifier)
        if classifier_name:
            spec["classifier"] = classifier_name
        return spec

    def _export_enumeration_literal(self, literal: IRPModelElement) -> Dict[str, object]:
        return {"name": literal.name, "type": "EnumerationLiteral"}

    def _export_dependency(self, element: IRPModelElement) -> Dict[str, object]:
        dependency = cast(IRPDependency, element)  # registry guarantees IRPDependency
        spec: Dict[str, object] = {"name": dependency.name, "type": "Dependency"}
        target = self._safe_read(lambda: dependency.depends_on)
        target_name = self._reference(target)
        if target_name:
            spec["depends_on"] = target_name
        return spec

    def _export_generalization(self, gen: IRPModelElement) -> Dict[str, object]:
        generalization = cast(IRPGeneralization, gen)  # registry guarantees IRPGeneralization
        spec: Dict[str, object] = {"name": generalization.name, "type": "Generalization"}
        base = self._safe_read(lambda: generalization.base_class)
        base_name = self._reference(base)
        if base_name:
            spec["base_class"] = base_name
        visibility = self._safe_read(lambda: generalization.visibility)
        if visibility:
            spec["visibility"] = visibility
        is_virtual = self._safe_read(lambda: generalization.is_virtual)
        if is_virtual is not None:
            spec["is_virtual"] = bool(is_virtual)
        return spec

    def _export_relation(self, element: IRPModelElement) -> Dict[str, object]:
        rel = cast(IRPRelation, element)  # registry maps Relation/Association(End) here
        spec: Dict[str, object] = {"name": rel.name, "type": "Relation"}
        relation_type = self._safe_read(lambda: rel.relation_type)
        if relation_type:
            spec["relation_type"] = relation_type
        source = self._safe_read(lambda: rel.of_class)
        source_name = self._reference(source)
        if source_name:
            spec["from"] = source_name
        target = self._safe_read(lambda: rel.other_class)
        target_name = self._reference(target)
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
        contract_name = self._safe_read(lambda: contract.name) if contract is not None else None
        # Rhapsody creates a <port>_implicitContract class when no explicit
        # contract is set; exporting it would fake a contract the port lacks.
        if isinstance(contract_name, str) and not contract_name.endswith("_implicitContract"):
            reference = self._reference(contract)
            if reference:
                spec["contract"] = reference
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
        base_name = self._reference(base)
        if base_name:
            spec["base_event"] = base_name
        sup = self._safe_read(lambda: event.super_event)
        sup_name = self._reference(sup)
        if sup_name:
            spec["super_event"] = sup_name
        return spec

    def _export_event_reception(self, element: IRPModelElement) -> Dict[str, object]:
        reception = cast(IRPEventReception, element)  # registry guarantees IRPEventReception
        spec: Dict[str, object] = {"name": reception.name, "type": "EventReception"}
        event = self._safe_read(reception.get_event)  # bound method: no lambda needed
        event_name = self._reference(event)
        if event_name:
            spec["event"] = event_name
        return spec

    def _export_actor(self, actor: IRPModelElement) -> Dict[str, object]:
        """Actors are classifier containers; children (ports, operations) round-trip."""
        return self._export_container(actor, "Actor")

    def _export_use_case(self, use_case: IRPModelElement) -> Dict[str, object]:
        """Use cases are classifier containers; children (operations) round-trip."""
        return self._export_container(use_case, "UseCase")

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

    def _export_constraint(self, constraint: IRPModelElement) -> Dict[str, object]:
        """Export a constraint element (name/type plus common stereotypes/tags)."""
        return {"name": constraint.name, "type": "Constraint"}

    def _export_stereotypes(self, element: IRPModelElement) -> List[str]:
        result: List[str] = []
        try:
            collection = element.stereotypes
            for st in collection:
                try:
                    result.append(st.name)
                except Exception:
                    continue
        except Exception:
            return result
        return result

    def _export_tags(self, element: IRPModelElement) -> Dict[str, str]:
        result: Dict[str, str] = {}
        try:
            collection = element.all_tags
            for tag in collection:
                try:
                    name = tag.name
                    # IRPTag exposes the pywin32 ``value`` property; there is no
                    # ``getValue`` in the generated interface.
                    value = tag.value
                    if name and value is not None:
                        result[name] = str(value)
                except Exception:
                    continue
        except Exception:
            return result
        return result

    # --- Private helpers ---

    def _wrap_if_needed(self, element: object) -> IRPModelElement:
        if isinstance(element, IRPModelElement):
            return element
        try:
            cast(_WrappedElement, element).get_meta_class  # noqa: B018 - probe, not a value use
            return cast(IRPModelElement, element)
        except AttributeError:
            return cast(IRPModelElement, IRPModelElement.wrap(element))

    def _export_container(self, container: IRPModelElement, type_name: str) -> Dict[str, object]:
        spec: Dict[str, object] = {"name": container.name, "type": type_name}
        children = self._collect_children(container)
        child_specs = self._export_children(children)
        if child_specs:
            spec["children"] = child_specs
        return spec

    def _export_children(self, children: List[IRPModelElement]) -> List[Dict[str, object]]:
        result: List[Dict[str, object]] = []
        for child in children:
            spec = self._export_element(child)
            if spec is not None:
                result.append(spec)
        return result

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

    @staticmethod
    def _scalar(value: object) -> Optional[object]:
        """Return only JSON-safe scalar values (mocks and wrappers are ignored)."""
        return value if isinstance(value, (str, int, bool)) else None

    def _collection_names(self, collection: Optional[IRPCollection]) -> List[str]:
        """Read element names from a 1-based IRPCollection."""
        names: List[str] = []
        if collection is None:
            return names
        try:
            count = int(collection.count)
            for index in range(1, count + 1):
                item = cast(IRPModelElement, collection.get_item(index))
                try:
                    raw_name = item.name
                except Exception:
                    continue  # one unreadable name must not abort the collection read
                name = self._scalar(raw_name)
                if name:
                    names.append(str(name))
        except Exception:
            pass
        return names

    def _collection_references(self, collection: Optional[IRPCollection]) -> List[str]:
        """Read full-path references from a 1-based IRPCollection."""
        references: List[str] = []
        if collection is None:
            return references
        try:
            count = int(collection.count)
            for index in range(1, count + 1):
                reference = self._reference(collection.get_item(index))
                if reference:
                    references.append(reference)
        except Exception:
            pass
        return references

    def _reference(self, element: object) -> Optional[str]:
        """Serialize one reference as a full path relative to the export root.

        Import can then descend the path directly instead of searching the
        whole project recursively. Elements outside the export root keep their
        full path; elements without a readable path fall back to their name.
        """
        if element is None:
            return None
        wrapped = self._wrap_if_needed(element)
        path = self._safe_read(lambda: wrapped.get_full_path_name())
        name = self._safe_read(lambda: wrapped.name)
        if isinstance(path, str) and path:
            parts = path.split("::")
            # Rhapsody encodes some nested elements (implicit contract classes,
            # relations) as ``Owner.Child`` in the last path segment, or reports
            # the owner's path for them. Normalize to ``Owner::Child`` so the
            # importer can descend to the element itself.
            if isinstance(name, str) and name:
                if "." in parts[-1]:
                    owner = parts[-1].split(".", 1)[0]
                    parts[-1:] = [owner, name] if owner else [name]
                elif parts[-1] != name:
                    parts.append(name)
            reference = "::".join(parts)
            prefix = self._root_path + "::"
            if self._root_path and reference.startswith(prefix):
                return reference[len(prefix) :]
            return reference
        return str(name) if name is not None else None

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
        target_name = self._reference(target)
        if target_name:
            spec["target"] = target_name
        return spec

    def _export_table_view(self, element: IRPModelElement) -> Dict[str, object]:
        view = cast(IRPTableView, element)  # registry guarantees IRPTableView
        spec: Dict[str, object] = {"name": view.name, "type": "TableView"}
        include_descendants = self._safe_read(lambda: view.include_descendants)
        if include_descendants is not None:
            spec["include_descendants"] = int(include_descendants)
        # ``use_owner_scope`` is not exported: the pywin32 wrapper's
        # get/set_use_owner_scope are JavaDoc-only stubs (documented
        # unavailable) that raise NotImplementedError — there is no live
        # value to read.
        scope = self._safe_read(view.get_scope)
        references = self._collection_references(scope)
        if references:
            spec["scope"] = references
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
                try:
                    model = item.model_object
                except Exception:
                    model = None
                if model is not None:
                    reference = self._reference(model)
                    if reference:
                        entry["model_element"] = reference
                geometry = self._read_geometry(item)
                if geometry is not None:
                    entry[ExchangeSchema.GEOMETRY_KEY] = geometry
                entries.append(entry)
        except Exception:
            pass
        return entries

    def _read_geometry(self, item: IRPGraphElement) -> Optional[Dict[str, int]]:
        """Read x/y/width/height from a graph node's graphical properties."""
        position = self._safe_read(lambda: item.get_graphical_property("Position"))
        width = self._safe_read(lambda: item.get_graphical_property("Width"))
        height = self._safe_read(lambda: item.get_graphical_property("Height"))
        if position is None or width is None or height is None:
            return None
        position_value = self._safe_read(lambda: position.value)
        width_value = self._safe_read(lambda: width.value)
        height_value = self._safe_read(lambda: height.value)
        if position_value is None or width_value is None or height_value is None:
            return None
        try:
            x_text, y_text = str(position_value).split(",", 1)
            return {
                "x": int(x_text.strip()),
                "y": int(y_text.strip()),
                "width": int(str(width_value).strip()),
                "height": int(str(height_value).strip()),
            }
        except ValueError:
            return None

    def _export_object_model_diagram(self, element: IRPModelElement) -> Dict[str, object]:
        return self._export_diagram(element, "ObjectModelDiagram")

    def _export_sequence_diagram(self, element: IRPModelElement) -> Dict[str, object]:
        return self._export_diagram(element, "SequenceDiagram")

    def _export_diagram(self, element: IRPModelElement, type_name: str) -> Dict[str, object]:
        diagram = cast(IRPDiagram, element)  # both diagram wrappers extend IRPDiagram
        spec: Dict[str, object] = {"name": diagram.name, "type": type_name}
        description = self._scalar(self._safe_read(lambda: diagram.description))
        if description:
            spec["description"] = description
        elements = self._safe_read(diagram.get_elements_in_diagram)  # bound method
        spec["elements"] = self._collection_references(elements)
        spec["graphics"] = self._export_graphics(diagram)
        return spec

    def _attach_common_fields(self, spec: Dict[str, object], element: IRPModelElement) -> None:
        stereotypes = self._export_stereotypes(element)
        if stereotypes:
            spec["stereotypes"] = stereotypes
        tags = self._export_tags(element)
        if tags:
            spec["tags"] = tags
        description = self._safe_read(lambda: element.description)
        if description:
            spec[ExchangeSchema.DESCRIPTION_KEY] = str(description)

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
            name = self._reference(item)
            if name:
                result.append(name)
        return result


#: Curated exporters by exchange type — exactly ``ExchangeSchema.CURATED_TYPES``.
#: Handler bodies cast the registry-wrapped element to its concrete wrapper
#: class (see the registry/dispatch invariant in the exchange plan and the
#: comment on each handler). Every other metaclass takes the generic container
#: walk in ``_export_element``.
_EXPORTERS: Dict[str, Callable[[RhapsodyExporter, IRPModelElement], Dict[str, object]]] = {
    "Package": RhapsodyExporter._export_package,
    "Class": RhapsodyExporter._export_class,
    "Operation": RhapsodyExporter._export_operation,
    "Argument": RhapsodyExporter._export_argument,
    "Attribute": RhapsodyExporter._export_attribute,
    "Type": RhapsodyExporter._export_type,
    "Object": RhapsodyExporter._export_object,
    "EnumerationLiteral": RhapsodyExporter._export_enumeration_literal,
    "Dependency": RhapsodyExporter._export_dependency,
    "Generalization": RhapsodyExporter._export_generalization,
    "Relation": RhapsodyExporter._export_relation,
    "Port": RhapsodyExporter._export_port,
    "Event": RhapsodyExporter._export_event,
    "EventReception": RhapsodyExporter._export_event_reception,
    "Actor": RhapsodyExporter._export_actor,
    "UseCase": RhapsodyExporter._export_use_case,
    "Statechart": RhapsodyExporter._export_statechart,
    "Requirement": RhapsodyExporter._export_requirement,
    "Constraint": RhapsodyExporter._export_constraint,
    "Tag": RhapsodyExporter._export_tag,
    "HyperLink": RhapsodyExporter._export_hyperlink,
    "TableView": RhapsodyExporter._export_table_view,
    "ObjectModelDiagram": RhapsodyExporter._export_object_model_diagram,
    "SequenceDiagram": RhapsodyExporter._export_sequence_diagram,
}
