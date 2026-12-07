"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPEvent``."""

from __future__ import annotations

from typing import cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interface_item import IRPInterfaceItem
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPEvent(IRPInterfaceItem):
    """Wraps ``IRPEvent``: an event in a Rhapsody model.

    pywin32 exposes the two JavaDoc accessor pairs as COM properties, so
    ``base_event`` and ``super_event`` are read/write Python properties.
    """

    # find_nested_element returns a generic dispatch; cast so this wrapper's
    # COM surface is the real IRPEvent interface.
    _PYWIN_INTERFACE = "IRPEvent"

    # IRPEvent method parity checklist:
    # [cast] _PYWIN_INTERFACE = "IRPEvent"  (original: generic/foreign dispatch)
    # [x] base_event                    [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPEvent]
    # [x] super_event                   [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPEvent]
    # [inherited] irp_classifier methods (covered by irp_classifier checklist)
    # [inherited] irp_interface_item methods (covered by irp_interface_item checklist)
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # [inherited] irp_unit methods (covered by irp_unit checklist)
    # No deprecated IRPEvent methods.

    @property
    def base_event(self) -> IRPEvent | None:
        """Returns the base event of this event.

        Returns:
            The base event, or None when this event has no base.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPEvent::getBaseEvent()
        """
        return cast(IRPEvent, self.wrap(self.get_com_property(self._com, "baseEvent")))

    @base_event.setter
    def base_event(self, base_event: IRPEvent) -> None:
        """Sets the base event of this event.

        Args:
            base_event: The base event.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPEvent::setBaseEvent(com.telelogic.rhapsody.core.IRPEvent baseEvent)
        """
        self.set_com_property(self._com, "baseEvent", base_event._com)

    @property
    def super_event(self) -> IRPEvent | None:
        """Returns the super event of this event.

        Returns:
            The super event, or None when this event has no super event.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPEvent::getSuperEvent()
        """
        return cast(IRPEvent, self.wrap(self.get_com_property(self._com, "superEvent")))

    @super_event.setter
    def super_event(self, super_event: IRPEvent) -> None:
        """Sets the super event of this event.

        Args:
            super_event: The super event.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPEvent::setSuperEvent(com.telelogic.rhapsody.core.IRPEvent superEvent)
        """
        self.set_com_property(self._com, "superEvent", super_event._com)


IRPModelElement.register_wrapper("Event", IRPEvent)
