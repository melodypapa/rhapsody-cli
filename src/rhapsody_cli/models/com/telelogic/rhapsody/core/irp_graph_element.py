"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPGraphElement``."""

from __future__ import annotations

from typing import TYPE_CHECKING, Optional, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graphical_property import IRPGraphicalProperty


class IRPGraphElement(IRPModelElement):
    """Wraps ``IRPGraphElement``: a graphical element placed on a diagram.

    The pywin32 catalog exposes the JavaDoc image, layout, interface-name,
    parent, and model-object accessors as COM properties, so the Python
    surface uses properties for those and plain methods for the remaining
    method-shaped members.
    """

    # IRPGraphElement method parity checklist:
    # [x] add_property                  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] apply_default_format          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] associated_image              [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_all_graphical_properties  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_all_properties            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_diagram                   [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPDiagram]
    # [x] get_graphical_property        [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPGraphicalProperty]
    # [x] get_graphical_property_of_text [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPGraphicalProperty]
    # [x] get_local_properties          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_property_value            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] graphical_parent              [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] image_layout                  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] interface_name                [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] model_object                  [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPModelElement]
    # [x] remove_property               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] selected_image                [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_graphical_property        [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_graphical_property_of_text [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_property_value            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPGraphElement methods.

    @property
    def associated_image(self) -> str:
        """Returns the associated image of this graph element.

        Returns:
            The associated image of this graph element.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::getAssociatedImage()
        """
        return str(self.get_com_property(self._com, "associatedImage"))

    @associated_image.setter
    def associated_image(self, associated_image: str) -> None:
        """Sets the associated image of this graph element.

        Args:
            associated_image: The associated image of this graph element.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::setAssociatedImage(java.lang.String associatedImage)
        """
        self.set_com_property(self._com, "associatedImage", associated_image)

    @property
    def graphical_parent(self) -> IRPGraphElement | None:
        """Returns the graphical parent of this graph element, if one exists.

        Returns:
            The graphical parent, or ``None`` for a top-level graph element.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::getGraphicalParent()
        """
        return cast(Optional[IRPGraphElement], self.wrap(self.get_com_property(self._com, "graphicalParent")))

    @property
    def image_layout(self) -> str:
        """Returns the image layout specified for the image linked to this graph element.

        Returns:
            The image layout specified for the image linked to this graph
            element.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::getImageLayout()
        """
        return str(self.get_com_property(self._com, "imageLayout"))

    @image_layout.setter
    def image_layout(self, image_layout: str) -> None:
        """Sets the image layout for the image linked to this graph element.

        Args:
            image_layout: The image layout to use for the linked image.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::setImageLayout(java.lang.String imageLayout)
        """
        self.set_com_property(self._com, "imageLayout", image_layout)

    @property
    def interface_name(self) -> str:
        """Returns the interface name of this graph element.

        Returns:
            The interface name of this graph element.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::getInterfaceName()
        """
        return str(self.get_com_property(self._com, "interfaceName"))

    @property
    def model_object(self) -> IRPModelElement:
        """Returns the model object associated with this graph element.

        Returns:
            The model object associated with this graph element.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::getModelObject()
        """
        return cast(IRPModelElement, self.wrap(self.get_com_property(self._com, "modelObject")))

    @property
    def selected_image(self) -> str:
        """Returns the full path of the image linked to this graph element.

        Returns:
            The full path of the image linked to this graph element.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::getSelectedImage()
        """
        return str(self.get_com_property(self._com, "selectedImage"))

    @selected_image.setter
    def selected_image(self, selected_image: str) -> None:
        """Links this graph element to the image at the specified path.

        Args:
            selected_image: The full path to the image that should be linked to
                the graph element. Use an empty string to remove the link.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::setSelectedImage(java.lang.String selectedImage)
        """
        self.set_com_property(self._com, "selectedImage", selected_image)

    def add_property(self, property_key: str, property_type: str, property_value: str) -> None:
        """Adds a property to this graph element.

        Args:
            property_key: The property key.
            property_type: The property type.
            property_value: The property value.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::addProperty(java.lang.String propertyKey, java.lang.String propertyType, java.lang.String propertyValue)
        """
        self.call_com(lambda: self._com.addProperty(property_key, property_type, property_value))

    def apply_default_format(self) -> None:
        """Applies the default format to this graph element.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::applyDefaultFormat()
        """
        self.call_com(lambda: self._com.applyDefaultFormat())

    def get_all_graphical_properties(self) -> IRPCollection:
        """Returns all graphical properties of this graph element.

        Returns:
            A collection of all graphical properties.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::getAllGraphicalProperties()
        """
        return IRPCollection(self.call_com(lambda: self._com.getAllGraphicalProperties()))

    def get_all_properties(self) -> IRPCollection:
        """Returns all properties of this graph element.

        Returns:
            A collection of all properties.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::getAllProperties()
        """
        return IRPCollection(self.call_com(lambda: self._com.getAllProperties()))

    def get_diagram(self) -> IRPDiagram:
        """Returns the diagram that contains this graph element.

        Returns:
            The diagram that contains this graph element.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::getDiagram()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram

        return cast(IRPDiagram, self.wrap(self.call_com(lambda: self._com.getDiagram())))

    def get_graphical_property(self, name: str) -> IRPGraphicalProperty:
        """Returns the specified graphical property of this graph element.

        Args:
            name: The name of the graphical property.

        Returns:
            The graphical property with the specified name.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::getGraphicalProperty(java.lang.String name)
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graphical_property import IRPGraphicalProperty

        return cast(IRPGraphicalProperty, self.wrap(self.call_com(lambda: self._com.getGraphicalProperty(name))))

    def get_graphical_property_of_text(self, text_name: str, name: str) -> IRPGraphicalProperty:
        """Returns the specified graphical property for a textual element associated with the graphic element.

        Args:
            text_name: The specific textual element that you want the property
                for.
            name: The name of the graphical property, for example,
                "TextFontName", "TextColor", "TextFontItalic", "TextFontSize",
                "TextFontBold".

        Returns:
            The graphical property that was requested.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::getGraphicalPropertyOfText(java.lang.String textName, java.lang.String name)
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graphical_property import IRPGraphicalProperty

        return cast(IRPGraphicalProperty, self.wrap(self.call_com(lambda: self._com.getGraphicalPropertyOfText(text_name, name))))

    def get_local_properties(self) -> IRPCollection:
        """Returns the local properties of this graph element.

        Returns:
            A collection of the local properties.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::getLocalProperties()
        """
        return IRPCollection(self.call_com(lambda: self._com.getLocalProperties()))

    def get_property_value(self, property_key: str) -> str:
        """Returns the value of the specified property.

        Args:
            property_key: The key of the property whose value should be
                returned.

        Returns:
            The value of the specified property.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::getPropertyValue(java.lang.String propertyKey)
        """
        return str(self.call_com(lambda: self._com.getPropertyValue(property_key)))

    def remove_property(self, property_key: str) -> None:
        """Removes the specified property from this graph element.

        Args:
            property_key: The key of the property to remove.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::removeProperty(java.lang.String propertyKey)
        """
        self.call_com(lambda: self._com.removeProperty(property_key))

    def set_graphical_property(self, name: str, value: str) -> None:
        """Sets a new value for a graphical property.

        Args:
            name: The name of the graphical property to set.
            value: The value to use for the specified property.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::setGraphicalProperty(java.lang.String name, java.lang.String value)
        """
        self.call_com(lambda: self._com.setGraphicalProperty(name, value))

    def set_graphical_property_of_text(self, text_name: str, name: str, value: str) -> None:
        """Sets a new value for a graphical property of a textual element associated with the graphic element.

        Args:
            text_name: The specific textual element that you want to set the
                property for.
            name: The name of the graphical property to set.
            value: The value to use for the specified property.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::setGraphicalPropertyOfText(java.lang.String textName, java.lang.String name, java.lang.String value)
        """
        self.call_com(lambda: self._com.setGraphicalPropertyOfText(text_name, name, value))

    def set_property_value(self, property_key: str, property_value: str) -> None:
        """Sets the value of the specified property.

        Args:
            property_key: The key of the property to set.
            property_value: The value to use for the specified property.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphElement::setPropertyValue(java.lang.String propertyKey, java.lang.String propertyValue)
        """
        self.call_com(lambda: self._com.setPropertyValue(property_key, property_value))


IRPModelElement.register_wrapper("GraphElement", IRPGraphElement)
