"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPPin``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_connector import IRPConnector
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier


class IRPPin(IRPConnector):
    """Wraps ``IRPPin``: an action pin or activity parameter in an activity diagram.

    pywin32 exposes the JavaDoc get/set accessors as COM properties, so the
    Python surface uses ``@property`` accessors with setters.
    """

    # IRPPin method parity checklist:
    # [x] is_parameter                  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] pin_direction                 [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] pin_type                      [x] impl  [x] docstring  [x] unit test  [ ] integration test  [cast typing IRPModelElement|None→IRPClassifier]
    # [inherited] irp_connector methods (covered by irp_connector checklist)
    # [inherited] irp_state_vertex methods (covered by irp_state_vertex checklist)
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPPin methods.

    @property
    def is_parameter(self) -> int:
        """Checks whether the element is an activity parameter or an action pin.

        Returns:
            1 if the element is an activity parameter, 0 if the element is an
            action pin.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPPin::getIsParameter()
        """
        return int(self.get_com_property(self._com, "isParameter"))

    @is_parameter.setter
    def is_parameter(self, is_parameter: int) -> None:
        """Specifies whether the element should be an activity parameter or an action pin.

        Args:
            is_parameter: Use 1 for an activity parameter, 0 for an action pin.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPPin::setIsParameter(int isParameter)
        """
        self.set_com_property(self._com, "isParameter", is_parameter)

    @property
    def pin_direction(self) -> str:
        """Returns the direction of the pin/parameter: In, Out, or InOut.

        Returns:
            The direction of the pin/parameter.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPPin::getPinDirection()
        """
        return str(self.get_com_property(self._com, "pinDirection"))

    @pin_direction.setter
    def pin_direction(self, pin_direction: str) -> None:
        """Specifies the direction of the pin/parameter.

        Args:
            pin_direction: The direction to use: In, Out, or InOut.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPPin::setPinDirection(java.lang.String pinDirection)
        """
        self.set_com_property(self._com, "pinDirection", pin_direction)

    @property
    def pin_type(self) -> IRPClassifier:
        """Returns the type of the value held by the pin/parameter.

        Returns:
            The type of the value held by the pin/parameter.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPPin::getPinType()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier

        return cast(IRPClassifier, self.wrap(self.get_com_property(self._com, "pinType")))

    @pin_type.setter
    def pin_type(self, pin_type: IRPClassifier) -> None:
        """Specifies the type to use for the value held by the pin/parameter.

        Args:
            pin_type: The type to use for the value held by the pin/parameter.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPPin::setPinType(com.telelogic.rhapsody.core.IRPClassifier pinType)
        """
        self.set_com_property(self._com, "pinType", pin_type._com)


IRPModelElement.register_wrapper("Pin", IRPPin)
