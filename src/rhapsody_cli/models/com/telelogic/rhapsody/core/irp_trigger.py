"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPTrigger``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interface_item import IRPInterfaceItem


class IRPTrigger(IRPModelElement):
    """Wraps ``IRPTrigger``: the trigger portion of a transition.

    pywin32 exposes ``body`` as a read/write COM property and the remaining
    JavaDoc members as COM methods (``getItsOperation``, ``isOperation``,
    ``isTimeout``), so the wrapper keeps that shape.
    """

    # IRPTrigger method parity checklist:
    # [x] body                          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_its_operation             [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPInterfaceItem]
    # [x] is_operation                  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_timeout                    [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPTrigger methods.

    @property
    def body(self) -> str:
        """Returns the body text of the trigger.

        Returns:
            The trigger body text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTrigger::getBody()
        """
        return str(self.get_com_property(self._com, "body"))

    @body.setter
    def body(self, body: str) -> None:
        """Sets the body text of the trigger.

        Args:
            body: The trigger body text.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTrigger::setBody(java.lang.String body)
        """
        self.set_com_property(self._com, "body", body)

    def get_its_operation(self) -> IRPInterfaceItem | None:
        """Returns the operation associated with the trigger.

        Returns:
            The operation as an interface item, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTrigger::getItsOperation()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interface_item import IRPInterfaceItem

        return cast(IRPInterfaceItem, self.wrap(self.call_com(lambda: self._com.getItsOperation())))

    def is_operation(self) -> int:
        """Returns ``1`` when the trigger is an operation trigger.

        Returns:
            ``1`` if the trigger is an operation trigger, ``0`` otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTrigger::isOperation()
        """
        return int(self.call_com(lambda: self._com.isOperation()))

    def is_timeout(self) -> int:
        """Returns ``1`` when the trigger is a timeout trigger.

        Returns:
            ``1`` if the trigger is a timeout trigger, ``0`` otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPTrigger::isTimeout()
        """
        return int(self.call_com(lambda: self._com.isTimeout()))


IRPModelElement.register_wrapper("Trigger", IRPTrigger)
IRPModelElement.register_wrapper("InterfaceItemTrigger", IRPTrigger)
