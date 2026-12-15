"""Tests for RhapsodyImporter.

UTS_XCH_00037: import_template rejects wrong schema version
UTS_XCH_00038: import_template processes each top-level spec
UTS_XCH_00039: _process_element dispatches Package and recurses children
UTS_XCH_00040: _process_element dispatches Class
UTS_XCH_00041: _process_element dispatches Operation (on Class)
UTS_XCH_00042: _process_element dispatches Attribute
UTS_XCH_00043: _process_element dispatches Argument (via Operation extras)
UTS_XCH_00044: _process_element dispatches Type with kind
UTS_XCH_00045: _process_element dispatches Object
UTS_XCH_00046: _process_element dispatches EnumerationLiteral (via Type extras)
UTS_XCH_00047: _process_element applies stereotypes and tags
UTS_XCH_00048: _process_element creates an unlisted type through addNewAggr
UTS_XCH_00049: _apply_operation_extras sets return_type
UTS_XCH_00050: _apply_operation_extras sets is_static
UTS_XCH_00051: _apply_operation_extras creates arguments
UTS_XCH_00052: _apply_argument_extras sets data_type
UTS_XCH_00053: _apply_argument_extras sets direction
UTS_XCH_00054: _apply_attribute_extras sets data_type, visibility, multiplicity, is_static
UTS_XCH_00055: _apply_type_extras creates enumeration literals
UTS_XCH_00056: _apply_object_extras sets classifier
UTS_XCH_00057: _apply_operation_extras warns on unresolvable return_type
UTS_XCH_00058: _apply_dependency_extras wires source/target
UTS_XCH_00059: _apply_generalization_extras wires derived/base
UTS_XCH_00060: _apply_relation_extras wires source/target and properties
UTS_XCH_00061: _apply_port_extras sets flags, contract, interfaces
UTS_XCH_00062: _apply_event_extras sets base_event and super_event
UTS_XCH_00063: _apply_event_reception_extras sets event reference
UTS_XCH_00064: _process_element dispatches 6 new element types
UTS_XCH_00095: the find-or-create lookup is symmetric with the export walk
UTS_XCH_00097: every element type without a curated creator is created through addNewAggr
UTS_XCH_00098: a type Rhapsody refuses is reported; its siblings are still imported
UTS_XCH_00099: documents carry the live metaclass; dispatch normalizes it
UTS_XCH_00100: the element description round-trips as a common field
UTS_XCH_00102: a malformed document is rejected before anything is created
"""

import logging
from typing import AbstractSet, Dict, Generator, List, Optional, Tuple, cast
from unittest.mock import MagicMock, Mock, patch

import pytest

from rhapsody_cli.exceptions import CliExecutionError, RhapsodyRuntimeException
from rhapsody_cli.exchange.importer import RhapsodyImporter
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_argument import IRPArgument
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_association_class import IRPAssociationClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_attribute import IRPAttribute
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_dependency import IRPDependency
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event import IRPEvent
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event_reception import IRPEventReception
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_generalization import IRPGeneralization
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_hyperlink import IRPHyperLink
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance import IRPInstance
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_object_model_diagram import IRPObjectModelDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_operation import IRPOperation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_port import IRPPort
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_relation import IRPRelation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_requirement import IRPRequirement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sequence_diagram import IRPSequenceDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_statechart import IRPStatechart
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_view import IRPTableView
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_tag import IRPTag
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_type import IRPType


class _UnsupportedFieldElement:
    """Fake element whose COM surface rejects specific field assignments."""

    name = "limited"

    def __setattr__(self, key: str, value: object) -> None:
        if key in {"derived_class", "base_class", "visibility", "is_virtual", "multiplicity", "is_static", "returns", "type"}:
            raise AttributeError(f"object has no attribute '{key}'")
        object.__setattr__(self, key, value)


def _rejecting_element(rejected: "AbstractSet[str]", name: str = "elem") -> object:
    """Fake element whose COM setters reject the listed fields."""

    class _Rejecting:
        def __init__(self) -> None:
            object.__setattr__(self, "name", name)
            object.__setattr__(self, "_rejected", rejected)

        def __setattr__(self, key: str, value: object) -> None:
            if key in object.__getattribute__(self, "_rejected"):
                raise RhapsodyRuntimeException(f"cannot set {key}")
            object.__setattr__(self, key, value)

    return _Rejecting()


def _make_importer(project: Optional[IRPModelElement] = None) -> RhapsodyImporter:
    """Build a RhapsodyImporter with mocked app and project (skips connect)."""
    importer = RhapsodyImporter.__new__(RhapsodyImporter)
    importer.app = MagicMock()
    importer.project = cast(Optional["IRPProject"], project)
    return importer


class TestWarnWithoutImportRun:
    """_warn degrades to log-only when no import run initialized the stats."""

    def test_warn_before_import_is_log_only(self) -> None:
        importer = _make_importer()

        # Must not raise even though exchange_stats is None.
        importer._warn("Cannot set %s", "field")

        assert importer.exchange_stats is None


class TestGuardedOperationExtras:
    """Rejected Operation field writes warn-and-skip instead of aborting (SWR_XCH_009)."""

    def test_rejected_return_type_warns_and_continues(self) -> None:
        classifier = MagicMock()
        classifier.name = "int"
        project = MagicMock()
        project.get_nested_elements.return_value = [classifier]
        importer = _make_importer(project=project)
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        operation = _UnsupportedFieldElement()

        # return_type resolves; the assignment itself must not raise out of here.
        importer._apply_operation_extras(cast("IRPOperation", operation), {"return_type": "int", "is_static": True})

        stats = importer.exchange_stats
        assert stats is not None
        assert any("is_static" in warning for warning in stats["warnings"])

    def test_rejected_is_static_warns_and_continues(self) -> None:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        operation = _UnsupportedFieldElement()

        importer._apply_operation_extras(cast("IRPOperation", operation), {"is_static": True})

        stats = importer.exchange_stats
        assert stats is not None
        assert any("is_static" in warning for warning in stats["warnings"])


class TestApplyStatechartExtras:
    """is_main_behavior=true promotes the statechart via setAsMainBehavior."""

    def test_main_behavior_calls_set_as_main_behavior(self) -> None:
        importer = _make_importer()
        chart = MagicMock()
        chart.name = "ExampleStatechart"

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
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        requirement = MagicMock()
        requirement.name = "ExampleRequirement"

        importer._apply_requirement_extras(cast("IRPRequirement", requirement), {"requirement_id": "REQ-1", "body": "text"})

        assert requirement.requirement_id == "REQ-1"
        stats = importer.exchange_stats
        assert stats is not None
        assert any("body" in warning for warning in stats["warnings"])


class TestApplyTableViewUseOwnerScope:
    """use_owner_scope is a JavaDoc-only stub (documented_unavailable) — warn, never call it."""

    def test_use_owner_scope_warns_and_never_calls_the_stub(self) -> None:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        view = MagicMock()
        view.name = "ExampleView"
        view.set_use_owner_scope.side_effect = NotImplementedError("setUseOwnerScope is not exposed")

        importer._apply_table_view_extras(cast("IRPTableView", view), {"include_descendants": 1, "use_owner_scope": 1})

        view.set_use_owner_scope.assert_not_called()
        stats = importer.exchange_stats
        assert stats is not None
        assert any("use_owner_scope" in warning for warning in stats["warnings"])

    def test_scope_wiring_survives_use_owner_scope_key(self) -> None:
        """A scope list still wires set_scope even with the stub unavailable."""
        target = MagicMock()
        target.name = "A"
        project = MagicMock()
        project.get_nested_elements.return_value = [target]
        importer = _make_importer(project=project)
        view = MagicMock()
        view.name = "ExampleView"

        importer._apply_table_view_extras(cast("IRPTableView", view), {"scope": ["A"]})

        view.set_scope.assert_called_once()

    def test_unresolved_scope_does_not_call_set_scope_on_empty_collection(self) -> None:
        importer = _make_importer()
        view = MagicMock()
        view.name = "ExampleView"

        importer._apply_table_view_extras(cast("IRPTableView", view), {"scope": ["Missing"]})

        view.set_scope.assert_not_called()
        cast(MagicMock, importer.app.create_new_collection).assert_not_called()


class TestApplyTagReadOnlyMembers:
    """base/from_profile are derived from the profile and have no setter — import ignores them silently."""

    def test_base_and_from_profile_are_ignored_without_warning(self) -> None:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        tag = MagicMock()
        tag.name = "InputPackage"

        importer._apply_tag_extras(cast("IRPTag", tag), {"base": "InputPackage", "from_profile": "ExampleProfile"})

        stats = importer.exchange_stats
        assert stats is not None
        assert stats["warnings"] == []


class TestApplyTagsUsesTagValue:
    """Stereotype tags go through getTag/setTagValue; plain properties keep setPropertyValue."""

    def test_defined_tag_is_set_via_set_tag_value(self) -> None:
        importer = _make_importer()
        element = MagicMock()
        element.name = "SharedName"
        tag = MagicMock()
        element.get_tag.return_value = tag

        importer.apply_tags(element, {"ExampleTag": "ExampleValue"})

        element.get_tag.assert_called_once_with("ExampleTag")
        element.set_tag_value.assert_called_once_with(tag, "ExampleValue")
        element.set_property_value.assert_not_called()

    def test_missing_local_tag_is_skipped_silently(self) -> None:
        """Mirrors Java setModelElementTagVaue: no getTag result means no write."""
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        element = MagicMock()
        element.name = "SharedName"
        element.get_tag.return_value = None

        importer.apply_tags(element, {"ExampleTag": "ExampleValue"})

        element.set_tag_value.assert_not_called()
        element.set_property_value.assert_not_called()
        stats = importer.exchange_stats
        assert stats is not None
        assert stats["warnings"] == []

    def test_full_path_key_uses_leaf_name_with_get_tag(self) -> None:
        importer = _make_importer()
        tag = MagicMock()
        element = MagicMock()
        element.name = "Target"
        element.get_tag.return_value = tag

        importer.apply_tags(element, {"View::SomeTag": "value"})

        element.get_tag.assert_called_once_with("SomeTag")
        element.set_tag_value.assert_called_once_with(tag, "value")

    def test_tag_rejection_is_warned_and_skipped(self) -> None:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        element = MagicMock()
        element.name = "SharedName"
        tag = MagicMock()
        element.get_tag.return_value = tag
        element.set_tag_value.side_effect = RhapsodyRuntimeException("0x80040002")

        importer.apply_tags(element, {"ExampleTag": "ExampleValue"})

        stats = importer.exchange_stats
        assert stats is not None
        assert any("ExampleTag" in warning for warning in stats["warnings"])


class TestObjectClassifierPrefersClass:
    """Package/Class name collisions resolve to the metaclass the site expects."""

    def _project_with_collision(self) -> "Tuple[MagicMock, MagicMock, MagicMock]":
        package = MagicMock()
        package.name = "SharedName"
        package.meta_class = "Package"
        package.get_nested_elements.return_value = []
        cls = MagicMock()
        cls.name = "SharedName"
        cls.meta_class = "Class"
        cls.get_nested_elements.return_value = []
        root = MagicMock()
        root.get_nested_elements.return_value = [package, cls]
        return root, package, cls

    def test_object_classifier_binds_to_the_class(self) -> None:
        """A classifier name collision must pick the Class,
        not the same-named Package (the old preorder-first pick caused a COM Type mismatch)."""
        root, package, cls = self._project_with_collision()
        importer = _make_importer(project=root)
        obj = MagicMock()
        obj.name = "exampleInstance"
        importer._deferred_classifiers = []

        importer._apply_object_extras(cast("IRPInstance", obj), {"classifier": "SharedName"})

        assert importer._deferred_classifiers == [(obj, cls, "SharedName")]


class TestResolveClassifierByPath:
    """Full-path references resolve by direct descent, without a recursive search."""

    def test_path_resolves_without_recursive_lookup(self) -> None:
        leaf = MagicMock()
        leaf.name = "Iface"
        leaf.meta_class = "Class"
        leaf.get_nested_elements.return_value = []
        package = MagicMock()
        package.name = "Pkg"
        package.meta_class = "Package"
        package.get_nested_elements.return_value = [leaf]
        root = MagicMock()
        root.get_nested_elements.return_value = [package]
        importer = _make_importer(project=root)

        with patch.object(importer, "_find_element_by_name") as recursive:
            resolved = importer.resolve_classifier("Pkg::Iface", "Class")

        assert resolved is leaf
        recursive.assert_not_called()

    def test_unresolved_interface_path_is_not_added(self) -> None:
        importer = _make_importer(project=MagicMock())
        port = MagicMock()
        port.name = "p1"
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}

        importer._apply_port_extras(cast("IRPPort", port), {"provided_interfaces": ["Missing::Iface"]})

        port.add_provided_interface.assert_not_called()
        stats = importer.exchange_stats
        assert stats is not None
        assert any("Cannot resolve provided_interface" in warning for warning in stats["warnings"])

    def test_document_project_name_is_not_recorded_as_unresolved(self) -> None:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._document_project_name = "SomeProject"

        assert importer.resolve_classifier("SomeProject") is None
        assert importer.exchange_stats is not None
        assert importer.exchange_stats["unresolved"] == []

    def test_unresolved_path_does_not_trigger_recursive_search(self) -> None:
        root = MagicMock()
        root.get_nested_elements.return_value = []
        importer = _make_importer(project=root)

        with patch.object(importer, "_find_element_by_name") as by_name, patch.object(importer, "_find_element_by_name_and_type") as by_type:
            resolved = importer.resolve_classifier("Missing::Iface", "Class")

        assert resolved is None
        by_name.assert_not_called()
        by_type.assert_not_called()

    def test_nested_contract_class_resolves_under_its_port(self) -> None:
        contract = MagicMock()
        contract.name = "port_0_implicitContract"
        contract.meta_class = "Class"
        contract.get_nested_elements.return_value = []
        port = MagicMock()
        port.name = "port_0"
        port.meta_class = "Port"
        port.get_nested_elements.return_value = [contract]
        package = MagicMock()
        package.name = "Pkg"
        package.meta_class = "Package"
        package.get_nested_elements.return_value = [port]
        root = MagicMock()
        root.get_nested_elements.return_value = [package]
        importer = _make_importer(project=root)

        resolved = importer.resolve_classifier("Pkg::port_0::port_0_implicitContract", "Class")

        assert resolved is contract

    def test_path_outside_import_root_resolves_from_project(self) -> None:
        leaf = MagicMock()
        leaf.name = "SomeEvent"
        leaf.meta_class = "Event"
        leaf.get_nested_elements.return_value = []
        folder = MagicMock()
        folder.name = "Types"
        folder.meta_class = "Package"
        folder.get_nested_elements.return_value = [leaf]
        profile = MagicMock()
        profile.name = "ProfilePkg"
        profile.meta_class = "Profile"
        profile.get_nested_elements.return_value = [folder]
        project = MagicMock()
        project.get_nested_elements.return_value = [profile]
        importer = _make_importer(project=MagicMock())
        importer.app = MagicMock()
        importer.app.active_project.return_value = project

        resolved = importer.resolve_by_path("ProfilePkg::Types::SomeEvent", "Event")

        assert resolved is leaf


class TestApplyStereotypesGuarded:
    """A rejected addStereotype warns and continues instead of aborting the import."""

    def test_rejected_stereotype_is_skipped_and_warned(self) -> None:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        element = MagicMock()
        element.name = "SharedName"
        element.meta_class = "Package"
        element.stereotypes = []

        def _add(name: str, meta_type: str) -> None:
            if name == "ExampleStereotype":
                raise RhapsodyRuntimeException("stereotype not found")

        element.add_stereotype.side_effect = _add

        importer.apply_stereotypes(element, ["OtherStereotype", "ExampleStereotype", "ThirdStereotype"])

        assert element.add_stereotype.call_count == 3  # every stereotype attempted
        stats = importer.exchange_stats
        assert stats is not None
        assert any("ExampleStereotype" in warning for warning in stats["warnings"])
        assert not any("OtherStereotype" in warning for warning in stats["warnings"])
        assert not any("ThirdStereotype" in warning for warning in stats["warnings"])

    def test_already_applied_stereotype_is_skipped(self) -> None:
        importer = _make_importer()
        element = MagicMock()
        element.name = "SharedName"
        element.meta_class = "Package"
        applied = MagicMock()
        applied.name = "OtherStereotype"
        element.stereotypes = [applied]

        importer.apply_stereotypes(element, ["OtherStereotype"])

        element.add_stereotype.assert_not_called()


class TestDiagramExtrasWarnOnUnresolvedElements:
    """Unresolvable diagram element names are reported, not silently dropped."""

    def test_unresolved_element_name_is_warned(self) -> None:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        diagram = MagicMock()
        diagram.name = "omd"

        importer._apply_diagram_extras(diagram, {"elements": ["Ghost"]})

        stats = importer.exchange_stats
        assert stats is not None
        assert any("Ghost" in warning for warning in stats["warnings"])

    def test_unresolved_graphic_model_element_is_warned(self) -> None:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        diagram = MagicMock()
        diagram.name = "seq"

        importer._apply_diagram_extras(diagram, {"elements": [], "graphics": [{"type": "IRPGraphNode", "model_element": "Ghost"}]})

        stats = importer.exchange_stats
        assert stats is not None
        assert any("Ghost" in warning for warning in stats["warnings"])


class TestDiagramGeometryImport:
    """SWR_XCH_015: exported geometry is applied when nodes are restored."""

    def _diagram_with_target(self) -> Tuple[MagicMock, MagicMock, RhapsodyImporter]:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        diagram = MagicMock()
        diagram.name = "omd"
        target = MagicMock()
        return diagram, target, importer

    def test_geometry_is_used_for_node_creation(self) -> None:
        diagram, target, importer = self._diagram_with_target()
        graphic = {
            "type": "IRPGraphNode",
            "model_element": "Node",
            "geometry": {"x": 185, "y": 257, "width": 399, "height": 254},
        }

        with patch.object(importer, "resolve_classifier", return_value=target):
            importer._apply_diagram_extras(diagram, {"elements": [], "graphics": [graphic]})

        diagram.add_new_node_for_element.assert_called_once_with(target, 185, 257, 399, 254)

    def test_graph_edge_is_not_restored_as_a_node(self) -> None:
        diagram, target, importer = self._diagram_with_target()
        graphic = {"type": "IRPGraphEdge", "model_element": "Node"}

        with patch.object(importer, "resolve_classifier", return_value=target):
            importer._apply_diagram_extras(diagram, {"graphics": [graphic]})

        diagram.add_new_node_for_element.assert_not_called()
        cast(MagicMock, importer.app.create_new_collection).assert_not_called()

    def test_populate_is_skipped_when_geometry_is_present(self) -> None:
        diagram, target, importer = self._diagram_with_target()
        graphic = {
            "type": "IRPGraphNode",
            "model_element": "Node",
            "geometry": {"x": 185, "y": 257, "width": 399, "height": 254},
        }

        with patch.object(importer, "resolve_classifier", return_value=target):
            importer._apply_diagram_extras(diagram, {"elements": ["Node"], "graphics": [graphic]})

        diagram.populate_diagram.assert_not_called()
        diagram.add_new_node_for_element.assert_called_once_with(target, 185, 257, 399, 254)

    def test_missing_geometry_uses_defaults(self) -> None:
        diagram, target, importer = self._diagram_with_target()

        with patch.object(importer, "resolve_classifier", return_value=target):
            importer._apply_diagram_extras(diagram, {"graphics": [{"type": "IRPGraphNode", "model_element": "Node"}]})

        diagram.add_new_node_for_element.assert_called_once_with(target, 20, 20, 80, 50)

    def test_malformed_geometry_warns_and_uses_defaults(self) -> None:
        diagram, target, importer = self._diagram_with_target()
        graphic = {
            "type": "IRPGraphNode",
            "model_element": "Node",
            "geometry": {"x": "bad", "y": 1, "width": 2, "height": 3},
        }

        with patch.object(importer, "resolve_classifier", return_value=target):
            importer._apply_diagram_extras(diagram, {"graphics": [graphic]})

        diagram.add_new_node_for_element.assert_called_once_with(target, 20, 20, 80, 50)
        stats = importer.exchange_stats
        assert stats is not None
        assert any("geometry" in warning for warning in stats["warnings"])


class TestDiagramImportOrder:
    """SWR_XCH_015: diagrams are created last and replace same-name diagrams."""

    def _importer_with_root(self) -> Tuple[RhapsodyImporter, MagicMock]:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        root = MagicMock()
        root.get_nested_elements.return_value = []
        return importer, root

    @staticmethod
    def _spec(name: str, element_type: str) -> Dict[str, object]:
        return {"name": name, "type": element_type}

    def test_diagram_is_created_after_earlier_class_spec(self) -> None:
        importer, root = self._importer_with_root()
        created: List[str] = []

        def create(parent: MagicMock, spec: Dict[str, object]) -> MagicMock:
            created.append(str(spec["name"]))
            element = MagicMock()
            element.name = spec["name"]
            return element

        specs = [self._spec("omd", "ObjectModelDiagram"), self._spec("cls", "Class")]
        with patch.object(importer, "_create_element", side_effect=create), patch.object(importer, "find_child_by_name", return_value=None), patch.object(importer, "_wire_element"):
            importer.import_template({"version": 3, "rhapsody-model": specs}, root)

        assert created == ["cls", "omd"]

    def test_existing_diagram_is_deleted_before_replacement(self) -> None:
        importer, root = self._importer_with_root()
        old = MagicMock()
        old.name = "omd"
        order: List[str] = []
        old.delete_from_project.side_effect = lambda: order.append("delete")

        def create(parent: MagicMock, spec: Dict[str, object]) -> MagicMock:
            order.append("create")
            element = MagicMock()
            element.name = spec["name"]
            return element

        with patch.object(importer, "find_child_by_name", return_value=old), patch.object(importer, "_create_element", side_effect=create), patch.object(importer, "_wire_element"):
            importer.import_template({"version": 3, "rhapsody-model": [self._spec("omd", "ObjectModelDiagram")]}, root)

        assert order == ["delete", "create"]

    def test_failed_deletion_skips_diagram(self) -> None:
        importer, root = self._importer_with_root()
        old = MagicMock()
        old.name = "omd"
        old.delete_from_project.side_effect = RhapsodyRuntimeException("locked")

        with patch.object(importer, "find_child_by_name", return_value=old), patch.object(importer, "_create_element") as create, patch.object(importer, "_wire_element"):
            importer.import_template({"version": 3, "rhapsody-model": [self._spec("omd", "ObjectModelDiagram")]}, root)

        create.assert_not_called()
        stats = importer.exchange_stats
        assert stats is not None
        assert stats["skipped"] == 1
        assert any("omd" in warning for warning in stats["warnings"])

    def test_process_element_still_creates_and_wires_a_diagram(self) -> None:
        importer, root = self._importer_with_root()
        with patch.object(importer, "find_child_by_name", return_value=None), patch.object(importer, "_wire_element") as wire:
            result = importer._process_element(root, self._spec("omd", "ObjectModelDiagram"))

        assert result is not None
        wire.assert_called_once()


class TestImportTemplateVersionCheck:
    """UTS_XCH_00037: import_template version validation."""

    def test_rejects_wrong_version(self) -> None:
        importer = _make_importer()
        root = MagicMock()

        with pytest.raises(CliExecutionError) as exc_info:
            importer.import_template({"version": 99, "rhapsody-model": []}, root)

        assert "version" in str(exc_info.value).lower()

    def test_accepts_version_one(self) -> None:
        importer = _make_importer()
        root = MagicMock()
        root.get_nested_elements.return_value = []

        importer.import_template({"version": 1, "rhapsody-model": []}, root)

        # No exception raised


class TestImportTemplateProcessesSpecs:
    """UTS_XCH_00038: import_template iterates rhapsody-model specs."""

    def test_processes_each_top_level_spec(self) -> None:
        importer = _make_importer()
        root = MagicMock()
        root.get_nested_elements.return_value = []
        new_pkg = MagicMock()
        root.add_new_aggr.return_value = new_pkg

        data = {
            "version": 1,
            "rhapsody-model": [
                {"name": "Pkg1", "type": "Package"},
                {"name": "Pkg2", "type": "Package"},
            ],
        }

        importer.import_template(data, root)

        assert root.add_new_aggr.call_count == 2


class TestProcessElementDispatch:
    """UTS_XCH_00039-00048: _process_element dispatch and common property application."""

    def test_dispatches_package_and_recurses_children(self) -> None:
        importer = _make_importer()
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_pkg = MagicMock()
        new_pkg.get_nested_elements.return_value = []
        parent.add_new_aggr.return_value = new_pkg

        spec: Dict[str, object] = {"name": "Pkg1", "type": "Package", "children": [{"name": "ChildCls", "type": "Class"}]}
        new_cls = MagicMock()
        new_cls.get_nested_elements.return_value = []
        new_pkg.add_new_aggr.return_value = new_cls

        importer._process_element(parent, spec)

        # Verify recursion: new_pkg.add_new_aggr called for the Class child
        new_pkg.add_new_aggr.assert_called_once_with("Class", "ChildCls")

    def test_dispatches_class(self) -> None:
        importer = _make_importer()
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_cls = MagicMock()
        new_cls.get_nested_elements.return_value = []
        parent.add_new_aggr.return_value = new_cls

        importer._process_element(parent, {"name": "Widget", "type": "Class"})

        parent.add_new_aggr.assert_called_once_with("Class", "Widget")

    def test_dispatches_operation_on_class(self) -> None:
        importer = _make_importer()
        parent = MagicMock()
        parent.meta_class = "Class"
        parent.get_nested_elements.return_value = []
        new_op = MagicMock()
        parent.add_new_aggr.return_value = new_op

        importer._process_element(parent, {"name": "reset", "type": "Operation"})

        parent.add_new_aggr.assert_called_once_with("Operation", "reset")

    def test_dispatches_attribute(self) -> None:
        importer = _make_importer()
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_attr = MagicMock()
        parent.add_new_aggr.return_value = new_attr

        importer._process_element(parent, {"name": "count", "type": "Attribute"})

        parent.add_new_aggr.assert_called_once_with("Attribute", "count")

    def test_dispatches_type_with_kind(self) -> None:
        importer = _make_importer()
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_type = MagicMock()
        parent.add_new_aggr.return_value = new_type

        importer._process_element(parent, {"name": "Color", "type": "Type", "kind": "Enumeration"})

        parent.add_new_aggr.assert_called_once_with("Type", "Color")
        assert new_type.kind == "Enumeration"

    def test_dispatches_object(self) -> None:
        importer = _make_importer()
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_obj = MagicMock()
        parent.add_new_aggr.return_value = new_obj

        importer._process_element(parent, {"name": "myObj", "type": "Object"})

        parent.add_new_aggr.assert_called_once_with("Object", "myObj")

    def test_applies_stereotypes_and_tags(self) -> None:
        importer = _make_importer()
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_pkg = MagicMock()
        new_pkg.meta_class = "Package"
        new_pkg.stereotypes = []
        new_pkg.get_tag.return_value = MagicMock()  # defined tag → setTagValue
        parent.add_new_aggr.return_value = new_pkg

        spec: Dict[str, object] = {
            "name": "Pkg1",
            "type": "Package",
            "stereotypes": ["ExampleStereotype"],
            "tags": {"status": "active"},
        }

        importer._process_element(parent, spec)

        new_pkg.add_stereotype.assert_called_once_with("ExampleStereotype", "Package")
        new_pkg.set_tag_value.assert_called_once_with(new_pkg.get_tag.return_value, "active")

    def test_creates_unlisted_type_generically(self) -> None:
        """A type without a curated creator is created through addNewAggr, not skipped."""
        importer = _make_importer()
        parent = MagicMock()
        parent.get_nested_elements.return_value = []

        result = importer._process_element(parent, {"name": "Foo", "type": "Activity"})

        parent.add_new_aggr.assert_called_once_with("Activity", "Foo")
        assert result is parent.add_new_aggr.return_value


class TestApplyOperationExtras:
    """UTS_XCH_00049-00051, UTS_XCH_00057: _apply_operation_extras."""

    def test_sets_return_type_when_classifier_resolvable(self) -> None:
        classifier = MagicMock()
        classifier.name = "int"
        project = MagicMock()
        project.get_nested_elements.return_value = [classifier]
        importer = _make_importer(project=project)
        op = MagicMock()
        op.name = "reset"

        importer._apply_operation_extras(cast("IRPOperation", op), {"return_type": "int"})

        assert op.returns is classifier

    def test_merge_fills_rhapsody_default_void_return_type(self) -> None:
        """Rhapsody's default 'void' is an unset return type, not a live value."""
        classifier = MagicMock()
        classifier.name = "int"
        project = MagicMock()
        project.get_nested_elements.return_value = [classifier]
        importer = _make_importer(project=project)
        importer.import_mode = "merge"
        importer.exchange_stats = {"created": 0, "found": 1, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._wiring_created = False
        void = MagicMock()
        void.name = "void"
        op = MagicMock()
        op.name = "reset"
        op.returns = void

        importer._apply_operation_extras(cast("IRPOperation", op), {"return_type": "int"})

        assert op.returns is classifier
        assert importer.exchange_stats["filled"] == 1

    def test_warns_when_return_type_unresolvable(self) -> None:
        project = MagicMock()
        project.get_nested_elements.return_value = []
        importer = _make_importer(project=project)
        op = MagicMock()
        op.name = "reset"

        importer._apply_operation_extras(cast("IRPOperation", op), {"return_type": "Missing"})

        assert "returns" not in op.__dict__

    def test_sets_is_static(self) -> None:
        importer = _make_importer()
        op = MagicMock()

        importer._apply_operation_extras(cast("IRPOperation", op), {"is_static": True})

        assert op.is_static is True

    def test_creates_arguments(self) -> None:
        importer = _make_importer()
        op = MagicMock()
        op.get_nested_elements.return_value = []
        new_arg = MagicMock()
        op.add_argument.return_value = new_arg

        importer._apply_operation_extras(cast("IRPOperation", op), {"arguments": [{"name": "x", "data_type": "int"}]})

        op.add_argument.assert_called_once_with("x")


class TestApplyArgumentExtras:
    """UTS_XCH_00052, UTS_XCH_00053: _apply_argument_extras."""

    def test_sets_data_type(self) -> None:
        classifier = MagicMock()
        classifier.name = "int"
        project = MagicMock()
        project.get_nested_elements.return_value = [classifier]
        importer = _make_importer(project=project)
        arg = MagicMock()
        arg.name = "x"

        importer._apply_argument_extras(arg, {"data_type": "int"})

        assert arg.type is classifier

    def test_sets_direction(self) -> None:
        importer = _make_importer()
        arg = MagicMock()

        importer._apply_argument_extras(arg, {"direction": "in"})

        assert arg.argument_direction == "in"


class TestApplyAttributeExtras:
    """UTS_XCH_00054: _apply_attribute_extras."""

    def test_sets_all_fields(self) -> None:
        classifier = MagicMock()
        classifier.name = "int"
        project = MagicMock()
        project.get_nested_elements.return_value = [classifier]
        importer = _make_importer(project=project)
        attr = MagicMock()
        attr.name = "count"

        importer._apply_attribute_extras(
            cast("IRPAttribute", attr),
            {
                "data_type": "int",
                "visibility": "public",
                "multiplicity": "1",
                "is_static": True,
            },
        )

        assert attr.type is classifier
        assert attr.visibility == "public"
        assert attr.multiplicity == "1"
        assert attr.is_static is True

    def test_unsupported_visibility_is_skipped(self) -> None:
        """A COM build without Attribute.visibility must not abort the import."""
        importer = _make_importer()
        attr = _UnsupportedFieldElement()

        importer._apply_attribute_extras(cast("IRPAttribute", attr), {"visibility": "public"})

        assert not hasattr(attr, "visibility")


class TestApplyTypeExtras:
    """UTS_XCH_00055: _apply_type_extras creates enumeration literals."""

    def test_creates_enumeration_literals(self) -> None:
        importer = _make_importer()
        type_element = MagicMock()
        type_element.get_nested_elements.return_value = []
        new_lit = MagicMock()
        type_element.add_new_aggr.return_value = new_lit

        importer._apply_type_extras(
            cast("IRPType", type_element),
            {"kind": "Enumeration", "literals": [{"name": "RED"}, {"name": "GREEN"}]},
        )

        assert type_element.add_new_aggr.call_count == 2
        type_element.add_new_aggr.assert_any_call("EnumerationLiteral", "RED")
        type_element.add_new_aggr.assert_any_call("EnumerationLiteral", "GREEN")


class TestApplyObjectExtras:
    """UTS_XCH_00056: _apply_object_extras."""

    class _AlreadyTypedObject:
        """Object whose other-class reference is already the target Class."""

        def __init__(self, classifier_name: str) -> None:
            self.name = "itsInstance"
            self.classifier = MagicMock()
            self.classifier.name = classifier_name
            self.set_attempts = 0

        @property
        def other_class(self) -> MagicMock:
            return self.classifier

        @other_class.setter
        def other_class(self, value: object) -> None:
            self.set_attempts += 1
            raise RhapsodyRuntimeException("0x80040001")

    def _project_with_class(self, name: str) -> MagicMock:
        classifier = MagicMock()
        classifier.name = name
        classifier.meta_class = "Class"
        project = MagicMock()
        project.get_nested_elements.return_value = [classifier]
        return project

    def test_sets_classifier(self) -> None:
        classifier = MagicMock()
        classifier.name = "MyClass"
        project = MagicMock()
        project.get_nested_elements.return_value = [classifier]
        importer = _make_importer(project=project)
        obj = MagicMock()
        obj.name = "myObj"
        importer._deferred_classifiers = []

        importer._apply_object_extras(cast("IRPInstance", obj), {"classifier": "MyClass"})

        assert importer._deferred_classifiers == [(obj, classifier, "MyClass")]

    def test_already_typed_object_skips_rejected_com_write(self) -> None:
        importer = _make_importer(project=self._project_with_class("SharedName"))
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        obj = self._AlreadyTypedObject("SharedName")

        importer._apply_object_extras(cast("IRPInstance", obj), {"classifier": "SharedName"})

        assert obj.set_attempts == 0
        assert importer.exchange_stats is not None
        assert importer.exchange_stats["warnings"] == []

    def test_final_pass_writes_other_class(self) -> None:
        obj = MagicMock()
        classifier = MagicMock()

        RhapsodyImporter._assign_classifier(cast("IRPInstance", obj), cast("IRPClassifier", classifier))

        assert obj.other_class is classifier

    def test_different_classifier_is_deferred_until_the_final_pass(self) -> None:
        importer = _make_importer(project=self._project_with_class("SharedName"))
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._deferred_classifiers = []
        obj = self._AlreadyTypedObject("OtherClass")

        importer._apply_object_extras(cast("IRPInstance", obj), {"classifier": "SharedName"})

        assert obj.set_attempts == 0
        assert len(importer._deferred_classifiers) == 1
        assert importer.exchange_stats is not None
        assert importer.exchange_stats["warnings"] == []


class TestApplyDependencyExtras:
    """UTS_XCH_00058: _apply_dependency_extras wires source/target."""

    def test_sets_dependent_and_depends_on(self) -> None:
        target = MagicMock()
        target.name = "OtherClass"
        project = MagicMock()
        project.get_nested_elements.return_value = [target]
        importer = _make_importer(project=project)
        dependency = MagicMock()
        dependency.name = "dep1"
        parent = MagicMock()
        parent.name = "MyClass"

        importer._apply_dependency_extras(cast("IRPDependency", dependency), {"depends_on": "OtherClass"}, parent)

        assert dependency.dependent is parent
        assert dependency.depends_on is target

    def test_warns_when_depends_on_unresolvable(self) -> None:
        project = MagicMock()
        project.get_nested_elements.return_value = []
        importer = _make_importer(project=project)
        dependency = MagicMock()
        dependency.name = "dep1"
        parent = MagicMock()
        parent.name = "MyClass"

        sentinel = object()
        dependency.depends_on = sentinel

        importer._apply_dependency_extras(cast("IRPDependency", dependency), {"depends_on": "Missing"}, parent)

        assert dependency.depends_on is sentinel
        # dependent is still set (source is always the parent)
        assert dependency.dependent is parent


class TestApplyGeneralizationExtras:
    """UTS_XCH_00059: _apply_generalization_extras wires derived/base."""

    def test_sets_derived_class_and_base_class(self) -> None:
        base = MagicMock()
        base.name = "BaseClass"
        project = MagicMock()
        project.get_nested_elements.return_value = [base]
        importer = _make_importer(project=project)
        generalization = MagicMock()
        generalization.name = "gen1"
        parent = MagicMock()
        parent.name = "MyClass"

        importer._apply_generalization_extras(
            generalization,
            {"base_class": "BaseClass", "visibility": "public", "is_virtual": True},
            parent,
        )

        assert generalization.derived_class is parent
        assert generalization.base_class is base
        assert generalization.visibility == "public"
        assert generalization.is_virtual == True  # noqa: E712 - wrapper stores int(0/1)

    def test_unsupported_fields_are_skipped(self) -> None:
        """A COM build without these members must not abort the import."""
        importer = _make_importer()
        generalization = _UnsupportedFieldElement()

        importer._apply_generalization_extras(cast(IRPModelElement, generalization), {"visibility": "public", "is_virtual": True}, MagicMock())

        assert not hasattr(generalization, "derived_class")
        assert not hasattr(generalization, "visibility")


class TestApplyRelationExtras:
    """UTS_XCH_00060: _apply_relation_extras wires source/target and properties."""

    def test_sets_source_target_and_properties(self) -> None:
        target = MagicMock()
        target.name = "OtherClass"
        project = MagicMock()
        project.get_nested_elements.return_value = [target]
        importer = _make_importer(project=project)
        relation = MagicMock()
        relation.name = "assoc1"
        parent = MagicMock()
        parent.name = "MyClass"

        importer._apply_relation_extras(
            cast("IRPRelation", relation),
            {
                "relation_type": "Association",
                "to": "OtherClass",
                "multiplicity": "0..*",
                "is_navigable": True,
                "role": "items",
                "visibility": "public",
            },
            parent,
        )

        assert relation.of_class == parent
        assert relation.other_class == target
        assert relation.relation_type == "Association"
        assert relation.multiplicity == "0..*"
        assert relation.is_navigable is True
        assert relation.relation_role_name == "items"
        # IRPRelation.visibility is read-only in pywin32; the importer warns instead.
        assert not relation.set_visibility.called

    def test_uses_from_override_when_provided(self) -> None:
        source = MagicMock()
        source.name = "ExplicitSource"
        target = MagicMock()
        target.name = "Target"
        project = MagicMock()
        project.get_nested_elements.return_value = [source, target]
        importer = _make_importer(project=project)
        relation = MagicMock()
        relation.name = "assoc1"
        parent = MagicMock()
        parent.name = "MyClass"

        importer._apply_relation_extras(
            cast("IRPRelation", relation),
            {"from": "ExplicitSource", "to": "Target"},
            parent,
        )

        assert relation.of_class == source

    def test_falls_back_to_parent_when_from_unresolvable(self) -> None:
        target = MagicMock()
        target.name = "Target"
        project = MagicMock()
        project.get_nested_elements.return_value = [target]
        importer = _make_importer(project=project)
        relation = MagicMock()
        relation.name = "assoc1"
        parent = MagicMock()
        parent.name = "MyClass"

        importer._apply_relation_extras(
            cast("IRPRelation", relation),
            {"from": "Missing", "to": "Target"},
            parent,
        )

        assert relation.of_class == parent


class TestApplyPortExtras:
    """UTS_XCH_00061: _apply_port_extras sets flags, contract, interfaces."""

    def test_sets_flags_and_contract(self) -> None:
        contract = MagicMock()
        contract.name = "IFoo"
        project = MagicMock()
        project.get_nested_elements.return_value = [contract]
        importer = _make_importer(project=project)
        port = MagicMock()
        port.name = "p1"

        importer._apply_port_extras(
            cast("IRPPort", port),
            {
                "is_behavioral": True,
                "is_reversed": False,
                "contract": "IFoo",
            },
        )

        assert port.is_behavioral is True
        assert port.is_reversed is False
        assert port.port_contract is contract

    def test_rejected_contract_is_deferred_until_the_final_pass(self) -> None:
        contract = MagicMock()
        contract.name = "IFoo"
        project = MagicMock()
        project.get_nested_elements.return_value = [contract]
        importer = _make_importer(project=project)
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._deferred_contracts = []
        port = MagicMock()
        port.name = "p1"
        type(port).port_contract = property(lambda self: self._contract, lambda self, value: self._reject(value))
        port._contract = None
        port._reject = Mock(side_effect=RhapsodyRuntimeException("E_FAIL"))

        importer._apply_port_extras(cast("IRPPort", port), {"contract": "IFoo"})

        assert len(importer._deferred_contracts) == 1
        assert importer.exchange_stats is not None
        assert importer.exchange_stats["warnings"] == []

    def test_adds_provided_and_required_interfaces(self) -> None:
        iface1 = MagicMock()
        iface1.name = "IFoo"
        iface2 = MagicMock()
        iface2.name = "IBar"
        project = MagicMock()
        project.get_nested_elements.return_value = [iface1, iface2]
        importer = _make_importer(project=project)
        port = MagicMock()
        port.name = "p1"
        port.provided_interfaces.count = 0
        port.required_interfaces.count = 0

        importer._apply_port_extras(
            cast("IRPPort", port),
            {"provided_interfaces": ["IFoo"], "required_interfaces": ["IBar"]},
        )

        port.add_provided_interface.assert_called_once_with(iface1)
        port.add_required_interface.assert_called_once_with(iface2)

    def test_failed_interface_add_is_deferred_not_warned(self) -> None:
        iface = MagicMock()
        iface.name = "IFoo"
        project = MagicMock()
        project.get_nested_elements.return_value = [iface]
        importer = _make_importer(project=project)
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._deferred_interfaces = []
        port = MagicMock()
        port.name = "p1"
        port.provided_interfaces.count = 0
        port.add_provided_interface.side_effect = RhapsodyRuntimeException("E_FAIL")

        importer._apply_port_extras(cast("IRPPort", port), {"provided_interfaces": ["IFoo"]})

        assert len(importer._deferred_interfaces) == 1
        assert importer.exchange_stats is not None
        assert importer.exchange_stats["warnings"] == []

    def test_existing_interface_is_not_added_again(self) -> None:
        iface = MagicMock()
        iface.name = "IFoo"
        project = MagicMock()
        project.get_nested_elements.return_value = [iface]
        importer = _make_importer(project=project)
        port = MagicMock()
        port.name = "p1"
        provided = MagicMock()
        provided.count = 1
        provided.get_item.return_value = iface
        port.provided_interfaces = provided

        importer._apply_port_extras(cast("IRPPort", port), {"provided_interfaces": ["IFoo"]})

        port.add_provided_interface.assert_not_called()


class TestApplyEventExtras:
    """UTS_XCH_00062: _apply_event_extras sets base_event and super_event."""

    def test_sets_base_and_super_event(self) -> None:
        base = MagicMock()
        base.name = "BaseEvent"
        sup = MagicMock()
        sup.name = "SuperEvent"
        project = MagicMock()
        project.get_nested_elements.return_value = [base, sup]
        importer = _make_importer(project=project)
        event = MagicMock()
        event.name = "TickEvent"

        importer._apply_event_extras(
            cast("IRPEvent", event),
            {"base_event": "BaseEvent", "super_event": "SuperEvent"},
        )

        assert event.base_event is base
        assert event.super_event is sup


class TestApplyEventReceptionExtras:
    """UTS_XCH_00063: _apply_event_reception_extras sets event reference."""

    def test_sets_event_reference(self) -> None:
        evt = MagicMock()
        evt.name = "TickEvent"
        project = MagicMock()
        project.get_nested_elements.return_value = [evt]
        importer = _make_importer(project=project)
        reception = MagicMock()
        reception.name = "onTick"

        importer._apply_event_reception_extras(cast("IRPEventReception", reception), {"event": "TickEvent"})

        reception.set_event.assert_called_once_with(evt)


class TestProcessElementNewTypes:
    """UTS_XCH_00064: _process_element dispatches the 6 new element types."""

    def test_dispatches_dependency(self) -> None:
        importer = _make_importer()
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_dep = MagicMock()
        new_dep.name = "dep1"
        parent.add_new_aggr.return_value = new_dep

        result = importer._process_element(parent, {"name": "dep1", "type": "Dependency"})

        parent.add_new_aggr.assert_called_once_with("Dependency", "dep1")
        assert result is not None
        assert result.name == "dep1"

    def test_dispatches_generalization(self) -> None:
        importer = _make_importer()
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_gen = MagicMock()
        new_gen.name = "gen1"
        parent.add_new_aggr.return_value = new_gen

        result = importer._process_element(parent, {"name": "gen1", "type": "Generalization"})

        parent.add_new_aggr.assert_called_once_with("Generalization", "gen1")
        assert result is not None
        assert result.name == "gen1"

    def test_dispatches_relation(self) -> None:
        importer = _make_importer()
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_rel = MagicMock()
        parent.add_new_aggr.return_value = new_rel

        importer._process_element(parent, {"name": "assoc1", "type": "Relation"})

        parent.add_new_aggr.assert_called_once_with("Association", "assoc1")

    def test_dispatches_port(self) -> None:
        importer = _make_importer()
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_port = MagicMock()
        parent.add_new_aggr.return_value = new_port

        importer._process_element(parent, {"name": "p1", "type": "Port"})

        parent.add_new_aggr.assert_called_once_with("Port", "p1")

    def test_dispatches_event(self) -> None:
        importer = _make_importer()
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_evt = MagicMock()
        parent.add_new_aggr.return_value = new_evt

        importer._process_element(parent, {"name": "TickEvent", "type": "Event"})

        parent.add_new_aggr.assert_called_once_with("Event", "TickEvent")

    def test_dispatches_event_reception(self) -> None:
        importer = _make_importer()
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        new_rec = MagicMock()
        parent.add_new_aggr.return_value = new_rec

        importer._process_element(parent, {"name": "onTick", "type": "EventReception"})

        parent.add_new_aggr.assert_called_once_with("EventReception", "onTick")


class TestImportStats:
    """Task 2b: import_template returns created/found/skipped/warnings stats."""

    def test_returns_created_count(self) -> None:
        importer = _make_importer()
        root = MagicMock()
        root.get_nested_elements.return_value = []
        data = {
            "version": 1,
            "rhapsody-model": [
                {"name": "Pkg1", "type": "Package"},
                {"name": "Pkg2", "type": "Package"},
            ],
        }

        stats = importer.import_template(data, root)

        assert stats["created"] == 2
        assert stats["found"] == 0

    def test_returns_found_count_when_children_exist(self) -> None:
        importer = _make_importer()
        root = MagicMock()
        existing = MagicMock()
        existing.get_nested_elements.return_value = []
        with patch.object(importer, "find_child_by_name", return_value=existing):
            data = {"version": 1, "rhapsody-model": [{"name": "Pkg1", "type": "Package"}]}

            stats = importer.import_template(data, root)

        assert stats["created"] == 0
        assert stats["found"] == 1

    def test_warnings_collected_in_stats(self) -> None:
        importer = _make_importer()
        root = MagicMock()
        cls = MagicMock()
        cls.get_nested_elements.return_value = []
        root.add_new_aggr.return_value = cls
        op = MagicMock()
        op.get_nested_elements.return_value = []
        cls.add_new_aggr.return_value = op

        with patch.object(importer, "resolve_classifier", return_value=None):
            data = {
                "version": 1,
                "rhapsody-model": [
                    {
                        "name": "Cls",
                        "type": "Class",
                        "children": [
                            {"name": "op", "type": "Operation", "return_type": "Missing"},
                        ],
                    }
                ],
            }

            stats = importer.import_template(data, root)

        assert any("Missing" in warning for warning in stats["warnings"])


class TestTwoPhaseImport:
    """Task 10c: phase 1 creates structure, phase 2 wires references.

    Discriminator: resolve_classifier consults a registry that only
    find_or_create_* populates. Single-pass: the Operation's extras run
    before MyType exists -> resolve fails -> op.returns is never set.
    Two-phase: extras run after all creation -> resolve succeeds.
    """

    def test_forward_type_reference_binds(self) -> None:
        importer = _make_importer()
        root = MagicMock()
        root.get_nested_elements.return_value = []
        registry: Dict[str, MagicMock] = {}
        add_order: List[str] = []

        def add_new_aggr(meta_class: str, name: str) -> MagicMock:
            element = MagicMock()
            element.get_nested_elements.return_value = []
            element.get_tag.return_value = None  # undefined tag → setPropertyValue fallback
            element.add_new_aggr = add_new_aggr
            element.add_global_function = add_new_aggr
            add_order.append(name)
            registry[name] = element
            return element

        root.add_new_aggr = add_new_aggr

        def fake_find_by_name(parent: object, meta_class: str, name: str) -> object:
            return registry.get(name)

        with patch.object(importer, "find_child_by_name", side_effect=fake_find_by_name):
            with patch.object(importer, "resolve_classifier", side_effect=lambda name, meta_class=None: registry.get(name)):
                data = {
                    "version": 1,
                    "rhapsody-model": [
                        {
                            "name": "Cls",
                            "type": "Class",
                            "children": [
                                {"name": "op", "type": "Operation", "return_type": "MyType"},
                            ],
                        },
                        {"name": "MyType", "type": "Type"},
                    ],
                }
                stats = importer.import_template(data, root)

        assert add_order == ["Cls", "op", "MyType"]  # file order preserved in phase 1
        op = registry["op"]
        assert op.returns is registry["MyType"]  # binding happened (attribute assignment)
        assert stats["unresolved"] == []


class TestNewMetaclasses:
    """Task 11b: Actor/UseCase/Statechart/Requirement/Constraint import."""

    def test_accepts_v1_files_and_rejects_future_versions(self) -> None:
        importer = _make_importer()
        root = MagicMock()
        root.get_nested_elements.return_value = []

        importer.import_template({"version": 1, "rhapsody-model": []}, root)

        with pytest.raises(CliExecutionError, match="Unsupported schema version"):
            importer.import_template({"version": 99, "rhapsody-model": []}, root)

    def test_creates_new_metaclasses_in_file_order(self) -> None:
        importer = _make_importer()
        root = MagicMock()
        root.get_nested_elements.return_value = []
        data = {
            "version": 2,
            "rhapsody-model": [
                {"name": "User", "type": "Actor"},
                {"name": "Checkout", "type": "UseCase"},
                {"name": "Demo_Statechart", "type": "Statechart"},
                {"name": "REQ_Login", "type": "Requirement", "requirement_id": "REQ-42", "body": "shall log in"},
                {"name": "MaxLatency", "type": "Constraint"},
            ],
        }

        stats = importer.import_template(data, root)

        root.add_new_aggr.assert_any_call("Actor", "User")
        root.add_new_aggr.assert_any_call("UseCase", "Checkout")
        root.add_new_aggr.assert_any_call("Statechart", "Demo_Statechart")
        root.add_new_aggr.assert_any_call("Requirement", "REQ_Login")
        root.add_new_aggr.assert_any_call("Constraint", "MaxLatency")
        assert stats["created"] == 5

    def test_requirement_extras_set_id_and_warn_on_body(self) -> None:
        """requirement_id is written; body warns (pywin32 has no IRPRequirement.body)."""
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        requirement = MagicMock()

        importer._apply_requirement_extras(cast("IRPRequirement", requirement), {"requirement_id": "REQ-7", "body": "text"})

        assert requirement.requirement_id == "REQ-7"
        stats = importer.exchange_stats
        assert stats is not None
        assert any("body" in warning for warning in stats["warnings"])


def test_specific_wrappers_cast_generic_com_dispatches() -> None:
    """Elements created via addNewAggr arrive as generic COM dispatches."""
    assert IRPGeneralization._PYWIN_INTERFACE == "IRPGeneralization"
    assert IRPAttribute._PYWIN_INTERFACE == "IRPAttribute"
    assert IRPEventReception._PYWIN_INTERFACE == "IRPEventReception"
    assert IRPEvent._PYWIN_INTERFACE == "IRPEvent"
    assert IRPPackage._PYWIN_INTERFACE == "IRPPackage"
    assert IRPProject._PYWIN_INTERFACE == "IRPProject"
    assert IRPClass._PYWIN_INTERFACE == "IRPClass"
    assert IRPDependency._PYWIN_INTERFACE == "IRPDependency"
    assert IRPArgument._PYWIN_INTERFACE == "IRPArgument"
    assert IRPRequirement._PYWIN_INTERFACE == "IRPRequirement"
    assert IRPObjectModelDiagram._PYWIN_INTERFACE == "IRPObjectModelDiagram"
    assert IRPSequenceDiagram._PYWIN_INTERFACE == "IRPSequenceDiagram"
    # Subclasses of IRPClass must override its cast; inheriting it casts their
    # dispatches to IRPClass and hides IRPStatechart/IRPAssociationClass members.
    assert IRPStatechart._PYWIN_INTERFACE == "IRPStatechart"
    assert IRPAssociationClass._PYWIN_INTERFACE == "IRPAssociationClass"
    # addNewAggr returns IRPModelElement for these two; their import extras
    # set URL / ofClass, which only exist on their specific COM interfaces.
    assert IRPHyperLink._PYWIN_INTERFACE == "IRPHyperLink"
    assert IRPRelation._PYWIN_INTERFACE == "IRPRelation"


def _container(children: Optional[List[MagicMock]] = None) -> MagicMock:
    """A fake container whose nested elements are ``children`` (none by default)."""
    element = MagicMock()
    element.get_nested_elements.return_value = children if children is not None else []
    return element


class TestGenericImport:
    """UTS_XCH_00097: any element type without a curated creator is created through addNewAggr."""

    def test_recurses_into_children_of_a_generic_container(self) -> None:
        importer = _make_importer()
        root = _container()
        flowchart = _container()
        root.add_new_aggr.return_value = flowchart
        spec: Dict[str, object] = {
            "name": "Flow",
            "type": "Flowchart",
            "children": [{"name": "Idle", "type": "State"}, {"name": "t1", "type": "Transition"}],
        }

        stats = importer.import_template({"version": 3, "rhapsody-model": [spec]}, root)

        root.add_new_aggr.assert_called_once_with("Flowchart", "Flow")
        assert [call.args for call in flowchart.add_new_aggr.call_args_list] == [("State", "Idle"), ("Transition", "t1")]
        assert stats["created"] == 3
        assert stats["skipped"] == 0

    def test_recurses_into_children_of_every_curated_type(self) -> None:
        """Children used to be visited for five hard-coded container types only."""
        importer = _make_importer()
        root = _container()
        statechart = _container()
        root.add_new_aggr.return_value = statechart

        importer.import_template({"version": 3, "rhapsody-model": [{"name": "SM", "type": "Statechart", "children": [{"name": "Idle", "type": "State"}]}]}, root)

        statechart.add_new_aggr.assert_called_once_with("State", "Idle")

    def test_finds_existing_generic_element_instead_of_duplicating(self) -> None:
        importer = _make_importer()
        existing = MagicMock()
        existing.meta_class = "Comment"
        existing.name = "Note"
        parent = _container([existing])

        result = importer._process_element(parent, {"name": "Note", "type": "Comment"})

        parent.add_new_aggr.assert_not_called()
        assert result is existing

    def test_applies_common_fields_to_generic_elements(self) -> None:
        """UTS_XCH_00100: stereotypes, tags and description are not curated-type privileges."""
        importer = _make_importer()
        root = _container()
        created = _container()
        created.meta_class = "Comment"
        created.stereotypes = []
        created.get_tag.return_value = MagicMock()  # defined tag → setTagValue
        root.add_new_aggr.return_value = created

        importer.import_template(
            {"version": 3, "rhapsody-model": [{"name": "Note", "type": "Comment", "description": "Why", "stereotypes": ["Draft"], "tags": {"status": "active"}}]},
            root,
        )

        created.add_stereotype.assert_called_once_with("Draft", "Comment")
        created.set_tag_value.assert_called_once_with(created.get_tag.return_value, "active")
        assert created.description == "Why"

    def test_generic_child_is_created_under_a_generic_parent(self) -> None:
        """A curated type under a generic container still uses its curated creator."""
        importer = _make_importer()
        root = _container()
        flowchart = _container()
        root.add_new_aggr.return_value = flowchart

        importer.import_template({"version": 3, "rhapsody-model": [{"name": "Flow", "type": "Flowchart", "children": [{"name": "x", "type": "Attribute"}]}]}, root)

        flowchart.add_new_aggr.assert_called_once_with("Attribute", "x")


class TestSkipOnRefusedType:
    """UTS_XCH_00098: a type Rhapsody refuses is reported; siblings are still imported."""

    def test_refused_type_skips_the_element_and_its_children(self) -> None:
        importer = _make_importer()
        root = _container()
        root.add_new_aggr.side_effect = [RhapsodyRuntimeException("bad metaclass"), MagicMock()]
        data = {
            "version": 3,
            "rhapsody-model": [
                {"name": "Weird", "type": "NotAMetaclass", "children": [{"name": "Child", "type": "Class"}]},
                {"name": "Pkg", "type": "Package"},
            ],
        }

        stats = importer.import_template(data, root)

        assert [call.args for call in root.add_new_aggr.call_args_list] == [("NotAMetaclass", "Weird"), ("Package", "Pkg")]
        assert stats["created"] == 1
        assert stats["skipped"] == 2
        warnings = stats["warnings"]
        assert len(warnings) == 1
        assert "NotAMetaclass" in warnings[0] and "1 nested element(s)" in warnings[0]

    def test_refused_curated_type_is_reported_not_raised(self) -> None:
        importer = _make_importer()
        root = _container()
        root.name = "Root"
        root.add_new_aggr.side_effect = RhapsodyRuntimeException("no ports here")

        stats = importer.import_template({"version": 3, "rhapsody-model": [{"name": "p", "type": "Port"}]}, root)

        assert stats["created"] == 0
        assert stats["skipped"] == 1
        assert stats["warnings"] == ["Cannot create Port 'p' under 'Root' (no ports here); skipped with 0 nested element(s)"]

    def test_none_from_add_new_aggr_is_skipped(self) -> None:
        importer = _make_importer()
        root = _container()
        root.add_new_aggr.return_value = None

        stats = importer.import_template({"version": 3, "rhapsody-model": [{"name": "Note", "type": "Comment"}]}, root)

        assert stats["created"] == 0
        assert stats["skipped"] == 1
        assert "returned no element" in stats["warnings"][0]

    def test_unrelated_programming_errors_still_propagate(self) -> None:
        """Only a COM refusal is skipped; a broken fixture must fail loudly."""
        importer = _make_importer()
        root = _container()
        root.add_new_aggr.side_effect = TypeError("fixture bug")

        with pytest.raises(TypeError, match="fixture bug"):
            importer.import_template({"version": 3, "rhapsody-model": [{"name": "Note", "type": "Comment"}]}, root)

    def test_refused_creation_is_not_counted_as_created(self) -> None:
        """``created`` is counted after the COM call, so the counts add up."""
        importer = _make_importer()
        root = _container()
        root.add_new_aggr.side_effect = RhapsodyRuntimeException("refused")

        stats = importer.import_template({"version": 3, "rhapsody-model": [{"name": "A", "type": "Class"}, {"name": "B", "type": "Class"}]}, root)

        assert stats["created"] + stats["found"] + stats["skipped"] == 2


class TestRealMetaclassAliases:
    """UTS_XCH_00099: documents carry the live metaclass; dispatch normalizes it."""

    def test_association_end_document_takes_the_relation_path(self) -> None:
        importer = _make_importer()
        parent = _container()
        created = MagicMock()
        parent.add_new_aggr.return_value = created

        importer._process_element(parent, {"name": "targets", "type": "AssociationEnd"})

        parent.add_new_aggr.assert_called_once_with("AssociationEnd", "targets")
        assert created.of_class is parent  # relation wiring ran, not just creation

    def test_instance_document_creates_the_instance_metaclass(self) -> None:
        importer = _make_importer()
        parent = _container()

        importer._process_element(parent, {"name": "obj", "type": "Instance"})

        parent.add_new_aggr.assert_called_once_with("Instance", "obj")

    def test_reimport_finds_a_stored_association_end(self) -> None:
        importer = _make_importer()
        existing = MagicMock()
        existing.meta_class = "AssociationEnd"
        existing.name = "targets"
        root = _container([existing])

        stats = importer.import_template({"version": 3, "rhapsody-model": [{"name": "targets", "type": "AssociationEnd"}]}, root)

        root.add_new_aggr.assert_not_called()
        assert stats["found"] == 1
        assert stats["created"] == 0

    def test_reimport_finds_a_package_global_function(self) -> None:
        """UTS_XCH_00095: getNestedElements() omits package globals; re-import must not duplicate them."""
        importer = _make_importer()
        existing = MagicMock()
        existing.meta_class = "Operation"
        existing.name = "globalFn"
        pkg = _container()
        pkg.meta_class = "Package"
        pkg.global_functions = [existing]
        pkg.global_variables = []
        pkg.global_objects = []

        stats = importer.import_template({"version": 3, "rhapsody-model": [{"name": "globalFn", "type": "Operation"}]}, pkg)

        pkg.add_global_function.assert_not_called()
        assert stats["found"] == 1
        assert stats["created"] == 0


class TestValidateBeforeCreate:
    """UTS_XCH_00102: a malformed document is rejected before anything is created."""

    def test_malformed_top_level_spec_creates_nothing(self) -> None:
        importer = _make_importer()
        root = _container()

        with pytest.raises(CliExecutionError, match=r"rhapsody-model\[1\]: 'type' must be a string"):
            importer.import_template({"version": 3, "rhapsody-model": [{"name": "Pkg", "type": "Package"}, {"name": "Broken"}]}, root)

        root.add_new_aggr.assert_not_called()

    def test_malformed_nested_spec_creates_nothing(self) -> None:
        importer = _make_importer()
        root = _container()
        data = {"version": 3, "rhapsody-model": [{"name": "Pkg", "type": "Package", "children": [{"name": "A", "type": "Class"}, {"note": "no name"}]}]}

        with pytest.raises(CliExecutionError, match=r"children\[1\]: 'name' must be a string"):
            importer.import_template(data, root)

        root.add_new_aggr.assert_not_called()


class TestExtendedTypeImport:
    """Schema v3 types are created instead of skipped."""

    def test_creates_tag_hyperlink_tableview_and_diagram(self) -> None:
        root = MagicMock()
        root.get_nested_elements.return_value = []
        importer = _make_importer(project=root)

        stats = importer.import_template(
            {
                "version": 3,
                "rhapsody-model": [
                    {"type": "Tag", "name": "Find_As", "value": "find", "multiplicity": "1"},
                    {"type": "HyperLink", "name": "doc", "url": "https://example.invalid"},
                    {"type": "TableView", "name": "table_view", "include_descendants": 1, "content": "a,b"},
                    {"type": "ObjectModelDiagram", "name": "omd", "elements": ["Missing"], "graphics": []},
                    {"type": "SequenceDiagram", "name": "seq", "elements": [], "graphics": []},
                ],
            },
            root,
        )

        assert stats["created"] == 5
        assert stats["skipped"] == 0
        created = [call.args[0] for call in root.add_new_aggr.call_args_list]
        assert created == ["Tag", "HyperLink", "TableView", "ObjectModelDiagram", "SequenceDiagram"]


def test_relation_extras_skip_fields_rejected_by_com() -> None:
    """A read-only ofClass must warn and continue, not abort the import."""
    importer = _make_importer()

    class _RejectingRelation:
        name = "rel"

        @property
        def of_class(self) -> object:
            return None

        @of_class.setter
        def of_class(self, _value: object) -> None:
            raise RhapsodyRuntimeException("Member not found")

    relation = _RejectingRelation()
    importer._apply_relation_extras(cast("IRPRelation", relation), {"from": "RelA", "relation_type": "Association"}, MagicMock())


class TestRejectedTagDoesNotAbortImport:
    """A tag the live server rejects must warn and let the import continue."""

    def test_rejected_tag_is_warned_and_skipped(self) -> None:
        importer = _make_importer()
        element = MagicMock()
        element.name = "ExampleElement"
        element.get_tag.return_value = MagicMock()
        element.set_tag_value.side_effect = [RhapsodyRuntimeException("0x80040002"), None]
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}

        importer.apply_tags(element, {"ExampleTag": "ExampleValue", "Other": "x"})

        assert element.set_tag_value.call_count == 2
        warnings = importer.exchange_stats["warnings"]
        assert any("ExampleTag" in warning for warning in warnings)


class TestAssociationEndCreationMetaclass:
    """The document's real metaclass decides what addNewAggr creates."""

    def test_association_document_still_creates_association(self) -> None:
        importer = _make_importer()
        parent = _container()
        parent.add_new_aggr.return_value = MagicMock()

        importer._process_element(parent, {"name": "link", "type": "Association"})

        parent.add_new_aggr.assert_called_once_with("Association", "link")


class TestMergeGates:
    """Merge mode fills gaps only; apply mode writes unconditionally."""

    def _merge_importer(self, project: Optional[IRPModelElement] = None) -> RhapsodyImporter:
        importer = _make_importer(project)
        importer.import_mode = "merge"
        return importer

    def test_should_fill_lets_empty_values_through(self) -> None:
        assert self._merge_importer()._should_fill(None) is True
        assert self._merge_importer()._should_fill("") is True

    def test_should_fill_blocks_set_values_in_merge_mode(self) -> None:
        importer = self._merge_importer()
        assert importer._should_fill("public") is False

    def test_apply_mode_always_fills(self) -> None:
        importer = _make_importer()
        importer.import_mode = "apply"
        assert importer._should_fill("public") is True

    def test_bool_gate_is_upgrade_only(self) -> None:
        importer = self._merge_importer()
        assert importer._should_fill_bool(False, True) is True
        assert importer._should_fill_bool(0, True) is True
        assert importer._should_fill_bool(True, False) is False
        assert importer._should_fill_bool(False, False) is False

    def test_description_filled_when_live_empty(self) -> None:
        importer = self._merge_importer(project=MagicMock())
        element = MagicMock()
        element.name = "X"
        element.description = ""
        importer.exchange_stats = {"created": 0, "found": 1, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._wire_element(MagicMock(), {"name": "X", "type": "Class", "description": "from yaml"}, element, False)
        assert element.description == "from yaml"
        assert importer.exchange_stats["filled"] == 1

    def test_description_kept_when_live_set(self) -> None:
        importer = self._merge_importer(project=MagicMock())
        element = MagicMock()
        element.name = "X"
        element.description = "live text"
        importer.exchange_stats = {"created": 0, "found": 1, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._wire_element(MagicMock(), {"name": "X", "type": "Class", "description": "from yaml"}, element, False)
        assert element.description == "live text"
        assert importer.exchange_stats["filled"] == 0

    def test_tags_keep_nonempty_live_values_in_merge(self) -> None:
        importer = self._merge_importer(project=MagicMock())
        element = MagicMock()
        element.name = "X"
        live_tag = MagicMock()
        live_tag.value = "live"
        element.get_tag.return_value = live_tag
        importer.exchange_stats = {"created": 0, "found": 1, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._wire_element(MagicMock(), {"name": "X", "type": "Class", "tags": {"status": "yaml"}}, element, False)
        element.set_tag_value.assert_not_called()


class TestMergeStructuralAppliers:
    """Merge gates on Operation/Attribute/Argument/Type/Object fields."""

    def _merge_importer(self) -> RhapsodyImporter:
        importer = _make_importer(MagicMock())
        importer.import_mode = "merge"
        importer.exchange_stats = {"created": 0, "found": 1, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._wiring_created = False
        importer._deferred_classifiers = []
        return importer

    def test_operation_is_static_upgrade_only(self) -> None:
        importer = self._merge_importer()
        operation = MagicMock()
        operation.name = "run"
        operation.is_static = 0
        importer._apply_operation_extras(operation, {"is_static": True})
        assert operation.is_static == True  # noqa: E712 - gate opened for the upgrade

    def test_operation_is_static_never_downgrades(self) -> None:
        importer = self._merge_importer()
        operation = MagicMock()
        operation.name = "run"
        operation.is_static = 1
        importer._apply_operation_extras(operation, {"is_static": False})
        assert operation.is_static == 1

    def test_attribute_multiplicity_filled_when_live_empty(self) -> None:
        importer = self._merge_importer()
        attribute = MagicMock()
        attribute.name = "speed"
        attribute.multiplicity = ""
        importer._apply_attribute_extras(attribute, {"multiplicity": "0..*"})
        assert attribute.multiplicity == "0..*"
        assert importer.exchange_stats is not None
        assert importer.exchange_stats["filled"] == 1

    def test_attribute_multiplicity_kept_when_live_set(self) -> None:
        importer = self._merge_importer()
        attribute = MagicMock()
        attribute.name = "speed"
        attribute.multiplicity = "1"
        importer._apply_attribute_extras(attribute, {"multiplicity": "0..*"})
        assert attribute.multiplicity == "1"
        assert importer.exchange_stats is not None
        assert importer.exchange_stats["filled"] == 0

    def test_type_kind_filled_when_live_empty(self) -> None:
        importer = self._merge_importer()
        type_element = MagicMock()
        type_element.name = "Colors"
        type_element.kind = ""
        importer._apply_type_extras(type_element, {"kind": "Enumeration"})
        assert type_element.kind == "Enumeration"

    def test_type_kind_kept_when_live_set(self) -> None:
        importer = self._merge_importer()
        type_element = MagicMock()
        type_element.name = "Colors"
        type_element.kind = "Structure"
        importer._apply_type_extras(type_element, {"kind": "Enumeration"})
        assert type_element.kind == "Structure"

    def test_object_classifier_is_updated_when_live_has_a_different_one(self) -> None:
        importer = self._merge_importer()
        obj = MagicMock()
        obj.name = "part"
        live_class = MagicMock()
        live_class.name = "LiveClass"
        obj.other_class = live_class
        yaml_class = MagicMock()
        yaml_class.name = "YamlClass"
        importer.resolve_classifier = MagicMock(return_value=yaml_class)  # type: ignore[method-assign]
        importer._apply_object_extras(obj, {"classifier": "YamlClass"})
        assert importer._deferred_classifiers == [(obj, yaml_class, "YamlClass")]

    def test_object_classifier_is_reapplied_even_when_live_already_matches(self) -> None:
        importer = self._merge_importer()
        obj = MagicMock()
        obj.name = "part"
        target_class = MagicMock()
        target_class.name = "YamlClass"
        obj.other_class = target_class
        importer.resolve_classifier = MagicMock(return_value=target_class)  # type: ignore[method-assign]
        importer._apply_object_extras(obj, {"classifier": "YamlClass"})
        assert importer._deferred_classifiers == [(obj, target_class, "YamlClass")]


class TestMergeReferenceAppliers:
    """Merge gates on reference and scalar appliers."""

    def _merge_importer(self) -> RhapsodyImporter:
        importer = _make_importer(MagicMock())
        importer.import_mode = "merge"
        importer.exchange_stats = {"created": 0, "found": 1, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._wiring_created = False
        return importer

    def test_dependency_depends_on_filled_when_live_empty(self) -> None:
        importer = self._merge_importer()
        dependency = MagicMock()
        dependency.name = "dep"
        dependency.depends_on = None
        target = MagicMock()
        target.name = "Target"
        importer.resolve_classifier = MagicMock(return_value=target)  # type: ignore[method-assign]
        importer._apply_dependency_extras(dependency, {"depends_on": "Target"}, MagicMock())
        assert dependency.depends_on == target

    def test_dependency_depends_on_kept_when_live_set(self) -> None:
        importer = self._merge_importer()
        dependency = MagicMock()
        dependency.name = "dep"
        live = MagicMock()
        live.name = "Live"
        dependency.depends_on = live
        importer.resolve_classifier = MagicMock(return_value=MagicMock())  # type: ignore[method-assign]
        importer._apply_dependency_extras(dependency, {"depends_on": "Other"}, MagicMock())
        assert dependency.depends_on == live

    def test_generalization_visibility_filled_when_live_empty(self) -> None:
        importer = self._merge_importer()
        generalization = MagicMock()
        generalization.name = "gen"
        generalization.visibility = ""
        generalization.base_class = None
        generalization.is_virtual = 0
        importer.resolve_classifier = MagicMock(return_value=MagicMock())  # type: ignore[method-assign]
        importer._apply_generalization_extras(generalization, {"visibility": "public", "base_class": "Base"}, MagicMock())
        assert generalization.visibility == "public"

    def test_relation_is_navigable_upgrade_only(self) -> None:
        importer = self._merge_importer()
        relation = MagicMock()
        relation.name = "rel"
        relation.is_navigable = 0
        importer._apply_relation_extras(relation, {"is_navigable": True}, MagicMock())
        assert relation.is_navigable == True  # noqa: E712

    def test_hyperlink_url_filled_when_live_empty(self) -> None:
        importer = self._merge_importer()
        link = MagicMock()
        link.name = "link"
        link.url = ""
        link.target = None
        importer._apply_hyperlink_extras(link, {"url": "https://example.com", "target": "T"})
        assert link.url == "https://example.com"

    def test_requirement_id_kept_when_live_set(self) -> None:
        importer = self._merge_importer()
        requirement = MagicMock()
        requirement.name = "req"
        requirement.requirement_id = "REQ-1"
        importer._apply_requirement_extras(requirement, {"requirement_id": "REQ-2"})
        assert requirement.requirement_id == "REQ-1"


class TestMergeDiagrams:
    """Merge mode keeps existing diagrams and adds only missing nodes."""

    def _merge_importer(self) -> RhapsodyImporter:
        importer = _make_importer(MagicMock())
        importer.import_mode = "merge"
        importer.exchange_stats = {"created": 0, "found": 1, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._wiring_created = False
        return importer

    def test_existing_diagram_is_not_deleted_in_merge(self) -> None:
        importer = self._merge_importer()
        existing = MagicMock()
        existing.name = "D"
        parent = MagicMock()
        importer.find_child_by_name = MagicMock(return_value=existing)  # type: ignore[method-assign]
        triples: List[Tuple[IRPModelElement, Dict[str, object], Optional[IRPModelElement], bool]] = []
        importer._flush_diagrams([(parent, {"name": "D", "type": "ObjectModelDiagram"})], triples)
        existing.delete_from_project.assert_not_called()
        assert triples[-1][2] is existing
        assert triples[-1][3] is False

    def test_existing_diagram_is_replaced_in_apply(self) -> None:
        importer = _make_importer(MagicMock())
        importer.import_mode = "apply"
        existing = MagicMock()
        existing.name = "D"
        parent = MagicMock()
        importer.find_child_by_name = MagicMock(return_value=existing)  # type: ignore[method-assign]
        created = MagicMock()
        importer._create_element = MagicMock(return_value=created)  # type: ignore[method-assign]
        triples: List[Tuple[IRPModelElement, Dict[str, object], Optional[IRPModelElement], bool]] = []
        importer._flush_diagrams([(parent, {"name": "D", "type": "ObjectModelDiagram"})], triples)
        existing.delete_from_project.assert_called_once()

    def test_merge_keeps_live_geometry_and_adds_missing_nodes(self) -> None:
        importer = self._merge_importer()
        diagram = MagicMock()
        diagram.name = "D"

        def node(name: str) -> MagicMock:
            node_item = MagicMock()
            node_item.model_object.name = name
            return node_item

        graphics = MagicMock()
        graphics.count = 2
        graphics.get_item.side_effect = [node("Live"), node("Other")]
        diagram.graphical_elements = graphics
        yaml_target = MagicMock()
        yaml_target.name = "New"
        importer.resolve_classifier = MagicMock(return_value=yaml_target)  # type: ignore[method-assign]
        graphic = {"type": "IRPGraphNode", "model_element": "P::New", "geometry": {"x": 5, "y": 6, "width": 7, "height": 8}}
        importer._apply_diagram_extras(diagram, {"name": "D", "type": "ObjectModelDiagram", "graphics": [graphic]})
        diagram.add_new_node_for_element.assert_called_once()
        args = diagram.add_new_node_for_element.call_args.args
        assert args[0] is yaml_target
        assert args[1:] == (5, 6, 7, 8)

    def test_merge_skips_graphics_for_live_nodes(self) -> None:
        importer = self._merge_importer()
        diagram = MagicMock()
        diagram.name = "D"

        def node(name: str) -> MagicMock:
            node_item = MagicMock()
            node_item.model_object.name = name
            return node_item

        graphics = MagicMock()
        graphics.count = 1
        graphics.get_item.side_effect = [node("Live")]
        diagram.graphical_elements = graphics
        yaml_target = MagicMock()
        yaml_target.name = "Live"
        importer.resolve_classifier = MagicMock(return_value=yaml_target)  # type: ignore[method-assign]
        importer._apply_diagram_extras(diagram, {"name": "D", "type": "ObjectModelDiagram", "graphics": [{"type": "IRPGraphNode", "model_element": "P::Live"}]})
        diagram.add_new_node_for_element.assert_not_called()

    def test_merge_populates_only_elements_missing_from_live(self) -> None:
        importer = self._merge_importer()
        diagram = MagicMock()
        diagram.name = "D"

        def node(name: str) -> MagicMock:
            node_item = MagicMock()
            node_item.model_object.name = name
            return node_item

        graphics = MagicMock()
        graphics.count = 1
        graphics.get_item.side_effect = [node("Live")]
        diagram.graphical_elements = graphics
        live_element = MagicMock()
        live_element.name = "Live"
        new_element = MagicMock()
        new_element.name = "New"
        importer.resolve_classifier = MagicMock(side_effect=lambda name: live_element if name.endswith("Live") else new_element)  # type: ignore[method-assign]

        class _ListCollection(List[object]):
            def add_item(self, item: object) -> None:
                self.append(item)

        cast(MagicMock, importer.app).create_new_collection.side_effect = _ListCollection
        importer._apply_diagram_extras(diagram, {"name": "D", "type": "ObjectModelDiagram", "elements": ["P::Live", "P::New"]})
        populate_args = diagram.populate_diagram.call_args.args
        added = list(populate_args[0])
        assert [item.name for item in added] == ["New"]


class TestImportProgress:
    """Progress counters: per-top-level INFO lines with cumulative element counts."""

    @pytest.fixture(autouse=True)
    def _restore_propagation(self) -> "Generator[None, None, None]":
        """CliLoggingConfigurator.configure() sets rhapsody_cli.propagate=False globally;
        caplog needs propagation to root, so re-enable it for the duration of the test."""
        chain_logger = logging.getLogger("rhapsody_cli")
        core_logger = logging.getLogger("rhapsody_cli.exchange.core")
        saved = (chain_logger.propagate, core_logger.propagate)
        chain_logger.propagate = True
        core_logger.propagate = True
        yield
        chain_logger.propagate, core_logger.propagate = saved

    def test_top_level_progress_lines(self, caplog: pytest.LogCaptureFixture) -> None:
        importer = _make_importer(MagicMock())
        importer.import_mode = "apply"
        packages: Dict[str, object] = {}

        def fake_create_package(parent: object, name: str) -> object:
            importer._record(True)  # creation paths record exactly once
            return packages.setdefault(name, MagicMock(name=name))

        importer.find_or_create_package = fake_create_package  # type: ignore[assignment]
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        importer._progress_total = 2
        importer._progress_top_total = 2
        importer._progress_top_done = 0
        with caplog.at_level("INFO", logger="rhapsody_cli.exchange.core"):
            importer._create_tree(MagicMock(), {"name": "A", "type": "Package"}, [], [], top_level=True)
        assert "Processing 1/2 top-level (1/2 elements): Package A" in caplog.text


class TestApplyTagsGuardedBranches:
    """apply_tags survives unreadable tags and respects merge-mode live values."""

    def _stats_importer(self) -> RhapsodyImporter:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        return importer

    def test_get_tag_failure_is_warned_and_skipped(self) -> None:
        importer = self._stats_importer()
        element = MagicMock()
        element.name = "SharedName"
        element.get_tag.side_effect = RhapsodyRuntimeException("tag lookup exploded")

        importer.apply_tags(element, {"ExampleTag": "ExampleValue"})

        element.set_tag_value.assert_not_called()
        stats = importer.exchange_stats
        assert stats is not None
        assert any("Cannot resolve tag" in warning for warning in stats["warnings"])

    def test_get_tag_attribute_error_is_warned_and_skipped(self) -> None:
        importer = self._stats_importer()
        element = MagicMock(spec=["name", "get_tag"])
        element.name = "SharedName"
        element.get_tag.side_effect = AttributeError("no get_tag")

        importer.apply_tags(element, {"ExampleTag": "ExampleValue"})

        stats = importer.exchange_stats
        assert stats is not None
        assert any("Cannot resolve tag" in warning for warning in stats["warnings"])

    def test_merge_mode_unreadable_live_value_is_overwritten(self) -> None:
        importer = self._stats_importer()
        importer.import_mode = "merge"
        element = MagicMock()
        element.name = "SharedName"
        tag = MagicMock()
        type(tag).value = property(lambda self: (_ for _ in ()).throw(RhapsodyRuntimeException("unreadable")))
        element.get_tag.return_value = tag

        importer.apply_tags(element, {"ExampleTag": "ExampleValue"})

        element.set_tag_value.assert_called_once_with(tag, "ExampleValue")

    def test_merge_mode_live_value_wins(self) -> None:
        importer = self._stats_importer()
        importer.import_mode = "merge"
        element = MagicMock()
        element.name = "SharedName"
        tag = MagicMock()
        tag.value = "live"
        element.get_tag.return_value = tag

        importer.apply_tags(element, {"ExampleTag": "incoming"})

        element.set_tag_value.assert_not_called()


class TestApplyStereotypesDefensive:
    """apply_stereotypes tolerates unreadable collections and names."""

    def test_unreadable_existing_name_is_skipped(self) -> None:
        importer = _make_importer()
        applied = MagicMock()
        type(applied).name = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))
        element = MagicMock()
        element.meta_class = "Class"
        element.stereotypes = [applied]

        importer.apply_stereotypes(element, ["Sensor"])

        element.add_stereotype.assert_called_once_with("Sensor", "Class")

    def test_unreadable_existing_collection_is_treated_as_empty(self) -> None:
        importer = _make_importer()
        element = MagicMock()
        element.meta_class = "Class"
        type(element).stereotypes = property(lambda self: (_ for _ in ()).throw(RuntimeError("gone")))

        importer.apply_stereotypes(element, ["Sensor"])

        element.add_stereotype.assert_called_once_with("Sensor", "Class")

    def test_rejected_add_is_warned_with_stats(self) -> None:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        element = MagicMock()
        element.meta_class = "Class"
        element.stereotypes = []
        element.name = "Camera"
        element.add_stereotype.side_effect = RhapsodyRuntimeException("rejected")

        importer.apply_stereotypes(element, ["Sensor"])

        stats = importer.exchange_stats
        assert stats is not None
        assert any("Sensor" in warning for warning in stats["warnings"])


class TestTallyFill:
    """_tally_fill counts merge-mode fills on pre-existing elements only."""

    def test_merge_mode_fill_is_counted(self) -> None:
        importer = _make_importer()
        importer.import_mode = "merge"
        importer._wiring_created = False
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}

        importer._tally_fill()

        stats = importer.exchange_stats
        assert stats is not None
        assert stats["filled"] == 1

    def test_apply_mode_fill_is_not_counted(self) -> None:
        importer = _make_importer()
        importer.import_mode = "apply"
        importer._wiring_created = False
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}

        importer._tally_fill()

        stats = importer.exchange_stats
        assert stats is not None
        assert stats["filled"] == 0

    def test_fill_on_created_element_is_not_counted(self) -> None:
        importer = _make_importer()
        importer.import_mode = "merge"
        importer._wiring_created = True
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}

        importer._tally_fill()

        stats = importer.exchange_stats
        assert stats is not None
        assert stats["filled"] == 0


class _GrowingRoot:
    """Fake root whose child list grows as the importer creates elements."""

    meta_class = "Project"
    owner = None

    def __init__(self) -> None:
        self.name = "Root"
        self._children: List[object] = []

    def get_nested_elements(self) -> List[object]:
        return list(self._children)

    def add_new_aggr(self, meta_class: str, name: str) -> object:
        raise AssertionError("override per test")


def _make_growing_root(custom: Dict[str, object]) -> MagicMock:
    """Build a MagicMock root whose created elements become findable children."""
    root = _GrowingRoot()

    def fake_add_new_aggr(meta_class: str, name: str) -> object:
        custom_child = custom.get(name)
        if custom_child is not None:
            root._children.append(custom_child)
            return custom_child
        child = MagicMock()
        child.name = name
        child.meta_class = meta_class
        root._children.append(child)
        return child

    mock_root = MagicMock(wraps=root)
    mock_root.name = "Root"
    mock_root.get_nested_elements.side_effect = lambda: root.get_nested_elements()
    mock_root.add_new_aggr.side_effect = fake_add_new_aggr
    return mock_root


class TestDeferredRetryPasses:
    """Rejected interface/contract writes retry in the final pass."""

    def test_rejected_provided_interface_retries_then_warns(self) -> None:
        """A port that rejects the interface add twice warns from the retry pass."""
        created_port = MagicMock()
        created_port.name = "bus"
        created_port.meta_class = "Port"
        created_port.add_provided_interface.side_effect = RhapsodyRuntimeException("not yet wired")
        root = _make_growing_root({"bus": created_port})
        data = {
            "version": 1,
            "project": "Root",
            "rhapsody-model": [
                {"type": "Class", "name": "IFoo"},
                {"type": "Port", "name": "bus", "provided_interfaces": ["IFoo"]},
            ],
        }
        importer = _make_importer()
        importer.import_template(data, cast(IRPModelElement, root))

        assert created_port.add_provided_interface.call_count == 2
        stats = importer.exchange_stats
        assert stats is not None
        assert any("add provided interface 'IFoo'" in warning for warning in stats["warnings"])

    def test_rejected_contract_write_retries_and_succeeds(self) -> None:
        """A port contract rejected mid-wiring is written by the final pass."""

        class _OnceRejectingPort:
            """Port fake whose port_contract setter rejects exactly once."""

            name = "bus"
            meta_class = "Port"

            def __init__(self) -> None:
                self._contract: object = None
                self._rejected = False

            @property
            def port_contract(self) -> object:
                return self._contract

            @port_contract.setter
            def port_contract(self, value: object) -> None:
                if not self._rejected:
                    self._rejected = True
                    raise RhapsodyRuntimeException("mid-wiring")
                self._contract = value

        port = _OnceRejectingPort()
        root = _make_growing_root({"bus": port})
        data = {
            "version": 1,
            "project": "Root",
            "rhapsody-model": [
                {"type": "Class", "name": "IContract"},
                {"type": "Port", "name": "bus", "contract": "IContract"},
            ],
        }
        importer = _make_importer()
        importer.import_template(data, cast(IRPModelElement, root))

        assert port._rejected is True
        assert port._contract is not None

    def test_deferred_classifier_write_is_assigned_in_the_final_pass(self) -> None:
        """An Object whose live other-class is unset gets it assigned at the end."""
        created_obj = MagicMock()
        created_obj.name = "part"
        created_obj.meta_class = "Object"
        created_obj.other_class = None
        root = _make_growing_root({"part": created_obj})
        data = {
            "version": 1,
            "project": "Root",
            "rhapsody-model": [
                {"type": "Class", "name": "CompClass"},
                {"type": "Object", "name": "part", "classifier": "CompClass"},
            ],
        }
        importer = _make_importer()
        importer.import_template(data, cast(IRPModelElement, root))

        # The retry pass re-assigns the deferred classifier through other_class.
        assert created_obj.other_class is not None
        assert created_obj.other_class.name == "CompClass"


class TestHasElementNamed:
    """_has_element_named scans 1-based COM collections defensively."""

    def test_finds_matching_name(self) -> None:
        importer = _make_importer()
        item = MagicMock()
        item.name = "Vehicles"
        collection = MagicMock()
        collection.count = 1
        collection.get_item.return_value = item

        assert importer._has_element_named(collection, "Vehicles") is True

    def test_collection_read_failure_returns_false(self) -> None:
        importer = _make_importer()
        collection = MagicMock()
        type(collection).count = property(lambda self: (_ for _ in ()).throw(RhapsodyRuntimeException("gone")))

        assert importer._has_element_named(collection, "Vehicles") is False


class TestMergeGateBool:
    """_should_fill_bool never downgrades a live True."""

    def test_live_true_blocks_merge_fill(self) -> None:
        importer = _make_importer()
        importer.import_mode = "merge"

        assert importer._should_fill_bool(True, True) is False


class TestWireElementGuardedWrites:
    """_wire_element warns and continues when a guarded write is rejected."""

    def _stats_importer(self) -> RhapsodyImporter:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        return importer

    def test_description_rejection_is_warned(self) -> None:
        importer = self._stats_importer()
        element = cast(IRPModelElement, _rejecting_element({"description"}, "Camera"))

        importer._wire_element(MagicMock(), {"type": "Class", "name": "Camera", "description": "text"}, element)

        stats = importer.exchange_stats
        assert stats is not None
        assert any("Cannot set description" in warning for warning in stats["warnings"])

    def test_argument_dispatch_reaches_the_argument_extras(self) -> None:
        importer = self._stats_importer()
        element = MagicMock()

        importer._wire_element(MagicMock(), {"type": "Argument", "name": "speed"}, element)

        # No crash and no warnings: argument extras only touch declared keys.
        stats = importer.exchange_stats
        assert stats is not None
        assert stats["warnings"] == []

    def test_is_static_rejection_is_warned(self) -> None:
        importer = self._stats_importer()
        element = cast(IRPModelElement, _rejecting_element({"is_static"}, "threshold"))

        importer._wire_element(MagicMock(), {"type": "Attribute", "name": "threshold", "is_static": True}, element)

        stats = importer.exchange_stats
        assert stats is not None
        assert any("Cannot set is_static" in warning for warning in stats["warnings"])

    def test_merge_kind_rejection_is_warned(self) -> None:
        importer = self._stats_importer()
        importer.import_mode = "merge"
        element = cast(IRPModelElement, _rejecting_element({"kind"}, "Color"))

        importer._wire_element(MagicMock(), {"type": "Type", "name": "Color", "kind": "Enumeration"}, element)

        stats = importer.exchange_stats
        assert stats is not None
        assert any("Cannot set kind" in warning for warning in stats["warnings"])

    def test_unreadable_other_class_is_warned(self) -> None:
        importer = self._stats_importer()
        element = MagicMock()
        element.name = "part"
        type(element).other_class = property(lambda self: (_ for _ in ()).throw(RhapsodyRuntimeException("gone")))

        with patch.object(importer, "resolve_classifier", return_value=MagicMock()):
            importer._wire_element(MagicMock(), {"type": "Object", "name": "part", "classifier": "Comp"}, element)

        stats = importer.exchange_stats
        assert stats is not None
        assert any("Cannot read other class" in warning for warning in stats["warnings"])

    def test_unresolved_classifier_is_warned(self) -> None:
        importer = self._stats_importer()
        importer.project = cast("IRPProject", MagicMock())
        element = MagicMock()
        element.name = "part"
        element.other_class = None

        importer._wire_element(MagicMock(), {"type": "Object", "name": "part", "classifier": "Nowhere"}, element)

        stats = importer.exchange_stats
        assert stats is not None
        assert any("Cannot resolve classifier 'Nowhere'" in warning for warning in stats["warnings"])

    def test_unresolved_contract_is_warned(self) -> None:
        importer = self._stats_importer()
        importer.project = cast("IRPProject", MagicMock())
        element = MagicMock()
        element.name = "bus"
        element.port_contract = None

        importer._wire_element(MagicMock(), {"type": "Port", "name": "bus", "contract": "Nowhere"}, element)

        stats = importer.exchange_stats
        assert stats is not None
        assert any("Cannot resolve contract 'Nowhere'" in warning for warning in stats["warnings"])

    def test_unresolved_required_interface_is_warned(self) -> None:
        importer = self._stats_importer()
        importer.project = cast("IRPProject", MagicMock())
        element = MagicMock()
        element.name = "bus"

        importer._wire_element(MagicMock(), {"type": "Port", "name": "bus", "required_interfaces": ["Nowhere"]}, element)

        stats = importer.exchange_stats
        assert stats is not None
        assert any("Cannot resolve required_interface 'Nowhere'" in warning for warning in stats["warnings"])

    def test_already_present_required_interface_is_skipped(self) -> None:
        importer = self._stats_importer()
        element = MagicMock()
        element.name = "bus"
        existing = MagicMock()
        existing.name = "IFoo"
        element.required_interfaces = MagicMock()
        element.required_interfaces.count = 1
        element.required_interfaces.get_item.return_value = existing

        importer._wire_element(MagicMock(), {"type": "Port", "name": "bus", "required_interfaces": ["IFoo"]}, element)

        element.add_required_interface.assert_not_called()


class TestApplyTableScopeMerge:
    """Table-view scope unions live entries and survives collection failures."""

    def _stats_importer(self) -> RhapsodyImporter:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        return importer

    def test_merge_mode_unions_live_scope(self) -> None:
        importer = self._stats_importer()
        importer.import_mode = "merge"
        live_item = MagicMock()
        live_item.name = "LivePkg"
        live_scope = MagicMock()
        live_scope.count = 1
        live_scope.get_item.return_value = live_item
        view = MagicMock()
        view.name = "MyTable"
        view.get_scope.return_value = live_scope
        live_target = MagicMock()
        live_target.name = "LivePkg"
        yaml_target = MagicMock()
        yaml_target.name = "YamlPkg"
        importer.project = cast("IRPProject", MagicMock())

        with patch.object(importer, "resolve_classifier", side_effect=lambda name: {"LivePkg": live_target, "YamlPkg": yaml_target}.get(name)):
            with patch.object(importer.app, "create_new_collection") as mock_collection:
                importer._apply_table_view_extras(view, {"scope": ["YamlPkg"]})

        added = [call.args[0] for call in mock_collection.return_value.add_item.call_args_list]
        assert live_target in added
        assert yaml_target in added

    def test_scope_collection_failure_is_warned(self) -> None:
        importer = self._stats_importer()
        view = MagicMock()
        view.name = "MyTable"
        importer.project = cast("IRPProject", MagicMock())

        with patch.object(importer, "resolve_classifier", return_value=MagicMock()):
            with patch.object(importer.app, "create_new_collection", side_effect=RuntimeError("com exploded")):
                importer._apply_table_view_extras(view, {"scope": ["Pkg"]})

        stats = importer.exchange_stats
        assert stats is not None
        assert any("Cannot create scope collection" in warning for warning in stats["warnings"])


class TestGeometryAndDiagramGuards:
    """Diagram population and graphic restore degrade instead of raising."""

    def _stats_importer(self) -> RhapsodyImporter:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        return importer

    def test_geometry_non_mapping_falls_back_to_defaults(self) -> None:
        importer = self._stats_importer()

        x, y, width, height = importer._geometry_tuple({"geometry": ["not", "a", "mapping"]}, "node", "diagram")

        assert (x, y, width, height) == (20, 20, 80, 50)

    def test_live_node_names_unreadable_count_is_empty(self) -> None:
        importer = self._stats_importer()
        diagram = MagicMock()
        graphics = MagicMock()
        type(graphics).count = property(lambda self: (_ for _ in ()).throw(RhapsodyRuntimeException("gone")))
        diagram.graphical_elements = graphics

        assert importer._live_node_names(diagram) == set()

    def test_live_node_names_unreadable_graphical_elements_is_empty(self) -> None:
        importer = self._stats_importer()
        diagram = MagicMock()
        type(diagram).graphical_elements = property(lambda self: (_ for _ in ()).throw(RhapsodyRuntimeException("gone")))

        assert importer._live_node_names(diagram) == set()

    def test_live_node_names_skip_unreadable_nodes(self) -> None:
        importer = self._stats_importer()
        node = MagicMock()
        type(node).model_object = property(lambda self: (_ for _ in ()).throw(RhapsodyRuntimeException("gone")))
        graphics = MagicMock()
        graphics.count = 1
        graphics.get_item.return_value = node
        diagram = MagicMock()
        diagram.graphical_elements = graphics

        assert importer._live_node_names(diagram) == set()

    def test_populate_failure_is_warned(self) -> None:
        importer = self._stats_importer()
        diagram = MagicMock()
        diagram.name = "Classes"

        with patch.object(importer.app, "create_new_collection", side_effect=RuntimeError("com exploded")):
            importer._populate(diagram, [MagicMock()])

        stats = importer.exchange_stats
        assert stats is not None
        assert any("Cannot populate diagram" in warning for warning in stats["warnings"])

    def test_apply_mode_populates_resolved_elements(self) -> None:
        importer = self._stats_importer()
        diagram = MagicMock()
        diagram.name = "Classes"
        target = MagicMock()
        target.name = "Camera"
        importer.project = cast("IRPProject", MagicMock())

        with patch.object(importer, "resolve_classifier", return_value=target):
            importer._apply_diagram_extras(diagram, {"elements": ["Camera"]})

        diagram.populate_diagram.assert_called_once()

    def test_graphic_without_model_element_is_skipped(self) -> None:
        importer = self._stats_importer()
        diagram = MagicMock()
        diagram.name = "Classes"

        importer._apply_diagram_extras(diagram, {"graphics": [{"type": "IRPGraphNode"}]})

        diagram.add_new_node_for_element.assert_not_called()

    def test_requirement_id_rejection_is_warned(self) -> None:
        importer = self._stats_importer()
        element = cast(IRPModelElement, _rejecting_element({"requirement_id"}, "REQ-1"))

        importer._wire_element(MagicMock(), {"type": "Requirement", "name": "REQ-1", "requirement_id": "2"}, element)

        stats = importer.exchange_stats
        assert stats is not None
        assert any("Cannot set requirement_id" in warning for warning in stats["warnings"])


class TestCreateTreeErrorPaths:
    """_create_tree records skips instead of aborting the import."""

    def _stats_importer(self) -> RhapsodyImporter:
        importer = _make_importer()
        importer.exchange_stats = {"created": 0, "found": 0, "skipped": 0, "warnings": [], "unresolved": [], "filled": 0}
        return importer

    def test_creation_refusal_records_a_skipped_triple(self) -> None:
        importer = self._stats_importer()
        parent = MagicMock()
        parent.name = "Root"
        parent.get_nested_elements.return_value = []
        parent.add_new_aggr.side_effect = RhapsodyRuntimeException("refused")

        triples: List[Tuple[IRPModelElement, Dict[str, object], Optional[IRPModelElement], bool]] = []
        importer._create_tree(parent, {"type": "Type", "name": "Broken"}, triples)

        assert len(triples) == 1
        assert triples[0][2] is None
        stats = importer.exchange_stats
        assert stats is not None
        assert stats["skipped"] >= 1

    def test_unwalkable_parent_skips_diagram_reuse(self) -> None:
        importer = self._stats_importer()
        parent = MagicMock(spec=["name", "add_new_aggr"])
        parent.name = "Root"

        triples: List[Tuple[IRPModelElement, Dict[str, object], Optional[IRPModelElement], bool]] = []
        diagrams: List[Tuple[IRPModelElement, Dict[str, object]]] = []
        importer._create_tree(parent, {"type": "ObjectModelDiagram", "name": "D"}, triples, diagrams)

        assert len(diagrams) == 1
        stats = importer.exchange_stats
        assert stats is not None
        assert stats["warnings"] == []

    def test_skip_reports_unknown_parent_name(self) -> None:
        importer = self._stats_importer()
        parent = MagicMock(spec=["add_new_aggr", "meta_class"])
        parent.meta_class = "Package"
        parent.add_new_aggr.side_effect = RhapsodyRuntimeException("refused")

        triples: List[Tuple[IRPModelElement, Dict[str, object], Optional[IRPModelElement], bool]] = []
        importer._create_tree(parent, {"type": "Type", "name": "Broken"}, triples)

        stats = importer.exchange_stats
        assert stats is not None
        assert any("'?'" in warning for warning in stats["warnings"])

    def test_nested_children_recurse(self) -> None:
        importer = self._stats_importer()
        parent = MagicMock()
        parent.name = "Root"
        parent.get_nested_elements.return_value = []
        created = MagicMock()
        created.name = "Outer"
        created.meta_class = "Class"
        parent.add_new_aggr.return_value = created

        triples: List[Tuple[IRPModelElement, Dict[str, object], Optional[IRPModelElement], bool]] = []
        importer._create_tree(
            parent,
            {"type": "Class", "name": "Outer", "children": [{"type": "Attribute", "name": "t"}]},
            triples,
        )

        assert len(triples) == 2


class TestCreateElementDispatch:
    """_create_element dispatches the remaining curated types."""

    def test_argument_dispatch(self) -> None:
        importer = _make_importer()
        parent = MagicMock()
        parent.get_nested_elements.return_value = []
        argument = MagicMock()
        parent.add_argument.return_value = argument

        result = importer._create_element(parent, {"type": "Argument", "name": "speed"})

        parent.add_argument.assert_called_once_with("speed")
        assert result is argument

    def test_enumeration_literal_dispatch(self) -> None:
        importer = _make_importer()
        parent = MagicMock()
        parent.meta_class = "Type"
        parent.get_nested_elements.return_value = []
        literal = MagicMock()
        parent.add_new_aggr.return_value = literal

        result = importer._create_element(parent, {"type": "EnumerationLiteral", "name": "RED"})

        parent.add_new_aggr.assert_called_once_with("EnumerationLiteral", "RED")
        assert result is literal
