"""Unit tests for IRPGraphElement."""

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graph_element import IRPGraphElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from tests.unit.models.fakes import make_fake_collection, make_fake_element


class TestIRPGraphElement:
    def test_is_registered(self) -> None:
        fake = make_fake_element("GraphElement", properties={"name": "ge1"})

        assert isinstance(IRPModelElement.wrap(fake), IRPGraphElement)

    def test_associated_image_reads_com_property(self) -> None:
        fake = make_fake_element("GraphElement", properties={"associatedImage": "img.png"})

        assert IRPGraphElement(fake).associated_image == "img.png"
        fake.getAssociatedImage.assert_not_called()

    def test_associated_image_writes_com_property(self) -> None:
        fake = make_fake_element("GraphElement", properties={"associatedImage": "img.png"})

        IRPGraphElement(fake).associated_image = "other.png"

        assert fake.associatedImage == "other.png"
        fake.setAssociatedImage.assert_not_called()

    def test_graphical_parent_reads_com_property(self) -> None:
        fake = make_fake_element("GraphElement")
        fake.graphicalParent = make_fake_element("GraphNode", properties={"name": "Parent"})

        result = IRPGraphElement(fake).graphical_parent

        assert isinstance(result, IRPGraphElement)
        assert result.name == "Parent"
        fake.getGraphicalParent.assert_not_called()

    def test_graphical_parent_returns_none_when_unset(self) -> None:
        fake = make_fake_element("GraphElement", properties={"graphicalParent": None})

        assert IRPGraphElement(fake).graphical_parent is None

    def test_image_layout_reads_com_property(self) -> None:
        fake = make_fake_element("GraphElement", properties={"imageLayout": "Structured"})

        assert IRPGraphElement(fake).image_layout == "Structured"
        fake.getImageLayout.assert_not_called()

    def test_image_layout_writes_com_property(self) -> None:
        fake = make_fake_element("GraphElement", properties={"imageLayout": "Structured"})

        IRPGraphElement(fake).image_layout = "Compartment"

        assert fake.imageLayout == "Compartment"
        fake.setImageLayout.assert_not_called()

    def test_interface_name_reads_com_property(self) -> None:
        fake = make_fake_element("GraphElement", properties={"interfaceName": "IFoo"})

        assert IRPGraphElement(fake).interface_name == "IFoo"
        fake.getInterfaceName.assert_not_called()

    def test_model_object_reads_com_property(self) -> None:
        fake = make_fake_element("GraphElement")
        fake.modelObject = make_fake_element("Class", properties={"name": "Widget"})

        result = IRPGraphElement(fake).model_object

        assert isinstance(result, IRPModelElement)
        assert result.name == "Widget"
        fake.getModelObject.assert_not_called()

    def test_selected_image_reads_com_property(self) -> None:
        fake = make_fake_element("GraphElement", properties={"selectedImage": "C:/img.png"})

        assert IRPGraphElement(fake).selected_image == "C:/img.png"
        fake.getSelectedImage.assert_not_called()

    def test_selected_image_writes_com_property(self) -> None:
        fake = make_fake_element("GraphElement", properties={"selectedImage": "C:/img.png"})

        IRPGraphElement(fake).selected_image = "C:/other.png"

        assert fake.selectedImage == "C:/other.png"
        fake.setSelectedImage.assert_not_called()

    def test_add_property_delegates(self) -> None:
        fake = make_fake_element("GraphElement")

        IRPGraphElement(fake).add_property("key", "type", "value")

        fake.addProperty.assert_called_once_with("key", "type", "value")

    def test_apply_default_format_delegates(self) -> None:
        fake = make_fake_element("GraphElement")

        IRPGraphElement(fake).apply_default_format()

        fake.applyDefaultFormat.assert_called_once_with()

    def test_get_all_graphical_properties_returns_collection(self) -> None:
        fake = make_fake_element("GraphElement")
        fake.getAllGraphicalProperties.return_value = make_fake_collection([])

        assert isinstance(IRPGraphElement(fake).get_all_graphical_properties(), IRPCollection)
        fake.getAllGraphicalProperties.assert_called_once_with()

    def test_get_all_properties_returns_collection(self) -> None:
        fake = make_fake_element("GraphElement")
        fake.getAllProperties.return_value = make_fake_collection([])

        assert isinstance(IRPGraphElement(fake).get_all_properties(), IRPCollection)
        fake.getAllProperties.assert_called_once_with()

    def test_get_diagram_wraps_result(self) -> None:
        fake = make_fake_element("GraphElement")
        fake.getDiagram.return_value = make_fake_element("ObjectModelDiagram", properties={"name": "Diagram1"})

        assert IRPGraphElement(fake).get_diagram().name == "Diagram1"
        fake.getDiagram.assert_called_once_with()

    def test_get_graphical_property_parameterized(self) -> None:
        fake = make_fake_element("GraphElement")
        fake.getGraphicalProperty.return_value = make_fake_element("GraphicalProperty", properties={"name": "FillColor"})

        assert IRPGraphElement(fake).get_graphical_property("FillColor").name == "FillColor"
        fake.getGraphicalProperty.assert_called_once_with("FillColor")

    def test_get_graphical_property_of_text_parameterized(self) -> None:
        fake = make_fake_element("GraphElement")
        fake.getGraphicalPropertyOfText.return_value = make_fake_element("GraphicalProperty", properties={"name": "TextColor"})

        assert IRPGraphElement(fake).get_graphical_property_of_text("Name", "TextColor").name == "TextColor"
        fake.getGraphicalPropertyOfText.assert_called_once_with("Name", "TextColor")

    def test_get_local_properties_returns_collection(self) -> None:
        fake = make_fake_element("GraphElement")
        fake.getLocalProperties.return_value = make_fake_collection([])

        assert isinstance(IRPGraphElement(fake).get_local_properties(), IRPCollection)
        fake.getLocalProperties.assert_called_once_with()

    def test_get_property_value_parameterized(self) -> None:
        fake = make_fake_element("GraphElement")
        fake.getPropertyValue.return_value = "someValue"

        assert IRPGraphElement(fake).get_property_value("myKey") == "someValue"
        fake.getPropertyValue.assert_called_once_with("myKey")

    def test_remove_property_delegates(self) -> None:
        fake = make_fake_element("GraphElement")

        IRPGraphElement(fake).remove_property("key")

        fake.removeProperty.assert_called_once_with("key")

    def test_set_graphical_property_parameterized(self) -> None:
        fake = make_fake_element("GraphElement")

        IRPGraphElement(fake).set_graphical_property("FillColor", "255")

        fake.setGraphicalProperty.assert_called_once_with("FillColor", "255")

    def test_set_graphical_property_of_text_parameterized(self) -> None:
        fake = make_fake_element("GraphElement")

        IRPGraphElement(fake).set_graphical_property_of_text("Name", "TextColor", "255")

        fake.setGraphicalPropertyOfText.assert_called_once_with("Name", "TextColor", "255")

    def test_set_property_value_parameterized(self) -> None:
        fake = make_fake_element("GraphElement")

        IRPGraphElement(fake).set_property_value("key", "value")

        fake.setPropertyValue.assert_called_once_with("key", "value")
