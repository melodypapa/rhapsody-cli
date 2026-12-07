"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPGraphicalProperty``."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPGraphicalProperty(IRPModelElement):
    """Wraps ``IRPGraphicalProperty``: a named graphical property of an element.

    The pywin32 binding exposes every JavaDoc getter as a read-only COM
    property, so the Python surface uses ``@property`` accessors.
    """

    # IRPGraphicalProperty method parity checklist:
    # [x] interface_name                [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] key                           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] value                         [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPGraphicalProperty methods.

    @property
    def interface_name(self) -> str:
        """Returns the interface name of this graphical property.

        Returns:
            The interface name of this graphical property.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphicalProperty::getInterfaceName()
        """
        return str(self.get_com_property(self._com, "interfaceName"))

    @property
    def key(self) -> str:
        """Returns the key of this graphical property.

        Returns:
            The key of this graphical property.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphicalProperty::getKey()
        """
        return str(self.get_com_property(self._com, "key"))

    @property
    def value(self) -> str:
        """Returns the value of this graphical property.

        Returns:
            The value of this graphical property.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPGraphicalProperty::getValue()
        """
        return str(self.get_com_property(self._com, "value"))


IRPModelElement.register_wrapper("GraphicalProperty", IRPGraphicalProperty)
