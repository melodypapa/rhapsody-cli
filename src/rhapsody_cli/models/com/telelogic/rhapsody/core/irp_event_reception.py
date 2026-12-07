"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPEventReception``."""

from __future__ import annotations

from typing import cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event import IRPEvent
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interface_item import IRPInterfaceItem
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPEventReception(IRPInterfaceItem):
    """Wraps ``IRPEventReception``: an event reception on a classifier.

    pywin32 exposes both JavaDoc accessors as COM methods (``getEvent`` and
    ``setEvent``), so the wrapper keeps methods.
    """

    # addNewAggr returns a generic IRPModelElement dispatch; cast so the
    # type-specific COM methods below are actually available.
    _PYWIN_INTERFACE = "IRPEventReception"

    # IRPEventReception method parity checklist:
    # [cast] _PYWIN_INTERFACE = "IRPEventReception"  (original: generic/foreign dispatch)
    # [x] get_event                     [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPEvent]
    # [x] set_event                     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_classifier methods (covered by irp_classifier checklist)
    # [inherited] irp_interface_item methods (covered by irp_interface_item checklist)
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # [inherited] irp_unit methods (covered by irp_unit checklist)
    # No deprecated IRPEventReception methods.

    def get_event(self) -> IRPEvent | None:
        """Returns the event received by this event reception.

        Returns:
            The received event, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPEventReception::getEvent()
        """

        return cast(IRPEvent, self.wrap(self.call_com(lambda: self._com.getEvent())))

    def set_event(self, event: IRPEvent) -> None:
        """Sets the event received by this event reception.

        Args:
            event: The received event.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPEventReception::setEvent(com.telelogic.rhapsody.core.IRPEvent event)
        """
        self.call_com(lambda: self._com.setEvent(event._com))


IRPModelElement.register_wrapper("EventReception", IRPEventReception)
