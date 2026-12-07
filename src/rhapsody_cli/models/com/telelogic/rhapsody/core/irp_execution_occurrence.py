"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPExecutionOccurrence``."""

from __future__ import annotations

from typing import cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_message import IRPMessage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPExecutionOccurrence(IRPModelElement):
    """Wraps ``IRPExecutionOccurrence``: a message execution occurrence.

    pywin32 exposes ``getMessage`` as the read-only COM property ``message``,
    so the wrapper uses a read-only Python property.
    """

    # IRPExecutionOccurrence method parity checklist:
    # [x] message                       [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPMessage]
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPExecutionOccurrence methods.

    @property
    def message(self) -> IRPMessage | None:
        """Returns the message associated with the execution occurrence.

        Returns:
            The message, or None.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPExecutionOccurrence::getMessage()
        """

        return cast(IRPMessage, self.wrap(self.get_com_property(self._com, "message")))


IRPModelElement.register_wrapper("ExecutionOccurrence", IRPExecutionOccurrence)
