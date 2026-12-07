"""Rhapsody model -> YAML dict exporter.

SWR_XCH_001: Export Command (root ``export``)
SWR_XCH_014: Generic Element Exchange
"""

import logging
from collections.abc import Iterable
from typing import Callable, Dict, List, Optional, TypedDict, cast

from rhapsody_cli.exchange.core import RhapsodyModelHelper
from rhapsody_cli.exchange.schema import DESCRIPTION_KEY, PROJECT_KEY, RHAPSODY_MODEL_KEY, SCHEMA_VERSION, TYPE_KEY, VERSION_KEY, normalize_exchange_type
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement

_LOGGER = logging.getLogger(__name__)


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
        project_name = self._get_project_name(wrapped)
        children = self._collect_children(wrapped)
        model_list: List[Dict[str, object]] = []
        for child in children:
            spec = self._export_element(child)
            if spec is not None:
                self.exchange_stats["elements"] += 1
                model_list.append(spec)
        return {
            VERSION_KEY: SCHEMA_VERSION,
            PROJECT_KEY: project_name,
            RHAPSODY_MODEL_KEY: model_list,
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
            exporter = _EXPORTERS.get(normalize_exchange_type(meta_class))
            spec = self._export_container(wrapped, meta_class) if exporter is None else exporter(self, wrapped)
            # The document ``type`` is always the element's real metaclass — the
            # string ``addNewAggr`` takes — even when a curated exporter spells
            # its dispatch key ("Relation" for an element stored as "AssociationEnd").
            spec[TYPE_KEY] = meta_class
            self._attach_common_fields(spec, wrapped)
        except Exception as exc:
            _LOGGER.warning("Skipping %s '%s': %s", meta_class, self._safe_name(wrapped), exc)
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

    def _export_type(self, type_element: IRPModelElement) -> Dict[str, object]:
        spec: Dict[str, object] = {"name": type_element.name, "type": "Type"}
        kind = self._safe_get(type_element, "kind")
        if kind:
            spec["kind"] = kind
        if kind == "Enumeration":
            literals = self._export_collection(type_element, "enumeration_literals")
            if literals:
                spec["literals"] = literals
        elif kind == "Structure":
            children = self._collect_children(type_element)
            child_specs = self._export_children(children)
            if child_specs:
                spec["children"] = child_specs
        return spec

    def _export_operation(self, op: IRPModelElement) -> Dict[str, object]:
        spec: Dict[str, object] = {"name": op.name, "type": "Operation"}
        return_classifier = cast(Optional[IRPModelElement], self._safe_get(op, "returns"))
        return_name = self.get_classifier_name(return_classifier) if return_classifier is not None else None
        if return_name:
            spec["return_type"] = return_name
        is_static = self._safe_get(op, "is_static")
        if is_static is not None:
            spec["is_static"] = bool(is_static)
        arguments = self._export_collection(op, "arguments")
        if arguments:
            spec["arguments"] = arguments
        return spec

    def _export_argument(self, arg: IRPModelElement) -> Dict[str, object]:
        spec: Dict[str, object] = {"name": arg.name, "type": "Argument"}
        type_classifier = cast(Optional[IRPModelElement], self._safe_prop(arg, "type"))
        type_name = self.get_classifier_name(type_classifier) if type_classifier is not None else None
        if type_name:
            spec["data_type"] = type_name
        direction = self._safe_get(arg, "argument_direction")
        if direction:
            spec["direction"] = direction
        return spec

    def _export_attribute(self, attr: IRPModelElement) -> Dict[str, object]:
        spec: Dict[str, object] = {"name": attr.name, "type": "Attribute"}
        type_classifier = cast(Optional[IRPModelElement], self._safe_prop(attr, "type"))
        type_name = self.get_classifier_name(type_classifier) if type_classifier is not None else None
        if type_name:
            spec["data_type"] = type_name
        visibility = self._safe_get(attr, "visibility")
        if visibility:
            spec["visibility"] = visibility
        multiplicity = self._safe_get(attr, "multiplicity")
        if multiplicity:
            spec["multiplicity"] = multiplicity
        is_static = self._safe_get(attr, "is_static")
        if is_static is not None:
            spec["is_static"] = bool(is_static)
        return spec

    def _export_object(self, obj: IRPModelElement) -> Dict[str, object]:
        spec: Dict[str, object] = {"name": obj.name, "type": "Object"}
        classifier = cast(Optional[IRPModelElement], self._safe_prop(obj, "of_class"))
        classifier_name = self.get_classifier_name(classifier) if classifier is not None else None
        if classifier_name:
            spec["classifier"] = classifier_name
        return spec

    def _export_enumeration_literal(self, literal: IRPModelElement) -> Dict[str, object]:
        return {"name": literal.name, "type": "EnumerationLiteral"}

    def _export_dependency(self, dep: IRPModelElement) -> Dict[str, object]:
        spec: Dict[str, object] = {"name": dep.name, "type": "Dependency"}
        target = self._safe_prop(dep, "depends_on")
        target_name = self._classifier_name(target)
        if target_name:
            spec["depends_on"] = target_name
        return spec

    def _export_generalization(self, gen: IRPModelElement) -> Dict[str, object]:
        spec: Dict[str, object] = {"name": gen.name, "type": "Generalization"}
        base = self._safe_prop(gen, "base_class")
        base_name = self._classifier_name(base)
        if base_name:
            spec["base_class"] = base_name
        visibility = self._safe_prop(gen, "visibility")
        if visibility:
            spec["visibility"] = visibility
        is_virtual = self._safe_prop(gen, "is_virtual")
        if is_virtual is not None:
            spec["is_virtual"] = bool(is_virtual)
        return spec

    def _export_relation(self, rel: IRPModelElement) -> Dict[str, object]:
        spec: Dict[str, object] = {"name": rel.name, "type": "Relation"}
        relation_type = self._safe_prop(rel, "relation_type")
        if relation_type:
            spec["relation_type"] = relation_type
        source = self._safe_prop(rel, "of_class")
        source_name = self._classifier_name(source)
        if source_name:
            spec["from"] = source_name
        target = self._safe_prop(rel, "other_class")
        target_name = self._classifier_name(target)
        if target_name:
            spec["to"] = target_name
        multiplicity = self._safe_prop(rel, "multiplicity")
        if multiplicity:
            spec["multiplicity"] = multiplicity
        is_navigable = self._safe_prop(rel, "is_navigable")
        if is_navigable is not None:
            spec["is_navigable"] = bool(is_navigable)
        role = self._safe_prop(rel, "relation_role_name")
        if role:
            spec["role"] = role
        visibility = self._safe_prop(rel, "visibility")
        if visibility:
            spec["visibility"] = visibility
        return spec

    def _export_port(self, port: IRPModelElement) -> Dict[str, object]:
        spec: Dict[str, object] = {"name": port.name, "type": "Port"}
        is_behavioral = self._safe_get(port, "is_behavioral")
        if is_behavioral is not None:
            spec["is_behavioral"] = bool(is_behavioral)
        is_reversed = self._safe_get(port, "is_reversed")
        if is_reversed is not None:
            spec["is_reversed"] = bool(is_reversed)
        contract = cast(Optional[IRPModelElement], getattr(port, "port_contract", None))
        contract_name = self._classifier_name(contract)
        if contract_name:
            spec["contract"] = contract_name
        provided = self._export_name_list(port, "provided_interfaces")
        if provided:
            spec["provided_interfaces"] = provided
        required = self._export_name_list(port, "required_interfaces")
        if required:
            spec["required_interfaces"] = required
        return spec

    def _export_event(self, event: IRPModelElement) -> Dict[str, object]:
        spec: Dict[str, object] = {"name": event.name, "type": "Event"}
        base = self._safe_prop(event, "base_event")
        base_name = self._classifier_name(base)
        if base_name:
            spec["base_event"] = base_name
        sup = self._safe_prop(event, "super_event")
        sup_name = self._classifier_name(sup)
        if sup_name:
            spec["super_event"] = sup_name
        return spec

    def _export_event_reception(self, reception: IRPModelElement) -> Dict[str, object]:
        spec: Dict[str, object] = {"name": reception.name, "type": "EventReception"}
        event = self._safe_get(reception, "get_event")
        event_name = self._classifier_name(event)
        if event_name:
            spec["event"] = event_name
        return spec

    def _export_actor(self, actor: IRPModelElement) -> Dict[str, object]:
        """Actors are classifier containers; children (ports, operations) round-trip."""
        return self._export_container(actor, "Actor")

    def _export_use_case(self, use_case: IRPModelElement) -> Dict[str, object]:
        """Use cases are classifier containers; children (operations) round-trip."""
        return self._export_container(use_case, "UseCase")

    def _export_statechart(self, statechart: IRPModelElement) -> Dict[str, object]:
        """Export a statechart shell (name/type); state contents remain out of scope."""
        spec: Dict[str, object] = {"name": statechart.name, "type": "Statechart"}
        is_main = self._safe_prop(statechart, "is_main_behavior")
        if is_main is not None:
            spec["is_main_behavior"] = bool(is_main)
        return spec

    def _export_requirement(self, requirement: IRPModelElement) -> Dict[str, object]:
        """Export a requirement's ID and free-text body."""
        spec: Dict[str, object] = {"name": requirement.name, "type": "Requirement"}
        requirement_id = self._safe_prop(requirement, "requirement_id")
        if requirement_id:
            spec["requirement_id"] = requirement_id
        body = self._safe_prop(requirement, "body")
        if body:
            spec["body"] = body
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
        if callable(getattr(element, "get_meta_class", None)):
            return cast(IRPModelElement, element)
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

    def _export_collection(self, element: IRPModelElement, member_name: str) -> List[Dict[str, object]]:
        try:
            value = getattr(element, member_name)
        except Exception:
            return []
        collection: Iterable[object] = value() if callable(value) else value
        if collection is None:
            return []
        result: List[Dict[str, object]] = []
        for item in collection:
            spec = self._export_element(item)
            if spec is not None:
                result.append(spec)
        return result

    @staticmethod
    def _scalar(value: object) -> Optional[object]:
        """Return only JSON-safe scalar values (mocks and wrappers are ignored)."""
        return value if isinstance(value, (str, int, bool)) else None

    def _collection_names(self, collection: object) -> List[str]:
        """Read element names from a 1-based IRPCollection-like object."""
        names: List[str] = []
        try:
            count = int(collection.count)  # type: ignore[attr-defined]
            for index in range(1, count + 1):
                element = collection.get_item(index)  # type: ignore[attr-defined]
                name = self._scalar(self._safe_get(element, "name"))
                if name:
                    names.append(str(name))
        except Exception:
            pass
        return names

    def _export_tag(self, tag: IRPModelElement) -> Dict[str, object]:
        spec: Dict[str, object] = {"name": tag.name, "type": "Tag"}
        for key in ("value", "multiplicity", "tag_meta_class"):
            value = self._scalar(self._safe_get(tag, key))
            if value not in (None, ""):
                spec[key] = value
        for key in ("base", "from_profile"):
            related = self._safe_get(tag, key)
            name = self._scalar(self._safe_get(related, "name")) if related is not None else None
            if name:
                spec[key] = name
        return spec

    def _export_hyperlink(self, link: IRPModelElement) -> Dict[str, object]:
        spec: Dict[str, object] = {"name": link.name, "type": "HyperLink"}
        url = self._scalar(self._safe_get(link, "url"))
        if url:
            spec["url"] = url
        target = self._safe_get(link, "target")
        target_name = self._scalar(self._safe_get(target, "name")) if target is not None else None
        if target_name:
            spec["target"] = target_name
        return spec

    def _export_table_view(self, view: IRPModelElement) -> Dict[str, object]:
        spec: Dict[str, object] = {"name": view.name, "type": "TableView"}
        for key in ("include_descendants", "use_owner_scope"):
            value = self._scalar(self._safe_get(view, key))
            if value is not None:
                spec[key] = value
        scope = self._safe_get(view, "get_scope")
        if scope is not None:
            spec["scope"] = self._collection_names(scope)
        try:
            content = view.get_content("ASCII")  # type: ignore[attr-defined]
            if isinstance(content, str) and content:
                spec["content"] = content
        except Exception:
            pass
        return spec

    def _export_graphics(self, diagram: IRPModelElement) -> List[Dict[str, object]]:
        entries: List[Dict[str, object]] = []
        graphics = self._safe_prop(diagram, "graphical_elements")
        if graphics is None:
            return entries
        try:
            count = int(graphics.count)  # type: ignore[attr-defined]
            for index in range(1, count + 1):
                item = graphics.get_item(index)  # type: ignore[attr-defined]
                entry: Dict[str, object] = {"type": type(item).__name__}
                model = self._safe_get(item, "model_object")
                if model is not None:
                    name = self._scalar(self._safe_get(model, "name"))
                    if name:
                        entry["model_element"] = name
                entries.append(entry)
        except Exception:
            pass
        return entries

    def _export_object_model_diagram(self, diagram: IRPModelElement) -> Dict[str, object]:
        return self._export_diagram(diagram, "ObjectModelDiagram")

    def _export_sequence_diagram(self, diagram: IRPModelElement) -> Dict[str, object]:
        return self._export_diagram(diagram, "SequenceDiagram")

    def _export_diagram(self, diagram: IRPModelElement, type_name: str) -> Dict[str, object]:
        spec: Dict[str, object] = {"name": diagram.name, "type": type_name}
        description = self._scalar(self._safe_get(diagram, "description"))
        if description:
            spec["description"] = description
        elements = self._safe_get(diagram, "get_elements_in_diagram")
        spec["elements"] = self._collection_names(elements) if elements is not None else []
        spec["graphics"] = self._export_graphics(diagram)
        return spec

    def _safe_get(self, element: object, member_name: str) -> Optional[object]:
        try:
            value = getattr(element, member_name)
            return value() if callable(value) else value  # type: ignore[no-any-return]
        except Exception:
            return None

    def _safe_prop(self, element: IRPModelElement, prop_name: str) -> Optional[object]:
        """Read a Python property without calling it (wrapper objects are not callable).

        A COM-backed property whose getter raises ``RhapsodyRuntimeException``
        (for example ``relationType`` on a bare ``Association``) must not skip
        the whole element, so every read is guarded here.
        """
        try:
            return getattr(element, prop_name)  # type: ignore[no-any-return]
        except Exception:
            return None

    def _attach_common_fields(self, spec: Dict[str, object], element: IRPModelElement) -> None:
        stereotypes = self._export_stereotypes(element)
        if stereotypes:
            spec["stereotypes"] = stereotypes
        tags = self._export_tags(element)
        if tags:
            spec["tags"] = tags
        description = self._safe_prop(element, "description")
        if description:
            spec[DESCRIPTION_KEY] = str(description)

    def _export_name_list(self, element: IRPModelElement, member_name: str) -> List[str]:
        try:
            value = getattr(element, member_name)
            collection: Iterable[object] = value() if callable(value) else value
            if collection is None:
                return []
            result: List[str] = []
            for item in collection:
                name = self._classifier_name(item)
                if name:
                    result.append(name)
            return result
        except Exception:
            return []

    def _classifier_name(self, classifier: object) -> Optional[str]:
        if classifier is None:
            return None
        try:
            wrapped = self._wrap_if_needed(classifier)
            return wrapped.name
        except Exception:
            return None


#: Curated exporters by exchange type — exactly ``exchange.schema.CURATED_TYPES``.
#: Every other metaclass takes the generic container walk in ``_export_element``.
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
