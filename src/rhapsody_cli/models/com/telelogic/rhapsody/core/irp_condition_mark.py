"""Wrapper for the Rhapsody ``IRPConditionMark`` interface."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_message import IRPMessage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPConditionMark(IRPMessage):
    """Wraps ``IRPConditionMark``: represents condition marks in sequence diagrams.

    The Java interface declares no members of its own; the wrapper surface is
    inherited from ``IRPMessage`` and ``IRPModelElement``.
    """

    # IRPConditionMark method parity checklist:
    # [inherited] IRPMessage methods (covered by i_r_p_message checklist)

    # IRPConditionMark method parity checklist:
    # [inherited] irp_message methods (covered by irp_message checklist)
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPConditionMark methods.


IRPModelElement.register_wrapper("ConditionMark", IRPConditionMark)
