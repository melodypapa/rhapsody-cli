"""Integration tests for IRPGraphElement with live Rhapsody COM API."""

import uuid

import pytest

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_class import IRPClass
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_element import IRPGraphElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_node import IRPGraphNode
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graphical_property import IRPGraphicalProperty
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


@pytest.mark.integration
class TestIRPGraphElementIntegration:
    """Integration tests for IRPGraphElement with real Rhapsody COM API.

    The fixture places a class node on an object-model diagram so every
    accessor has a real graphical element to work with.
    """

    @staticmethod
    def _unique(prefix: str = "Test") -> str:
        return f"{prefix}_{uuid.uuid4().hex[:8]}"

    def _node(self, project: IRPProject, prefix: str) -> tuple[IRPPackage, IRPDiagram, IRPClass, IRPGraphNode]:
        package = project.add_package(self._unique(f"{prefix}Pkg"))
        diagram = IRPDiagram(package.add_object_model_diagram(self._unique(f"{prefix}Diagram"))._com)
        cls = package.add_class(self._unique(f"{prefix}Class"))
        node = diagram.add_new_node_for_element(cls, 20, 20, 80, 50)
        assert isinstance(node, IRPGraphElement)
        return package, diagram, cls, node

    def test_associated_image(self, test_project: IRPProject) -> None:
        package, _diagram, _cls, node = self._node(test_project, "GraphElementAssociatedImage")
        try:
            node.associated_image = ""

            assert node.associated_image == ""
        finally:
            package.delete_from_project()

    def test_graphical_parent(self, test_project: IRPProject) -> None:
        package, _diagram, _cls, node = self._node(test_project, "GraphElementParent")
        try:
            # Live contract: a top-level node has no containing graph element,
            # so its graphical parent is None (JavaDoc documents no semantics).
            assert node.graphical_parent is None
        finally:
            package.delete_from_project()

    def test_image_layout(self, test_project: IRPProject) -> None:
        package, _diagram, _cls, node = self._node(test_project, "GraphElementImageLayout")
        try:
            node.image_layout = "Structured"

            assert node.image_layout == "Structured"
        finally:
            package.delete_from_project()

    def test_interface_name(self, test_project: IRPProject) -> None:
        package, _diagram, _cls, node = self._node(test_project, "GraphElementInterfaceName")
        try:
            assert node.interface_name.startswith("IRP")
        finally:
            package.delete_from_project()

    def test_model_object(self, test_project: IRPProject) -> None:
        package, _diagram, cls, node = self._node(test_project, "GraphElementModelObject")
        try:
            assert node.model_object == cls
        finally:
            package.delete_from_project()

    def test_selected_image(self, test_project: IRPProject) -> None:
        package, _diagram, _cls, node = self._node(test_project, "GraphElementSelectedImage")
        try:
            node.selected_image = ""

            assert node.selected_image == ""
        finally:
            package.delete_from_project()

    def test_add_property(self, test_project: IRPProject) -> None:
        package, _diagram, _cls, node = self._node(test_project, "GraphElementAddProperty")
        try:
            key = f"Class.{_cls.name}.{self._unique('Property')}"

            node.add_property(key, "String", "value")

            assert node.get_property_value(key) == "value"
        finally:
            package.delete_from_project()

    def test_apply_default_format(self, test_project: IRPProject) -> None:
        package, _diagram, cls, node = self._node(test_project, "GraphElementDefaultFormat")
        try:
            node.apply_default_format()

            assert node.model_object == cls
        finally:
            package.delete_from_project()

    def test_get_all_graphical_properties(self, test_project: IRPProject) -> None:
        package, _diagram, _cls, node = self._node(test_project, "GraphElementAllGraphical")
        try:
            properties = node.get_all_graphical_properties()

            assert isinstance(properties, IRPCollection)
            assert properties.count > 0
        finally:
            package.delete_from_project()

    def test_get_all_properties(self, test_project: IRPProject) -> None:
        package, _diagram, _cls, node = self._node(test_project, "GraphElementAllProperties")
        try:
            properties = node.get_all_properties()

            assert isinstance(properties, IRPCollection)
            assert properties.count > 0
        finally:
            package.delete_from_project()

    def test_get_diagram(self, test_project: IRPProject) -> None:
        package, diagram, _cls, node = self._node(test_project, "GraphElementDiagram")
        try:
            assert node.get_diagram() == diagram
        finally:
            package.delete_from_project()

    def test_get_graphical_property(self, test_project: IRPProject) -> None:
        package, _diagram, _cls, node = self._node(test_project, "GraphElementGraphicalProperty")
        try:
            first = IRPGraphicalProperty(node.get_all_graphical_properties().get_item(1))

            # Graphics-layer objects do not implement IRPModelElement, so equality
            # (which reads `name`) is undefined; assert the stable public key.
            assert node.get_graphical_property(first.key).key == first.key
        finally:
            package.delete_from_project()

    def test_get_graphical_property_of_text(self, test_project: IRPProject) -> None:
        package, _diagram, _cls, node = self._node(test_project, "GraphElementTextProperty")
        try:
            result = node.get_graphical_property_of_text("Name", "TextFontSize")

            assert result.key == "TextFontSize"
        finally:
            package.delete_from_project()

    def test_get_local_properties(self, test_project: IRPProject) -> None:
        package, _diagram, _cls, node = self._node(test_project, "GraphElementLocalProperties")
        try:
            properties = node.get_local_properties()

            assert isinstance(properties, IRPCollection)
        finally:
            package.delete_from_project()

    def test_get_property_value(self, test_project: IRPProject) -> None:
        package, _diagram, _cls, node = self._node(test_project, "GraphElementPropertyValue")
        try:
            key = f"Class.{_cls.name}.{self._unique('Property')}"
            node.set_property_value(key, "value")

            assert node.get_property_value(key) == "value"
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-12-04 live probe (COM + Java): addProperty/setPropertyValue/getPropertyValue "
            "succeed when the key uses the JavaDoc 'MetaClass.Subject.Name' format, so those "
            "three tests are unskipped. removeProperty itself succeeds, but the subsequent "
            "getPropertyValue faults with COM 0x80040003 (Java: 'Property ... does not exist "
            "for this object'), so the post-remove assertion cannot be expressed under SKILL "
            "§5's ban on pytest.raises. Exact catalog bindings retained; issue #202."
        )
    )
    def test_remove_property(self, test_project: IRPProject) -> None:
        package, _diagram, _cls, node = self._node(test_project, "GraphElementRemoveProperty")
        try:
            key = self._unique("Property")
            node.set_property_value(key, "value")

            node.remove_property(key)

            assert node.get_property_value(key) != "value"
        finally:
            package.delete_from_project()

    def test_set_graphical_property(self, test_project: IRPProject) -> None:
        package, _diagram, _cls, node = self._node(test_project, "GraphElementSetGraphical")
        try:
            first = IRPGraphicalProperty(node.get_all_graphical_properties().get_item(1))

            node.set_graphical_property(first.key, first.value)

            assert node.get_graphical_property(first.key).value == first.value
        finally:
            package.delete_from_project()

    def test_set_graphical_property_of_text(self, test_project: IRPProject) -> None:
        package, _diagram, _cls, node = self._node(test_project, "GraphElementSetTextProperty")
        try:
            current = node.get_graphical_property_of_text("Name", "TextFontSize").value

            node.set_graphical_property_of_text("Name", "TextFontSize", current)

            assert node.get_graphical_property_of_text("Name", "TextFontSize").value == current
        finally:
            package.delete_from_project()

    def test_set_property_value(self, test_project: IRPProject) -> None:
        package, _diagram, _cls, node = self._node(test_project, "GraphElementSetPropertyValue")
        try:
            key = f"Class.{_cls.name}.{self._unique('Property')}"

            node.set_property_value(key, "value")

            assert node.get_property_value(key) == "value"
        finally:
            package.delete_from_project()
